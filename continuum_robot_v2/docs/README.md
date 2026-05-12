# Continuum Robot V2 GUI Documentation

This folder contains the project documentation for the **Continuum Robot V2 Operator Console**.

Start here if you are integrating the GUI with firmware, explaining the GUI to another engineer, or preparing the project for handover.

## Document map

| Document | Purpose |
|---|---|
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Explains the GUI code structure, modules, signal flow, threading model, and why each file exists. |
| [`APPLICATION_FLOW.md`](APPLICATION_FLOW.md) | Explains what happens from startup to serial connection, mode selection, target movement, PWM sending, homing, and logging. |
| [`SERIAL_PROTOCOL.md`](SERIAL_PROTOCOL.md) | Defines the JSON-line packets exchanged between GUI and MCU. |
| [`MCU_INTEGRATION_GUIDE.md`](MCU_INTEGRATION_GUIDE.md) | Practical firmware-side guide for integrating this GUI with STM32 or any other MCU. |
| [`OPERATOR_GUIDE.md`](OPERATOR_GUIDE.md) | User-facing guide for running and operating the application safely. |
| [`DEVELOPER_GUIDE.md`](DEVELOPER_GUIDE.md) | Notes for modifying the GUI, adding tabs, changing the solver, and building launchers/executables. |

## Current design summary

The GUI is intentionally simple on the serial line:

- The PC/Raspberry Pi GUI performs preview math and sends final `pulse_us` values.
- The MCU does not need to understand GUI canvas coordinates.
- The MCU receives JSON objects, one per line.
- Motion packets are mode-gated by the GUI.
- `SAFE` is the only safety/output gate in the GUI; the separate Output Enable switch has been removed.

Current clean target packet:

```json
{"type":"target","pulse_us":[1694,1306,1355,1645],"seq":789}
```

The GUI still displays X/Y/Z values for the operator, but those values stay inside the GUI.

- [Robot Info / Pin Assignment Panel](ROBOT_INFO_PANEL.md)

## Workspace limits

- [WORKSPACE_LIMITS.md](WORKSPACE_LIMITS.md) explains the saved X/Y/Z limit mapping used by the Tip Target tab.

- [Hamburger Menu Drawer and Settings](MENU_DRAWER_SETTINGS.md)
