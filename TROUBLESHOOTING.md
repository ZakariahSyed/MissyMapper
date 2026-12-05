# Troubleshooting

Common problems with MissyMapper and how to fix them.

## Build problems (build.bat)

### `ERROR: Could not open requirements file ... 'requirements.txt'` and `No module named PyInstaller`
**Cause:** `build.bat` was running from a different folder than the one that holds `requirements.txt`. This commonly happens when the file is launched with "Run as administrator" or from a shortcut, which can start the window in `C:\Windows\System32`. Because the install failed, PyInstaller was never installed either.

**Fix:**
1. Use the latest `build.bat` from this repository. It now switches to its own folder automatically and stops with a clear "BUILD FAILED" message instead of a false "Done".
2. Make sure `build.bat`, `missymapper.py` and `requirements.txt` are all in the same folder.
3. Double-click `build.bat` normally (no administrator needed).

Older versions of `build.bat` printed "Done" even when the build failed. If you see "Done" but there is no `dist` folder, update `build.bat`.

### `'python' is not recognized as an internal or external command`
**Cause:** Python isn't installed, or wasn't added to PATH.

**Fix:** Reinstall Python from python.org and check **Add python.exe to PATH** on the first installer screen. Open a new command window and run `build.bat` again.

### Package install errors (for example "No matching distribution found" or a failed wheel build)
**Cause:** A brand-new Python release can be missing prebuilt packages for the libraries this app uses.

**Fix:** Install Python 3.12 or 3.13 from python.org instead, then run `build.bat` again. Several Python versions can be installed side by side.

### There is no `dist` folder
**Cause:** The build failed, or you're looking in the wrong folder.

**Fix:** `dist` is created next to `build.bat`. If it is missing, open the folder in File Explorer, click the address bar, type `cmd`, press Enter, then run `build.bat` and read the last lines for the error. Also check that you extracted the files from the zip first.

### Antivirus blocks the build, or I have to run the build as administrator
**Cause:** PyInstaller creates a new unsigned .exe, which antivirus programs often block. Administrator rights are not needed for the build itself.

**Fix (easiest, no exe needed):** Skip the build and double-click `run.bat`. It installs the requirements, asks for administrator rights, and runs the app straight from `missymapper.py`. Nothing new is created for the antivirus to block.

**Fix (if you want the exe):** Add the project folder to your antivirus exclusions, then run `build.bat` again. In Windows Security this is **Virus & threat protection > Manage settings > Add or remove exclusions > Add an exclusion > Folder**. Only exclude a folder containing files you trust.

## Running the app

### Windows says "Windows protected your PC" (SmartScreen)
**Cause:** The exe is unsigned, which is normal for apps you build yourself.

**Fix:** Click **More info**, then **Run anyway**.

### Antivirus flags or deletes the exe
**Cause:** Apps that read global keyboard input and are packaged with PyInstaller are sometimes flagged as false positives.

**Fix:** Add the app's folder to your antivirus exclusions, then rebuild if the file was removed. Only do this for an exe you built yourself.

### The app opens, but no controller shows up in `joy.cpl`
**Cause:** The ViGEmBus driver isn't installed.

**Fix:** Install ViGEmBus (search "ViGEmBus releases" on GitHub), restart MissyMapper, and check `joy.cpl` again. The project has been retired by its author but still works for many setups.

### The game ignores my keys
**Cause:** The game or its launcher is running as administrator, which blocks input from a normal app.

**Fix:** Right-click `MissyMapper.exe` and choose **Run as administrator**.
Also confirm the bar is green (ON) and that the game is set to use a controller.

### My keys also type into other windows
**Cause:** MissyMapper is OFF, so keys behave normally.

**Fix:** Press your on/off key (default F8) so the bar turns green.

### I'm stuck in ON and can't use my keyboard normally
**Fix:** Press your on/off key to turn the app off. If you forgot it, click **Turn On / Off** in the window with your mouse, or close the app.

### My saved key bindings disappeared
**Cause:** Settings are stored in `.missymapper.json` in your user folder. Renaming the app from an older version starts a fresh file.

**Fix:** Rebind your keys, or click **Reset to defaults**.

### The exe still shows the old icon after a rebuild
**Cause:** Windows caches icons.

**Fix:** Move or rename the exe, or restart Windows Explorer (Task Manager > Windows Explorer > Restart). If you change the icon, keep `missy.ico` in the same folder as `build.bat` when building.
