# Application Flow

This document explains the runtime flow of the Continuum Robot V2 GUI.

## 1. Startup flow

```text
User starts run_gui.py
   |
   v
run_gui.py checks files and imports
   |
   v
QApplication starts
   |
   v
ContinuumConsoleApp is created
   |
   v
System Rail + Tabs + Log Console are built
   |
   v
Initial mode = SAFE
   |
   v
GUI waits for user action
```

Initial behavior:

- app starts in `SAFE`
- target/PWM TX is blocked
- All Stop remains allowed
- no serial connection is opened until the operator clicks Connect

## 2. Connection flow

```text
Operator clicks Connect
   |
   v
ConnectionDialog opens
   |
   v
Operator selects port and baud
   |
   v
SerialTransport starts SerialWorker in background thread
   |
   v
Serial port opens
   |
   v
System Rail shows CONNECTED
   |
   v
RX worker listens for incoming lines
```

The connect button turns green and shows `CONNECTED` after a successful connection.

Disconnect closes the serial worker and returns the link status to disconnected.

## 3. Mode selection flow

The mode buttons are in the System Rail:

- Manual
- GUI
- Homing
- Safe

Selecting a mode sends a mode packet:

```json
{"type":"mode","mode":"GUI","seq":1}
```

Mode selection is always transmitted because the MCU needs to know the intended state.

## 4. Mode-gating flow

The GUI uses mode as the only safety/output gate.

```text
User action requests TX
   |
   v
main.py checks current_mode
   |
   +-- target/pwm allowed only in GUI mode
   +-- homing actions allowed only in HOMING mode
   +-- all_stop always allowed
   |
   v
Allowed packet is encoded and sent
```

Blocked packets are not sent. The Log Console shows why the TX was blocked.

## 5. Tip Target flow

```text
Operator clicks/drags inside circular workspace
   |
   v
WorkspaceCanvas updates normalized target x/y
   |
   v
TipTargetTab reads z slider
   |
   v
solver.py computes preview pulse_us[4]
   |
   v
Target Values table updates
   |
   v
PWM Preview table updates
   |
   +-- if Live Send ON: emit target command
   +-- if Live Send OFF: wait for Send Current PWM
```

Important behavior:

- clicks outside the circle are ignored
- the target does not jump to the circular boundary
- X/Y mapping limits change displayed mapped values only
- X/Y mapping limits do not change the circle shape
- only `pulse_us` is sent to MCU

Target packet:

```json
{"type":"target","pulse_us":[1694,1306,1355,1645],"seq":789}
```

## 6. PWM Console flow

```text
Operator moves actuator slider
   |
   v
ActuatorCard updates pulse display
   |
   +-- if Live Send ON: emit pwm command
   +-- if Live Send OFF: wait for Send PWM Now
```

PWM packet:

```json
{"type":"pwm","pulse_us":[1500,1500,1500,1500],"seq":790}
```

PWM Console packets are allowed only in GUI mode.

## 7. Homing flow

```text
Operator selects HOMING mode
   |
   v
GUI sends mode HOMING
   |
   v
Operator clicks Home Stage 1 / Home Stage 2 / Home All
   |
   v
GUI sends action packet
```

Example:

```json
{"type":"action","name":"home_stage_1","seq":15}
```

Homing actions are blocked unless current mode is `HOMING`.

## 8. All Stop flow

All Stop is always allowed.

```text
Operator clicks All Stop
   |
   v
GUI sends stop packet immediately
```

Packet:

```json
{"type":"stop","seq":16}
```

The MCU should treat this as a safety-priority command.

## 9. RX/log flow

```text
MCU sends serial line
   |
   v
SerialWorker reads line in background thread
   |
   v
rx_line signal reaches GUI thread
   |
   v
Protocol.decode_line parses JSON if possible
   |
   v
Log Console displays RX
   |
   v
Status packet updates GUI if applicable
```

Expected RX examples:

```json
{"type":"ack","seq":789,"ok":1}
{"type":"status","mode":"GUI","fault":0}
{"type":"log","level":"info","msg":"PCA9685 ready"}
```

Plain text from the MCU is also shown in the log console.

## 10. Resize/layout flow

The GUI has two independent resize ideas:

1. Tip Target side splitter:
   - resizes canvas vs Target/PWM side panel

2. Bottom log splitter:
   - resizes center/canvas area vs debug log
   - does not shrink the System Rail

The System Rail remains fixed-width so its buttons stay readable.
