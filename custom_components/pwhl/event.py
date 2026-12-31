"""Event entity firing on goals, penalties, game start and end."""

from __future__ import annotations

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import PWHLConfigEntry
from .const import EVENT_TYPES
from .coordinator import PWHLLiveCoordinator
from .entity import PWHLEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: PWHLConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([PWHLGameEvents(entry.runtime_data.live, entry)])


class PWHLGameEvents(PWHLEntity, EventEntity):
    _attr_event_types = EVENT_TYPES
    # Narrows the type declared by CoordinatorEntity so mypy knows `new_events`.
    coordinator: PWHLLiveCoordinator

    def __init__(
        self, coordinator: PWHLLiveCoordinator, entry: PWHLConfigEntry
    ) -> None:
        super().__init__(coordinator, entry, "game_events")

    @callback
    def _handle_coordinator_update(self) -> None:
        for event_type, payload in self.coordinator.new_events:
            self._trigger_event(event_type, payload)
        self.async_write_ha_state()
