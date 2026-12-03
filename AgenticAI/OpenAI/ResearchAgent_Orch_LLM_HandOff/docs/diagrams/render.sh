#!/bin/sh
# Render the LinkedIn/README diagrams (1080x1350 @2x) with headless Chrome.
cd "$(dirname "$0")"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
for name in agent-collaboration research-lifecycle; do
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --window-size=1080,1350 --screenshot="$PWD/../$name.png" "file://$PWD/$name.html" >/dev/null 2>&1
done
