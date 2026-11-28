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
    # HomeKit has no "gate" type: both `gate` and `garage` bridge to a single
    # Garage Door Opener accessory. `gate` is the correct class for HA's own UI
    # (gate icon/wording) and gives the identical HomeKit/Siri result.
    _attr_device_class = CoverDeviceClass.GATE
    _attr_supported_features = CoverEntityFeature.OPEN | CoverEntityFeature.CLOSE
    # Live position is only available over Bluetooth; when the gate is driven via
    # the cloud (out of BLE range) the state is assumed from the last command.
    _attr_assumed_state = True

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.mac}_gate"

    @property
    def is_closed(self) -> bool | None:
        # cgrp.r6 (0 = closed, else open); cinf.cstate is static on this firmware.
        # The coordinator sets this optimistically after a command and overwrites
        # it with the real value whenever Bluetooth is in range.
        return states.gate_is_closed(self.coordinator.data or {})

    async def async_open_cover(self, **kwargs) -> None:
        await self.coordinator.async_action("open")

    async def async_close_cover(self, **kwargs) -> None:
        await self.coordinator.async_action("close")
