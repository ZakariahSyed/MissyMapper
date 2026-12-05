@echo off
REM Runs MissyMapper straight from source (no .exe needed) and asks for administrator rights.

REM Relaunch as administrator if not already
net session >nul 2>&1
if errorlevel 1 (
    powershell -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

REM Admin windows can start in System32, so move to this file's folder
cd /d "%~dp0"

python -m pip install -r requirements.txt
if errorlevel 1 goto fail

python missymapper.py
if errorlevel 1 goto fail
exit /b 0

:fail
echo.
echo MissyMapper could not start. Read the messages above, then see TROUBLESHOOTING.md.
pause
exit /b 1
