"""Sensors for the PWHL integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
import logging

from homeassistant.const import MATCH_ALL
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import PWHLConfigEntry
from .const import CONF_TEAM_LOGO
from .entity import PWHLEntity
from .helpers import build_game
from .teams import colors_for

_LOGGER = logging.getLogger(__name__)


def _game_attrs(game: dict[str, Any] | None) -> dict[str, Any]:
    if not game:
        return {}
    return {
        "game_id": game["game_id"],
        "start": game["start"].isoformat() if game["start"] else None,
        "home": game["is_home"],
        "opponent": game["opponent_name"],
        "opponent_code": game["opponent_code"],
        "game_type": game["game_type"],
        "venue": game["venue"],
        "venue_location": game["venue_location"],
        "team_goals": game["team_goals"],
        "opponent_goals": game["opponent_goals"],
        "result": game["result"],
        "overtime": game["overtime"],
        "shootout": game["shootout"],
        "notes": game["notes"],
    }


def _last_state(d: dict[str, Any]) -> str | None:
    g = d.get("last")
    return f"{g['result']} {g['team_goals']}-{g['opponent_goals']}" if g else None


def _stand(key: str) -> Callable[[dict[str, Any], Any], Any]:
    def fn(d: dict[str, Any], _live: Any) -> Any:
        row = d.get("standing")
        if not row:
            return None
        value = row.get(key)
        try:
            return int(value)
        except (TypeError, ValueError):
            return value or None

    return fn


def _player(name_rows: str) -> Callable[[dict[str, Any], Any], Any]:
    def fn(d: dict[str, Any], _live: Any) -> Any:
        rows = d.get(name_rows) or []
        return rows[0].get("name") if rows else None

    return fn


def _roster_attrs(d: dict[str, Any]) -> dict[str, Any]:
    return {
        "players": [
            {
                "name": p.get("name")
                or f"{p.get('first_name', '')} {p.get('last_name', '')}".strip(),
                "number": p.get("tp_jersey_number"),
                "position": p.get("position"),
                "shoots": p.get("shoots"),
                "birthdate": p.get("birthdate"),
                "hometown": p.get("hometown"),
                "country": (p.get("homecntry") or "").strip() or None,
                "player_id": p.get("player_id"),
                "image": p.get("player_image"),
                "rookie": str(p.get("rookie")) == "1",
                "height": (p.get("height_hyphenated") or "").strip("- ") or None,
                "weight": (
                    p.get("weight") if p.get("weight") not in (None, "", "0") else None
                ),
            }
            for p in d.get("roster", [])
        ]
    }


@dataclass(frozen=True, kw_only=True)
class PWHLSensorDescription(SensorEntityDescription):
    live: bool = False
    big: bool = False
    value_fn: Callable[[Any, Any], Any]
    attrs_fn: Callable[[Any, Any], dict[str, Any]] | None = None


def _live(key: str) -> Callable[[Any, Any], Any]:
    return lambda _d, live: live.get(key) if live else None


SENSORS: tuple[PWHLSensorDescription, ...] = (
    PWHLSensorDescription(
        key="next_game",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda d, _l: d["next"]["start"] if d.get("next") else None,
        attrs_fn=lambda d, _l: _game_attrs(d.get("next")),
    ),
    PWHLSensorDescription(
        key="next_opponent",
        value_fn=lambda d, _l: d["next"]["opponent_name"] if d.get("next") else None,
    ),
    PWHLSensorDescription(
        key="last_game",
        value_fn=lambda d, _l: _last_state(d),
        attrs_fn=lambda d, _l: _game_attrs(d.get("last")),
    ),
    PWHLSensorDescription(
        key="league_rank",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_stand("overall_rank"),
    ),
    PWHLSensorDescription(
        key="points",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_stand("points"),
    ),
    PWHLSensorDescription(
        key="games_played",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_stand("games_played"),
    ),
    PWHLSensorDescription(
        key="wins",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_stand("wins"),
    ),
    PWHLSensorDescription(
        key="losses",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_stand("losses"),
    ),
    PWHLSensorDescription(
        key="goals_for",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_stand("goals_for"),
    ),
    PWHLSensorDescription(
        key="goals_against",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_stand("goals_against"),
    ),
    PWHLSensorDescription(
        key="streak",
        value_fn=_stand("streak_wl"),
        attrs_fn=lambda d, _l: dict(d.get("standing") or {}),
    ),
    PWHLSensorDescription(
        key="standings",
        big=True,
        value_fn=lambda d, _l: len(d.get("standings", [])) or None,
        attrs_fn=lambda d, _l: {"teams": d.get("standings", [])},
    ),
    PWHLSensorDescription(
        key="top_scorer",
        big=True,
        value_fn=_player("skaters"),
        attrs_fn=lambda d, _l: {"skaters": d.get("skaters", [])},
    ),
    PWHLSensorDescription(
        key="top_goalie",
        big=True,
        value_fn=_player("goalies"),
        attrs_fn=lambda d, _l: {"goalies": d.get("goalies", [])},
    ),
    PWHLSensorDescription(
        key="roster",
        big=True,
        value_fn=lambda d, _l: len(d.get("roster", [])) or None,
        attrs_fn=lambda d, _l: _roster_attrs(d),
    ),
    PWHLSensorDescription(
        key="schedule_list",
        big=True,
        value_fn=lambda d, _l: sum(1 for g in d.get("schedule", []) if not g["final"])
        or None,
        attrs_fn=lambda d, _l: {"games": d.get("schedule", [])},
    ),
    PWHLSensorDescription(
        key="league_schedule_list",
        big=True,
        value_fn=lambda d, _l: sum(
            1 for g in d.get("league_schedule", []) if not g["final"]
        )
        or None,
        attrs_fn=lambda d, _l: {"games": d.get("league_schedule", [])},
    ),
    PWHLSensorDescription(
        key="league_skaters",
        big=True,
        value_fn=lambda d, _l: len(d.get("league_skaters", [])) or None,
        attrs_fn=lambda d, _l: {"skaters": d.get("league_skaters", [])},
    ),
    PWHLSensorDescription(
        key="league_goalies",
        big=True,
        value_fn=lambda d, _l: len(d.get("league_goalies", [])) or None,
        attrs_fn=lambda d, _l: {"goalies": d.get("league_goalies", [])},
    ),
    # Live sensors
    PWHLSensorDescription(key="live_status", live=True, value_fn=_live("status")),
    PWHLSensorDescription(
        key="live_team_score", live=True, value_fn=_live("team_goals")
    ),
    PWHLSensorDescription(
        key="live_opponent_score", live=True, value_fn=_live("opponent_goals")
    ),
    PWHLSensorDescription(key="live_period", live=True, value_fn=_live("period")),
    PWHLSensorDescription(key="live_clock", live=True, value_fn=_live("clock")),
    PWHLSensorDescription(
        key="live_team_shots", live=True, value_fn=_live("team_shots")
    ),
    PWHLSensorDescription(
        key="live_opponent_shots", live=True, value_fn=_live("opponent_shots")
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: PWHLConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    rt = entry.runtime_data
    entities: list[SensorEntity] = [
        (PWHLDataSensor if d.big else PWHLSensor)(
            rt.live if d.live else rt.data, rt, entry, d
        )
        for d in SENSORS
    ]
    entities.append(PWHLGameSensor(rt, entry))
    async_add_entities(entities)


class PWHLSensor(PWHLEntity, SensorEntity):
    entity_description: PWHLSensorDescription

    def __init__(
        self, coordinator, rt, entry, description: PWHLSensorDescription
    ) -> None:
        super().__init__(coordinator, entry, description.key)
        self.entity_description = description
        self._rt = rt
        if description.key == "next_game":
            self._attr_entity_picture = entry.data.get(CONF_TEAM_LOGO)

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(
            self._rt.data.data or {}, self._rt.live.data
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        fn = self.entity_description.attrs_fn
        return fn(self._rt.data.data or {}, self._rt.live.data) if fn else None


class PWHLDataSensor(PWHLSensor):
    """Sensor with large attributes that must not be stored in the database."""

    _unrecorded_attributes = frozenset({MATCH_ALL})


GAME_STATES = ["pre", "in", "post", "not_found"]


class PWHLGameSensor(PWHLEntity, SensorEntity):
    """Team Tracker style view of the current, last or next game."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = GAME_STATES
    _unrecorded_attributes = frozenset({MATCH_ALL})

    def __init__(self, rt, entry) -> None:
        super().__init__(rt.live, entry, "game")
        self._rt = rt
        self._last_good: dict[str, Any] | None = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        # Also refresh when schedule, standings or the last summary change.
        self.async_on_remove(
            self._rt.data.async_add_listener(self.async_write_ha_state)
        )

    def _game(self) -> dict[str, Any]:
        try:
            self._last_good = self._build()
        except Exception:  # noqa: BLE001 - the feed is undocumented and may change
            _LOGGER.exception("Could not build the game view; keeping the previous one")
            if self._last_good is None:
                return {"state": "not_found"}
        return dict(self._last_good)

    def _build(self) -> dict[str, Any]:
        data = self._rt.data.data or {}
        return build_game(
            team_id=self._rt.data.team_id,
            teams=data.get("teams", {}),
            standings=data.get("standings", []),
            games=data.get("games", []),
            live=self._rt.live.data,
            last_summary=data.get("last_summary"),
            now=dt_util.now(),
            colors_for=colors_for,
        )

    @property
    def native_value(self) -> str:
        return self._game()["state"].lower()

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attrs = self._game()
        attrs.pop("state", None)
        return attrs
