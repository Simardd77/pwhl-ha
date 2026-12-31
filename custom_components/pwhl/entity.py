"""Base entity."""

from __future__ import annotations

from typing import Any

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
)

from .const import CONF_TEAM_ID, CONF_TEAM_NAME, DOMAIN
from . import PWHLConfigEntry


class PWHLEntity(CoordinatorEntity[Any]):
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: DataUpdateCoordinator[Any],
        entry: PWHLConfigEntry,
        key: str,
    ) -> None:
        super().__init__(coordinator)
        team_id = entry.data[CONF_TEAM_ID]
        self._entry = entry
        self._attr_translation_key = key
        self._attr_unique_id = f"{team_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, str(team_id))},
            name=entry.data[CONF_TEAM_NAME],
            manufacturer="PWHL",
            entry_type=DeviceEntryType.SERVICE,
        )
