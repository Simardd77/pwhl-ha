"""Constants for the PWHL / LPHF integration."""

from __future__ import annotations

DOMAIN = "pwhl"
VERSION = "1.0.0"
FRONTEND_URL = "/pwhl_static"

# Public key embedded in the PWHL website (HockeyTech / LeagueStat feed).
API_URL = "https://lscluster.hockeytech.com/feed/index.php"
API_KEY = "446521baf8c38984"
CLIENT_CODE = "pwhl"

CONF_TEAM_ID = "team_id"
CONF_TEAM_NAME = "team_name"
CONF_TEAM_CODE = "team_code"
CONF_TEAM_LOGO = "team_logo"
CONF_LIVE_INTERVAL = "live_interval"
CONF_FEED_SECRET = "feed_secret"

ICS_URL_PREFIX = f"/api/{DOMAIN}/ics"
CONTENT_TYPE_ICS = "text/calendar"

DEFAULT_LIVE_INTERVAL = 15  # seconds, while a game is in progress
IDLE_INTERVAL = 60  # seconds, live coordinator when nothing is happening
MAIN_INTERVAL = 300  # seconds, schedule and standings
SLOW_INTERVAL = 3600  # seconds, roster and player statistics

DAILY_INTERVAL = (
    24 * 3600
)  # seconds, everything that is not a live game, outside game days
ACTIVE_BEFORE = (
    2 * 3600
)  # start refreshing the schedule and standings 2 h before a game
ACTIVE_AFTER = 5 * 3600  # keep doing so until 5 h after it started

POST_GAME_KEEP = (
    12 * 3600
)  # keep the final live view for as long as the card shows the final
PRE_GAME_WINDOW = 15 * 60  # start polling the live feed 15 min before puck drop
MAX_GAME_DURATION = 6 * 3600

EVENT_TYPES = [
    "team_goal",
    "opponent_goal",
    "team_penalty",
    "opponent_penalty",
    "game_start",
    "game_end",
]
