"""Tests of the iCalendar writer. It does not need Home Assistant."""

import importlib.util
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

PKG = Path(__file__).parent.parent / "custom_components" / "pwhl"
spec = importlib.util.spec_from_file_location("pwhl_ics", PKG / "ics.py")
ics = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ics)

NOW = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)


def _event(**kw):
    start = datetime(2026, 12, 27, 20, 0, tzinfo=timezone.utc)
    base = {
        "uid": "366-3",
        "start": start,
        "end": start + timedelta(hours=3),
        "summary": "Montréal Victoire @ Boston Fleet",
        "location": "Tsongas Center, Lowell",
        "description": "https://tv\nhttps://billets",
    }
    return {**base, **kw}


def test_text_is_escaped():
    assert ics.escape_text("a,b;c\\d") == "a\\,b\\;c\\\\d"
    assert ics.escape_text("a\r\nb\nc") == "a\\nb\\nc"
    assert ics.escape_text("10:30") == "10:30"


def test_long_lines_are_folded_on_characters_under_75_octets():
    line = "SUMMARY:" + "é" * 80
    folded = ics.fold_line(line)
    assert len(folded) > 1
    assert all(len(part.encode("utf-8")) <= ics.MAX_LINE_OCTETS for part in folded)
    assert all(part.startswith(" ") for part in folded[1:])
    assert "".join([folded[0], *(p[1:] for p in folded[1:])]) == line


def test_the_feed_has_the_required_structure():
    body = ics.build_ics("Victoire, Montréal", [_event()], now=NOW)
    assert body.startswith("BEGIN:VCALENDAR\r\n")
    assert body.endswith("END:VCALENDAR\r\n")
    assert "\n" not in body.replace("\r\n", "")
    assert "X-WR-CALNAME:Victoire\\, Montréal" in body
    assert "UID:366-3@pwhl-ha" in body
    assert "DTSTAMP:20261224T120000Z" in body
    assert "TRANSP:TRANSPARENT" in body
    # The comma of the location is escaped, and the description keeps its two lines.
    assert "LOCATION:Tsongas Center\\, Lowell" in body
    assert "DESCRIPTION:https://tv\\nhttps://billets" in body


def test_times_are_local_and_floating_with_a_time_zone():
    body = ics.build_ics("T", [_event()], now=NOW, tz=ZoneInfo("America/Toronto"))
    assert "DTSTART:20261227T150000\r\n" in body
    assert "DTEND:20261227T180000\r\n" in body
    assert "Z\r\n" not in body.split("DTSTART")[1].split("SUMMARY")[0]


def test_times_are_utc_without_a_time_zone():
    body = ics.build_ics("T", [_event()], now=NOW)
    assert "DTSTART:20261227T200000Z" in body


def test_an_empty_calendar_is_a_valid_feed():
    body = ics.build_ics("T", [], now=NOW)
    assert "BEGIN:VEVENT" not in body
    assert body.count("BEGIN:VCALENDAR") == 1 and body.count("END:VCALENDAR") == 1


@pytest.mark.parametrize("missing", ["location", "description"])
def test_optional_fields_can_be_missing(missing):
    body = ics.build_ics("T", [_event(**{missing: None})], now=NOW)
    assert f"{missing.upper()}:" not in body
