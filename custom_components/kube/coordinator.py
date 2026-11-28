"""BLE-preferred coordinator with cloud fallback for a KUBE gate."""
from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.components import bluetooth
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from kubegate.ble import KubeBleDevice
from kubegate.cloud import KubeCloud, KubeGate

from .const import (
    CONF_EMAIL, CONF_ESP_AUTH_ID, CONF_GATE_PEM, CONF_INSTALLATION_ID,
    CONF_KEY_P, CONF_KEY_Q, CONF_MAC, CONF_PASSKEY, CONF_REFRESH_TOKEN,
    CONF_VENDOR, DEFAULT_SCAN_INTERVAL, DOMAIN,
)

_LOGGER = logging.getLogger(__name__)


class KubeCoordinator(DataUpdateCoordinator[dict]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass, _LOGGER, name=f"{DOMAIN} {entry.title}",
                         update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL))
        self.entry = entry
        self.mac: str = entry.data.get(CONF_MAC, "")
        self._passkey: str = entry.data.get(CONF_PASSKEY, "")
        self._device: KubeBleDevice | None = None
        self.last_transport: str | None = None
        d = entry.data
        self._cloud_ok = bool(d.get(CONF_REFRESH_TOKEN) and d.get(CONF_ESP_AUTH_ID)
                              and d.get(CONF_GATE_PEM) and d.get(CONF_KEY_P) and d.get(CONF_EMAIL))

    # ---- BLE ----
    def _ble_in_range(self):
        if not self.mac:
            return None
        # HA's bluetooth cache is keyed by UPPERCASE address; format_mac stores
        # it lowercase, so a lowercase lookup never matches -> always "cloud".
        return bluetooth.async_ble_device_from_address(
            self.hass, self.mac.upper(), connectable=True)

    async def _ensure_connected(self) -> KubeBleDevice:
        if self._device is not None and self._device.is_connected:
            return self._device
        dev_ble = self._ble_in_range()
        if dev_ble is None:
            raise UpdateFailed(f"KUBE gate {self.mac} not in BLE range")
        dev = KubeBleDevice(dev_ble, self._passkey)
        await dev.connect()
        self._device = dev
        return dev

    # ---- cloud ----
    async def _cloud_send(self, action: str) -> None:
        d = self.entry.data
        session = async_get_clientsession(self.hass)
        cloud = KubeCloud(d[CONF_VENDOR], session)
        await cloud.auth.from_refresh_token(d[CONF_REFRESH_TOKEN])
        gate = KubeGate(
            vendor_key=d[CONF_VENDOR], installation_id=d.get(CONF_INSTALLATION_ID, ""),
            name=self.entry.title, owner_email=d[CONF_EMAIL], passkey=self._passkey,
            key_p=d[CONF_KEY_P], key_q=d[CONF_KEY_Q], gate_pem=d[CONF_GATE_PEM],
            esp_auth_id=d[CONF_ESP_AUTH_ID],
        )
        await cloud.send_command(gate, action)

    # ---- coordinator ----
    async def _async_update_data(self) -> dict:
        if self._ble_in_range() is None:
            # BLE out of range: stay available for cloud control, keep last status
            if self._cloud_ok:
                return self.data or {}
            raise UpdateFailed(f"KUBE gate {self.mac} not in BLE range")
        try:
            dev = await self._ensure_connected()
            return await dev.refresh()
        except Exception as err:  # noqa: BLE001
            self._device = None
            if self._cloud_ok:
                return self.data or {}
            raise UpdateFailed(str(err)) from err

    async def async_action(self, action: str) -> None:
        # Prefer BLE (fast, local); fall back to cloud when out of range.
        if self._ble_in_range() is not None:
            try:
                dev = await self._ensure_connected()
                await dev.action(action)
                _LOGGER.debug("KUBE %s sent via BLE", action)
                self.last_transport = "bluetooth"
                await self.async_request_refresh()
                return
            except Exception as err:  # noqa: BLE001
                _LOGGER.warning("KUBE BLE action failed (%s); trying cloud", err)
                self._device = None
        if self._cloud_ok:
            await self._cloud_send(action)
            _LOGGER.warning("KUBE %s sent via cloud (BLE unavailable)", action)
            self.last_transport = "cloud"
            return
        raise HomeAssistantError(
            "KUBE gate not reachable (out of BLE range, no cloud configured)")

    async def async_shutdown(self) -> None:
        await super().async_shutdown()
        if getattr(self, "_device", None) is not None:
            await self._device.disconnect()
            self._device = None
