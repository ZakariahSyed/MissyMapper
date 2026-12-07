# Keyboard to Xbox

A small Windows app that maps keyboard keys to a virtual Xbox controller.

- Choose your own on/off hotkey (default: F8)
- Double-click any control to rebind it
- Settings save automatically to `~/.missymapper.json`
- While ON, mapped keys go only to the controller; while OFF, the keyboard works normally

## Run from source
1. Install Python for Windows
2. `pip install -r requirements.txt` (the first vgamepad install prompts for the ViGEmBus driver; accept it)
3. `python missymapper.py`

## Run without building (as administrator)
Double-click `run.bat`. It installs requirements, asks for administrator rights and starts the app. Useful if antivirus blocks the exe or the game needs admin.

## Build an .exe
Double-click `build.bat`. The result is `dist\MissyMapper.exe`.

## Icon
The app icon is `missy.ico` and the picture shown in the window is `missy_logo.png` (both are Missy). Replace those files to change them, then rebuild. Keep both in the same folder as `build.bat`.

## Notes
- Windows only
- If a game runs as administrator, run this app as administrator too
- Triggers and sticks are all-or-nothing (not analog)

## Problems?
See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for common issues and fixes.
