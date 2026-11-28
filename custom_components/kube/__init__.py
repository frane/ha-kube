"""The KUBE Gate integration."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN, PLATFORMS
from .coordinator import KubeCoordinator

type KubeConfigEntry = ConfigEntry[KubeCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: KubeConfigEntry) -> bool:
    coordinator = KubeCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: KubeConfigEntry) -> bool:
    unload = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload:
        await entry.runtime_data.async_shutdown()
    return unload
