"""Pure helpers (no Home Assistant imports) to normalise feed data."""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Any, cast

_CLINCH = re.compile(r"^([a-z])\s*-\s*(.+)$", re.IGNORECASE)


def strip_clinch(row: dict[str, Any]) -> dict[str, Any]:
    """Late in the season the feed writes "x - MTL" for clinched teams.

    The letter moves to row["clinch"] and is removed from the code and the
    name, so teams can still be matched by code.
    """
    for key in ("team_code", "name"):
        value = row.get(key)
        match = _CLINCH.match(value) if isinstance(value, str) else None
        if match:
            row["clinch"] = match.group(1).lower()
            row[key] = match.group(2).strip()
    return row


def _dicts(seq: Any) -> list[dict[str, Any]]:
    """Keep only dict items. The feed pads some lists with null or [] entries."""
    return (
        [x for x in seq or [] if isinstance(x, dict)] if isinstance(seq, list) else []
    )


def _int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def game_start(game: dict[str, Any]) -> datetime | None:
    """Return the scheduled start as an aware datetime."""
    raw = game.get("GameDateISO8601")
    if not raw:
        return None
    try:
        return datetime.fromisoformat(raw)
    except ValueError:
        return None


def _start_of(game: dict[str, Any]) -> datetime:
    """Start of a game already known to have one (callers filter on it first)."""
    return cast(datetime, game_start(game))


def in_game_window(
    games: list[dict[str, Any]], now: datetime, before: timedelta, after: timedelta
) -> bool:
    """True when `now` is close to the start of any of the given games."""
    for game in games:
        start = game_start(game)
        if start is not None and start - before <= now <= start + after:
            return True
    return False


def is_final(game: dict[str, Any]) -> bool:
    return str(game.get("final")) == "1"


def is_started(game: dict[str, Any]) -> bool:
    return str(game.get("started")) == "1"


def is_live(game: dict[str, Any]) -> bool:
    return is_started(game) and not is_final(game)


def game_view(game: dict[str, Any], team_id: str) -> dict[str, Any]:
    """Describe a schedule game from the point of view of the chosen team."""
    is_home = str(game.get("home_team")) == str(team_id)
    side, other = ("home", "visiting") if is_home else ("visiting", "home")
    team_goals = _int(game.get(f"{side}_goal_count"))
    opp_goals = _int(game.get(f"{other}_goal_count"))
    final = is_final(game)
    overtime = str(game.get("overtime")) == "1"
    shootout = str(game.get("shootout")) == "1"

    result = None
    if final:
        won = team_goals > opp_goals
        if shootout:
            result = "SOW" if won else "SOL"
        elif overtime:
            result = "OTW" if won else "OTL"
        else:
            result = "W" if won else "L"

    return {
        "game_id": str(game.get("game_id") or game.get("id")),
        "start": game_start(game),
        "is_home": is_home,
        "opponent_id": str(game.get(f"{other}_team")),
        "opponent_name": game.get(f"{other}_team_name"),
        "opponent_code": game.get(f"{other}_team_code"),
        "team_goals": team_goals,
        "opponent_goals": opp_goals,
        "final": final,
        "started": is_started(game),
        "overtime": overtime,
        "shootout": shootout,
        "result": result,
        "game_type": game.get("game_type"),
        "venue": game.get("venue_name"),
        "venue_location": game.get("venue_location"),
        "status_text": game.get("game_status"),
        "notes": game.get("notes_text") or game.get("schedule_notes") or None,
    }


def split_games(
    games: list[dict[str, Any]], now: datetime
) -> tuple[dict | None, dict | None, dict | None]:
    """Return (current live game, next game, last finished game), raw dicts."""
    dated = [g for g in games if game_start(g)]
    dated.sort(key=game_start)  # type: ignore[arg-type]
    current = next((g for g in dated if is_live(g)), None)
    upcoming = [g for g in dated if not is_started(g) and game_start(g) >= now - timedelta(hours=1)]  # type: ignore[operator]
    finished = [g for g in dated if is_final(g)]
    return (
        current,
        upcoming[0] if upcoming else None,
        finished[-1] if finished else None,
    )


def standing_for(
    rows: list[dict[str, Any]], team_code: str | None
) -> dict[str, Any] | None:
    for row in rows:
        if row.get("team_code") == team_code:
            data = dict(row)
            data["wins"] = _int(row.get("regulation_wins")) + _int(
                row.get("non_reg_wins")
            )
            return data
    return None


