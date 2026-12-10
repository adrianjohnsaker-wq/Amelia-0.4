#!/usr/bin/env bash
set -euo pipefail
pkg=org.amelia.orange.research.cgexp01x00
mkdir -p emulator-evidence
adb install -r /tmp/cybergothic-export-test.apk
adb shell am start -n "$pkg/org.amelia.orange.MainActivity"
sleep 8
coordinates=""
for attempt in $(seq 1 15); do
  adb shell uiautomator dump /sdcard/window.xml >/dev/null 2>&1 || true
  adb exec-out cat /sdcard/window.xml > emulator-evidence/window.xml 2>/dev/null || true
  coordinates="$(python - <<'PY'
import re,xml.etree.ElementTree as ET
try:
 root=ET.parse('emulator-evidence/window.xml').getroot()
 for node in root.iter():
  if 'Test saving a file' in (node.get('text','')+' '+node.get('content-desc','')):
   n=list(map(int,re.findall(r'\d+',node.get('bounds',''))))
   if len(n)==4: print((n[0]+n[2])//2,(n[1]+n[3])//2);break
except (OSError,ET.ParseError): pass
PY
)"
  [ -n "$coordinates" ] && break
  sleep 2
done
if [ -z "$coordinates" ]; then
  adb shell screencap -p /sdcard/test.png || true
  adb pull /sdcard/test.png emulator-evidence/test.png || true
  echo "Test button was not present in accessibility tree" >&2
  exit 1
fi
adb shell input tap $coordinates
folder="/sdcard/Android/data/$pkg/files/cybergothic-exports"
found=""
for attempt in $(seq 1 40); do
  found="$(adb shell ls "$folder" 2>/dev/null | tr -d '\r' | grep '^cybergothic-92000001-.*\.zip$' | head -n 1 || true)"
  [ -n "$found" ] && break
  sleep 2
done
adb shell uiautomator dump /sdcard/window-final.xml >/dev/null 2>&1 || true
adb exec-out cat /sdcard/window-final.xml > emulator-evidence/window-final.xml 2>/dev/null || true
adb shell screencap -p /sdcard/final.png || true
adb pull /sdcard/final.png emulator-evidence/final.png >/dev/null 2>&1 || true
if [ -z "$found" ]; then
  adb logcat -d -t 400 > emulator-evidence/logcat.txt
  echo "No exported fixture was found" >&2
  exit 1
fi
adb pull "$folder/$found" emulator-evidence/export.zip >/dev/null
echo 'd7d87f1ecbf041f2eb646b972fad6b68b3080d60857796b8699ac5c16a5254e9  emulator-evidence/export.zip' | sha256sum -c -
echo "PASS: isolated Android WebView exported and verified a fictional ZIP."
