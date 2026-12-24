"""Write the games of a team as an iCalendar feed (RFC 5545).

This module does not import Home Assistant, so it can be tested alone. Three
details decide how Apple Calendar and Google Calendar show the feed:

- text values must escape ``\\``, ``;``, ``,`` and line breaks, and a line
  longer than 75 octets must be folded. An unescaped comma in a title cuts the
  property in two and corrupts the event;
- an event written in UTC (suffix ``Z``) makes Apple Calendar show a "GMT"
  line. When the local time zone is known, the time is therefore written as a
  local "floating" time, with no suffix and no zone: the app shows it as is;
- the lines end with CRLF, the last one included.
"""

from __future__ import annotations

from datetime import datetime, timezone, tzinfo
from typing import Any

#: Longest line, in octets, before folding (RFC 5545, 3.1).
MAX_LINE_OCTETS = 75
PRODID = "-//PWHL for Home Assistant//iCalendar feed//EN"
#: Suggested time between two refreshes by the client.
REFRESH_HINT = "PT1H"
#: Makes an event identifier unique between calendars.
UID_SUFFIX = "pwhl-ha"


def escape_text(value: str) -> str:
    """Escape a text value. The colon is allowed in a value and is left alone."""
    # The backslash goes first, or the escapes added after it would be escaped.
    escaped = value.replace("\\", "\\\\")
    escaped = escaped.replace(";", "\\;").replace(",", "\\,")
    escaped = escaped.replace("\r\n", "\\n").replace("\n", "\\n")
    return escaped.replace("\r", "\\n")


def fold_line(line: str) -> list[str]:
    """Fold a long line on character boundaries, never inside a UTF-8 sequence.

    The limit is in octets, not characters: an accent counts twice. The lines
    that continue another one start with a space.
    """
    if len(line.encode("utf-8")) <= MAX_LINE_OCTETS:
        return [line]
    chunks: list[str] = []
    current = ""
    current_octets = 0
    # The first line has the 75 octets; the next ones give one to the space.
    limit = MAX_LINE_OCTETS
    for char in line:
        size = len(char.encode("utf-8"))
        if current_octets + size > limit:
            chunks.append(current)
            current = char
            current_octets = size
            limit = MAX_LINE_OCTETS - 1
        else:
            current += char
            current_octets += size
    chunks.append(current)
    return [chunks[0], *(f" {chunk}" for chunk in chunks[1:])]


def _utc(value: datetime) -> str:
    return value.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _local(value: datetime, tz: tzinfo) -> str:
    return value.astimezone(tz).strftime("%Y%m%dT%H%M%S")


def _event_lines(event: dict[str, Any], dtstamp: str, tz: tzinfo | None) -> list[str]:
    fmt = _utc if tz is None else (lambda v: _local(v, tz))
    lines = [
        "BEGIN:VEVENT",
        f"UID:{event['uid']}@{UID_SUFFIX}",
        f"DTSTAMP:{dtstamp}",
        f"DTSTART:{fmt(event['start'])}",
        f"DTEND:{fmt(event['end'])}",
        f"SUMMARY:{escape_text(event['summary'])}",
    ]
    if event.get("description"):
        lines.append(f"DESCRIPTION:{escape_text(event['description'])}")
    if event.get("location"):
        lines.append(f"LOCATION:{escape_text(event['location'])}")
    # A game is information: it must not mark the person as busy.
    lines.append("TRANSP:TRANSPARENT")
    lines.append("END:VEVENT")
    return lines


def build_ics(
    calendar_name: str,
    events: list[dict[str, Any]],
    *,
    now: datetime | None = None,
    tz: tzinfo | None = None,
) -> str:
    """The whole calendar. Each event is a dict from ``calendar_events``.

    ``now`` fixes the generation time in tests. With ``tz``, the times are
    local floating times; without it, they are UTC.
    """
    dtstamp = _utc(now or datetime.now(timezone.utc))
    name = escape_text(calendar_name)
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        f"PRODID:{PRODID}",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"NAME:{name}",
        f"X-WR-CALNAME:{name}",
        f"REFRESH-INTERVAL;VALUE=DURATION:{REFRESH_HINT}",
        f"X-PUBLISHED-TTL:{REFRESH_HINT}",
    ]
    for event in events:
        lines.extend(_event_lines(event, dtstamp, tz))
    lines.append("END:VCALENDAR")
    folded: list[str] = []
    for line in lines:
        folded.extend(fold_line(line))
    return "\r\n".join(folded) + "\r\n"
