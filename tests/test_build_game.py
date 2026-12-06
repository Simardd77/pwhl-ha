"""Tests for build_game. Run: python -m pytest tests"""

import importlib.util
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

_dir = Path(__file__).parent.parent / "custom_components" / "pwhl"
_spec = importlib.util.spec_from_file_location("pwhl_helpers2", _dir / "helpers.py")
h = importlib.util.module_from_spec(_spec)
sys.modules["pwhl_helpers2"] = h
_spec.loader.exec_module(h)

NOW = datetime(2026, 12, 5, 20, 0, tzinfo=timezone.utc)
TEAMS = {
    "3": {
        "id": "3",
        "name": "Montréal Victoire",
        "code": "MTL",
        "team_logo_url": "m.png",
    },
    "11": {
        "id": "11",
        "name": "Hamilton Havoc",
        "code": "HAM",
        "team_logo_url": "h.png",
    },
}
STANDINGS = [
    {
        "team_code": "MTL",
        "regulation_wins": 3,
        "non_reg_wins": 3,
        "losses": 2,
        "non_reg_losses": 1,
        "points": 18,
        "overall_rank": "1",
        "games_played": "9",
        "streak_wl": "1W",
    },
    {
        "team_code": "HAM",
        "regulation_wins": 1,
        "non_reg_wins": 0,
        "losses": 4,
        "non_reg_losses": 0,
        "points": 3,
        "overall_rank": "9",
        "games_played": "5",
        "streak_wl": "2L",
    },
]


def colors(_tid):
    return ["#000000", "#ffffff"]


def _game(gid, start, **kw):
    g = {
        "game_id": gid,
        "GameDateISO8601": start.isoformat(),
        "home_team": "3",
        "visiting_team": "11",
        "home_team_name": "Montréal Victoire",
        "visiting_team_name": "Hamilton Havoc",
        "home_team_code": "MTL",
        "visiting_team_code": "HAM",
        "home_goal_count": "0",
        "visiting_goal_count": "0",
        "started": "0",
        "final": "0",
        "overtime": "0",
        "shootout": "0",
        "game_type": "Regular Season",
        "venue_name": "Place Bell | Laval",
        "broadcasters": {"home_video": [{"name": "RDS"}], "visitor": [{"name": "RDS"}]},
    }
    g.update(kw)
    return g


def _build(games, live=None, last_summary=None):
    return h.build_game(
        team_id="3",
        teams=TEAMS,
        standings=STANDINGS,
        games=games,
        live=live,
        last_summary=last_summary,
        now=NOW,
        colors_for=colors,
    )


def test_not_found_without_games():
    assert _build([])["state"] == "NOT_FOUND"


def test_pre_game():
    a = _build([_game("1", NOW + timedelta(hours=3))])
    assert a["state"] == "PRE"
    assert a["team_abbr"] == "MTL" and a["opponent_abbr"] == "HAM"
    assert a["team_record"] == "6-2-1" and a["team_rank"] == 1
    assert a["venue"] == "Place Bell" and a["location"] == "Laval"
    assert a["tv_network"] == "RDS"


def test_post_game_within_window_then_pre():
    done = _game(
        "1",
        NOW - timedelta(hours=4),
        started="1",
        final="1",
        home_goal_count="3",
        visiting_goal_count="1",
    )
    nxt = _game("2", NOW + timedelta(days=3))
    assert _build([done, nxt])["state"] == "POST"
    old = _game(
        "1",
        NOW - timedelta(days=2),
        started="1",
        final="1",
        home_goal_count="3",
        visiting_goal_count="1",
    )
    a = _build([old, nxt])
    assert a["state"] == "PRE" and a["season_series"][0]["result"] == "W"
    assert a["series_summary"] == "1-0"


def test_live_game_uses_summary():
    g = _game("1", NOW - timedelta(minutes=30), started="1")
    summary = {
        "meta": {
            "home_team": "3",
            "started": "1",
            "final": "0",
            "period": "2",
            "game_clock": "00:12:34",
        },
        "status_value": "In Progress",
        "totalGoals": {"home": 2, "visitor": 1},
        "totalShots": {"home": 15, "visitor": 9},
        "goals": [],
        "penalties": [],
        "periods": {"1": {}, "2": {}},
        "goalsByPeriod": {"home": {"1": 1, "2": 1}, "visitor": {"1": 0, "2": 1}},
        "shotsByPeriod": {"home": {"1": 8, "2": 7}, "visitor": {"1": 4, "2": 5}},
    }
    live = h.summary_view(summary, "3") | {"game_id": "1", "summary": summary}
    a = _build([g], live=live)
    assert a["state"] == "IN"
    assert (a["team_score"], a["opponent_score"]) == (2, 1)
    assert a["clock"] == "12:34" and a["team_goals_by_period"] == [1, 1]


