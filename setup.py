#!/usr/bin/python3
"""Install the Misty Lake panel layout from a running XFCE X11 session."""

import argparse
import json
import os
import re
import shutil
import subprocess as sp
import time
from pathlib import Path

import dbus

home = Path.home()
config = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")
panel = config / "xfce4/panel"
css = config / "gtk-3.0/gtk.css"
assets = Path(__file__).resolve().parent / "assets"
state = config / "xfce4/misty-lake"
live = state / "assets"
backup = state / "backup"
channel = "xfce4-panel"
types = {
    k: getattr(dbus, k)
    for k in ("String", "UInt32", "Int32", "Boolean", "Double", "UInt64", "Int64")
}
launchers = {
    13: ("Terminal", "exo-open --launch TerminalEmulator", "org.xfce.terminalemulator"),
    14: ("Files", "exo-open --launch FileManager", "org.xfce.filemanager"),
    15: ("Browser", "exo-open --launch WebBrowser", "org.xfce.webbrowser"),
    16: ("App Finder", "xfce4-appfinder", "org.xfce.appfinder"),
}


def encode(v):
    if isinstance(v, dbus.Array):
        return ["Array", [encode(item) for item in v]]
    name = type(v).__name__
    if name not in types:
        raise ValueError(name)
    return [name, v]


def decode(pair):
    name, value = pair
    if name == "Array":
        return dbus.Array([decode(i) for i in value], signature="v")
    return types[name](value)


def put(key, value, group=channel):
    if type(value) == int:
        value = dbus.UInt32(value)
    if type(value) == list:
        value = dbus.Array([dbus.Int32(i) for i in value], signature="v")
    xf.SetProperty(group, key, value)


def screens():
    result = {}
    for line in sp.check_output(
        ["xrandr", "--listactivemonitors"], text=True
    ).splitlines()[1:]:
        m = re.search(r"(\d+)(?:/\d+)?x(\d+)(?:/\d+)?([+-]\d+)([+-]\d+)", line)
        if m:
            result[line.split()[-1]] = tuple(map(int, m.groups()))
    return result


def extras():
    changes = [
        ("xfwm4", "/general/workspace_count", dbus.Int32(4)),
        ("xfwm4", "/general/use_compositing", True),
    ]
    for name in selected:
        for w in range(4):
            base = f"/backdrop/screen0/monitor{name}/workspace{w}/"
            changes.extend(
                [
                    (
                        "xfce4-desktop",
                        base + "last-image",
                        str(live / (args.wallpaper + ".png")),
                    ),
                    ("xfce4-desktop", base + "image-style", dbus.Int32(5)),
                ]
            )
    if args.themes:
        changes.extend(
            [
                ("xsettings", "/Net/ThemeName", "MacTahoe-Dark"),
                ("xfwm4", "/general/theme", "MacTahoe-Dark"),
                ("xsettings", "/Net/IconThemeName", "WhiteSur-dark"),
            ]
        )
    return changes


def save():
    old = xf.GetAllProperties(channel, "/")
    other = [
        [g, k, encode(xf.GetProperty(g, k)) if xf.PropertyExists(g, k) else None]
        for g, k, _ in extras()
    ]
    data = json.dumps([{str(k): encode(v) for k, v in old.items()}, other])
    backup.mkdir(parents=True, mode=0o700)
    if panel.exists():
        shutil.copytree(panel, backup / "panel", symlinks=True)
    if css.exists():
        shutil.copy2(css, backup / "gtk.css")
    (backup / "settings.json").write_text(data)


def restore():
    old, other = json.loads((backup / "settings.json").read_text())
    for key in ("/panels", "/plugins"):
        if any(
            k == key or k.startswith(key + "/")
            for k in xf.GetAllProperties(channel, "/")
        ):
            xf.ResetProperty(channel, key, True)
    for key, val in old.items():
        put(key, decode(val))
    for g, k, val in other:
        if val is None and xf.PropertyExists(g, k):
            xf.ResetProperty(g, k, False)
        elif val is not None:
            put(k, decode(val), g)
    saved = state / time.strftime("replaced-%Y%m%d-%H%M%S")
    saved.mkdir()
    for dest, src in [(panel, backup / "panel"), (css, backup / "gtk.css")]:
        if dest.exists():
            shutil.move(dest, saved / dest.name)
        if src.exists():
            shutil.move(src, dest)
    shutil.move(backup, saved / "snapshot")
    if live.exists():
        shutil.move(live, saved / "assets")
    print("Restored previous settings. Replaced files saved in", saved)


