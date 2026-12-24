"""Tests for the pure helpers. Run: python -m pytest tests"""

import importlib.util
import sys
from datetime import datetime, timezone
from pathlib import Path

_path = Path(__file__).parent.parent / "custom_components" / "pwhl" / "helpers.py"
_spec = importlib.util.spec_from_file_location("pwhl_helpers", _path)
h = importlib.util.module_from_spec(_spec)
sys.modules["pwhl_helpers"] = h
_spec.loader.exec_module(h)


def _game(**kw):
    base = {
        "game_id": "1",
        "GameDateISO8601": "2026-12-05T19:00:00-05:00",
        "home_team": "2",
        "visiting_team": "3",
        "home_goal_count": "4",
        "visiting_goal_count": "2",
        "home_team_name": "Minnesota Frost",
        "visiting_team_name": "Montréal Victoire",
        "started": "1",
        "final": "1",
        "overtime": "0",
        "shootout": "0",
    }
    base.update(kw)
    return base


def test_win_at_home():
    v = h.game_view(_game(), "2")
    assert (
        v["is_home"]
        and v["result"] == "W"
        and v["opponent_name"] == "Montréal Victoire"
    )


def test_loss_away_overtime_and_shootout():
    assert h.game_view(_game(overtime="1"), "3")["result"] == "OTL"
    assert h.game_view(_game(shootout="1"), "3")["result"] == "SOL"


def test_split_games():
    now = datetime(2026, 12, 10, tzinfo=timezone.utc)
    past = _game(game_id="1")
    live = _game(game_id="2", final="0", GameDateISO8601="2026-12-10T00:00:00-05:00")
    future = _game(
        game_id="3", started="0", final="0", GameDateISO8601="2026-12-20T19:00:00-05:00"
    )
    cur, nxt, last = h.split_games([future, past, live], now)
    assert cur["game_id"] == "2" and nxt["game_id"] == "3" and last["game_id"] == "1"


def test_clock_and_keys():
    assert h.clean_clock("00:12:34") == "12:34"
    assert h.clean_clock("12:34") == "12:34"
    goal = {
        "period_id": "1",
        "time": "0:39",
        "team_id": "1",
        "goal_scorer": {"player_id": "97"},
    }
    assert h.goal_key(goal) == "g|1|0:39|1|97"


def test_standing_for():
    rows = [{"team_code": "MIN", "regulation_wins": "3", "non_reg_wins": "1"}]
    assert h.standing_for(rows, "MIN")["wins"] == 4
    assert h.standing_for(rows, "BOS") is None


def test_strip_clinch_prefix():
    row = h.strip_clinch({"team_code": "x - MTL", "name": "x - Montréal Victoire"})
    assert (
        row["team_code"] == "MTL"
        and row["name"] == "Montréal Victoire"
        and row["clinch"] == "x"
    )
    plain = h.strip_clinch({"team_code": "SJ", "name": "San Jose Sea Lions"})
    assert plain["team_code"] == "SJ" and "clinch" not in plain


def test_calendar_events_have_a_stable_unique_id_and_the_same_titles():
    views = [
        h.game_view(_game(game_id="1"), "3"),
        h.game_view(
            _game(game_id="2", GameDateISO8601="2026-12-12T19:00:00-05:00"), "3"
        ),
    ]
    events = h.calendar_events(views, "Montréal Victoire", "3")
    assert [e["uid"] for e in events] == ["1-3", "2-3"]
    assert events[0]["end"] - events[0]["start"] == h.GAME_LENGTH
    assert events[0]["summary"].startswith("Montréal Victoire @ Minnesota Frost")


def test_feed_secrets_are_long_and_different():
    a, b = h.new_feed_secret(), h.new_feed_secret()
    assert a != b and len(a) >= 40
    assert all(c.isalnum() or c in "-_" for c in a)
