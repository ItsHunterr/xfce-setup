#!/usr/bin/python3
"""Optional Misty Lake terminal setup, independent of the desktop layout."""

import argparse
import fcntl
import json
import os
import shutil
import subprocess as sp
import time
from pathlib import Path

src = Path(__file__).resolve().parent / "terminal"
cfg = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
state = cfg / "misty-lake-terminal"
manifest = state / "manifest.json"
xf = ["xfconf-query", "-c", "xfwm4", "-p", "/general/use_compositing"]


def launch():
    entry = cfg / "autostart/misty-lake-blur.desktop"
    entry.write_text(
        '[Desktop Entry]\nType=Application\nName=Misty Lake terminal blur\nOnlyShowIn=XFCE;\nExec=/usr/bin/python3 "'
        + str(state / "blur.py")
        + '"\n'
    )
    with (state / "picom.log").open("w") as log:
        proc = sp.Popen(
            ["/usr/bin/python3", str(state / "blur.py")],
            stdout=log,
            stderr=sp.STDOUT,
            stdin=sp.DEVNULL,
            start_new_session=True,
        )
    for _ in range(60):
        time.sleep(0.1)
        if proc.poll() is not None:
            break
        if (state / "ready").exists():
            return
    raise RuntimeError("Picom failed to start. Check picom.log in the saved archive.")


def restore():
    meta = json.loads(manifest.read_text())
    if meta["compositor"]:
        (state / "stop").touch()
        with (state / "active.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            sp.run(xf + ["-s", meta["compositor"]], check=True)
    for rel in meta["files"]:
        target = cfg / rel
        old = state / "original" / rel
        if target.exists():
            saved = state / "replaced" / rel
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, saved)
        if old.exists():
            shutil.copy2(old, target)
        else:
            target.unlink(missing_ok=True)
    archive = state.with_name("misty-lake-terminal-" + str(time.time_ns()))
    state.rename(archive)
    print("Restored. Archived files:", archive)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["check", "install", "restore"])
    ap.add_argument("--otter", action="store_true")
    ap.add_argument("--blur", action="store_true")
    args = ap.parse_args()
    if os.getuid() == 0:
        ap.error("Run as your desktop user")
    if args.action == "restore":
        if not manifest.exists():
            ap.error("No terminal backup found")
        restore()
        return
    if state.exists():
        ap.error("Existing setup found. Restore before reinstalling.")
    files = ["alacritty/alacritty.toml"]
    commands = ["alacritty"]
    if args.otter:
        commands.append("neofetch")
        files.extend(["neofetch/config.conf", "neofetch/otter-shaded.txt"])
    if args.blur:
        if os.getenv("XDG_SESSION_TYPE") != "x11" or not os.getenv("DISPLAY"):
            ap.error("Blur requires an XFCE X11 session")
        commands.extend(["picom", "xfconf-query"])
        files.append("autostart/misty-lake-blur.desktop")
        if any(
            (cfg / "autostart" / n).exists()
            for n in (
                "picom.desktop",
                "misty-alacritty.desktop",
                "misty-lake-blur.desktop",
            )
        ):
            ap.error(
                "Existing compositor startup found. Use your existing Picom setup."
            )
    missing = [cmd for cmd in commands if not shutil.which(cmd)]
    if missing:
        ap.error("Missing: " + ", ".join(missing))
    for rel in files:
        target = cfg / rel
        if (
            target.is_symlink()
            or target.parent.is_symlink()
            or (target.exists() and not target.is_file())
        ):
            ap.error("Manage this path manually: " + str(target))
    compositor = sp.check_output(xf, text=True).strip() if args.blur else None
    if args.blur and compositor != "true":
        ap.error("Expected the built-in XFWM compositor. Do not run two compositors.")
    print("Targets:", *files, sep="\n  ")
    print("Private backup:", state)
    if args.action == "check":
        return
    state.mkdir(mode=0o700, parents=True)
    for rel in files:
        target = cfg / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            old = state / "original" / rel
            old.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, old)
    manifest.write_text(json.dumps({"files": files, "compositor": compositor}))
    try:
        shutil.copyfile(src / "alacritty.toml", cfg / files[0])
        if args.otter:
            shutil.copyfile(src / "otter-shaded.txt", cfg / "neofetch/otter-shaded.txt")
            with (cfg / "neofetch/config.conf").open("a") as f:
                f.write("\n" + (src / "otter.conf").read_text())
        if args.blur:
            for name in ("blur.py", "picom.conf"):
                shutil.copy2(src / name, state / name)
            launch()
    except BaseException:
        restore()
        raise
    print("Installed. Open Alacritty" + (" and run neofetch." if args.otter else "."))


if __name__ == "__main__":
    main()
