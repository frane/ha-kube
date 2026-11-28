"""BLE connection + status coordinator for a KUBE gate."""
from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.components import bluetooth
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from kubegate.ble import KubeBleDevice

from .const import CONF_MAC, CONF_PASSKEY, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class KubeCoordinator(DataUpdateCoordinator[dict]):
    """Keeps a BLE session to the gate and polls its status."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass, _LOGGER, name=f"{DOMAIN} {entry.title}",
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self.entry = entry
        self.mac: str = entry.data[CONF_MAC]
        self._passkey: str = entry.data[CONF_PASSKEY]
        self._device: KubeBleDevice | None = None

    def _ble_device(self):
        dev = bluetooth.async_ble_device_from_address(self.hass, self.mac, connectable=True)
        if dev is None:
            raise UpdateFailed(f"KUBE gate {self.mac} not in range")
        return dev

    async def _ensure_connected(self) -> KubeBleDevice:
        if self._device is None:
            dev = KubeBleDevice(self._ble_device(), self._passkey)
            await dev.connect()
            self._device = dev
        return self._device

    async def _async_update_data(self) -> dict:
        try:
            dev = await self._ensure_connected()
            return await dev.refresh()
        except Exception as err:  # noqa: BLE001
            self._device = None
            raise UpdateFailed(str(err)) from err

    async def async_action(self, action: str) -> None:
        dev = await self._ensure_connected()
        try:
            await dev.action(action)
        except Exception:  # noqa: BLE001
            self._device = None
            raise
        await self.async_request_refresh()

    async def async_shutdown(self) -> None:
        await super().async_shutdown()
        if self._device is not None:
            await self._device.disconnect()
            self._device = None
