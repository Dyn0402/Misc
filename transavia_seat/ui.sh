#!/bin/bash
# Drive an unlocked, USB-connected Android phone one step at a time.
# ui.sh              list the text on screen (text | description [bounds])
# ui.sh X Y [WAIT]   tap at X Y, wait WAIT seconds (default 5), then list
# A screenshot is saved to $UI_SHOT (default /tmp/ui_shot.png).
A=$(command -v adb || echo "$HOME/Android/Sdk/platform-tools/adb")
if ! "$A" shell dumpsys window | grep -q 'mDreamingLockscreen=false'; then
  echo "phone is locked or not connected" >&2; exit 1
fi
if [ -n "$2" ]; then "$A" shell input tap "$1" "$2"; sleep "${3:-5}"; fi
"$A" exec-out screencap -p > "${UI_SHOT:-/tmp/ui_shot.png}"
"$A" shell uiautomator dump /sdcard/u.xml >/dev/null
"$A" exec-out cat /sdcard/u.xml | python3 -c "
import html, re, sys
for n in re.findall(r'<node [^>]*>', sys.stdin.read()):
    g = lambda k: html.unescape(re.search(k + r'=\"([^\"]*)\"', n).group(1))
    if g('text') or g('content-desc'):
        print(g('text')[:150], '|', g('content-desc')[:150], g('bounds'))"
"$A" shell rm -f /sdcard/u.xml
