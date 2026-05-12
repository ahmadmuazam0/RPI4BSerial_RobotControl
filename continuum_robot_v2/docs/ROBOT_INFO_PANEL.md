# Robot Info / Pin Assignment Panel

The GUI includes an operator-editable Robot Info panel in the left System Rail. It is intended to keep the electronics pinout visible while testing, wiring, debugging, or integrating a new MCU.

## What it shows

Each row contains:

| Field | Meaning |
|---|---|
| Pin / Connector | MCU pin, connector name, bus name, or board label. Examples: `PB15`, `USART2`, `I2C1`, `J3-4`. |
| Name / Function | Operator-friendly description. Examples: `Stage 1 Button`, `GUI Serial Link`, `PCA9685 Servo Bus`. |

The panel appears below the System Rail status cards.

## Menu options

The System Rail has a **Menu** button. Currently it has two options:

1. **Edit Pin Assignments...**
   - Opens the pin assignment editor.
   - Add rows, remove rows, and edit pin/name text.
   - Press **Save** to update the Robot Info panel.

2. **Show/Hide Robot Info Panel**
   - Toggles whether the Robot Info panel is visible.
   - The visibility setting is saved for the next launch.

## Persistence

The pin assignments are saved outside the source tree so they survive project ZIP replacement and future application updates.

Default save location:

```text
~/.continuum_robot_v2_gui/pin_assignments.json
```

On Raspberry Pi with user `medicalbot`, this is usually:

```text
/home/medicalbot/.continuum_robot_v2_gui/pin_assignments.json
```

On Windows, this is usually inside the user's home folder:

```text
C:\Users\<username>\.continuum_robot_v2_gui\pin_assignments.json
```

## Default entries

If no saved file exists, the GUI starts with a useful default list for the current project:

```text
PB15   Stage 1 Button
PB14   Stage 2 Button
PA6    Joystick Axis 1
PA7    Joystick Axis 2
PB0    Joystick Axis 3
PB1    Joystick Axis 4
I2C1   PCA9685 Servo Bus
USART2 GUI Serial Link
```

These defaults can be edited and saved from the menu.

## MCU integration use

This panel is display-only. It does not send pin data to the MCU. It is meant as an operator reference during testing so the GUI can show the wiring/electronics map beside link, mode, safety, and TX status.
