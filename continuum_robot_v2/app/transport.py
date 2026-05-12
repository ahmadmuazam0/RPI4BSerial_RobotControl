"""
transport.py

Serial transport layer for the Continuum Robot V2 GUI.

The serial reader runs in a background QThread so the GUI cannot hang while
waiting for STM32 data. All UI interaction happens through Qt signals.
"""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass

import serial
from PySide6.QtCore import QObject, QThread, Signal


@dataclass(frozen=True)
class SerialSettings:
    """
    Serial connection settings.
    """
    port: str
    baud: int
    timeout_s: float = 0.05


class SerialThread(QThread):
    """
    Dedicated serial RX thread.

    The object also exposes a thread-safe send() method. TX packets are short,
    so the GUI remains responsive while pyserial write_timeout bounds failures.
    """

    connected = Signal(str, int)
    disconnected = Signal()
    rx_line = Signal(bytes)
    tx_line = Signal(bytes)
    error = Signal(str)

    def __init__(self, settings: SerialSettings) -> None:
        super().__init__()
        self.settings = settings
        self._serial: serial.Serial | None = None
        self._running = False
        self._write_lock = threading.Lock()

    def run(self) -> None:
        """
        Open the serial port and process RX lines until stopped.
        """
        try:
            self._serial = serial.Serial(
                port=self.settings.port,
                baudrate=self.settings.baud,
                timeout=self.settings.timeout_s,
                write_timeout=0.2,
            )
        except Exception as exc:
            self.error.emit(f"Serial open failed: {exc}")
            self.disconnected.emit()
            return

        self._running = True
        self.connected.emit(self.settings.port, self.settings.baud)

        while self._running:
            try:
                if self._serial is None:
                    break

                line = self._serial.readline()
                if line:
                    self.rx_line.emit(line.rstrip(b"\r\n"))
                else:
                    # Small sleep avoids CPU spin when no serial data arrives.
                    time.sleep(0.005)
            except Exception as exc:
                self.error.emit(f"Serial RX error: {exc}")
                break

        self._close_serial()
        self.disconnected.emit()

    def stop(self) -> None:
        """
        Request the RX loop to stop.
        """
        self._running = False

    def send(self, data: bytes) -> None:
        """
        Send one JSON-line packet.
        """
        if not data:
            return

        with self._write_lock:
            try:
                if self._serial is None or not self._serial.is_open:
                    self.error.emit("TX failed: serial port is not connected")
                    return

                self._serial.write(data)
                self._serial.flush()
                self.tx_line.emit(data.rstrip(b"\r\n"))
            except Exception as exc:
                self.error.emit(f"Serial TX error: {exc}")

    def _close_serial(self) -> None:
        """
        Close the serial port safely.
        """
        try:
            if self._serial is not None and self._serial.is_open:
                self._serial.close()
        except Exception as exc:
            self.error.emit(f"Serial close error: {exc}")
        finally:
            self._serial = None


class SerialTransport(QObject):
    """
    Main-thread serial facade used by the GUI.
    """

    connected = Signal(str, int)
    disconnected = Signal()
    rx_line = Signal(bytes)
    tx_line = Signal(bytes)
    error = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self._thread: SerialThread | None = None

    def is_connected(self) -> bool:
        """
        Return True if the serial thread is active.
        """
        return self._thread is not None and self._thread.isRunning()

    def connect_serial(self, settings: SerialSettings) -> None:
        """
        Connect to the selected serial port.
        """
        if self.is_connected():
            self.error.emit("Already connected")
            return

        self._thread = SerialThread(settings)
        self._thread.connected.connect(self.connected)
        self._thread.disconnected.connect(self._handle_disconnected)
        self._thread.rx_line.connect(self.rx_line)
        self._thread.tx_line.connect(self.tx_line)
        self._thread.error.connect(self.error)
        self._thread.start()

    def disconnect_serial(self) -> None:
        """
        Disconnect from serial and stop the RX thread.
        """
        if self._thread is None:
            self.disconnected.emit()
            return

        self._thread.stop()
        self._thread.wait(1000)

        if self._thread is not None and self._thread.isRunning():
            self.error.emit("Serial thread did not stop cleanly")

        self._thread = None
        self.disconnected.emit()

    def send(self, data: bytes) -> None:
        """
        Send encoded packet bytes.
        """
        if self._thread is None or not self._thread.isRunning():
            self.error.emit("TX failed: not connected")
            return

        self._thread.send(data)

    def _handle_disconnected(self) -> None:
        """
        Handle natural serial disconnection or worker exit.
        """
        self._thread = None
        self.disconnected.emit()
