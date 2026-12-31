"""Team colours (primary, secondary), taken from the team logos.

The feed does not provide colours. Cards can override them with their own
`colors` option.
"""

from __future__ import annotations

TEAM_COLORS: dict[str, list[str]] = {
    "1": ["#2b514c", "#071c2a"],  # Boston Fleet
    "2": ["#282362", "#9d7cb7"],  # Minnesota Frost
    "3": ["#0b2142", "#a51c2f"],  # Montréal Victoire
    "4": ["#00b8b2", "#0a2545"],  # New York Sirens
    "5": ["#a51c2f", "#fcb61b"],  # Ottawa Charge
    "6": ["#081938", "#facf0b"],  # Toronto Sceptres
    "8": ["#085256", "#8cb7c9"],  # Seattle Torrent
    "9": ["#0f447e", "#e8a317"],  # Vancouver Goldeneyes
    "10": ["#1a1a1a", "#c8102e"],  # Detroit Clutch
    "11": ["#4a0f18", "#e3d3ba"],  # Hamilton Havoc
    "12": ["#676f2e", "#fdb71b"],  # Vegas Vanguards
    "13": ["#09223d", "#2971b8"],  # San Jose Sea Lions
}
DEFAULT_COLORS = ["#320a8a", "#8a8a8a"]  # PWHL violet


def colors_for(team_id: str | int | None) -> list[str]:
    return TEAM_COLORS.get(str(team_id), DEFAULT_COLORS)