def layout(index, name):
    width, height, x, y = outputs[name]
    offset = index * 100
    top = 1 + index * 2

    def plugin(i, kind, **props):
        key = f"/plugins/plugin-{offset + i}"
        put(key, kind)
        for k, v in props.items():
            put(key + "/" + k.replace("_", "-"), v)

    for i in [1, 32]:
        plugin(
            i,
            "applicationsmenu",
            show_button_title=False,
            button_icon=str(live / "peaks.svg"),
        )
    plugin(2, "tasklist", grouping=1, show_labels=False, include_all_monitors=True)
    for i in (3, 5, 7):
        plugin(i, "separator", style=0, expand=i != 5)
    plugin(4, "pager", rows=2, miniature_view=False, workspace_scrolling=True)
    plugin(
        8,
        "clock",
        mode=2,
        digital_layout=3,
        digital_time_format="%a %d %b   %-I:%M %p",
        digital_time_font="Sans Medium 11",
    )
    plugin(10, "actions", appearance=1, title=1)
    plugin(30, "notification-plugin")
    plugin(
        31,
        "pulseaudio",
        enable_keyboard_shortcuts=index == 0,
        enable_multimedia_keys=index == 0,
    )
    if index == 0:
        plugin(6, "systray", square_icons=True, symbolic_icons=True)
        plugin(25, "xfce4-clipman-plugin")
    for i, (title, cmd, icon) in launchers.items():
        folder = panel / f"launcher-{offset + i}"
        folder.mkdir()
        (folder / "app.desktop").write_text(
            f"[Desktop Entry]\nType=Application\nName={title}\nExec={cmd}\nIcon={icon}\nTerminal=false\n"
        )
        plugin(
            i, "launcher", items=dbus.Array([dbus.String("app.desktop")], signature="v")
        )
    for i, mode, period in [(41, "net", 10000), (42, "weather", 120000)]:
        if i == 42 and not args.weather:
            continue
        plugin(i, "genmon")
        (panel / f"genmon-{offset + i}.rc").write_text(
            f'Command=/usr/bin/python3 "{live}/status.py" {mode}\nUseLabel=0\nUpdatePeriod={period}\n'
        )
    ids = (
        [1, 4, 10, 3, 8, 7]
        + ([42] if args.weather else [])
        + [41, 31, 30]
        + ([25, 6] if not index else [])
        + [5]
    )
    for dock in (False, True):
        prefix = f"/panels/panel-{top + int(dock)}/"
        color = [0.105, 0.11, 0.16, 0.91] if dock else [0.008, 0.009, 0.018, 0.87]
        order = [32, 13, 15, 14, 16, 2] if dock else ids
        props = {
            "position": f"p={10 if dock else 6};x={x + width // 2};y={y + height - 32 if dock else y}",
            "output-name": name,
            "position-locked": True,
            "span-monitors": False,
            "mode": 0,
            "length": 1.0 if dock else 100.0,
            "length-adjust": True,
            "size": 74 if dock else 40,
            "icon-size": 52 if dock else 20,
            "autohide-behavior": 2 if dock else 0,
            "background-style": 1,
            "background-rgba": dbus.Array(color, signature="v"),
            "plugin-ids": [offset + i for i in order],
        }
        for k, v in props.items():
            put(prefix + k, v)


def install():
    shutil.copytree(assets, live)
    if args.weather:
        (live / "weather.txt").write_text(args.weather)
    if panel.exists():
        panel.rename(backup / "original-directory")
    panel.mkdir(parents=True)
    css.parent.mkdir(parents=True, exist_ok=True)
    with css.open("a") as f:
        f.write("\n" + (live / "panel.css").read_text())
    for key in ("/panels", "/plugins"):
        if any(
            k == key or k.startswith(key + "/")
            for k in xf.GetAllProperties(channel, "/")
        ):
            xf.ResetProperty(channel, key, True)
    put("/configver", dbus.Int32(2))
    put("/panels/dark-mode", True)
    for i, name in enumerate(selected):
        layout(i, name)
    put("/panels", list(range(1, len(selected) * 2 + 1)))
    for g, k, v in extras():
        put(k, v, g)