def clean_clock(clock: str | None) -> str | None:
    """Turn '00:12:34' into '12:34'."""
    if not clock:
        return None
    parts = clock.split(":")
    if len(parts) == 3 and parts[0] in ("0", "00"):
        return ":".join(parts[1:])
    return clock


def player_name(info: dict[str, Any] | None) -> str | None:
    if not info:
        return None
    name = f"{info.get('first_name') or ''} {info.get('last_name') or ''}".strip()
    return name or None


def goal_key(goal: dict[str, Any]) -> str:
    scorer = (goal.get("goal_scorer") or {}).get("player_id")
    return (
        f"g|{goal.get('period_id')}|{goal.get('time')}|{goal.get('team_id')}|{scorer}"
    )


def penalty_key(pen: dict[str, Any]) -> str:
    who = (pen.get("player_penalized_info") or {}).get("player_id")
    return (
        f"p|{pen.get('period_id')}|{pen.get('time_off_formatted')}|"
        f"{pen.get('team_id')}|{who}|{pen.get('offence')}"
    )


def _period_label(pid: int) -> str:
    if pid <= 3:
        return str(pid)
    return "OT" if pid == 4 else f"OT{pid - 3}"


def _split_venue(raw: dict[str, Any]) -> tuple[str | None, str | None]:
    name = raw.get("venue_name") or ""
    venue, _, city = (p.strip() for p in name.partition("|"))
    return venue or None, city or raw.get("venue_location") or None


def _broadcasters(raw: dict[str, Any]) -> list[str]:
    seen: list[str] = []
    for group in (raw.get("broadcasters") or {}).values():
        for b in group or []:
            if isinstance(b, dict) and b.get("name") and b["name"] not in seen:
                seen.append(b["name"])
    return seen


def _record(row: dict[str, Any] | None) -> str | None:
    if not row:
        return None
    return f"{row.get('wins', 0)}-{row.get('losses', 0)}-{row.get('non_reg_losses', 0)}"


def _by_period(values: dict[str, Any] | None, labels: list[int]) -> list[int]:
    values = values or {}
    return [_int(values.get(str(p))) for p in labels]


def _events(summary: dict[str, Any], team_id: str, home_id: str) -> tuple[list, list]:
    """Goals (with running score) and penalties, in game order."""
    goals_raw = sorted(
        _dicts(summary.get("goals")),
        key=lambda g: (_int(g.get("period_id")), _int(g.get("s"))),
    )
    mine = opp = 0
    goals = []
    for g in goals_raw:
        is_team = str(g.get("team_id")) == str(team_id)
        mine += is_team
        opp += not is_team
        assists = [
            {
                "name": player_name(g.get(k)),
                "number": (g.get(k) or {}).get("jersey_number"),
            }
            for k in ("assist1_player", "assist2_player")
            if player_name(g.get(k))
        ]
        scorer = g.get("goal_scorer") or {}
        goals.append(
            {
                "side": "team" if is_team else "opponent",
                "period": _period_label(_int(g.get("period_id"))),
                "time": g.get("time"),
                "scorer": player_name(scorer),
                "number": scorer.get("jersey_number"),
                "assists": assists,
                "power_play": g.get("power_play") == "1",
                "short_handed": g.get("short_handed") == "1",
                "empty_net": g.get("empty_net") == "1",
                "penalty_shot": g.get("penalty_shot") == "1",
                "game_winning": g.get("game_winning") == "1",
                "team_score": mine,
                "opponent_score": opp,
            }
        )
    pens_raw = sorted(
        _dicts(summary.get("penalties")),
        key=lambda p: (_int(p.get("period_id")), _int(p.get("s"))),
    )
    penalties = []
    for p in pens_raw:
        who = p.get("player_penalized_info") or {}
        served = p.get("player_served_info") or {}
        penalties.append(
            {
                "side": "team" if str(p.get("team_id")) == str(team_id) else "opponent",
                "period": _period_label(_int(p.get("period_id"))),
                "time": p.get("time_off_formatted"),
                "player": player_name(who)
                or ("Bench" if p.get("bench") == "1" else None),
                "number": who.get("jersey_number"),
                "served_by": (
                    player_name(served)
                    if served.get("player_id") != who.get("player_id")
                    else None
                ),
                "description": p.get("lang_penalty_description"),
                "minutes": p.get("minutes"),
                "class": p.get("penalty_class"),
                "penalty_shot": p.get("penalty_shot") == "1",
            }
        )
    return goals, penalties


