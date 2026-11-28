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
        cs = self._cstate()
        return None if cs is None else states.label(cs)

    @property
    def extra_state_attributes(self) -> dict:
        cinf = (self.coordinator.data or {}).get("cinf", {})
        cs = self._cstate()
        attrs: dict = {}
        if cs is not None:
            attrs["cstate"] = cs
            attrs["ha_state"] = states.ha_cover_state(cs)
        if "rstate" in cinf:
            attrs["rstate"] = cinf["rstate"]
        return attrs
