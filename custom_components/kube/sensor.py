"""Gate-state sensor for a KUBE gate."""
from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from kubegate import states

from . import KubeConfigEntry
from .entity import KubeEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: KubeConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([KubeGateStateSensor(entry.runtime_data)])


class KubeGateStateSensor(KubeEntity, SensorEntity):
    _attr_translation_key = "gate_state"
    _attr_icon = "mdi:gate"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.mac}_gate_state"

    @property
    def native_value(self) -> str | None:
        closed = states.gate_is_closed(self.coordinator.data or {})
        if closed is None:
            return None
        return "closed" if closed else "open"

    @property
    def extra_state_attributes(self) -> dict:
        data = self.coordinator.data or {}
        attrs: dict = {}
        cs = self._cstate()
        if cs is not None:
            attrs["cstate_raw"] = cs
        r6 = (data.get("cgrp") or {}).get("r6")
        if r6 is not None:
            attrs["r6"] = r6
        return attrs
