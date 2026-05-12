# Continuum Robot V2 Operator Console

A lightweight PySide6 desktop GUI for Continuum Robot V2.

The GUI runs on Ubuntu 22.04 / Raspberry Pi 4B and communicates with an STM32 controller over serial using JSON-line packets.


## Documentation

Detailed project documentation is included in the [`docs/`](docs/) folder.

Recommended reading order:

1. [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) - code architecture and module responsibilities
2. [`docs/APPLICATION_FLOW.md`](docs/APPLICATION_FLOW.md) - GUI runtime flow and mode behavior
3. [`docs/SERIAL_PROTOCOL.md`](docs/SERIAL_PROTOCOL.md) - JSON-line packet definitions
4. [`docs/MCU_INTEGRATION_GUIDE.md`](docs/MCU_INTEGRATION_GUIDE.md) - firmware-side integration guide for STM32 or any MCU
5. [`docs/OPERATOR_GUIDE.md`](docs/OPERATOR_GUIDE.md) - how to operate the GUI
6. [`docs/DEVELOPER_GUIDE.md`](docs/DEVELOPER_GUIDE.md) - how to modify/build/extend the GUI

## Features

- Operator-editable Robot Info panel for MCU/electronics pin assignments

- Professional operator-console layout
- Selectable visual themes
- Serial connection dialog with port dropdown, baud field, refresh, connect, and cancel
- Left System Rail with operating modes, quick actions, and status cards
- Single safety/output gate: **SAFE mode**
- Tip Target tab with rectangular canvas, fixed circular XY workspace, X/Y mapping limits, Z slider, target values, and PWM preview
- Resizable Target Values / PWM Preview side panel
- Manual **Send Current PWM** button in the Tip Target PWM Preview panel
- PWM Console tab with four actuator cards and stable sliders
- Bottom log console with TX, RX, INFO, and ERROR color coding
- Serial receive thread so the GUI does not block on serial input
- Lightweight placeholder solver module for future IK replacement
- Startup self-check for project file completeness and import availability

## Safety behavior

The GUI uses **SAFE mode** as the only safety/output gate. There is no separate Output Enable switch in this build.

- SAFE mode sends a mode packet once, then blocks target, PWM, and homing commands.
- Manual, GUI, and Homing modes allow command packets.
- All Stop is always allowed because it is a safety command.
- The Tip Target canvas ignores clicks outside the circular workspace, so the target will not jump to the boundary.

## Install on Ubuntu 22.04 / Raspberry Pi 4B

```bash
sudo apt update
sudo apt install -y python3-pip python3-venv

cd continuum_robot_v2_gui
python3 -m venv .venv
source .venv/bin/activate

pip install PySide6 pyserial
```

## Run

```bash
source .venv/bin/activate
python run_gui.py
```


## Tip Target workspace mapping

The XY area is intentionally drawn as a circular robot workspace inside the rectangular GUI canvas.

The X/Y limit controls below the canvas do **not** change the circle shape. They only map the normalized circular target into command values:

```text
mapped_x = x_norm * x_limit
mapped_y = y_norm * y_limit
```

Example: if `x_limit = 100` and the target marker is halfway to the right side of the circle, the GUI displays `X mapped = 50` and `X norm = 0.5`. These values are for operator feedback and preview math only; they are not sent to STM32.

## Serial protocol

The GUI sends one JSON object per line. Each packet ends with a newline.

Example TX packets:

```json
{"type":"mode","mode":"GUI","seq":1}
{"type":"pwm","pulse_us":[1500,1500,1500,1500],"seq":3}
{"type":"target","pulse_us":[1590,1410,1465,1535],"seq":4}
{"type":"action","name":"home_all","seq":5}
{"type":"stop","seq":6}
```

Example RX packets from STM32:

```json
{"type":"status","mode":"GUI","fault":0}
{"type":"log","level":"info","msg":"PCA9685 ready"}
{"type":"ack","seq":3}
```

Plain text received from STM32 is also displayed in the log console.

## Notes for STM32 firmware

The GUI is intentionally simple on the wire. The STM32 only receives final `pulse_us` values for motion commands. X/Y/Z, normalized coordinates, and workspace limits stay inside the GUI for display and preview calculations only.

