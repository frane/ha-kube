"""Sensors for a KUBE gate: gate state, signal, connection, cycle counters."""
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

from kubegate import __version__ as KUBEGATE_VERSION, states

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
        KubeTotalCyclesSensor(coordinator),
        KubeCyclesToMaintenanceSensor(coordinator),
    ])


class KubeGateStateSensor(KubeEntity, SensorEntity):
    """Detailed gate status (full c77 label), with raw fields as attributes."""

    _attr_translation_key = "gate_state"
    _attr_icon = "mdi:gate"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.mac}_gate_state"

    @property
    def native_value(self) -> str | None:
        return states.door_label(self.coordinator.data or {})

    @property
    def extra_state_attributes(self) -> dict:
        data = self.coordinator.data or {}
        attrs: dict = {}
        door = states.door_status(data)
        if door is not None:
            attrs["door_status"] = door
        # raw parameters, so the mapping can be verified against the physical gate
        cpar = data.get("cpar") or {}
        for key in ("c77", "c76", "c6A", "c6B"):
            if key in cpar:
                attrs[f"{key}_raw"] = cpar[key]
        cs = self._cstate()
        if cs is not None:
            attrs["cstate_raw"] = cs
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
        c = self.coordinator
        data = c.data or {}
        attrs: dict = {"lib_version": KUBEGATE_VERSION}
        if c.last_transport:
            attrs["last_used"] = c.last_transport
        if c.last_auth_ok is not None:
            attrs["ble_auth_ok"] = c.last_auth_ok
        if c.ble_paused:
            attrs["ble_paused"] = True
        frames = [k for k in data if k != "cpar"]
        if data.get("cpar"):
            frames.append("cpar:" + ",".join(sorted(data["cpar"])))
        attrs["frames"] = frames
        return attrs


class KubeTotalCyclesSensor(KubeEntity, SensorEntity):
    """Total gate cycles (c6A)."""

    _attr_translation_key = "total_cycles"
    _attr_icon = "mdi:counter"
    _attr_native_unit_of_measurement = "cycles"
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.mac}_total_cycles"

    @property
    def native_value(self) -> int | None:
        return states.total_cycles(self.coordinator.data or {})


class KubeCyclesToMaintenanceSensor(KubeEntity, SensorEntity):
    """Cycles remaining until maintenance (c6B)."""

    _attr_translation_key = "cycles_to_maintenance"
    _attr_icon = "mdi:calendar-clock"
    _attr_native_unit_of_measurement = "cycles"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.mac}_cycles_to_maintenance"

    @property
    def native_value(self) -> int | None:
        return states.cycles_to_maintenance(self.coordinator.data or {})
