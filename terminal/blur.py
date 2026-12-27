#!/usr/bin/python3
"""Run one Picom instance and return compositing to XFWM when it exits."""

import fcntl
import signal
import subprocess as sp
import time
from pathlib import Path

base = Path(__file__).resolve().parent
control = ["xfconf-query", "-c", "xfwm4", "-p", "/general/use_compositing"]
stopping = False


def stop(*_):
    global stopping
    stopping = True


def main():
    lock = (base / "active.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s, stop)
    marker = base / "stop"
    if marker.exists():
        return
    old = sp.check_output(control, text=True).strip()
    if old not in ("true", "false"):
        raise RuntimeError("Unexpected XFWM compositor setting")
    proc = None
    ready = base / "ready"
    try:
        sp.run(control + ["-s", "false"], check=True)
        time.sleep(0.7)
        if stopping or marker.exists():
            return
        proc = sp.Popen(["picom", "--config", str(base / "picom.conf")])
        time.sleep(1)
        if proc.poll() is not None:
            raise RuntimeError("Picom startup failed")
        ready.touch()
        while not stopping and not marker.exists():
            if proc.poll() is not None:
                raise RuntimeError("Picom exited")
            time.sleep(0.4)
    finally:
        ready.unlink(missing_ok=True)
        if proc and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=4)
            except sp.TimeoutExpired:
                proc.kill()
                proc.wait()
        sp.run(control + ["-s", "true"], check=False)


if __name__ == "__main__":
    main()