def main():
    global xf, outputs, selected, args
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["check", "install", "restore", "group-tray"])
    ap.add_argument(
        "--outputs", nargs="+", help="One or two xrandr outputs, tray first"
    )
    ap.add_argument("--weather", metavar="LAT,LON")
    ap.add_argument(
        "--themes",
        action="store_true",
        help="Use installed MacTahoe-Dark and WhiteSur-dark",
    )
    ap.add_argument(
        "--wallpaper",
        choices=["misty-lake", "amber-summit", "neon-summit"],
        default="misty-lake",
    )
    args = ap.parse_args()
    if (
        os.getuid() == 0
        or not os.getenv("DISPLAY")
        or os.getenv("XDG_SESSION_TYPE") == "wayland"
    ):
        ap.error("Run as your desktop user in XFCE on X11")
    xf = dbus.Interface(
        dbus.SessionBus().get_object("org.xfce.Xfconf", "/org/xfce/Xfconf"),
        "org.xfce.Xfconf",
    )
    if args.action == "group-tray":
        if (
            not (backup / "settings.json").exists()
            or xf.GetProperty(channel, "/plugins/plugin-6") != "systray"
        ):
            ap.error("Install this layout first")
        for suffix in ("items", "legacy-items"):
            key = "/plugins/plugin-6/known-" + suffix
            if xf.PropertyExists(channel, key):
                put("/plugins/plugin-6/hidden-" + suffix, xf.GetProperty(channel, key))
        print("Grouped known tray icons. Use the tray arrow to reveal them.")
        return
    if args.action == "restore":
        if not (backup / "settings.json").exists():
            ap.error("No backup found")
    else:
        outputs = screens()
        selected = args.outputs or list(outputs)
        if (
            not 1 <= len(selected) <= 2
            or len(set(selected)) != len(selected)
            or not set(selected) <= outputs.keys()
        ):
            ap.error(f"Choose one or two unique outputs from {list(outputs)}")
        if args.weather:
            lat, lon = map(float, args.weather.split(","))
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                ap.error("Invalid coordinates")
        if args.themes:
            for folder in ("themes/MacTahoe-Dark", "icons/WhiteSur-dark"):
                if not any(
                    (root / folder).is_dir()
                    for root in [home / ".local/share", Path("/usr/share")]
                ):
                    ap.error("Missing " + folder)
        missing = [
            cmd
            for cmd in [
                "xfce4-panel",
                "xfdesktop",
                "exo-open",
                "xfce4-appfinder",
                "nm-connection-editor",
                "ip",
                "xclip",
                "curl",
            ]
            if not shutil.which(cmd)
        ]
        for plugin in [
            "notification-plugin",
            "pulseaudio",
            "xfce4-clipman-plugin",
            "genmon",
        ]:
            if not Path(f"/usr/share/xfce4/panel/plugins/{plugin}.desktop").exists():
                missing.append(plugin)
        print(
            "Displays:",
            selected,
            "Wallpaper:",
            args.wallpaper,
            "Weather:",
            bool(args.weather),
            "Backup:",
            backup,
        )
        if missing:
            ap.error("Missing: " + ", ".join(missing))
        if args.action == "check":
            return
        if backup.exists() or live.exists() or css.is_symlink() or panel.is_symlink():
            ap.error("Restore first or check for symlinked panel/gtk.css")
    sp.run(["xfce4-panel", "--quit"], check=True)
    try:
        time.sleep(1)
        if args.action == "restore":
            restore()
        else:
            state.mkdir(mode=0o700, parents=True, exist_ok=True)
            save()
            try:
                install()
            except BaseException:
                restore()
                raise
    finally:
        sp.Popen(
            ["xfce4-panel"],
            start_new_session=True,
            stdin=sp.DEVNULL,
            stdout=sp.DEVNULL,
            stderr=sp.DEVNULL,
        )
        sp.run(["xfdesktop", "--reload"], check=False)


if __name__ == "__main__":
    main()
