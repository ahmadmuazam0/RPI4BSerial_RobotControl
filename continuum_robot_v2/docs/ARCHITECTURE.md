# Architecture

## Goal

The Continuum Robot V2 Operator Console is a lightweight desktop GUI for controlling and debugging a continuum robot controller over serial.

The application is designed to run on:

- Windows during development
- Ubuntu 22.04
- Raspberry Pi 4B

The GUI uses **PySide6** and communicates with the MCU using **JSON-line serial packets**.

## High-level architecture

```text
Operator
   |
   v
PySide6 GUI
   |
   +-- System Rail              mode, connect, homing, status
   +-- Tip Target Tab           circular workspace -> preview PWM
   +-- PWM Console Tab          direct actuator pulse control
   +-- Log Console              TX/RX/error/info display
   |
   v
Protocol Layer                  JSON packet creation/parsing
   |
   v
Serial Transport                background RX thread, safe TX
   |
   v
MCU Firmware                    parses mode/target/pwm/action/stop
   |
   v
Servo Output Layer              PCA9685 / servo drivers
```

## Directory structure

```text
continuum_robot_v2_gui/
├── run_gui.py
├── README.md
├── requirements.txt
├── requirements-build.txt
├── launch_gui_windows.bat
├── build_windows_exe.bat
├── install_windows_shortcut.ps1
├── launch_gui.sh
├── install_desktop_launcher.sh
├── build_linux_binary.sh
├── assets/
│   ├── continuum_robot_v2.ico
│   └── continuum_robot_v2.svg
├── docs/
│   ├── README.md
│   ├── ARCHITECTURE.md
│   ├── APPLICATION_FLOW.md
│   ├── SERIAL_PROTOCOL.md
│   ├── MCU_INTEGRATION_GUIDE.md
│   ├── OPERATOR_GUIDE.md
│   └── DEVELOPER_GUIDE.md
└── app/
    ├── __init__.py
    ├── main.py
    ├── config.py
    ├── protocol.py
    ├── transport.py
    ├── solver.py
    ├── widgets.py
    └── panels/
        ├── __init__.py
        ├── connection_dialog.py
        ├── system_rail.py
        ├── tip_target_tab.py
        ├── pwm_tab.py
        └── log_console.py
```

## File responsibilities

### `run_gui.py`

Application entry point.

Responsibilities:

- checks that the expected project files exist
- checks that PySide6 and pyserial are installed
- creates the QApplication
- creates and shows `ContinuumConsoleApp`

This file should stay small.

### `app/main.py`

Main window and application wiring.

Responsibilities:

- creates the System Rail, Tip Target tab, PWM Console tab, and Log Console
- connects UI signals to serial protocol functions
- owns the current mode state
- enforces GUI-side mode gating
- sends packets through `SerialTransport`
- receives RX lines and updates the log/status UI

Mode gating is handled here because it is a system-level rule, not a widget-level rule.

Current mode rules:

| Mode | GUI target/PWM packets | Homing actions | Stop |
|---|---:|---:|---:|
| SAFE | Blocked | Blocked | Allowed |
| MANUAL | Blocked | Blocked | Allowed |
| GUI | Allowed | Blocked | Allowed |
| HOMING | Blocked | Allowed | Allowed |

### `app/config.py`

Central configuration file.

Responsibilities:

- app name and subtitle
- actuator count
- servo min/home/max pulse values
- serial default baud rate
- workspace mapping limits
- theme stylesheets
- shared UI sizing constants

Most UI color/style changes should be made here.

### `app/protocol.py`

JSON-line protocol builder/parser.

Responsibilities:

- assign `seq` numbers
- encode outgoing dictionaries into compact JSON plus newline
- decode received serial lines
- build mode/action/stop/pwm/target packets

The target packet is intentionally clean:

```json
{"type":"target","pulse_us":[1694,1306,1355,1645],"seq":789}
```

### `app/transport.py`

Serial communication layer.

Responsibilities:

- open/close serial port
- run RX loop in a worker thread
- emit received lines to the GUI thread using Qt signals
- send outgoing bytes safely
- report serial errors without freezing the GUI

The GUI thread should never block on `readline()`.

### `app/solver.py`

Placeholder solver.

Responsibilities:

- converts normalized target values to four actuator pulse values
- gives home/min/max pulse helpers
- provides a clean location to replace preview math with real IK later

This solver is not final robot kinematics. It is a safe placeholder for GUI preview and early integration.

### `app/widgets.py`

Reusable custom widgets.

Important classes:

- `StatusCard`: compact status block used in the System Rail
- `SmallHeader`: title/subtitle header
- `WorkspaceCanvas`: rectangular canvas with fixed circular workspace
- `ActuatorCard`: actuator pulse slider card

### `app/panels/system_rail.py`

Left-side system control panel.

Contains:

- Connect / Disconnect
- Theme selector
- Operating modes
- Quick actions
- status cards

The System Rail is kept outside the vertical log splitter so resizing the log console does not shrink rail buttons.

### `app/panels/tip_target_tab.py`

Tip target operator panel.

Contains:

- fixed circular XY workspace inside rectangular canvas
- Z slider
- X/Y mapping limit controls
- Target Values table
- PWM Preview table
- Send Current PWM
- Live Send switch-style button
- Reset Target

Only final `pulse_us` values are transmitted to the MCU.

### `app/panels/pwm_tab.py`

Direct PWM console.

Contains:

- four actuator cards
- large sliders
- MIN/HOME/MAX buttons
- Live Send switch-style button
- Send PWM Now
- Set All HOME

PWM Console packets are allowed only in GUI mode.

### `app/panels/log_console.py`

Bottom debug console.

Displays:

- TX packets
- RX packets
- INFO messages
- ERROR messages

The log uses a maximum block count to avoid unbounded memory growth.

## Threading model

```text
GUI thread:
- UI rendering
- button clicks
- packet creation
- log display

Serial worker thread:
- serial open
- serial readline loop
- serial close

Qt signals connect both sides safely.
```

The serial worker emits received bytes to the GUI thread. The GUI thread parses and displays the result.

## Why JSON-line protocol

JSON-line means:

- every packet is one JSON object
- every packet ends with `\n`
- the MCU can parse line-by-line
- the GUI log can display exactly what was sent/received

This is easy to debug with a normal serial terminal.

## Safety architecture

The GUI uses **mode-based gating**.

There is no separate Output Enable switch in the current design. This reduces operator confusion.

The GUI safety rule is:

```text
Only GUI mode may send target/pwm packets.
Only HOMING mode may send homing action packets.
All Stop is always allowed.
```

The MCU should also enforce the same rule. The GUI-side guard is helpful, but firmware-side validation is still required.
