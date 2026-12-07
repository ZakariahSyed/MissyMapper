@echo off
REM Builds dist\MissyMapper.exe (run on Windows with Python installed)

REM Always work from the folder this file lives in, even if launched from elsewhere
cd /d "%~dp0"

python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto fail

python -m PyInstaller --onefile --noconsole --collect-all vgamepad --icon missy.ico --add-data "missy.ico;." --add-data "missy_logo.png;." --name MissyMapper missymapper.py
if errorlevel 1 goto fail

echo.
echo Done. Your executable is at: %~dp0dist\MissyMapper.exe
pause
exit /b 0

:fail
echo.
echo BUILD FAILED. Read the messages above, then see TROUBLESHOOTING.md.
pause
exit /b 1