def _lineup(summary: dict[str, Any], key: str) -> dict[str, Any]:
    lineup = summary.get(key)
    lineup = lineup if isinstance(lineup, dict) else {}
    decisions: dict[str, str] = {}
    segments = summary.get("goalies")
    segments = segments if isinstance(segments, dict) else {}
    for seg in _dicts(segments.get("home" if key.startswith("home") else "visitor")):
        for flag, label in (
            ("win", "W"),
            ("loss", "L"),
            ("ot_loss", "OTL"),
            ("shootout_loss", "SOL"),
        ):
            if str(seg.get(flag)) == "1":
                decisions[str(seg.get("player_id"))] = label
    goalies = []
    for g in _dicts(lineup.get("goalies")):
        if _int(g.get("seconds")) <= 0 and str(g.get("start")) != "1":
            continue
        sa, saves = _int(g.get("shots_against")), _int(g.get("saves"))
        goalies.append(
            {
                "name": player_name(g),
                "number": g.get("jersey_number"),
                "starter": str(g.get("start")) == "1",
                "time": g.get("time"),
                "shots_against": sa,
                "saves": saves,
                "goals_against": _int(g.get("goals_against")),
                "save_pct": round(saves / sa, 3) if sa else None,
                "decision": decisions.get(str(g.get("player_id"))),
            }
        )
    skaters = []
    for p in _dicts(lineup.get("players")):
        skaters.append(
            {
                "name": player_name(p),
                "number": p.get("jersey_number"),
                "position": p.get("position_str"),
                "goals": _int(p.get("goals")),
                "assists": _int(p.get("assists")),
                "points": _int(p.get("goals")) + _int(p.get("assists")),
                "plus_minus": _int(p.get("plusminus")),
                "pim": _int(p.get("pim")),
                "shots": _int(p.get("shots")),
                "hits": _int(p.get("hits")),
                "blocks": _int(p.get("shots_blocked_by_player")),
                "faceoff_wins": _int(p.get("faceoff_wins")),
                "faceoff_attempts": _int(p.get("faceoff_attempts")),
            }
        )
    return {"goalies": goalies, "skaters": skaters}


def _side_block(
    prefix: str,
    team: dict[str, Any],
    row: dict[str, Any] | None,
    colors: list[str],
    side: str | None,
    summary: dict[str, Any] | None,
    labels: list[int],
    score: int,
    is_home: bool,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        f"{prefix}_id": str(team.get("id")),
        f"{prefix}_name": team.get("name"),
        f"{prefix}_abbr": team.get("code"),
        f"{prefix}_city": team.get("city"),
        f"{prefix}_nickname": team.get("nickname"),
        f"{prefix}_logo": team.get("team_logo_url"),
        f"{prefix}_colors": colors,
        f"{prefix}_homeaway": "home" if is_home else "away",
        f"{prefix}_score": score,
        f"{prefix}_record": _record(row),
        f"{prefix}_rank": _int(row.get("overall_rank")) if row else None,
        f"{prefix}_points": row.get("points") if row else None,
        f"{prefix}_games_played": _int(row.get("games_played")) if row else None,
        f"{prefix}_streak": (row.get("streak_wl") or None) if row else None,
    }
    if summary and side:
        sb = summary.get
        faceoffs = (sb("totalFaceoffs") or {}).get(side) or {}
        out.update(
            {
                f"{prefix}_shots": _int((sb("totalShots") or {}).get(side)),
                f"{prefix}_shots_by_period": _by_period(
                    (sb("shotsByPeriod") or {}).get(side), labels
                ),
                f"{prefix}_goals_by_period": _by_period(
                    (sb("goalsByPeriod") or {}).get(side), labels
                ),
                f"{prefix}_pp_goals": _int((sb("powerPlayGoals") or {}).get(side)),
                f"{prefix}_pp_opportunities": _int(
                    (sb("powerPlayCount") or {}).get(side)
                ),
                f"{prefix}_pim": _int((sb("pimTotal") or {}).get(side)),
                f"{prefix}_hits": _int((sb("totalHits") or {}).get(side)),
                f"{prefix}_faceoff_wins": _int(faceoffs.get("won")),
                f"{prefix}_faceoff_attempts": _int(faceoffs.get("att")),
            }
        )
    return out


