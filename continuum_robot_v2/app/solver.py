"""
solver.py

Lightweight target-to-PWM solver for Continuum Robot V2.

This is intentionally small and deterministic so the GUI stays efficient on a
Raspberry Pi 4B. Replace this module later with a real IK model without needing
to rewrite the GUI panels.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.config import ACTUATOR_COUNT, SERVO_HOME_US, SERVO_MAX_US, SERVO_MIN_US
from app.workspace_limits_store import WorkspaceLimits


@dataclass(frozen=True)
class Target:
    """
    Normalized robot target.

    x:
        Normalized lateral target, -1.0 to +1.0.
    y:
        Normalized lateral target, -1.0 to +1.0.
    z:
        Normalized insertion/extension target, 0.0 to +1.0.
    """
    x: float
    y: float
    z: float


class ContinuumSolver:
    """
    Placeholder continuum solver.

    Current behavior:
    - Converts normalized XY target into 4 antagonistic actuator pulses.
    - Adds a small Z-based common offset.
    - Clamps every pulse to configured servo limits.

    Mapping:
    - actuator 0 responds +X
    - actuator 1 responds -X
    - actuator 2 responds +Y
    - actuator 3 responds -Y
    """

    def __init__(self) -> None:
        self.bend_range_us = 350
        self.z_range_us = 120

    @staticmethod
    def clamp(value: int, low: int, high: int) -> int:
        """
        Clamp integer pulse value to servo-safe limits.
        """
        return max(low, min(high, int(value)))

    @staticmethod
    def clamp_float(value: float, low: float, high: float) -> float:
        """
        Clamp float target value to normalized workspace limits.
        """
        return max(low, min(high, float(value)))

    @staticmethod
    def map_range(value: float, in_min: float, in_max: float, out_min: float, out_max: float) -> float:
        """
        Map a value from one numeric range into another numeric range.
        """
        if abs(in_max - in_min) < 1e-9:
            return out_min
        ratio = (value - in_min) / (in_max - in_min)
        return out_min + ratio * (out_max - out_min)

    def solve(self, target: Target, limits: WorkspaceLimits | None = None) -> list[int]:
        """
        Convert a normalized target into actuator pulse widths.

        If limits are provided, X/Y/Z are mapped into operator-configurable
        absolute PWM pulse ranges. These limits are pulse_us values, not canvas
        scaling values.
        """
        x = self.clamp_float(target.x, -1.0, 1.0)
        y = self.clamp_float(target.y, -1.0, 1.0)
        z = self.clamp_float(target.z, 0.0, 1.0)

        if limits is None:
            z_offset = int((z - 0.5) * 2.0 * self.z_range_us)
            x_offset = int(x * self.bend_range_us)
            y_offset = int(y * self.bend_range_us)
            pulses = [
                SERVO_HOME_US + z_offset + x_offset,
                SERVO_HOME_US + z_offset - x_offset,
                SERVO_HOME_US + z_offset + y_offset,
                SERVO_HOME_US + z_offset - y_offset,
            ]
        else:
            clean_limits = limits.normalized()

            # Convert normalized operator target into absolute axis PWM values.
            # Example: with X range 1000..2100 us, full left maps to 1000 us,
            # center maps near 1550 us, and full right maps to 2100 us.
            x_pwm = self.map_range(x, -1.0, 1.0, clean_limits.x_min, clean_limits.x_max)
            y_pwm = self.map_range(y, -1.0, 1.0, clean_limits.y_min, clean_limits.y_max)
            z_pwm = self.map_range(z, 0.0, 1.0, clean_limits.z_min, clean_limits.z_max)

            # Use each configured range midpoint as that axis neutral. This keeps
            # center behavior correct even if the operator sets asymmetric ranges
            # such as 1000..2100 us.
            x_center = (clean_limits.x_min + clean_limits.x_max) * 0.5
            y_center = (clean_limits.y_min + clean_limits.y_max) * 0.5
            x_offset = int(round(x_pwm - x_center))
            y_offset = int(round(y_pwm - y_center))
            z_base = int(round(z_pwm))

            pulses = [
                z_base + x_offset,  # A1, X-positive side
                z_base - x_offset,  # A2, X-negative side
                z_base + y_offset,  # A3, Y-positive side
                z_base - y_offset,  # A4, Y-negative side
            ]

            if clean_limits.enforce_limits:
                # Safety deadlock: final outgoing actuator pulses are not
                # allowed outside the operator-configured axis limits.
                pulses = [
                    self.clamp(pulses[0], int(clean_limits.x_min), int(clean_limits.x_max)),
                    self.clamp(pulses[1], int(clean_limits.x_min), int(clean_limits.x_max)),
                    self.clamp(pulses[2], int(clean_limits.y_min), int(clean_limits.y_max)),
                    self.clamp(pulses[3], int(clean_limits.y_min), int(clean_limits.y_max)),
                ]
            else:
                # Free-move/test mode: only global servo safety bounds apply.
                pulses = [self.clamp(v, SERVO_MIN_US, SERVO_MAX_US) for v in pulses]

        if limits is None:
            pulses = [self.clamp(v, SERVO_MIN_US, SERVO_MAX_US) for v in pulses]

        # Keep exactly ACTUATOR_COUNT values even if the project constant changes.
        if len(pulses) < ACTUATOR_COUNT:
            pulses.extend([SERVO_HOME_US] * (ACTUATOR_COUNT - len(pulses)))

        return pulses[:ACTUATOR_COUNT]

    def home_pulses(self) -> list[int]:
        """
        Return neutral actuator pulses.
        """
        return [SERVO_HOME_US for _ in range(ACTUATOR_COUNT)]

    def min_pulses(self) -> list[int]:
        """
        Return minimum actuator pulses.
        """
        return [SERVO_MIN_US for _ in range(ACTUATOR_COUNT)]

    def max_pulses(self) -> list[int]:
        """
        Return maximum actuator pulses.
        """
        return [SERVO_MAX_US for _ in range(ACTUATOR_COUNT)]
