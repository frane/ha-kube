"""The KUBE Gate integration."""
from __future__ import annotations

import logging

from homeassistant.components import bluetooth
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from kubegate.cloud import KubeCloud
from kubegate.crypto import decode_passkey

from .const import (
    CONF_EMAIL, CONF_INSTALLATION_ID, CONF_MAC, CONF_PASSKEY,
    CONF_REFRESH_TOKEN, CONF_VENDOR, DOMAIN, PLATFORMS,
)
from .coordinator import KubeCoordinator

_LOGGER = logging.getLogger(__name__)

type KubeConfigEntry = ConfigEntry[KubeCoordinator]


async def _backfill_passkey(hass: HomeAssistant, entry: KubeConfigEntry) -> None:
    """Make sure the entry holds the real BLE passkey.

    Account setups either stored no passkey (old versions) or the cloud's
    encoded form ("114:117:..."), which the gate rejects. Decode it with the
    module's BLE name, or re-read it from the account.
    """
    d = entry.data
    pk = d.get(CONF_PASSKEY, "")
    if pk and ":" not in pk:
        return
    if pk and d.get(CONF_MAC):
        info = bluetooth.async_last_service_info(hass, d[CONF_MAC].upper(), connectable=True)
        fixed = decode_passkey(pk, (info.name if info else "") or "")
        if ":" not in fixed:
            hass.config_entries.async_update_entry(entry, data={**d, CONF_PASSKEY: fixed})
            _LOGGER.info("Decoded cloud passkey for %s", entry.title)
            return
    if not (d.get(CONF_REFRESH_TOKEN) and d.get(CONF_EMAIL) and d.get(CONF_VENDOR)):
        return
    try:
        session = async_get_clientsession(hass)
        cloud = KubeCloud(d[CONF_VENDOR], session)
        await cloud.auth.from_refresh_token(d[CONF_REFRESH_TOKEN])
        gates = await cloud.discover(d[CONF_EMAIL])
        iid = d.get(CONF_INSTALLATION_ID)
        gate = next((g for g in gates if g.installation_id == iid), None)
        if gate is None and gates:
            gate = gates[0]
        if gate and gate.passkey and ":" not in gate.passkey:
            hass.config_entries.async_update_entry(
                entry, data={**d, CONF_PASSKEY: gate.passkey,
                             CONF_MAC: d.get(CONF_MAC) or gate.mac})
            _LOGGER.info("Refreshed passkey for %s from the account", entry.title)
    except Exception:  # noqa: BLE001 — best effort; cloud still works without it
        _LOGGER.debug("passkey refresh skipped for %s", entry.title, exc_info=True)


async def async_setup_entry(hass: HomeAssistant, entry: KubeConfigEntry) -> bool:
    await _backfill_passkey(hass, entry)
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
