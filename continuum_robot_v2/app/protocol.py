"""
protocol.py

JSON-line protocol helpers for communication between the GUI and STM32.

Each packet is a single JSON object encoded as UTF-8 and terminated by '\n'.
This keeps parsing simple on both the PC/Raspberry Pi and the STM32 side.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any


@dataclass
class PacketResult:
    """
    Parsed receive result.

    ok:
        True when a JSON object was decoded.
    packet:
        Decoded dict when ok is True.
    raw:
        Original received line.
    error:
        Decode error text when ok is False.
    """
    ok: bool
    packet: dict[str, Any] | None
    raw: str
    error: str = ""


class Protocol:
    """
    Stateful JSON-line packet builder.

    A monotonically increasing seq value is attached to each TX packet.
    """

    def __init__(self) -> None:
        self._seq = 0

    def next_seq(self) -> int:
        """
        Return the next packet sequence number.
        """
        self._seq += 1
        return self._seq

    def encode(self, packet: dict[str, Any]) -> bytes:
        """
        Convert a packet dictionary into compact JSON-line bytes.
        """
        clean_packet = dict(packet)
        clean_packet.setdefault("seq", self.next_seq())

        line = json.dumps(clean_packet, separators=(",", ":"), ensure_ascii=True)
        return (line + "\n").encode("utf-8")

    @staticmethod
    def decode_line(line: bytes | str) -> PacketResult:
        """
        Decode one received serial line.

        Plain text is treated as a non-JSON line, not as a fatal error.
        """
        if isinstance(line, bytes):
            raw = line.decode("utf-8", errors="replace").strip()
        else:
            raw = str(line).strip()

        if not raw:
            return PacketResult(ok=False, packet=None, raw=raw, error="empty line")

        try:
            value = json.loads(raw)
        except json.JSONDecodeError as exc:
            return PacketResult(ok=False, packet=None, raw=raw, error=str(exc))

        if not isinstance(value, dict):
            return PacketResult(ok=False, packet=None, raw=raw, error="JSON value is not an object")

        return PacketResult(ok=True, packet=value, raw=raw)

    def make_mode(self, mode: str) -> bytes:
        """
        Build an operating mode command.
        """
        return self.encode({"type": "mode", "mode": mode})

    def make_action(self, name: str) -> bytes:
        """
        Build a quick-action command.
        """
        return self.encode({"type": "action", "name": name})

    def make_stop(self) -> bytes:
        """
        Build an all-stop command.
        """
        return self.encode({"type": "stop"})

    def make_pwm(self, pulse_us: list[int]) -> bytes:
        """
        Build a direct PWM pulse command.
        """
        return self.encode({"type": "pwm", "pulse_us": [int(v) for v in pulse_us]})

    def make_target(self, command: dict[str, Any]) -> bytes:
        """
        Build the clean Tip Target command for STM32.

        The GUI still computes and displays X/Y/Z values for the operator, but
        the STM32 firmware only needs the final servo pulse values. Therefore,
        the serial packet intentionally contains only:
        - type
        - pulse_us
        - seq
        """
        pulse_us = command.get("pulse_us", [])

        return self.encode(
            {
                "type": "target",
                "pulse_us": [int(v) for v in pulse_us],
            }
        )
