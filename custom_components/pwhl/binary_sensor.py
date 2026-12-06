"""Binary sensors for the PWHL integration."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import PWHLConfigEntry
from .entity import PWHLEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: PWHLConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    rt = entry.runtime_data
    async_add_entities(
        [PWHLGameInProgress(rt.live, entry), PWHLHomeGame(rt.data, entry)]
    )


class PWHLGameInProgress(PWHLEntity, BinarySensorEntity):
    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry, "game_in_progress")

    @property
    def is_on(self) -> bool:
        data = self.coordinator.data
        return bool(data and data["started"] and not data["ended"])


class PWHLHomeGame(PWHLEntity, BinarySensorEntity):
    """On when the next game is played at home."""

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry, "next_game_home")

    @property
    def is_on(self) -> bool | None:
        game = (self.coordinator.data or {}).get("next")
        return game["is_home"] if game else None
