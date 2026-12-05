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

## Build an .exe
Double-click `build.bat`. The result is `dist\MissyMapper.exe`. run.bat is an alternative for people who have a stingy antivirus (Asks for administrator rights and installs the requirements)

## Notes
- Windows only
- If a game runs as administrator, run this app as administrator too
- Triggers and sticks are all-or-nothing (not analog)
