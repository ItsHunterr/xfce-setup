#!/usr/bin/python3
import html
import json
import subprocess as sp
import sys
import time
from pathlib import Path


def display(label, tip, cmd, icon="", textcmd=None):
    if icon:
        print(f"<icon>{icon}-symbolic</icon><iconclick>{cmd}</iconclick>", end="")
    if not label:
        print(f"<tool>{html.escape(tip)}</tool>")
        return
    print(
        f'<txt><span font="Monospace 11" foreground="#e3e7f3">{label} </span></txt><txtclick>{textcmd or cmd}</txtclick><tool>{html.escape(tip)}</tool>'
    )


mode = sys.argv[1]
if mode == "copy":
    from ipaddress import IPv4Address

    value = str(IPv4Address(sys.argv[2]))
    sp.run(
        ["xclip", "-selection", "clipboard", "-in"], input=value.encode(), check=True
    )
elif mode == "stats":

    def cpu():
        v = list(map(int, open("/proc/stat").readline().split()[1:9]))
        return sum(v), v[3] + v[4]

    a, b = cpu()
    time.sleep(0.4)
    c, d = cpu()
    m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo")}
    ram = 100 * (1 - m["MemAvailable"] / m["MemTotal"])
    pct = 100 * (1 - (d - b) / max(1, c - a))
    display(
        f'<span foreground="#a8b7ff">CPU</span> {pct:2.0f}%  <span foreground="#a8b7ff">RAM</span> {ram:2.0f}%',
        "Open Task Manager",
        "xfce4-taskmanager",
    )
elif mode == "net":
    routes = json.loads(sp.check_output(["ip", "-j", "-4", "route", "show", "default"]))
    dev = next((r["dev"] for r in routes if "dev" in r), "")
    wifi = dev and Path("/sys/class/net", dev, "wireless").exists()
    addr = next(
        (
            a["local"]
            for r in json.loads(sp.check_output(["ip", "-j", "-4", "addr"]))
            if r["ifname"] == dev
            for a in r["addr_info"]
            if a["scope"] == "global"
        ),
        "Offline",
    )
    network = addr + " · " + dev
    import re

    stats = sp.check_output(["/usr/bin/python3", __file__, "stats"], text=True)
    network += "\n" + re.sub("<[^>]*>", "", stats.split("</txt>")[0]).strip()
    display(
        addr,
        network + "\nClick IP to copy · Click icon for settings",
        "nm-connection-editor",
        "network-wireless-signal-excellent"
        if wifi
        else "network-wired"
        if dev
        else "network-wired-disconnected",
        f'/usr/bin/python3 "{__file__}" copy {addr}' if addr != "Offline" else "true",
    )
elif mode == "weather":
    import fcntl

    coords = Path(__file__).with_name("weather.txt").read_text().strip()
    lat, lon = map(float, coords.split(","))
    assert -90 <= lat <= 90 and -180 <= lon <= 180
    (Path.home() / ".cache").mkdir(exist_ok=True)
    cache = Path.home() / f".cache/xfce-peaks-{lat}-{lon}"
    with cache.open("a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        try:
            stamp, w = json.load(f)
        except Exception:
            stamp, w = 0, None
        age = time.time() - stamp
        if age >= 900:
            try:
                w = json.loads(
                    sp.check_output(
                        [
                            "curl",
                            "-fsS",
                            "--max-time",
                            "6",
                            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,weather_code,is_day",
                        ]
                    )
                )["current"]
                f.seek(0)
                f.truncate()
                json.dump([time.time(), w], f)
                age = 0
            except Exception:
                pass
    code = w["weather_code"] if w else 3
    sym = (
        ("clear" if w["is_day"] else "clear-night")
        if code == 0
        else "few-clouds"
        if code < 3
        else "overcast"
        if code == 3
        else "fog"
        if code < 50
        else "storm"
        if code >= 95
        else "snow"
        if 71 <= code <= 77
        else "showers"
    )
    label = f"{w['temperature_2m']:.1f} °C" if w and age < 7200 else "— °C"
    display(
        label + (" *" if w and 900 <= age < 7200 else ""),
        "Weather · Open-Meteo" + (" · Last reading" if age >= 900 else ""),
        "exo-open --launch WebBrowser https://open-meteo.com/",
        "weather-" + sym,
    )
