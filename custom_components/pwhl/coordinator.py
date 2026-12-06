"""Data coordinators for the PWHL integration."""

from __future__ import annotations

import logging
import time
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import PWHLApi, PWHLApiError
from .const import (
    ACTIVE_AFTER,
    ACTIVE_BEFORE,
    DAILY_INTERVAL,
    CONF_TEAM_CODE,
    CONF_TEAM_ID,
    DOMAIN,
    IDLE_INTERVAL,
    MAIN_INTERVAL,
    MAX_GAME_DURATION,
    POST_GAME_KEEP,
    PRE_GAME_WINDOW,
    SLOW_INTERVAL,
)
from .teams import colors_for
from .helpers import (
    in_game_window,
    league_schedule_view,
    schedule_view,
    game_start,
    game_view,
    goal_key,
    is_final,
    is_live,
    penalty_key,
    player_name,
    split_games,
    standing_for,
    summary_view,
)

_LOGGER = logging.getLogger(__name__)


class PWHLDataCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Schedule, standings, roster and season statistics."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        api: PWHLApi,
        season_id: str,
        teams: list[dict[str, Any]],
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_{entry.data[CONF_TEAM_ID]}",
            update_interval=timedelta(seconds=MAIN_INTERVAL),
        )
        self.api = api
        self.season_id = season_id
        self.team_id: str = str(entry.data[CONF_TEAM_ID])
        self.team_code: str = entry.data[CONF_TEAM_CODE]
        self._slow_at = 0.0
        self.teams: dict[str, dict[str, Any]] = {str(t["id"]): t for t in teams}
        self._slow: dict[str, Any] = {
            "roster": [],
            "skaters": [],
            "goalies": [],
            "league_skaters": [],
            "league_goalies": [],
        }
        self._last_summary: dict[str, Any] | None = None
        self._full_at = 0.0
        self._was_active = False

    async def _async_update_data(self) -> dict[str, Any]:
        # Outside the hours around a game of the team, everything is read once
        # a day. Around a game it is read every 5 minutes (roster and
        # statistics every hour), and once more when the window closes.
        now = dt_util.now()
        active = in_game_window(
            (self.data or {}).get("games", []),
            now,
            timedelta(seconds=ACTIVE_BEFORE),
            timedelta(seconds=ACTIVE_AFTER),
        )
        # A game that is still on, however late it started, is never "outside".
        active = active or any(is_live(g) for g in (self.data or {}).get("games", []))
        leaving = self._was_active and not active
        if (
            self.data is not None
            and not active
            and not leaving
            and time.monotonic() - self._full_at < DAILY_INTERVAL
        ):
            return self.data
        self._was_active = active
        self._full_at = time.monotonic()
        try:
            games = await self.api.schedule(self.team_id)
            league_games = await self.api.league_schedule()
            standings = await self.api.standings(self.season_id)
            if not active or time.monotonic() - self._slow_at > SLOW_INTERVAL:
                self._slow = {
                    "roster": await self.api.roster(self.team_id),
                    "skaters": await self.api.players(
                        self.team_id, self.season_id, "skaters"
                    ),
                    "goalies": await self.api.players(
                        self.team_id, self.season_id, "goalies"
                    ),
                    "league_skaters": await self.api.players(
                        "all", self.season_id, "skaters", limit=500
                    ),
                    "league_goalies": await self.api.players(
                        "all", self.season_id, "goalies", limit=100
                    ),
                }
                self._slow_at = time.monotonic()
        except PWHLApiError as err:
            raise UpdateFailed(str(err)) from err

        current, upcoming, last = split_games(games, dt_util.now())
        await self._refresh_last_summary(last)
        by_code = {t["code"]: t for t in self.teams.values()}
        standings = [r for r in standings if r.get("team_code")]
        for row in standings:
            team = by_code.get(row.get("team_code"), {})
            row["team_id"] = team.get("id")
            row["logo"] = team.get("team_logo_url")
            row["conference"] = team.get("division_long_name")
            row["colors"] = colors_for(team.get("id"))
            row["wins"] = _wins(row)
        return {
            "teams": self.teams,
            "schedule": schedule_view(games, self.team_id, self.teams),
            "league_schedule": league_schedule_view(league_games, self.teams),
            "last_summary": self._last_summary,
            "games": games,
            "current_raw": current,
            "next_raw": upcoming,
            "last_raw": last,
            "current": game_view(current, self.team_id) if current else None,
            "next": game_view(upcoming, self.team_id) if upcoming else None,
            "last": game_view(last, self.team_id) if last else None,
            "standing": standing_for(standings, self.team_code),
            "standings": standings,
            **self._slow,
        }

    async def _refresh_last_summary(self, last: dict[str, Any] | None) -> None:
        """Keep the summary of the last finished game (one request per game)."""
        if not last:
            return
        gid = str(last.get("game_id") or last.get("id"))
        if self._last_summary and self._last_summary["id"] == gid:
            return
        try:
            summary = await self.api.game_summary(gid)
        except PWHLApiError as err:
            _LOGGER.debug("Could not fetch summary of game %s: %s", gid, err)
            return
        self._last_summary = {"id": gid, "summary": summary}

    def game_views(self) -> list[dict[str, Any]]:
        return [game_view(g, self.team_id) for g in (self.data or {}).get("games", [])]


