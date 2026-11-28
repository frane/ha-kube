"""Connect-per-command BLE coordinator (with cloud fallback) for a KUBE gate.

A held BLE connection contends with the gate module, so every command and every
status poll uses a fresh connect -> act -> read -> disconnect cycle, serialised
by a lock. Polling interval is configurable (0 disables it).
"""
from __future__ import annotations

import asyncio
import logging
import time
from datetime import timedelta

from homeassistant.components import bluetooth
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from kubegate.ble import KubeAuthError, KubeBleDevice, KubeProtocolError
from kubegate.cloud import KubeCloud, KubeGate

from .const import (
    CONF_EMAIL, CONF_ESP_AUTH_ID, CONF_GATE_PEM, CONF_INSTALLATION_ID,
    CONF_KEY_P, CONF_KEY_Q, CONF_MAC, CONF_PASSKEY, CONF_REFRESH_TOKEN,
    CONF_SCAN_INTERVAL, CONF_VENDOR, DEFAULT_SCAN_INTERVAL, DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

BLE_MAX_FAILURES = 3      # consecutive rejected/invalid handshakes before pausing
BLE_PAUSE_SECONDS = 1800  # do not keep knocking on a gate that refuses us


def scan_interval_seconds(entry: ConfigEntry) -> int:
    raw = entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
    try:
        return max(0, int(raw))
    except (TypeError, ValueError):
        return DEFAULT_SCAN_INTERVAL


class KubeCoordinator(DataUpdateCoordinator[dict]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        secs = scan_interval_seconds(entry)
        super().__init__(
            hass, _LOGGER, name=f"{DOMAIN} {entry.title}",
            update_interval=timedelta(seconds=secs) if secs > 0 else None,
        )
        self.entry = entry
        self.mac: str = entry.data.get(CONF_MAC, "")
        self._passkey: str = entry.data.get(CONF_PASSKEY, "")
        self._ble_lock = asyncio.Lock()
        self.last_transport: str | None = None
        self.last_auth_ok: bool | None = None
        self._ble_failures = 0
        self._ble_paused_until = 0.0
        d = entry.data
        self._cloud_ok = bool(d.get(CONF_REFRESH_TOKEN) and d.get(CONF_ESP_AUTH_ID)
                              and d.get(CONF_GATE_PEM) and d.get(CONF_KEY_P) and d.get(CONF_EMAIL))

    # ---- BLE (fresh connection per operation; never held) ----
    def _ble_device(self):
        if not self.mac:
            return None
        # HA's bluetooth cache is keyed by UPPERCASE address.
        return bluetooth.async_ble_device_from_address(
            self.hass, self.mac.upper(), connectable=True)

    @property
    def ble_paused(self) -> bool:
        return time.monotonic() < self._ble_paused_until

    async def _ble_session(self, do_action: str | None) -> dict | None:
        """Fresh connect -> optional action -> read status -> disconnect.

        Raises only if the session could not be set up or the command itself
        could not be written. Returns None when a command was delivered but the
        status read after it failed.
        """
        async with self._ble_lock:
            dev_ble = self._ble_device()
            if dev_ble is None:
                raise UpdateFailed(f"KUBE gate {self.mac} not in BLE range")
            if self.ble_paused:
                raise UpdateFailed("KUBE BLE paused after repeated handshake failures")
            dev = KubeBleDevice(dev_ble, self._passkey)
            try:
                await dev.connect()
            except (KubeAuthError, KubeProtocolError) as err:
                self.last_auth_ok = dev.auth_ok
                await dev.disconnect()
                self._ble_failures += 1
                if self._ble_failures >= BLE_MAX_FAILURES:
                    self._ble_paused_until = time.monotonic() + BLE_PAUSE_SECONDS
                    _LOGGER.warning(
                        "KUBE gate %s: Bluetooth handshake failed %d times (%s); pausing "
                        "Bluetooth for %d minutes. Reload the integration to retry sooner.",
                        self.mac, self._ble_failures, err, BLE_PAUSE_SECONDS // 60)
                raise
            except Exception:
                self.last_auth_ok = dev.auth_ok
                await dev.disconnect()
                raise
            self._ble_failures = 0
            try:
                self.last_auth_ok = dev.auth_ok
                if do_action is None:
                    return await dev.refresh()
                await dev.action(do_action)
                # The command is delivered once the write has returned. A status
                # read that fails afterwards (timeout, link dropped while the gate
                # starts moving) must not look like a failed command, or the caller
                # would send the same command again through the cloud.
                try:
                    await asyncio.sleep(0.8)  # let the gate update before reading
                    return await dev.refresh()
                except Exception as err:  # noqa: BLE001
                    _LOGGER.debug(
                        "KUBE %s sent via BLE; status read afterwards failed (%s), "
                        "keeping previous status", do_action, err)
                    return None
            finally:
                try:
                    await dev.disconnect()
                except Exception:  # noqa: BLE001
                    pass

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
        if self._ble_device() is None or self.ble_paused:
            # Out of BLE range (or paused): stay available for cloud control, keep last status.
            if self._cloud_ok:
                return self.data or {}
            raise UpdateFailed(f"KUBE gate {self.mac} not in BLE range")
        try:
            status = await self._ble_session(None)
            self.last_transport = "bluetooth"
            return status or {}
        except Exception as err:  # noqa: BLE001
            if self._cloud_ok:
                _LOGGER.debug("KUBE BLE poll failed (%s); keeping last status", err)
                return self.data or {}
            raise UpdateFailed(str(err)) from err

    async def async_action(self, action: str) -> None:
        # Prefer BLE (local, and it returns fresh status); fall back to cloud.
        if self._ble_device() is not None and not self.ble_paused:
            try:
                status = await self._ble_session(action)
                self.last_transport = "bluetooth"
                if status is not None:
                    self.async_set_updated_data(status)
                _LOGGER.debug("KUBE %s sent via BLE", action)
                return
            except Exception as err:  # noqa: BLE001
                _LOGGER.warning("KUBE BLE action failed (%s); trying cloud", err)
        if self._cloud_ok:
            await self._cloud_send(action)
            self.last_transport = "cloud"
            _LOGGER.debug("KUBE %s sent via cloud (BLE unavailable)", action)
            return
        raise HomeAssistantError(
            "KUBE gate not reachable (out of BLE range, no cloud configured)")

    async def async_shutdown(self) -> None:
        await super().async_shutdown()
