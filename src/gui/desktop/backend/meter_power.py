"""Manual STLINK OUT control using the existing meter protocol."""

import re
from src.stlink.stlink_protocol import Device, identify_device


class MeterPower:
    def __init__(self):
        self._device = None
        self._port = None
        self._verified_ports = set()

    def get(self, port, timeout=None):
        # A monitoring connection must never use Device.close(): it powers OUT off.
        temporary = self._device is None or self._port != port
        device = Device(port) if temporary else self._device
        try:
            if port not in self._verified_ports:
                identity = (
                    device.command("whoami")
                    if timeout is None
                    else device.command("whoami", timeout=timeout)
                )
                if "STLINK-V3PWR" not in identity:
                    raise RuntimeError("This is not an STLINK-V3PWR measurement port")
                self._verified_ports.add(port)
            response = (
                device.command("pwr vout get")
                if timeout is None
                else device.command("pwr vout get", timeout=timeout)
            )
            match = re.search(r"\b(on|off)\s*$", response, re.I)
            if not match:
                raise RuntimeError(f"Unknown STLINK OUT state: {response}")
            return {"port": port, "enabled": match[1].lower() == "on"}
        finally:
            if temporary:
                device.serial.close()

    def set(self, port, voltage, enabled):
        if enabled:
            voltage = float(voltage)
        if self._port != port:
            self.close()
        try:
            if self._device is None:
                self._device = Device(port)
                self._port = port
                if port not in self._verified_ports:
                    identify_device(self._device)
                    self._verified_ports.add(port)
                else:
                    self._device.command("status", timeout=2)
                self._device.command("htc")
            self._device.command("pwr off")
            if enabled:
                self._device.command(f"volt vout {round(voltage * 1000)}m")
                self._device.command("pwr vout on")
            else:
                self.close()
        except BaseException:
            self.close()
            raise
        return {"port": port, "enabled": enabled, "voltage": voltage if enabled else None}

    def close(self):
        device, self._device = self._device, None
        self._port = None
        if device is not None:
            device.close()
