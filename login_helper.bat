@echo off
rem Double-click to open the KUBE Gate sign-in helper on localhost.
cd /d "%~dp0"
set PORT=8765
start "" python -m http.server %PORT% --bind 127.0.0.1
timeout /t 1 >nul
start "" "http://localhost:%PORT%/login_helper.html"
echo The sign-in page opened at http://localhost:%PORT%/login_helper.html
echo Sign in, copy the Email + Refresh token into Home Assistant.
