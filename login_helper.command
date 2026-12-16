#!/bin/bash
# Double-click to open the KUBE Gate sign-in helper on localhost.
cd "$(dirname "$0")" || exit 1
PORT=8765
# start a tiny local web server in the background (quietly)
( python3 -m http.server "$PORT" --bind 127.0.0.1 >/dev/null 2>&1 & ) 2>/dev/null
sleep 1
open "http://localhost:${PORT}/login_helper.html" 2>/dev/null
echo "The sign-in page opened at http://localhost:${PORT}/login_helper.html"
echo "Sign in, copy the Email + Refresh token into Home Assistant, then close this window."
