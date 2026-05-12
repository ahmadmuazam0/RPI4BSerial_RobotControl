# Operator Guide

This guide explains how to run and use the Continuum Robot V2 Operator Console.

## Starting the app on Windows

Recommended during development:

```bat
launch_gui_windows.bat
```

This uses the local virtual environment in the project folder.

## Starting the app on Linux/Raspberry Pi

```bash
./launch_gui.sh
```

Or manually:

```bash
source .venv/bin/activate
python run_gui.py
```

## Connecting to MCU

1. Click **Connect...**.
2. Select the serial port.
3. Set baud rate, usually `115200`.
4. Click **Connect**.

When connected, the button turns green and displays **CONNECTED**.

Use **Disconnect** to close the serial link.

## Selecting mode

Modes are in the System Rail.

| Mode | Use for |
|---|---|
| SAFE | No motion. Motion commands blocked. |
| MANUAL | Firmware/joystick-side manual control. PC target/PWM blocked. |
| GUI | PC GUI sends target/PWM commands. |
| HOMING | Home Stage 1, Home Stage 2, Home All. |

## Tip Target tab

Use this tab to move the tip target using the circular workspace.

Controls:

- circular canvas: XY target
- Z slider: Z target value
- Workspace Mapping Limits: scales displayed X/Y command values
- Target Values: operator feedback table
- PWM Preview: computed actuator pulses
- Send Current PWM: sends current preview once
- Live Send: ON/OFF switch-style button
- Reset Target: center XY and reset Z

Important behavior:

- Clicks outside the circle are ignored.
- The circle shape stays fixed.
- X/Y limits do not resize the circle.
- Only final `pulse_us` values are sent to MCU.

## PWM Console tab

Use this tab to directly command actuator pulse widths.

Each actuator card has:

- pulse display
- large slider
- MIN button
- HOME button
- MAX button

Controls:

- **Live Send: ON/OFF**: stream slider changes when ON
- **Send PWM Now**: send one packet with current slider values
- **Set All HOME**: set every slider to home pulse

PWM Console commands are allowed only in **GUI mode**.

## Quick Actions

| Button | Required mode | Effect |
|---|---|---|
| Home Stage 1 | HOMING | Sends `home_stage_1` action. |
| Home Stage 2 | HOMING | Sends `home_stage_2` action. |
| Home All | HOMING | Sends `home_all` action. |
| All Stop | Any mode | Sends stop packet immediately. |

## Log console

The bottom log console shows:

- `TX`: packets sent by GUI
- `RX`: packets or text received from MCU
- `INFO`: GUI status messages
- `ERROR`: serial or protocol errors

The log console can be resized without shrinking the System Rail.

## Safe operation checklist

Before moving the robot:

1. Confirm mechanical area is clear.
2. Confirm serial connection is stable.
3. Select GUI mode only when ready for PC control.
4. Keep Live Send OFF for first test.
5. Press Send Current PWM for one controlled packet.
6. Confirm MCU ACK and expected servo response.
7. Use All Stop if anything is unexpected.

## Shared Motor State Between Tip Target and PWM Console

The GUI keeps one shared last-commanded motor state. When a command is actually sent from either control panel:

- Tip Target sends a target or current PWM command -> PWM Console sliders update to those final actuator pulses.
- PWM Console sends a PWM command -> Tip Target estimates the closest X/Y/Z position and updates its Target Values and PWM Preview.

This synchronization only occurs after the command is allowed by the active mode and sent from the GUI. If the GUI blocks a command because the robot is not in GUI mode, the panels do not update as if the robot moved.

## Menu Switches

The hamburger menu uses slider-style switches for configuration options such as enforcing PWM limits and showing/hiding panels. The switch knob slides right when ON and left when OFF. Live Send remains a larger command-style switch and turns green when ON.
