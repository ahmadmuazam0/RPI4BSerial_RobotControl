# Serial Protocol

## Transport

- Physical transport: UART/USB serial
- Encoding: UTF-8 text
- Framing: one JSON object per line
- Line ending: `\n`
- Recommended baud: `115200`

Every GUI packet includes a monotonically increasing `seq` value.

## Packet format

General form:

```json
{"type":"packet_type","seq":1}
```

The MCU should parse complete lines only. Do not try to parse partial UART chunks as complete JSON.

## GUI to MCU packets

### 1. Mode packet

Sent when the operator selects a mode.

```json
{"type":"mode","mode":"GUI","seq":1}
```

Supported mode strings:

```text
SAFE
MANUAL
GUI
HOMING
```

Recommended MCU behavior:

| Mode | Meaning |
|---|---|
| SAFE | Ignore motion commands; hold or stop outputs safely. |
| MANUAL | Joystick/local/manual control. Ignore GUI target/PWM packets. |
| GUI | Accept GUI `target` and `pwm` packets. |
| HOMING | Accept homing `action` packets. Ignore target/PWM. |

### 2. Target packet

Sent by Tip Target tab.

```json
{"type":"target","pulse_us":[1694,1306,1355,1645],"seq":789}
```

Fields:

| Field | Type | Description |
|---|---|---|
| `type` | string | Always `target`. |
| `pulse_us` | array of int | Final actuator pulse widths in microseconds. |
| `seq` | int | Sequence number assigned by GUI. |

Notes:

- The GUI does not send X/Y/Z in this packet.
- The MCU only needs to apply or queue `pulse_us` values.
- The MCU should accept this packet only in `GUI` mode.

### 3. PWM packet

Sent by PWM Console tab or by the Tip Target `Send Current PWM` button.

```json
{"type":"pwm","pulse_us":[1500,1500,1500,1500],"seq":790}
```

Recommended use:

- direct actuator testing
- servo bring-up
- manual debugging

The MCU should accept this packet only in `GUI` mode unless you intentionally define a separate diagnostic mode.

### 4. Action packet

Sent by Quick Actions in the System Rail.

```json
{"type":"action","name":"home_stage_1","seq":10}
```

Current action names:

```text
home_stage_1
home_stage_2
home_all
```

The MCU should accept homing actions only in `HOMING` mode.

### 5. Stop packet

Sent by All Stop.

```json
{"type":"stop","seq":11}
```

The MCU should accept `stop` in every mode.

Recommended MCU behavior:

- stop active motion
- optionally set mode to SAFE
- optionally hold current outputs or move to a safe home/neutral output depending on mechanism risk
- return an ACK/status packet

## MCU to GUI packets

The GUI can display both JSON and plain text. JSON is preferred.

### 1. ACK packet

```json
{"type":"ack","seq":789,"ok":1}
```

Recommended fields:

| Field | Type | Description |
|---|---|---|
| `type` | string | Always `ack`. |
| `seq` | int | Sequence number being acknowledged. |
| `ok` | int/bool | 1/true if accepted, 0/false if rejected. |
| `msg` | string | Optional explanation. |

Example rejection:

```json
{"type":"ack","seq":790,"ok":0,"msg":"target ignored: not in GUI mode"}
```

### 2. Status packet

```json
{"type":"status","mode":"GUI","fault":0}
```

Recommended optional fields:

```json
{"type":"status","mode":"GUI","fault":0,"servo_seq":125,"rx_count":900,"i2c_ok":1}
```

The current GUI reads `mode`, `outputs` if present, and `fault` if present. Since Output Enable has been removed, `outputs` is no longer required.

### 3. Log packet

```json
{"type":"log","level":"info","msg":"PCA9685 ready"}
```

Supported `level` values can be:

```text
info
warn
error
fault
```

The GUI displays `error` and `fault` as error messages.

## Recommended validation rules on MCU

For every packet:

1. Confirm complete line was received.
2. Confirm JSON object is valid.
3. Confirm `type` exists.
4. Confirm mode allows the requested command.
5. Confirm `pulse_us` array has the expected actuator count.
6. Clamp or reject pulses outside safe servo range.
7. Return ACK.

Recommended pulse validation:

```text
for each pulse_us:
    if pulse_us < SERVO_MIN_US or pulse_us > SERVO_MAX_US:
        reject packet or clamp safely
```

For a medical/robotic mechanism, rejecting invalid packets is usually safer than silently accepting impossible values.

## Example session

```text
TX {"type":"mode","mode":"GUI","seq":1}
RX {"type":"ack","seq":1,"ok":1}
RX {"type":"status","mode":"GUI","fault":0}

TX {"type":"target","pulse_us":[1512,1488,1504,1496],"seq":2}
RX {"type":"ack","seq":2,"ok":1}

TX {"type":"stop","seq":3}
RX {"type":"ack","seq":3,"ok":1}
RX {"type":"status","mode":"SAFE","fault":0}
```
