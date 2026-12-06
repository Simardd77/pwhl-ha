"""Async client for the HockeyTech feed used by the PWHL website."""

from __future__ import annotations

import asyncio
import json
from typing import Any

import aiohttp

from .const import API_KEY, API_URL, CLIENT_CODE
from .helpers import strip_clinch


class PWHLApiError(Exception):
    """Raised when the feed cannot be reached or returns unexpected data."""


def _decode(text: str) -> Any:
    """Decode a feed response. Some views wrap the JSON in parentheses."""
    text = text.strip()
    if text.startswith("(") and text.endswith(")"):
        text = text[1:-1]
    return json.loads(text)


class PWHLApi:
    """Thin wrapper around the feed."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session

    async def _get(self, **params: Any) -> Any:
        query = {"key": API_KEY, "client_code": CLIENT_CODE, "fmt": "json", **params}
        try:
            async with asyncio.timeout(20):
                resp = await self._session.get(API_URL, params=query)
                resp.raise_for_status()
                return _decode(await resp.text())
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise PWHLApiError(f"Feed request failed: {err}") from err

    async def teams(self) -> tuple[str, list[dict[str, Any]]]:
        """Return (current season id, teams)."""
        data = await self._get(feed="modulekit", view="teamsbyseason")
        try:
            kit = data["SiteKit"]
            return str(kit["Parameters"]["season_id"]), kit["Teamsbyseason"]
        except (KeyError, TypeError) as err:
            raise PWHLApiError("Unexpected teams payload") from err

    async def schedule(self, team_id: str) -> list[dict[str, Any]]:
        data = await self._get(feed="modulekit", view="schedule", team_id=team_id)
        try:
            return data["SiteKit"]["Schedule"]
        except (KeyError, TypeError) as err:
            raise PWHLApiError("Unexpected schedule payload") from err

    async def standings(self, season_id: str) -> list[dict[str, Any]]:
        data = await self._get(
            feed="statviewfeed",
            view="teams",
            groupTeamsBy="league",
            context="overall",
            site_id=0,
            season=season_id,
            special="false",
            lang="en",
            league_id=1,
        )
        return [strip_clinch(row) for row in _rows(data)]

    async def league_schedule(self) -> list[dict[str, Any]]:
        """Every game of the season, all teams."""
        data = await self._get(feed="modulekit", view="schedule")
        try:
            return data["SiteKit"]["Schedule"]
        except (KeyError, TypeError) as err:
            raise PWHLApiError("Unexpected league schedule payload") from err

    async def roster(self, team_id: str) -> list[dict[str, Any]]:
        data = await self._get(feed="modulekit", view="roster", team_id=team_id)
        try:
            # The feed ends the list with an empty array: keep real players only.
            return [p for p in data["SiteKit"]["Roster"] if isinstance(p, dict)]
        except (KeyError, TypeError) as err:
            raise PWHLApiError("Unexpected roster payload") from err

    async def players(
        self, team_id: str, season_id: str, position: str, limit: int = 100
    ) -> list[dict[str, Any]]:
        """Player statistics. position is 'skaters' or 'goalies'."""
        data = await self._get(
            feed="statviewfeed",
            view="players",
            season=season_id,
            team=team_id,
            position=position,
            rookies=0,
            statsType="standard",
            site_id=0,
            first=0,
            limit=limit,
            sort="points" if position == "skaters" else "wins",
            league_id=1,
            lang="en",
            division=-1,
            qualified="all",
        )
        # The feed appends pseudo-rows ("Empty Net", "Totals") that are not players.
        rows = _rows(data)
        for row in rows:
            row["name"] = (row.get("name") or "").strip()
        return [r for r in rows if r["name"] not in ("Empty Net", "Totals")]

    async def game_summary(self, game_id: str) -> dict[str, Any]:
        data = await self._get(feed="gc", tab="gamesummary", game_id=game_id)
        try:
            return data["GC"]["Gamesummary"]
        except (KeyError, TypeError) as err:
            raise PWHLApiError("Unexpected game summary payload") from err


def _rows(data: Any) -> list[dict[str, Any]]:
    """Flatten the statviewfeed structure into a list of row dicts."""
    try:
        sections = data[0]["sections"]
    except (KeyError, IndexError, TypeError) as err:
        raise PWHLApiError("Unexpected statviewfeed payload") from err
    rows: list[dict[str, Any]] = []
    for section in sections:
        rows.extend(item.get("row", {}) for item in section.get("data", []))
    return rows
