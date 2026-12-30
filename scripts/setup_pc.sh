#!/usr/bin/env bash
# PC-side helper: checks the four client tools this library needs.
set -e
for t in adb ssh tailscale python3; do
  if command -v "$t" >/dev/null 2>&1; then echo "OK   $t"; else echo "MISS $t - install it first"; fi
done
echo "adb:     Android platform-tools  https://developer.android.com/tools/adb"
echo "tailscale: https://tailscale.com/download"
python3 -m pip install -e . && echo "phone-relay-lib installed"
