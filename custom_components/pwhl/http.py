"""Publish the calendar of the team as an iCalendar feed.

Home Assistant does not publish its calendars in a format that a calendar app
can subscribe to. This view fills the gap, so that iCloud, Google Calendar or
Outlook can follow the games of the team.

Security: the access cannot be checked with a Home Assistant token, because a
calendar app cannot present one. It rests on a secret in the address, which
makes the address a credential. The access is read-only, and the secret can be
renewed from the options of the integration.
"""

from __future__ import annotations

import hmac
import logging
from http import HTTPStatus

from aiohttp import web
from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from .const import (
    CONF_FEED_SECRET,
    CONF_TEAM_ID,
    CONF_TEAM_NAME,
    CONTENT_TYPE_ICS,
    DOMAIN,
    ICS_URL_PREFIX,
)
from .helpers import calendar_events
from .ics import build_ics

_LOGGER = logging.getLogger(__name__)


class PWHLIcsView(HomeAssistantView):
    """The calendar of one entry, as an iCalendar feed."""

    url = f"{ICS_URL_PREFIX}/{{entry_id}}/{{secret}}"
    name = f"api:{DOMAIN}:ics"
    requires_auth = False

    def __init__(self, hass: HomeAssistant) -> None:
        # The view is registered once for all entries and finds the entry of
        # each request.
        self.hass = hass

    async def get(
        self, request: web.Request, entry_id: str, secret: str
    ) -> web.Response:
        entry = self.hass.config_entries.async_get_entry(entry_id)
        if entry is None or entry.domain != DOMAIN:
            return web.Response(text="404: Not Found", status=HTTPStatus.NOT_FOUND)
        expected = entry.data.get(CONF_FEED_SECRET)
        # Some clients add the extension themselves.
        supplied = secret[:-4] if secret.endswith(".ics") else secret
        if not expected or not supplied:
            return web.Response(text="403: Forbidden", status=HTTPStatus.FORBIDDEN)
        if not hmac.compare_digest(supplied, str(expected)):
            _LOGGER.warning("Feed requested with a wrong secret for '%s'", entry.title)
            return web.Response(
                text="401: Unauthorized", status=HTTPStatus.UNAUTHORIZED
            )
        runtime = getattr(entry, "runtime_data", None)
        if runtime is None:
            return web.Response(
                text="503: Service Unavailable", status=HTTPStatus.SERVICE_UNAVAILABLE
            )
        events = calendar_events(
            runtime.data.game_views(),
            entry.data[CONF_TEAM_NAME],
            entry.data[CONF_TEAM_ID],
        )
        # An empty calendar is still a valid feed: the subscription is created
        # and fills at the next refresh, instead of failing in the client.
        body = build_ics(entry.title, events, tz=dt_util.get_default_time_zone())
        _LOGGER.debug("Feed served for '%s' (%d events)", entry.title, len(events))
        return web.Response(text=body, content_type=CONTENT_TYPE_ICS)
