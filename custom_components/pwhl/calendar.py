"""Calendar of the team's games."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import PWHLConfigEntry
from .const import CONF_TEAM_ID, CONF_TEAM_NAME
from .coordinator import PWHLDataCoordinator
from .entity import PWHLEntity
from .helpers import calendar_events


async def async_setup_entry(
    hass: HomeAssistant, entry: PWHLConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([PWHLCalendar(entry.runtime_data.data, entry)])


class PWHLCalendar(PWHLEntity, CalendarEntity):
    # Narrows the type declared by CoordinatorEntity so mypy knows `game_views`.
    coordinator: PWHLDataCoordinator

    def __init__(
        self, coordinator: PWHLDataCoordinator, entry: PWHLConfigEntry
    ) -> None:
        super().__init__(coordinator, entry, "schedule")

    def _events(self) -> list[CalendarEvent]:
        return [
            CalendarEvent(
                start=e["start"],
                end=e["end"],
                summary=e["summary"],
                location=e["location"],
                description=e["description"],
            )
            for e in calendar_events(
                self.coordinator.game_views(),
                self._entry.data[CONF_TEAM_NAME],
                self._entry.data[CONF_TEAM_ID],
            )
        ]

    @property
    def event(self) -> CalendarEvent | None:
        now = dt_util.now()
        return next((e for e in self._events() if e.end > now), None)

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        return [e for e in self._events() if e.end > start_date and e.start < end_date]
