"""Cover entity for a KUBE gate."""
from __future__ import annotations

from homeassistant.components.cover import (
    CoverDeviceClass,
    CoverEntity,
    CoverEntityFeature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from kubegate import states

from . import KubeConfigEntry
from .entity import KubeEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: KubeConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([KubeGateCover(entry.runtime_data)])


class KubeGateCover(KubeEntity, CoverEntity):
    _attr_name = None
    # HomeKit has no "gate" type: `gate` and `garage` both bridge to a Garage
    # Door Opener, so Siri is unchanged, but `gate` is the correct class for HA.
    _attr_device_class = CoverDeviceClass.GATE
    _attr_supported_features = CoverEntityFeature.OPEN | CoverEntityFeature.CLOSE

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.mac}_gate"

    @property
    def is_closed(self) -> bool | None:
        # cgrp.r6 (0 = closed, else open); cinf.cstate is static on this firmware.
        return states.gate_is_closed(self.coordinator.data or {})

    async def async_open_cover(self, **kwargs) -> None:
        await self.coordinator.async_action("open")

    async def async_close_cover(self, **kwargs) -> None:
        await self.coordinator.async_action("close")
