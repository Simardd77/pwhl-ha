"""Config flow for the PWHL integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.network import NoURLAvailableError, get_url
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
)

from .api import PWHLApi, PWHLApiError
from .const import (
    CONF_FEED_SECRET,
    CONF_LIVE_INTERVAL,
    CONF_TEAM_CODE,
    CONF_TEAM_ID,
    CONF_TEAM_LOGO,
    CONF_TEAM_NAME,
    DEFAULT_LIVE_INTERVAL,
    DOMAIN,
    ICS_URL_PREFIX,
)
from .helpers import new_feed_secret


class PWHLConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._teams: dict[str, dict[str, Any]] = {}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if not self._teams:
            try:
                _, teams = await PWHLApi(async_get_clientsession(self.hass)).teams()
            except PWHLApiError:
                return self.async_abort(reason="cannot_connect")
            self._teams = {str(t["id"]): t for t in teams}

        if user_input is not None:
            team = self._teams[user_input[CONF_TEAM_ID]]
            await self.async_set_unique_id(str(team["id"]))
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=team["name"],
                data={
                    CONF_TEAM_ID: str(team["id"]),
                    CONF_TEAM_NAME: team["name"],
                    CONF_TEAM_CODE: team["code"],
                    CONF_TEAM_LOGO: team.get("team_logo_url"),
                    CONF_FEED_SECRET: new_feed_secret(),
                },
            )

        options = [
            SelectOptionDict(value=tid, label=t["name"])
            for tid, t in sorted(self._teams.items(), key=lambda kv: kv[1]["name"])
        ]
        return self.async_show_form(
            step_id="user",
            # Home Assistant installs probatio under the name "voluptuous" at
            # runtime; mypy still sees the real voluptuous classes.
            data_schema=vol.Schema(  # type: ignore[arg-type]
                {
                    vol.Required(CONF_TEAM_ID): SelectSelector(
                        SelectSelectorConfig(options=options)
                    )
                }
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry) -> OptionsFlow:
        return PWHLOptionsFlow()


class PWHLOptionsFlow(OptionsFlow):
    """The live refresh interval, and the calendar feed (address and secret)."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self.config_entry
        current = entry.options.get(CONF_LIVE_INTERVAL, DEFAULT_LIVE_INTERVAL)
        if user_input is not None:
            current = int(user_input[CONF_LIVE_INTERVAL])
            if not user_input.get("rotate_secret"):
                return self.async_create_entry(data={CONF_LIVE_INTERVAL: current})
            # Renewing cancels the existing subscriptions at once. The form is
            # shown again with the new address, to copy it without reopening.
            self.hass.config_entries.async_update_entry(
                entry, data={**entry.data, CONF_FEED_SECRET: new_feed_secret()}
            )
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(  # type: ignore[arg-type]
                {
                    vol.Required(CONF_LIVE_INTERVAL, default=current): NumberSelector(
                        NumberSelectorConfig(
                            min=5,
                            max=120,
                            step=1,
                            unit_of_measurement="s",
                            mode=NumberSelectorMode.BOX,
                        )
                    ),
                    vol.Optional("rotate_secret", default=False): cv.boolean,
                }
            ),
            description_placeholders={"url": self._feed_url()},
        )

    def _feed_url(self) -> str:
        entry = self.config_entry
        secret = entry.data.get(CONF_FEED_SECRET)
        if not secret:
            return "No secret yet: reload the integration."
        path = f"{ICS_URL_PREFIX}/{entry.entry_id}/{secret}.ics"
        try:
            base = get_url(self.hass, prefer_external=True)
        except NoURLAvailableError:
            return (
                f"{path} (set an external URL in Settings > System > Network "
                "to get the full address)"
            )
        return f"{base}{path}"
