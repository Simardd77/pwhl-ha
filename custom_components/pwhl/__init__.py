"""PWHL / LPHF integration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from aiohttp import web
from homeassistant.components.http import HomeAssistantView
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType

from .api import PWHLApi, PWHLApiError
from .const import (
    CONF_FEED_SECRET,
    CONF_LIVE_INTERVAL,
    DEFAULT_LIVE_INTERVAL,
    DOMAIN,
    FRONTEND_URL,
    VERSION,
)
from .coordinator import PWHLDataCoordinator, PWHLLiveCoordinator
from .helpers import new_feed_secret
from .http import PWHLIcsView

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.CALENDAR, Platform.EVENT]


CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


WWW = Path(__file__).parent / "www"


class PWHLStaticView(HomeAssistantView):
    """Serve the card files.

    Plain static paths send no cache header, so a browser may keep serving
    an older copy of a card after an update. JavaScript is therefore
    revalidated on every load, while images are cached for a day so that
    they do not flash when a card refreshes.
    """

    url = FRONTEND_URL + "/{path:.+}"
    name = "pwhl:static"
    requires_auth = False

    async def get(self, request: web.Request, path: str) -> web.StreamResponse:
        file = (WWW / path).resolve()
        if not file.is_relative_to(WWW.resolve()) or not file.is_file():
            raise web.HTTPNotFound
        cache = (
            "no-cache" if file.suffix in (".js", ".json") else "public, max-age=86400"
        )
        return web.FileResponse(file, headers={"Cache-Control": cache})


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the PWHL cards and load them in every dashboard."""
    hass.http.register_view(PWHLStaticView())
    hass.http.register_view(PWHLIcsView(hass))
    add_extra_js_url(hass, f"{FRONTEND_URL}/pwhl-cards.js?v={VERSION}")
    return True


@dataclass
class PWHLRuntimeData:
    data: PWHLDataCoordinator
    live: PWHLLiveCoordinator


type PWHLConfigEntry = ConfigEntry[PWHLRuntimeData]


async def async_setup_entry(hass: HomeAssistant, entry: PWHLConfigEntry) -> bool:
    if not entry.data.get(CONF_FEED_SECRET):
        # An entry made before the calendar feed existed gets its secret now.
        # This runs before the update listener is added, so it reloads nothing.
        hass.config_entries.async_update_entry(
            entry, data={**entry.data, CONF_FEED_SECRET: new_feed_secret()}
        )
    api = PWHLApi(async_get_clientsession(hass))
    try:
        season_id, teams = await api.teams()
    except PWHLApiError as err:
        raise ConfigEntryNotReady(str(err)) from err

    data = PWHLDataCoordinator(hass, entry, api, season_id, teams)
    await data.async_config_entry_first_refresh()
    live = PWHLLiveCoordinator(
        hass, entry, data, entry.options.get(CONF_LIVE_INTERVAL, DEFAULT_LIVE_INTERVAL)
    )
    await live.async_config_entry_first_refresh()

    entry.runtime_data = PWHLRuntimeData(data=data, live=live)
    entry.async_on_unload(entry.add_update_listener(_reload))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _reload(hass: HomeAssistant, entry: PWHLConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: PWHLConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