def test_player_name_ignores_null_parts():
    assert h.player_name({"first_name": None, "last_name": None}) is None
    assert h.player_name({"first_name": "Katie", "last_name": "Chan"}) == "Katie Chan"


def test_pre_game_summary_with_null_padding():
    """Before the puck drop the feed pads stars, officials and lists with null."""
    g = _game("1", NOW - timedelta(minutes=20), started="1")
    summary = {
        "meta": {
            "home_team": "3",
            "started": "1",
            "final": "0",
            "period": "1",
            "game_clock": "00:20:00",
        },
        "status_value": "In Progress (20:00 remaining in 1st)",
        "totalGoals": {"home": 0, "visitor": 0},
        "totalShots": {"home": 0, "visitor": 0},
        "goals": [None, []],
        "penalties": [None],
        "mvps": [None, None, None],
        "officialsOnIce": [None],
        "goalies": [],
        "periods": {"1": {}},
        "home_team_lineup": [],
        "visitor_team_lineup": {"goalies": [None], "players": [None]},
        "goalsByPeriod": {"home": {}, "visitor": {}},
        "shotsByPeriod": {"home": {}, "visitor": {}},
    }
    live = h.summary_view(summary, "3") | {"game_id": "1", "summary": summary}
    a = _build([g], live=live)
    assert a["state"] == "IN" and a["three_stars"] == [] and a["goals"] == []


def test_in_game_window():
    games = [_game("1", NOW + timedelta(hours=1)), _game("2", NOW + timedelta(days=3))]
    before, after = timedelta(hours=2), timedelta(hours=5)
    assert h.in_game_window(games, NOW, before, after)  # 1 h before a game
    assert h.in_game_window(
        games, NOW + timedelta(hours=5), before, after
    )  # 4 h after it started
    assert not h.in_game_window(
        games, NOW + timedelta(hours=7), before, after
    )  # window closed
    assert not h.in_game_window(games, NOW - timedelta(days=1), before, after)
    assert not h.in_game_window([], NOW, before, after)


def _summary(**meta):
    base = {
        "home_team": "3",
        "started": "1",
        "final": "0",
        "pending_final": "0",
        "period": "3",
        "game_clock": "00:00:00",
    }
    base.update(meta)
    return {
        "meta": base,
        "status_value": (
            "Unofficial Final" if base["pending_final"] == "1" else "In Progress"
        ),
        "totalGoals": {"home": 1, "visitor": 0},
        "totalShots": {"home": 28, "visitor": 24},
        "goals": [],
        "penalties": [],
        "periods": {"1": {}, "2": {}, "3": {}},
        "goalsByPeriod": {
            "home": {"1": 0, "2": 1, "3": 0},
            "visitor": {"1": 0, "2": 0, "3": 0},
        },
        "shotsByPeriod": {
            "home": {"1": 9, "2": 12, "3": 7},
            "visitor": {"1": 9, "2": 5, "3": 10},
        },
    }


def _live(**meta):
    summary = _summary(**meta)
    return h.summary_view(summary, "3") | {"game_id": "1", "summary": summary}


def test_unofficial_final_ends_the_game():
    """Tonight's case: the buzzer went, the league says 'Unofficial Final' and keeps final at 0."""
    view = _live(pending_final="1")
    assert view["final"] is False
    assert view["ended"] is True and view["unofficial"] is True
    assert _live(final="1")["ended"] is True and _live(final="1")["unofficial"] is False
    assert _live()["ended"] is False and _live()["unofficial"] is False


def test_game_is_post_as_soon_as_it_is_unofficially_over():
    # the schedule still says started, not final
    g = _game("1", NOW - timedelta(hours=2), started="1")
    a = _build([g], live=_live(pending_final="1"))
    assert a["state"] == "POST"
    assert a["unofficial"] is True
    assert (a["team_score"], a["opponent_score"]) == (1, 0)


def test_game_in_progress_is_not_over():
    g = _game("1", NOW - timedelta(minutes=30), started="1")
    assert _build([g], live=_live())["state"] == "IN"


def test_official_final_is_not_marked_unofficial():
    g = _game(
        "1", NOW - timedelta(hours=3), started="1", final="1", home_goal_count="1"
    )
    a = _build([g], live=_live(final="1", pending_final="0"))
    assert a["state"] == "POST" and a["unofficial"] is False


def test_an_old_live_view_does_not_keep_the_game_in_post_forever():
    g = _game("1", NOW - timedelta(days=2), started="1", final="1")
    nxt = _game("2", NOW + timedelta(days=1))
    a = _build([g, nxt], live=_live(final="1"))
    assert a["state"] == "PRE"
