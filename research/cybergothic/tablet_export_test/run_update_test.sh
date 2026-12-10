#!/usr/bin/env bash
set -euo pipefail
pkg=org.amelia.orange.research.cgupdat001
mkdir -p update-evidence
dump(){ adb shell uiautomator dump /sdcard/window.xml >/dev/null 2>&1 || true; adb exec-out cat /sdcard/window.xml > update-evidence/window.xml 2>/dev/null || true; }
wait_text(){ for _ in $(seq 1 25); do dump; if grep -q "$1" update-evidence/window.xml; then return 0; fi; sleep 2; done; return 1; }
fail(){ adb shell screencap -p /sdcard/failure.png || true; adb pull /sdcard/failure.png update-evidence/failure.png >/dev/null 2>&1 || true; adb logcat -d -t 500 > update-evidence/logcat.txt || true; echo "$1" >&2; exit 1; }
adb install /tmp/triple-before.apk
adb shell am start -n "$pkg/org.amelia.orange.MainActivity"
wait_text 'UPDATE FIXTURE READY' || fail 'Baseline fixture was not written'
adb install -r /tmp/triple-after.apk
adb shell am force-stop "$pkg"
adb shell am start -n "$pkg/org.amelia.orange.MainActivity"
wait_text 'MEMORY FIXTURE PRESERVED' || fail 'Synthetic memory did not survive the update'
echo 'PASS: same-package Android update preserved IndexedDB and localStorage fixtures.'
coordinates="$(python - <<'PY'
import re,xml.etree.ElementTree as ET
root=ET.parse('update-evidence/window.xml').getroot()
for node in root.iter():
 if 'Test saving a file' in (node.get('text','')+' '+node.get('content-desc','')):
  n=list(map(int,re.findall(r'\d+',node.get('bounds',''))))
  if len(n)==4: print((n[0]+n[2])//2,(n[1]+n[3])//2);break
PY
)"
[ -n "$coordinates" ] || fail 'No export button'
adb shell input tap $coordinates
wait_text 'OFFLINE EXPORT TEST PASSED' || fail 'Export did not pass after update'
folder="/sdcard/Android/data/$pkg/files/cybergothic-exports"
found="$(adb shell ls "$folder" | tr -d '\r' | grep '^cybergothic-92000001-.*\.zip$' | head -n 1)"
[ -n "$found" ] || fail 'No export archive'
adb pull "$folder/$found" update-evidence/export.zip >/dev/null
echo 'd7d87f1ecbf041f2eb646b972fad6b68b3080d60857796b8699ac5c16a5254e9  update-evidence/export.zip' | sha256sum -c -
echo 'PASS: updated Android app exported a checksum-verified fictional ZIP.'
adb install -r /tmp/triple-rollback.apk
adb shell am force-stop "$pkg"
adb shell am start -n "$pkg/org.amelia.orange.MainActivity"
wait_text 'MEMORY FIXTURE PRESERVED' || fail 'Synthetic memory did not survive the recovery update'
echo 'PASS: same-key original-code recovery update preserved both memory fixtures.'
