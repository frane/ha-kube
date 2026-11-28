"""Courtesy-light entity for a KUBE gate (state from c76 bit 25)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.light import ColorMode, LightEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from kubegate import states

from . import KubeConfigEntry
from .entity import KubeEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: KubeConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([KubeGateLight(entry.runtime_data)])


class KubeGateLight(KubeEntity, LightEntity):
    _attr_translation_key = "light"
    _attr_supported_color_modes = {ColorMode.ONOFF}
    _attr_color_mode = ColorMode.ONOFF

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.mac}_light"

    @property
    def is_on(self) -> bool | None:
        return states.light_is_on(self.coordinator.data or {})

    @property
    def icon(self) -> str:
        return "mdi:lightbulb" if self.is_on else "mdi:lightbulb-outline"

    async def async_turn_on(self, **kwargs: Any) -> None:
        # The gate exposes a single light toggle; only act if currently off.
        if self.is_on:
            return
        await self.coordinator.async_action("light")

    async def async_turn_off(self, **kwargs: Any) -> None:
        if self.is_on is False:
            return
        await self.coordinator.async_action("light")