class PWHLLiveCoordinator(DataUpdateCoordinator[dict[str, Any] | None]):
    """Live game feed. Makes no request when no game is close."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        main: PWHLDataCoordinator,
        live_interval: int,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_{entry.data[CONF_TEAM_ID]}_live",
            update_interval=timedelta(seconds=IDLE_INTERVAL),
        )
        self.main = main
        self._live_interval = live_interval
        self.new_events: list[tuple[str, dict[str, Any]]] = []
        self._seen: dict[str, set[str]] = {}
        self._prev: dict[str, tuple[bool, bool]] = {}
        self._done: set[str] = set()
        self._finished: dict[str, Any] | None = None
        self._finished_at = 0.0

    def _candidate(self) -> dict[str, Any] | None:
        """Return the raw schedule game worth polling right now."""
        now = dt_util.now()
        for game in (self.main.data or {}).get("games", []):
            gid = str(game.get("game_id") or game.get("id"))
            if gid in self._done or is_final(game):
                continue
            start = game_start(game)
            if start is None:
                continue
            delta = (now - start).total_seconds()
            if is_live(game) or -PRE_GAME_WINDOW <= delta <= MAX_GAME_DURATION:
                return game
        return None

    async def _async_update_data(self) -> dict[str, Any] | None:
        self.new_events = []
        game = self._candidate()
        if game is None:
            self.update_interval = timedelta(seconds=IDLE_INTERVAL)
            # Keep the final view for a while: the live sensors then still show
            # the final score instead of going unknown the moment the game ends.
            if self._finished and time.monotonic() - self._finished_at < POST_GAME_KEEP:
                return self._finished
            return None

        gid = str(game.get("game_id") or game.get("id"))
        try:
            summary = await self.main.api.game_summary(gid)
        except PWHLApiError as err:
            raise UpdateFailed(str(err)) from err

        view = summary_view(summary, self.main.team_id)
        view["game_id"] = gid
        view["summary"] = summary
        self._detect_events(gid, view)

        if view["final"]:
            self._done.add(gid)
            self._finished, self._finished_at = view, time.monotonic()
            self.update_interval = timedelta(seconds=IDLE_INTERVAL)
            self.hass.async_create_task(self.main.async_request_refresh())
        elif view["ended"]:
            # Unofficial final: keep reading, slowly, until the league confirms
            # (stars, final statistics, the "final" flag of the schedule).
            self._finished, self._finished_at = view, time.monotonic()
            self.update_interval = timedelta(seconds=IDLE_INTERVAL)
        elif view["started"]:
            self.update_interval = timedelta(seconds=self._live_interval)
        else:
            self.update_interval = timedelta(seconds=IDLE_INTERVAL)
        return view

    def _detect_events(self, gid: str, view: dict[str, Any]) -> None:
        keys = [(goal_key(g), "goal", g) for g in view["goals"]] + [
            (penalty_key(p), "penalty", p) for p in view["penalties"]
        ]
        first_time = gid not in self._seen
        seen = self._seen.setdefault(gid, set())
        team_id = self.main.team_id

        if not first_time:
            for key, kind, item in keys:
                if key in seen:
                    continue
                mine = str(item.get("team_id")) == team_id
                if kind == "goal":
                    assists = [
                        player_name(item.get("assist1_player")),
                        player_name(item.get("assist2_player")),
                    ]
                    payload = {
                        "scorer": player_name(item.get("goal_scorer")),
                        "assists": [a for a in assists if a],
                        "period": item.get("period_id"),
                        "time": item.get("time"),
                        "power_play": item.get("power_play") == "1",
                        "short_handed": item.get("short_handed") == "1",
                        "empty_net": item.get("empty_net") == "1",
                        "game_winning": item.get("game_winning") == "1",
                        "score": f"{view['team_goals']}-{view['opponent_goals']}",
                    }
                    self.new_events.append(
                        ("team_goal" if mine else "opponent_goal", payload)
                    )
                else:
                    payload = {
                        "player": player_name(item.get("player_penalized_info")),
                        "description": item.get("lang_penalty_description"),
                        "minutes": item.get("minutes"),
                        "period": item.get("period_id"),
                        "time": item.get("time_off_formatted"),
                    }
                    self.new_events.append(
                        ("team_penalty" if mine else "opponent_penalty", payload)
                    )

        seen.update(k for k, _, _ in keys)

        prev = self._prev.get(gid)
        if prev is not None:
            if view["started"] and not prev[0]:
                self.new_events.append(("game_start", {}))
            if view["ended"] and not prev[1]:
                self.new_events.append(
                    (
                        "game_end",
                        {"score": f"{view['team_goals']}-{view['opponent_goals']}"},
                    )
                )
        self._prev[gid] = (view["started"], view["ended"])


def _wins(row: dict[str, Any]) -> int:
    try:
        return int(row.get("regulation_wins") or 0) + int(row.get("non_reg_wins") or 0)
    except (TypeError, ValueError):
        return 0
