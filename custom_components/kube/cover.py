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
    # GARAGE bridges to a single HomeKit "Garage Door Opener" accessory
    # (one Open/Closed toggle). The device is a gate, but garage gives the
    # clean single-switch HomeKit mapping the gate's impulse control fits.
    _attr_device_class = CoverDeviceClass.GARAGE
    _attr_supported_features = CoverEntityFeature.OPEN | CoverEntityFeature.CLOSE

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.mac}_gate"

    @property
    def is_closed(self) -> bool | None:
        cs = self._cstate()
        if cs is None:
            return None
        if states.is_closed(cs):
            return True
        if states.is_open(cs) or states.is_opening(cs) or states.is_closing(cs):
            return False
        return None  # unknown / stopped mid-travel

    @property
    def is_opening(self) -> bool | None:
        cs = self._cstate()
        return None if cs is None else states.is_opening(cs)

    @property
    def is_closing(self) -> bool | None:
        cs = self._cstate()
        return None if cs is None else states.is_closing(cs)

    async def async_open_cover(self, **kwargs) -> None:
        # "open" == val 8 (toggle); from a closed gate this opens it. HA only
        # calls this when the gate is not already open, so toggle == open here.
        await self.coordinator.async_action("open")

    async def async_close_cover(self, **kwargs) -> None:
        # "close" == val 4 (explicit close).
        await self.coordinator.async_action("close")
