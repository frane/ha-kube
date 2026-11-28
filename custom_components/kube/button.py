"""Button entities (pedestrian / light) for a KUBE gate."""
from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Callable, Coroutine
from typing import Any

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import KubeConfigEntry
from .coordinator import KubeCoordinator
from .entity import KubeEntity


@dataclass(frozen=True, kw_only=True)
class KubeButtonDescription(ButtonEntityDescription):
    action: str


BUTTONS: tuple[KubeButtonDescription, ...] = (
    KubeButtonDescription(key="pedestrian", translation_key="pedestrian",
                          icon="mdi:walk", action="pedestrian"),
    KubeButtonDescription(key="light", translation_key="light",
                          icon="mdi:lightbulb", action="light"),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: KubeConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coord = entry.runtime_data
    async_add_entities(KubeButton(coord, desc) for desc in BUTTONS)


class KubeButton(KubeEntity, ButtonEntity):
    entity_description: KubeButtonDescription

    def __init__(self, coordinator: KubeCoordinator, desc: KubeButtonDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = desc
        self._attr_unique_id = f"{coordinator.mac}_{desc.key}"

    async def async_press(self) -> None:
        await self.coordinator.async_action(self.entity_description.action)
