"""Dismiss only the precise disposable Chrome uninstall-data prompt using Keep Data."""
import pathlib
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

prefix = sys.argv[1]
out = pathlib.Path("evidence")
out.mkdir(exist_ok=True)
path = f"/sdcard/{prefix}-chrome-data.xml"
local = out / f"{prefix}-chrome-data.xml"
subprocess.run(["adb", "shell", "uiautomator", "dump", path], check=False)
subprocess.run(["adb", "pull", path, str(local)], check=False)
try:
    chrome = [n for n in ET.parse(local).getroot().iter("node") if n.get("package") == "com.android.chrome"]
except (OSError, ET.ParseError):
    chrome = []
if any("also has data in Chrome" in n.get("text", "") for n in chrome):
    buttons = [n for n in chrome if n.get("text") == "Keep Data" and n.get("clickable") == "true"]
    if len(buttons) != 1:
        raise RuntimeError("Unexpected Chrome uninstall-data prompt; refusing to tap")
    box = list(map(int, re.findall(r"\d+", buttons[0].get("bounds", ""))))
    if len(box) != 4:
        raise RuntimeError("No current bounds for Keep Data")
    subprocess.run(["adb", "shell", "input", "tap", str((box[0]+box[2])//2), str((box[1]+box[3])//2)], check=True)
    time.sleep(3)
    print("Dismissed exact disposable Chrome prompt with Keep Data")
else:
    print("No matching Chrome uninstall-data prompt shown")