def build_game(
    *,
    team_id: str,
    teams: dict[str, dict[str, Any]],
    standings: list[dict[str, Any]],
    games: list[dict[str, Any]],
    live: dict[str, Any] | None,
    last_summary: dict[str, Any] | None,
    now: datetime,
    colors_for,
    post_window: timedelta = timedelta(hours=12),
) -> dict[str, Any]:
    """Build the attributes of the 'game' sensor (a Team Tracker style view)."""
    by_id = {str(g.get("game_id") or g.get("id")): g for g in games}
    current, upcoming, last = split_games(games, now)
    summary: dict[str, Any] | None = None
    raw: dict[str, Any] | None = None
    state = "NOT_FOUND"

    live_id = str(live["game_id"]) if live else None
    live_start = game_start(by_id[live_id]) if live and live_id in by_id else None
    live_recent = live_start is not None and now - live_start < post_window
    unofficial = False
    if live and live_id in by_id and live["started"] and not live["ended"]:
        state, raw, summary = "IN", by_id[live_id], live["summary"]
    elif live and live_id is not None and live["ended"] and live_recent:
        # Over, officially or not: do not wait for the schedule to say so.
        state, raw, summary = "POST", by_id[live_id], live["summary"]
        unofficial = live["unofficial"]
    elif current:
        raw = current
        state = "IN"
        if live and live_id == str(current.get("game_id")):
            summary = live["summary"]
    elif last and (last_start := game_start(last)) and now - last_start < post_window:
        state, raw = "POST", last
        if last_summary and str(last_summary.get("id")) == str(last.get("game_id")):
            summary = last_summary["summary"]
    elif upcoming:
        state, raw = "PRE", upcoming

    base: dict[str, Any] = {
        "state": state,
        "league_name": "PWHL",
        "last_update": now.isoformat(),
    }
    if raw is None:
        base["api_message"] = "No upcoming game"
        team = teams.get(str(team_id), {})
        base.update(
            _side_block(
                "team",
                team,
                standing_for(standings, team.get("code")),
                colors_for(team_id),
                None,
                None,
                [],
                0,
                True,
            )
        )
        return base

    view = game_view(raw, team_id)
    team = teams.get(str(team_id), {})
    opp = teams.get(
        view["opponent_id"],
        {
            "id": view["opponent_id"],
            "name": view["opponent_name"],
            "code": view["opponent_code"],
        },
    )
    row_t = standing_for(standings, team.get("code"))
    row_o = standing_for(standings, opp.get("code"))
    is_home = view["is_home"]
    labels: list[int] = []
    team_goals, opp_goals = view["team_goals"], view["opponent_goals"]
    if summary:
        keys = {
            int(k) for k in (summary.get("goalsByPeriod") or {}).get("home", {})
        } | {int(k) for k in (summary.get("periods") or {})}
        labels = sorted(keys)
        sv = summary_view(summary, team_id)
        team_goals, opp_goals = sv["team_goals"], sv["opponent_goals"]
    t_side, o_side = ("home", "visitor") if is_home else ("visitor", "home")

    venue, city = _split_venue(raw)
    start = view["start"]
    base.update(
        {
            "game_id": view["game_id"],
            "event_name": f"{opp.get('code') if is_home else team.get('code')} @ "
            f"{team.get('code') if is_home else opp.get('code')}",
            "date": start.isoformat() if start else None,
            "venue": venue,
            "location": city,
            "game_type": view["game_type"],
            "game_number": raw.get("game_number"),
            "tv_network": ", ".join(_broadcasters(raw)) or None,
            "broadcasters": _broadcasters(raw),
            "tickets_url": raw.get("tickets_url") or None,
            "notes": view["notes"],
            "overtime": view["overtime"],
            "shootout": view["shootout"],
            "unofficial": unofficial,
            "result": view["result"],
            "team_winner": (team_goals > opp_goals) if state == "POST" else None,
            "opponent_winner": (opp_goals > team_goals) if state == "POST" else None,
        }
    )
    base.update(
        _side_block(
            "team",
            team,
            row_t,
            colors_for(team_id),
            t_side,
            summary,
            labels,
            team_goals,
            is_home,
        )
    )
    base.update(
        _side_block(
            "opponent",
            opp,
            row_o,
            colors_for(opp.get("id")),
            o_side,
            summary,
            labels,
            opp_goals,
            not is_home,
        )
    )

    if summary:
        meta = summary.get("meta", {})
        goals, penalties = _events(summary, team_id, str(meta.get("home_team")))
        sv = summary_view(summary, team_id)
        base.update(
            {
                "periods": [_period_label(p) for p in labels],
                "period": sv["period"],
                "period_label": _period_label(sv["period"]) if sv["period"] else None,
                "clock": sv["clock"],
                "status_text": summary.get("status_value"),
                "attendance": _int(meta.get("attendance")) or None,
                "game_length": summary.get("game_length") or None,
                "goals": goals,
                "penalties": penalties,
                "shootout_detail": summary.get("shootoutDetail") or [],
                "team_lineup": _lineup(
                    summary, "home_team_lineup" if is_home else "visitor_team_lineup"
                ),
                "opponent_lineup": _lineup(
                    summary, "visitor_team_lineup" if is_home else "home_team_lineup"
                ),
                "three_stars": [
                    {
                        "star": i + 1,
                        "name": player_name(m),
                        "number": m.get("jersey_number"),
                        "side": (
                            "team" if bool(m.get("home")) == is_home else "opponent"
                        ),
                    }
                    for i, m in enumerate(_dicts(summary.get("mvps")))
                ],
                "officials": [
                    {
                        "role": o.get("description"),
                        "name": player_name(o),
                        "number": o.get("jersey_number"),
                    }
                    for o in _dicts(summary.get("officialsOnIce"))
                ],
            }
        )
        timeline = sorted(
            [("goal", g) for g in goals] + [("penalty", p) for p in penalties],
            key=lambda e: (_period_order(e[1]["period"]), _mmss(e[1].get("time"))),
        )
        if timeline:
            kind, e = timeline[-1]
            base["last_play"] = (
                f"{'GOAL' if kind == 'goal' else 'Penalty'} {e.get('scorer') or e.get('player')} "
                f"({e['period']} {e.get('time')})"
            )
    else:
        base["status_text"] = view["status_text"]

    # Season series and recent form
    opp_id = view["opponent_id"]
    finals = [g for g in games if is_final(g) and game_start(g)]
    finals.sort(key=_start_of)
    series = [
        game_view(g, team_id)
        for g in finals
        if str(g.get("home_team")) == opp_id or str(g.get("visiting_team")) == opp_id
    ]
    base["season_series"] = [
        {
            "date": s["start"].isoformat(),
            "home": s["is_home"],
            "team_score": s["team_goals"],
            "opponent_score": s["opponent_goals"],
            "result": s["result"],
        }
        for s in series
    ]
    wins = sum(1 for s in series if s["result"] and s["result"].endswith("W"))
    base["series_summary"] = f"{wins}-{len(series) - wins}" if series else None
    base["last_five"] = [
        {
            "opponent": v["opponent_code"],
            "result": v["result"],
            "team_score": v["team_goals"],
            "opponent_score": v["opponent_goals"],
            "home": v["is_home"],
        }
        for v in (game_view(g, team_id) for g in finals[-5:])
    ]
    return base