## Performance choices

- No heavy plotting framework is used.
- Workspace drawing uses direct QPainter primitives.
- Serial RX runs in a worker thread.
- Serial TX packets are short JSON lines.
- No busy-loop is used in the GUI.
- Log console keeps a maximum block count to avoid memory growth.


## Current Tip Target Workspace Behavior

- The rectangular canvas contains a fixed circular workspace.
- The circle is not shrinkable or stretched by X/Y limits.
- X/Y limit fields only map normalized canvas position into GUI-displayed values.
- The Target Values / PWM Preview side column is resizable with a horizontal splitter.
- Tip Target sends clean target packets: `{"type":"target","pulse_us":[...],"seq":n}`.
- The PWM Preview panel includes **Send Current PWM** for one-shot PWM sending when Live Send is disabled.


## Install and run on Windows using virtual environment

This is the best workflow while developing on Windows.

Open PowerShell or Command Prompt inside the project folder and run:

```bat
launch_gui_windows.bat
```

The first run will:

- create `.venv` if it does not already exist
- install `PySide6` and `pyserial`
- start the GUI with `.venv\Scripts\python.exe`

After that, double-clicking `launch_gui_windows.bat` will run the GUI from the same virtual environment.

## Create a Windows desktop shortcut

From PowerShell inside the project folder:

```powershell
powershell -ExecutionPolicy Bypass -File .\install_windows_shortcut.ps1
```

This creates a Desktop shortcut named **Continuum Robot V2**. The shortcut points to `launch_gui_windows.bat`, so it uses your project folder and virtual environment.

This option is recommended during active development because code changes are picked up immediately.

## Build a Windows EXE

Build the `.exe` on Windows, not inside Linux or WSL, because the output must match the target OS.

From Command Prompt inside the project folder:

```bat
build_windows_exe.bat
```

The output will be created here:

```text
dist\ContinuumRobotV2\ContinuumRobotV2.exe
```

For PySide6 apps, the one-folder output is recommended because it starts faster and avoids many Qt plugin path issues. To move the app to another Windows PC, copy the whole `dist\ContinuumRobotV2` folder, not only the `.exe`.

To create a Desktop shortcut to the built EXE:

```powershell
powershell -ExecutionPolicy Bypass -File .\install_windows_exe_shortcut.ps1
```

## Desktop launcher icon on Ubuntu/Raspberry Pi

Run this once from inside the project folder:

```bash
chmod +x install_desktop_launcher.sh launch_gui.sh
./install_desktop_launcher.sh
```

This creates:

- an application-menu launcher at `~/.local/share/applications/continuum-robot-v2.desktop`
- a desktop icon at `~/Desktop/continuum-robot-v2.desktop` when the Desktop folder exists

The launcher runs `launch_gui.sh`, which starts the GUI from this project folder. If `.venv` or dependencies are missing, it creates the virtual environment and installs `PySide6` and `pyserial`.

On some Ubuntu desktops, the first time you click the desktop icon you may need to right-click it and select **Allow Launching**.

## Optional Linux executable build

A Windows `.exe` is for Windows only. For Ubuntu/Raspberry Pi, use the desktop launcher above, or build a Linux binary with PyInstaller.

Build on the same machine type you will run on:

```bash
chmod +x build_linux_binary.sh
./build_linux_binary.sh
```

The output will be created under:

```text
dist/ContinuumRobotV2/ContinuumRobotV2
```

For Raspberry Pi, build on the Raspberry Pi itself so the binary matches ARM architecture.


## Robot Info / Pin Assignments

Use **Menu > Edit Pin Assignments...** in the System Rail to edit the displayed pin/connector map. Use **Menu > Show/Hide Robot Info Panel** to toggle the panel. Settings are saved in `~/.continuum_robot_v2_gui/pin_assignments.json`. See `docs/ROBOT_INFO_PANEL.md` for details.

## Workspace Limits

The Tip Target tab uses a fixed circular normalized canvas. X/Y/Z min/max output ranges are edited from **System Rail -> Menu -> Workspace Limits...** and are saved in the user's home folder. See `docs/WORKSPACE_LIMITS.md` for details.
