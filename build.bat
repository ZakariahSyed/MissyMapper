@echo off
REM Builds dist\MissyMapper.exe (run on Windows with Python installed)
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --onefile --noconsole --collect-all vgamepad --name MissyMapper missymapper.py
echo.
echo Done. Your executable is in the dist folder.
pause
