# Workspace / PWM Limits

The Tip Target canvas remains normalized and circular. It only shows directions:

- X+
- X-
- Y+
- Y-

The numeric limits are configured from the top-right menu drawer:

`Menu -> Configuration -> Absolute PWM Axis Limits`

These limits are absolute PWM pulse values in microseconds, not canvas scaling values.

Example:

```text
X min = 1000 us
X max = 2100 us
```

The GUI maps the normalized canvas X position into this PWM range. The same applies to Y and Z.

The STM32 packet remains clean and only receives final actuator pulses:

```json
{"type":"target","pulse_us":[1694,1306,1355,1645],"seq":1}
```

The Target Values panel shows the mapped X/Y/Z PWM values for operator feedback. The PWM Preview panel shows the final actuator pulses A1-A4.


## Safety clamp behavior

The X/Y/Z PWM limits are now treated as a GUI-side safety deadlock when **Enforce PWM safety limits** is enabled.

- A1 and A2 are clamped to the configured X min/max range.
- A3 and A4 are clamped to the configured Y min/max range.
- Z sets the shared base command before the final actuator clamps are applied.
- When **Enforce PWM safety limits** is disabled, the GUI enters free-move testing mode and only the global servo limits apply. Use this only while characterizing the mechanism.

## Latest behavior: enforcement and free move

The **Enforce PWM safety limits** control in the hamburger menu is now a blue/grey switch-style control.

When enforcement is **ON**:

- Tip Target output is clamped before serial TX.
- PWM Console output is also clamped before serial TX.
- PWM Console sliders are restricted to the configured safety ranges.
- A1/A2 are clamped to the X min/max range.
- A3/A4 are clamped to the Y min/max range.
- Tip Target canvas remains constrained to the circular workspace.

When enforcement is **OFF**:

- The Tip Target canvas enters free-move test mode and can move inside the full rectangular canvas area.
- PWM Console sliders return to global servo bounds.
- Outgoing pulses are still limited by the global servo bounds in `app/config.py`.
- This mode is intended only for finding safe mechanical limits before re-enabling the safety deadlock.

The final serial packet to STM32 still remains clean:

```json
{"type":"target","pulse_us":[1500,1500,1500,1500],"seq":1}
```

or:

```json
{"type":"pwm","pulse_us":[1500,1500,1500,1500],"seq":2}
```
