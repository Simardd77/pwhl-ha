"""Calendar of the team's games."""

from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import PWHLConfigEntry
from .entity import PWHLEntity

GAME_LENGTH = timedelta(hours=3)


async def async_setup_entry(
    hass: HomeAssistant, entry: PWHLConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([PWHLCalendar(entry.runtime_data.data, entry)])


class PWHLCalendar(PWHLEntity, CalendarEntity):
    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry, "schedule")

    def _events(self) -> list[CalendarEvent]:
        events = []
        for g in self.coordinator.game_views():
            if not g["start"]:
                continue
            sep = "vs" if g["is_home"] else "@"
            summary = f"{self._entry.data['team_name']} {sep} {g['opponent_name']}"
            if g["final"]:
                summary += f" ({g['result']} {g['team_goals']}-{g['opponent_goals']})"
            events.append(
                CalendarEvent(
                    start=g["start"],
                    end=g["start"] + GAME_LENGTH,
                    summary=summary,
                    location=", ".join(
                        x for x in (g["venue"], g["venue_location"]) if x
                    )
                    or None,
                    description=g["notes"],
                )
            )
        return sorted(events, key=lambda e: e.start)

    @property
    def event(self) -> CalendarEvent | None:
        now = dt_util.now()
        return next((e for e in self._events() if e.end > now), None)

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        return [e for e in self._events() if e.end > start_date and e.start < end_date]
