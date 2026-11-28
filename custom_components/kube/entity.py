"""Base entity for KUBE gate."""
from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import KubeCoordinator


class KubeEntity(CoordinatorEntity[KubeCoordinator]):
    """Common device info / availability for KUBE entities."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: KubeCoordinator) -> None:
        super().__init__(coordinator)
        mac = coordinator.mac
        cinf = (coordinator.data or {}).get("cinf", {})
        kbinf = (coordinator.data or {}).get("kbinf", {})
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, mac)},
            connections={("bluetooth", mac)},
            name=coordinator.entry.title,
            manufacturer="Key Automation (KUBE)",
            model=kbinf.get("kmod") or cinf.get("cFFF6") or "KUBE",
            serial_number=str(cinf.get("cFFFC", "")) or None,
            sw_version=str(kbinf.get("kfwv", "")) or None,
        )

    def _cstate(self) -> int | None:
        cinf = (self.coordinator.data or {}).get("cinf", {})
        val = cinf.get("cstate")
        return int(val) if val is not None else None
