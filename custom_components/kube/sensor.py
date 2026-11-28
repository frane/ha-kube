"""Sensors for a KUBE gate: gate state, Bluetooth signal, connection path."""
from __future__ import annotations

from homeassistant.components import bluetooth
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import EntityCategory, SIGNAL_STRENGTH_DECIBELS_MILLIWATT
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from kubegate import states

from . import KubeConfigEntry
from .entity import KubeEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: KubeConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities([
        KubeGateStateSensor(coordinator),
        KubeSignalSensor(coordinator),
        KubeConnectionSensor(coordinator),
    ])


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


class KubeSignalSensor(KubeEntity, SensorEntity):
    """Bluetooth signal strength (RSSI) of the gate, from HA's BLE advertisements."""

    _attr_translation_key = "signal_strength"
    _attr_device_class = SensorDeviceClass.SIGNAL_STRENGTH
    _attr_native_unit_of_measurement = SIGNAL_STRENGTH_DECIBELS_MILLIWATT
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.mac}_rssi"

    @property
    def native_value(self) -> int | None:
        if not self.coordinator.mac:
            return None
        info = bluetooth.async_last_service_info(
            self.coordinator.hass, self.coordinator.mac.upper(), connectable=True)
        return info.rssi if info else None


class KubeConnectionSensor(KubeEntity, SensorEntity):
    """Which path is available/used: Bluetooth (preferred) or cloud fallback."""

    _attr_translation_key = "connection"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["bluetooth", "cloud", "unavailable"]
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_icon = "mdi:transit-connection-variant"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.mac}_connection"

    @property
    def native_value(self) -> str:
        c = self.coordinator
        if c.mac and bluetooth.async_ble_device_from_address(
                c.hass, c.mac.upper(), connectable=True) is not None:
            return "bluetooth"
        if getattr(c, "_cloud_ok", False):
            return "cloud"
        return "unavailable"

    @property
    def extra_state_attributes(self) -> dict:
        lt = getattr(self.coordinator, "last_transport", None)
        return {"last_used": lt} if lt else {}
