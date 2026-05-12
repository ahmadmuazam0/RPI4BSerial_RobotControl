# Developer Guide

This guide is for engineers modifying the GUI.

## Development setup on Windows

```bat
launch_gui_windows.bat
```

This creates or reuses `.venv`, installs dependencies, and starts the app.

For manual setup:

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python run_gui.py
```

## Development setup on Linux/Raspberry Pi

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_gui.py
```

## Where to make common changes

| Change | File |
|---|---|
| Colors/theme/UI styling | `app/config.py` |
| Serial packet format | `app/protocol.py` |
| Mode gating rules | `app/main.py` |
| Tip Target layout/behavior | `app/panels/tip_target_tab.py` |
| PWM Console layout/behavior | `app/panels/pwm_tab.py` |
| Circular workspace drawing | `app/widgets.py` |
| Serial worker behavior | `app/transport.py` |
| Placeholder IK/pulse math | `app/solver.py` |

## Replacing the solver

Current solver is a placeholder in `app/solver.py`.

Current path:

```text
TipTargetTab.current_target()
   -> ContinuumSolver.solve(target)
   -> pulse_us[4]
   -> protocol.make_target()
```

To replace with real IK:

1. Keep the public method:

```python
def solve(self, target: Target) -> list[int]:
    ...
```

2. Return a list of actuator pulse widths in microseconds.
3. Keep output length equal to `ACTUATOR_COUNT` from `app/config.py`.
4. Clamp or validate against servo min/max values.

## Changing actuator count

Current GUI uses four actuators.

To change:

1. Update `ACTUATOR_COUNT` in `app/config.py`.
2. Update solver output in `app/solver.py`.
3. Confirm MCU expects the same number of pulses.
4. Test PWM Console layout.

## Adding a new tab

1. Create a new file in `app/panels/`.
2. Define a QWidget subclass.
3. Add it in `app/main.py`:

```python
self.tabs.addTab(new_tab, "New Tab")
```

4. Connect any signals to handler methods in `main.py`.
5. Add protocol methods if it sends new packet types.

## Adding a new packet type

1. Add a builder in `app/protocol.py`.
2. Add a sending method in `app/main.py`.
3. Connect UI signal to the sending method.
4. Update `docs/SERIAL_PROTOCOL.md`.
5. Update MCU parser.

## Building a Windows EXE

Run on Windows:

```bat
build_windows_exe.bat
```

Output:

```text
dist\ContinuumRobotV2\ContinuumRobotV2.exe
```

Copy the whole `dist\ContinuumRobotV2` folder if moving to another PC.

## Creating a Windows desktop shortcut

For development shortcut:

```powershell
powershell -ExecutionPolicy Bypass -File .\install_windows_shortcut.ps1
```

For EXE shortcut:

```powershell
powershell -ExecutionPolicy Bypass -File .\install_windows_exe_shortcut.ps1
```

## Building on Linux/Raspberry Pi

```bash
chmod +x build_linux_binary.sh
./build_linux_binary.sh
```

Build on the same architecture you will run on. For Raspberry Pi, build on the Pi.

## Packaging hygiene

Before sharing a ZIP:

```bash
find . -type d -name __pycache__ -prune -exec rm -rf {} +
python -m compileall -q .
find . -type d -name __pycache__ -prune -exec rm -rf {} +
```

Then zip the project folder.
