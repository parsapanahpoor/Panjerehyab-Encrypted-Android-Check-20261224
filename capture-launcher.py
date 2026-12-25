"""Capture only disposable emulator's launcher and Android App Info icon."""
import pathlib
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

prefix = sys.argv[1]
out = pathlib.Path("evidence")
out.mkdir(exist_ok=True)
package = "ir.panjerehyab.twa"

def adb(*args, check=True, **kwargs):
    return subprocess.run(["adb", *args], check=check, **kwargs)

def screenshot(name):
    with (out / f"{prefix}-{name}.png").open("wb") as file:
        adb("exec-out", "screencap", "-p", stdout=file)

def dump(name):
    path = f"/sdcard/{prefix}-{name}.xml"
    adb("shell", "uiautomator", "dump", path, check=False)
    local = out / f"{prefix}-{name}.xml"
    adb("pull", path, str(local), check=False)
    try:
        return list(ET.parse(local).getroot().iter("node"))
    except (OSError, ET.ParseError):
        return []

try:
    adb("shell", "input", "keyevent", "KEYCODE_HOME")
    time.sleep(2)
    raw = adb("shell", "wm", "size", capture_output=True, text=True).stdout
    w, h = map(int, re.findall(r"(\d+)x(\d+)", raw)[-1])
    adb("shell", "input", "swipe", str(w//2), str(int(h*.90)), str(w//2), str(int(h*.22)), "350")
    time.sleep(2)
    found = False
    for attempt in range(5):
        nodes = dump(f"launcher-{attempt}")
        found = any(
            "پنجره" in (n.get("text", "") + n.get("content-desc", ""))
            or (n.get("text", "") + n.get("content-desc", "")).strip() == "Windows"
            for n in nodes
        )
        if found:
            screenshot("launcher")
            break
        adb("shell", "input", "swipe", str(w//2), str(int(h*.79)), str(w//2), str(int(h*.25)), "350")
        time.sleep(1)
    if not found:
        screenshot("launcher-unlocated")
    (out / f"{prefix}-launcher-status.txt").write_text(f"Launcher label located: {found}")
finally:
    # Android Settings explicitly resolves the installed package and displays its app icon.
    adb("shell", "am", "start", "-W", "-a", "android.settings.APPLICATION_DETAILS_SETTINGS", "-d", "package:"+package)
    time.sleep(2)
    screenshot("app-info")
    dump("app-info")
    adb("shell", "input", "keyevent", "KEYCODE_HOME")