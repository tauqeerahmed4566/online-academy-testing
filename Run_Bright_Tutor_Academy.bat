@echo off
title Bright Tutor Academy - Web Server
color 1F

echo ========================================================
echo        BRIGHT TUTOR ACADEMY - WEB SERVER LAUNCHER
echo ========================================================
echo.
echo Starting Bright Tutor Academy Web Application...
echo.

cd /d "%~dp0"

start "" http://127.0.0.1:5000

if exist "C:\Program Files\IBM\SPSS Statistics\Python3\python.exe" (
    "C:\Program Files\IBM\SPSS Statistics\Python3\python.exe" app.py
) else (
    python app.py
)

pause
