# Hamburger Menu Drawer

The top-right hamburger button opens a right-side drawer with four tabs.

## Configuration

Use this tab to set X/Y/Z PWM offset limits in microseconds.

These values are not canvas scaling values. The circular workspace always stays circular. The normalized target is mapped into these PWM offset ranges before the preview solver calculates final actuator `pulse_us` values.

Default values:

| Axis | Min offset | Max offset |
|---|---:|---:|
| X | -350 us | +350 us |
| Y | -350 us | +350 us |
| Z | -120 us | +120 us |

The final servo pulses are still clamped by the global servo limits in `app/config.py`.

## Settings

Use this tab to show or hide UI panels:

- Robot Info panel in the System Rail
- Bottom Debug / Log Console

These settings are saved in the user's home folder.

## Theme

Use this tab to switch between Dark Pro and Light Lab themes. The theme selection is saved and restored the next time the GUI starts.

## Pin Assignments

Use this tab to edit Robot Info pin assignments. Saved rows are shown in the System Rail under the Status cards.

Saved user settings are stored outside the project source tree under:

```text
~/.continuum_robot_v2_gui/
```