def _period_order(label: str) -> int:
    if label.isdigit():
        return int(label)
    return 4 if label == "OT" else 3 + _int(label.replace("OT", ""), 1)


def _mmss(value: str | None) -> int:
    try:
        m, s = (value or "0:0").split(":")[-2:]
        return int(m) * 60 + int(s)
    except ValueError:
        return 0


def schedule_view(
    games: list[dict[str, Any]], team_id: str, teams: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    """Compact schedule for the schedule card."""
    out = []
    for g in sorted((g for g in games if game_start(g)), key=_start_of):
        v = game_view(g, team_id)
        opp = teams.get(v["opponent_id"], {})
        out.append(
            {
                "game_id": v["game_id"],
                "date": v["start"].isoformat(),
                "home": v["is_home"],
                "opponent_id": v["opponent_id"],
                "opponent_name": v["opponent_name"],
                "opponent_abbr": v["opponent_code"],
                "opponent_logo": opp.get("team_logo_url"),
                "team_score": v["team_goals"],
                "opponent_score": v["opponent_goals"],
                "result": v["result"],
                "final": v["final"],
                "live": is_live(g),
                "status": v["status_text"],
                "venue": v["venue"],
                "game_type": v["game_type"],
                "broadcasters": _broadcasters(g),
            }
        )
    return out


GAME_LENGTH = timedelta(hours=3)


def calendar_events(
    views: list[dict[str, Any]], team_name: str, team_id: str = ""
) -> list[dict[str, Any]]:
    """Calendar events of a team, from its game views (see game_view).

    A game lasts 3 hours: the feed gives no end time. The calendar entity and
    the iCalendar feed both read this list, so they always show the same games.
    """
    events = []
    for g in views:
        if not g["start"]:
            continue
        sep = "vs" if g["is_home"] else "@"
        summary = f"{team_name} {sep} {g['opponent_name']}"
        if g["final"]:
            summary += f" ({g['result']} {g['team_goals']}-{g['opponent_goals']})"
        events.append(
            {
                "uid": f"{g['game_id']}-{team_id}" if team_id else g["game_id"],
                "start": g["start"],
                "end": g["start"] + GAME_LENGTH,
                "summary": summary,
                "location": ", ".join(x for x in (g["venue"], g["venue_location"]) if x)
                or None,
                "description": g["notes"],
            }
        )
    return sorted(events, key=lambda e: e["start"])


def new_feed_secret(length: int = 32) -> str:
    """The secret in the address of the calendar feed, safe to put in a URL.

    A calendar app cannot present a Home Assistant token, so the secret travels
    in the address, which must be treated as a password.
    """
    from secrets import token_urlsafe

    return token_urlsafe(length)


def league_schedule_view(
    games: list[dict[str, Any]], teams: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    """Compact list of every game of the league, for the league schedule card."""

    def side(raw: dict[str, Any], key: str, goals: str) -> dict[str, Any]:
        tid = str(raw.get(f"{key}_team"))
        team = teams.get(tid, {})
        return {
            "id": tid,
            "abbr": raw.get(f"{key}_team_code") or team.get("code"),
            "name": raw.get(f"{key}_team_name") or team.get("name"),
            "logo": team.get("team_logo_url"),
            "score": _int(raw.get(goals)),
        }

    out = []
    for g in sorted((g for g in games if game_start(g)), key=_start_of):
        out.append(
            {
                "game_id": str(g.get("game_id") or g.get("id")),
                "date": _start_of(g).isoformat(),
                "home": side(g, "home", "home_goal_count"),
                "away": side(g, "visiting", "visiting_goal_count"),
                "final": is_final(g),
                "live": is_live(g),
                "overtime": str(g.get("overtime")) == "1",
                "shootout": str(g.get("shootout")) == "1",
                "status": g.get("game_status"),
                "venue": g.get("venue_name"),
                "game_type": g.get("game_type"),
            }
        )
    return out


def summary_view(summary: dict[str, Any], team_id: str) -> dict[str, Any]:
    """Describe a game summary from the point of view of the chosen team."""
    meta = summary.get("meta", {})
    is_home = str(meta.get("home_team")) == str(team_id)
    side, other = ("home", "visitor") if is_home else ("visitor", "home")
    goals = summary.get("totalGoals") or {}
    shots = summary.get("totalShots") or {}
    final = str(meta.get("final")) == "1"
    # The league confirms a result several minutes after the buzzer: until then
    # "final" stays 0 and "pending_final" is 1 ("Unofficial Final").
    pending = str(meta.get("pending_final")) == "1"
    return {
        "is_home": is_home,
        "started": str(meta.get("started")) == "1",
        "final": final,
        "ended": final or pending,
        "unofficial": pending and not final,
        "period": _int(meta.get("period")),
        "clock": clean_clock(meta.get("game_clock")),
        "status": summary.get("status_value"),
        "team_goals": _int(goals.get(side)),
        "opponent_goals": _int(goals.get(other)),
        "team_shots": _int(shots.get(side)),
        "opponent_shots": _int(shots.get(other)),
        "goals": _dicts(summary.get("goals")),
        "penalties": _dicts(summary.get("penalties")),
    }
