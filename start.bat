@echo off
title Lumina Lume — GNoME Screener
echo.
echo   LUMINA LUME / GNoME Screener
echo   --------------------------------
echo   Starting local proxy server...
echo   http://localhost:8181
echo.

cd /d "%~dp0"

REM Try python, then python3
where python >nul 2>&1
if %errorlevel%==0 (
    python -c "import requests" >nul 2>&1
    if %errorlevel% neq 0 (
        echo   Installing requests library...
        pip install requests -q
    )
    start "" "http://localhost:8181"
    python proxy.py
    goto :end
)

where python3 >nul 2>&1
if %errorlevel%==0 (
    python3 -c "import requests" >nul 2>&1
    if %errorlevel% neq 0 (
        echo   Installing requests library...
        pip3 install requests -q
    )
    start "" "http://localhost:8181"
    python3 proxy.py
    goto :end
)

echo   ERROR: Python not found. Install Python 3.8+ and re-run.
pause
:end
