# MCU Integration Guide

This document explains how to integrate the Continuum Robot V2 GUI with STM32 firmware or any other MCU.

## MCU responsibility

The GUI is the operator interface. The MCU is the real-time actuator controller.

Recommended split:

```text
GUI:
- operator input
- serial connection
- mode selection
- target/PWM preview
- final pulse_us command output
- logging and visualization

MCU:
- parse JSON-line packets
- enforce mode safety
- validate pulse_us values
- apply servo outputs at deterministic timing
- run local/manual/joystick control
- run homing behavior
- report ACK/status/log messages
```

## Current GUI assumptions

The GUI currently sends final actuator pulses only:

```json
{"type":"target","pulse_us":[1694,1306,1355,1645],"seq":789}
```

The MCU does not need to parse:

```text
x
y
z
x_norm
y_norm
x_limit
y_limit
```

Those values are GUI display/preview values only.

## Recommended firmware state machine

Use a mode variable similar to:

```c
typedef enum
{
    CTRL_MODE_SAFE = 0,
    CTRL_MODE_MANUAL,
    CTRL_MODE_GUI,
    CTRL_MODE_HOMING
} control_mode_t;
```

If your firmware still has `CTRL_MODE_CALIBRATION`, keep it if needed, but treat it separately from PC GUI modes.

Recommended behavior:

| Mode | Firmware behavior |
|---|---|
| SAFE | Do not accept target/PWM/homing motion commands. Hold or stop outputs safely. |
| MANUAL | Joystick/local control only. Ignore PC target/PWM. |
| GUI | Accept `target` and `pwm` pulse packets from GUI. |
| HOMING | Accept `action` home commands. Ignore target/PWM. |

## Packet handling flow

```text
UART RX bytes
   |
   v
line buffer until '\n'
   |
   v
parse JSON object
   |
   v
switch packet.type
   |
   +-- mode   -> update mode
   +-- target -> if mode == GUI, validate/apply pulse_us
   +-- pwm    -> if mode == GUI, validate/apply pulse_us
   +-- action -> if mode == HOMING, start homing action
   +-- stop   -> stop immediately / enter SAFE
   |
   v
send ACK/status/log
```

## Minimal command handling pseudocode

```c
void handle_packet(const packet_t *pkt)
{
    if (pkt->type == PKT_MODE)
    {
        app_mode = parse_mode(pkt->mode);
        send_ack(pkt->seq, true, "mode accepted");
        send_status();
        return;
    }

    if (pkt->type == PKT_STOP)
    {
        app_mode = CTRL_MODE_SAFE;
        stop_motion_now();
        send_ack(pkt->seq, true, "stopped");
        send_status();
        return;
    }

    if (pkt->type == PKT_TARGET || pkt->type == PKT_PWM)
    {
        if (app_mode != CTRL_MODE_GUI)
        {
            send_ack(pkt->seq, false, "ignored: not GUI mode");
            return;
        }

        if (!validate_pulses(pkt->pulse_us, APP_SERVO_COUNT))
        {
            send_ack(pkt->seq, false, "bad pulse_us");
            return;
        }

        queue_servo_frame(pkt->pulse_us);
        send_ack(pkt->seq, true, "ok");
        return;
    }

    if (pkt->type == PKT_ACTION)
    {
        if (app_mode != CTRL_MODE_HOMING)
        {
            send_ack(pkt->seq, false, "ignored: not HOMING mode");
            return;
        }

        start_homing_action(pkt->name);
        send_ack(pkt->seq, true, "homing started");
        return;
    }

    send_ack(pkt->seq, false, "unknown packet type");
}
```

## Pulse validation

The GUI uses servo pulse settings in `app/config.py`, but the MCU must still validate independently.

Recommended validation:

```c
bool validate_pulses(const uint16_t *pulse_us, uint8_t count)
{
    if (count != APP_SERVO_COUNT)
    {
        return false;
    }

    for (uint8_t i = 0; i < count; i++)
    {
        if (pulse_us[i] < APP_SERVO_MIN_US || pulse_us[i] > APP_SERVO_MAX_US)
        {
            return false;
        }
    }

    return true;
}
```

For your current four-actuator GUI, the GUI sends four pulses. If firmware has `APP_SERVO_COUNT = 8`, either:

1. configure firmware GUI packet handling to accept 4 GUI-controlled actuators, or
2. update the GUI actuator count to match 8, or
3. map the first four GUI pulses into selected channels and keep the remaining channels unchanged/home.

## Converting pulse_us to PCA9685 counts

At 50 Hz, the PWM period is 20,000 us.

```text
counts = pulse_us * 4096 / 20000
```

Example C helper:

```c
static uint16_t pulse_us_to_counts(uint16_t pulse_us)
{
    uint32_t counts = ((uint32_t)pulse_us * 4096UL + 10000UL) / 20000UL;

    if (counts > 4095UL)
    {
        counts = 4095UL;
    }

    return (uint16_t)counts;
}
```

Then apply:

```c
PCA9685_SetPWM(channel, 0, pulse_us_to_counts(pulse_us));
```

## Recommended STM32 task split

A stable FreeRTOS design:

```text
SerialRxTask:
- read UART bytes
- assemble complete lines
- parse JSON or pass line to parser queue

CommandTask:
- validate packets
- update app mode
- build servo_frame_t for GUI target/PWM commands
- start homing actions

ControlTask:
- run manual joystick control when mode == MANUAL
- run homing state machine when mode == HOMING
- remain idle/safe when mode == SAFE

I2CTask:
- receive latest servo_frame_t
- write PCA9685 outputs

LogTask:
- transmit logs/status/ack messages
```

For low memory, use fixed-size buffers and queues. Avoid heap allocation inside packet handling.

## ACK and status recommendations

After every valid packet, send an ACK:

```json
{"type":"ack","seq":123,"ok":1}
```

After rejecting a packet, include a short reason:

```json
{"type":"ack","seq":124,"ok":0,"msg":"ignored: not GUI mode"}
```

Periodically or after mode changes, send status:

```json
{"type":"status","mode":"GUI","fault":0}
```

## Handling GUI disconnects

The MCU will not always know when the GUI is unplugged unless you add a heartbeat.

Optional robust behavior:

- GUI sends heartbeat every 500 ms or 1 s
- MCU enters SAFE if heartbeat is missing for a timeout

This heartbeat is not required in the current GUI, but it is a good future safety addition.

## Integration checklist

Use this checklist when bringing up a new MCU firmware.

1. Confirm UART baud matches GUI setting.
2. Confirm MCU receives complete JSON lines ending in `\n`.
3. Confirm MCU responds to `mode` packet with ACK.
4. Confirm GUI log displays ACK.
5. Select GUI mode.
6. Send one PWM packet from PWM Console.
7. Validate pulse values before applying.
8. Convert pulse_us to PCA9685 counts.
9. Apply to safe test channels only.
10. Test All Stop from every mode.
11. Test that target/PWM are ignored in SAFE and MANUAL.
12. Test homing actions only in HOMING.
