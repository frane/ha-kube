"""The KUBE Gate integration (local Bluetooth only)."""
from __future__ import annotations

import logging

from homeassistant.components import bluetooth
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from kubegate.crypto import decode_passkey

from .const import CONF_MAC, CONF_PASSKEY, DOMAIN, PLATFORMS
from .coordinator import KubeCoordinator

_LOGGER = logging.getLogger(__name__)

type KubeConfigEntry = ConfigEntry[KubeCoordinator]


async def _decode_passkey_if_needed(hass: HomeAssistant, entry: KubeConfigEntry) -> None:
    """A passkey copied out of the app can be the colon-blob form ("114:117:..."),
    which the gate rejects. Decode it with the module's BLE name when we can see it.
    A normal passkey (no colon) is left untouched.
    """
    d = entry.data
    pk = d.get(CONF_PASSKEY, "")
    if not pk or ":" not in pk or not d.get(CONF_MAC):
        return
    info = bluetooth.async_last_service_info(hass, d[CONF_MAC].upper(), connectable=True)
    fixed = decode_passkey(pk, (info.name if info else "") or "")
    if ":" not in fixed:
        hass.config_entries.async_update_entry(entry, data={**d, CONF_PASSKEY: fixed})
        _LOGGER.info("Decoded passkey for %s", entry.title)


async def async_setup_entry(hass: HomeAssistant, entry: KubeConfigEntry) -> bool:
    await _decode_passkey_if_needed(hass, entry)
    coordinator = KubeCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _async_update_listener(hass: HomeAssistant, entry: KubeConfigEntry) -> None:
    """Reload when options (e.g. scan interval) change."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: KubeConfigEntry) -> bool:
    unload = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload:
        await entry.runtime_data.async_shutdown()
    return unload
