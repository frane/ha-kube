"""Number entity to set the BLE status poll interval, shown on the device."""
from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import KubeConfigEntry
from .const import (
    CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL, MAX_SCAN_INTERVAL, MIN_SCAN_INTERVAL,
)
from .entity import KubeEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: KubeConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([KubePollInterval(entry.runtime_data)])


class KubePollInterval(KubeEntity, NumberEntity):
    """How often to poll the gate for status over BLE (0 = only after a command)."""

    _attr_translation_key = "scan_interval"
    _attr_icon = "mdi:timer-sync-outline"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX
    _attr_native_min_value = MIN_SCAN_INTERVAL
    _attr_native_max_value = MAX_SCAN_INTERVAL
    _attr_native_step = 5
    _attr_native_unit_of_measurement = UnitOfTime.SECONDS

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.mac}_scan_interval"

    @property
    def native_value(self) -> float:
        return float(self.coordinator.entry.options.get(
            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL))

    async def async_set_native_value(self, value: float) -> None:
        secs = max(MIN_SCAN_INTERVAL, min(MAX_SCAN_INTERVAL, int(value)))
        self.hass.config_entries.async_update_entry(
            self.coordinator.entry,
            options={**self.coordinator.entry.options, CONF_SCAN_INTERVAL: secs},
        )
