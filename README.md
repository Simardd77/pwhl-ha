# PWHL / LPHF for Home Assistant

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/custom_components/pwhl/brand/dark_icon@2x.png">
    <img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/custom_components/pwhl/brand/icon@2x.png" alt="PWHL / LPHF" width="128">
  </picture>
</p>

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg?style=for-the-badge)](https://github.com/hacs/integration)
[![Latest release](https://img.shields.io/github/v/release/Simardd77/pwhl-ha.svg?style=for-the-badge&label=release)](https://github.com/Simardd77/pwhl-ha/releases/latest)
[![MIT license](https://img.shields.io/badge/license-MIT-green.svg?style=for-the-badge)](https://github.com/Simardd77/pwhl-ha/blob/HEAD/LICENSE)

**English** · [Français](https://github.com/Simardd77/pwhl-ha/blob/HEAD/README.fr.md)

Home Assistant integration that follows one team of the Professional Women's Hockey League (PWHL, in French LPHF): live score, schedule, standings, statistics, events for your automations, and ten dashboard cards.

## Contents

- [Features](#features)
- [Requirements](#requirements)
- [Compatibility](#compatibility)
- [Installation](#installation)
- [Configuration](#configuration)
- [Entities](#entities)
- [Cards](#cards)
- [Add the calendar to iCloud or Google Calendar](#add-the-calendar-to-icloud-or-google-calendar)
- [Automation example](#automation-example)
- [Troubleshooting](#troubleshooting)
- [Data source and limits](#data-source-and-limits)
- [Development](#development)
- [Support](#support)
- [License](#license)

## Features

- A **game sensor** (upcoming, live or final) that carries every detail of the game in its attributes, in the spirit of Team Tracker
- **Live score, period, clock and shots**, refreshed every 15 seconds during a game and only then
- **Events for automations**: team goal, opponent goal, penalties, game start and end
- Standings, **team and league schedules**, roster, season statistics and league leaders
- A **calendar** with the team's games, for the Home Assistant calendar card and for automations, and a **feed** to subscribe to from iCloud, Google Calendar or Outlook
- **Ten dashboard cards**, loaded automatically, in English and French, that fit any width
- One entry per team: follow as many teams as you like

## Requirements

- Home Assistant **2026.3.0** or newer, the version from which Home Assistant reads the logo and icon that an integration ships. It is developed and tested on 2026.12
- To install it: the **Marketplace** of Home Assistant (2026.11 or newer) or [HACS](https://hacs.xyz) (earlier versions)

The integration has no Python dependency to install.

## Compatibility

It is an **integration**, not an add-on: it runs inside the Home Assistant process, on every installation method (Home Assistant OS, Container, Core, Supervised). Home Assistant needs to reach `lscluster.hockeytech.com`, and your browser loads the team logos and player photos from `assets.leaguestat.com`.

## Installation

The button below opens the repository in the Marketplace on Home Assistant 2026.11 or newer, and in HACS on an earlier version. The Marketplace keeps the buttons made for HACS.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Simardd77&category=integration&repository=pwhl-ha)

### With the Marketplace (Home Assistant 2026.11 or newer)

The Marketplace is built into Home Assistant: HACS was absorbed into it, so there is nothing to download.

1. **Settings → Marketplace**
2. Search for "PWHL / LPHF", or use the button above. If it is not in the catalog, choose **Add from link** (top right) and enter `Simardd77/pwhl-ha`. This asks you to connect a GitHub account, read-only
3. Install. The setup wizard opens without a restart. An update does need a restart

Updates appear in **Settings → Updates**.

### With HACS (Home Assistant older than 2026.11)

Use the same button, install, then restart Home Assistant. A HACS installation moves to the Marketplace by itself when you upgrade to 2026.11: installed integrations and their updates are kept.

### Manual installation

1. Copy `custom_components/pwhl` into the `custom_components` folder of your Home Assistant configuration
2. Restart Home Assistant

## Configuration

The integration is set up entirely from the interface.

1. **Settings → Devices & services → Add integration**
2. Search for "PWHL / LPHF"
3. Choose your team

To follow another team, add the integration again: each team is its own entry.

**Configure** on the integration card sets the **live refresh interval**, in seconds (15 by default, from 5 to 120). It only applies while a game is on.

Entity IDs are built from your team name and from the language of your instance when you add the integration: the game sensor of Montréal Victoire is `sensor.montreal_victoire_match` on a French instance, for example. Look yours up in **Settings → Devices & services → Entities**. The examples below use that one: replace it with yours.

## Entities

| Platform | Entities |
|---|---|
| Sensor | **Game** (`pre`, `in`, `post` or `not_found`, with every detail of the current, last or next game in its attributes), next game (timestamp), next opponent, last game (e.g. `W 4-2`, `OTL 2-3`), league rank, points, games played, wins, regulation losses, goals for/against, streak, standings, top scorer and top goalie (full statistics in attributes), roster, schedule list, league schedule list, league skater and goalie statistics |
| Live sensors | Status, team score, opponent score, period, clock, team shots, opponent shots |
| Binary sensor | Game in progress, next game at home |
| Calendar | Full team schedule with results |
| Event | `team_goal`, `opponent_goal`, `team_penalty`, `opponent_penalty`, `game_start`, `game_end`, with scorer, assists, period, time, score |

Entity names are translated in English and French. Sensors with large attributes are excluded from the recorder, so they do not grow your database.

## Cards

The integration serves its cards and loads them in every dashboard, so there is no resource to add. Add a card with *Edit dashboard > Add card* and search for "PWHL", or paste the YAML below.

Every card takes an `entity`: any entity of your team, for example the game sensor. The card finds the sensor it needs on the same device. All cards follow the Home Assistant language (English or French) and fit their width without a horizontal scrollbar.

The screenshots use real data from the PWHL feed: the 2025-26 season for standings and statistics, and the Montréal–Hamilton game of December 5, 2026 for the game cards. The live card is rebuilt from that game at 15:30 of the third period, and the upcoming card shows the same game with its start time moved to the future.

### Game card

`custom:pwhl-game-card`: a scoreboard in the spirit of [Team Tracker](https://github.com/vasqued2/ha-teamtracker-card), for the live game, the last game (for 12 hours after it ends) or the next one.

**Upcoming**: start time, countdown, venue, TV, ticket link, season series and last five results. After the scheduled time and before the puck drop, the card shows "Starting soon", then "Waiting for puck drop" once the game is 15 minutes late.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/en/game-pre.png" width="440" alt="Game card, upcoming">

**Live**: score, period and clock, shots, last play, goals and penalties with the running score, goals and shots by period, and statistics bars (shots, power play, penalty minutes, hits, faceoffs).

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/en/game-live.png" width="440" alt="Game card, live">

**Final**: final score (with OT or shootout), the same details, and the three stars.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/en/game-final.png" width="440" alt="Game card, final">

```yaml
type: custom:pwhl-game-card
entity: sensor.montreal_victoire_match
show_penalties: true
outline: true
```

| Option | Default | Description |
|---|---|---|
| `card_title` | none | Replaces the title (by default "Game - team name", with the team logo) |
| `show_title` | `true` | Shows the title with the team logo (`show_league` is the former name) |
| `show_rank`, `show_record` | `true` | Rank, streak, record and points under each team |
| `home_side` | none | `left` or `right`: force the home team to that side. By default your team is on the left |
| `outline`, `outline_color` | `false`, `white` | Outline the logos (useful on dark themes) |
| `background` | `logo` | Scoreboard background: `logo` (the two team logos, large and faint), `color` (a gradient of the team colours) or `none` |
| `background_opacity` | `0.08` (`0.10` on dark themes) | How visible the background logos are, from `0` to `1` |
| `colors` | team colours | Two CSS colours: your team, then the opponent |
| `team_url`, `opponent_url` | none | URL opened when a logo is tapped, or `more-info` |
| `show_details` | `true` | Turns off everything below the scoreboard |
| `show_period_table`, `show_stats`, `show_goals`, `show_stars` | `true` | Sections of a live or finished game |
| `show_penalties` | `false` | Penalties list |
| `show_series`, `show_form` | `true` | Season series and last five games, before the game |

When the goals or penalties section is displayed, the last-play line under the venue is hidden, because it would repeat the list.

### Events card

`custom:pwhl-events-card`: goals and penalties of the live or last game, period by period, with power play, short-handed, empty-net and game-winning tags.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/en/events.png" width="440" alt="Events card">

```yaml
type: custom:pwhl-events-card
entity: sensor.montreal_victoire_match
title: Game events
latest_first: false
```

Options: `show_goals` and `show_penalties` (both `true`), `latest_first` (`false`), `title`.

### Box score card

`custom:pwhl-boxscore-card`: lines of every skater and goalie of both teams for the live or last game, and the officials. Secondary columns are hidden on narrow cards.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/en/boxscore.png" width="440" alt="Box score card">

```yaml
type: custom:pwhl-boxscore-card
entity: sensor.montreal_victoire_match
tabs: [skaters, goalies, info]
```

### Team schedule card

`custom:pwhl-schedule-card`: upcoming games and results of your team, with the opponent, the venue and the time or the score. The next game is highlighted.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/en/schedule.png" width="440" alt="Team schedule card">

```yaml
type: custom:pwhl-schedule-card
entity: sensor.montreal_victoire_match
title: Schedule
limit: 8
```

Options: `mode` (`tabs`, `upcoming`, `past` or `all`), `limit` (8), `title`.

### League schedule card

`custom:pwhl-league-schedule-card`: games of every team, grouped by day. Your team's games are highlighted.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/en/league-schedule.png" width="440" alt="League schedule card">

```yaml
type: custom:pwhl-league-schedule-card
entity: sensor.montreal_victoire_match
limit: 8
```

Options: `mode` (`tabs`, `upcoming`, `past` or `all`), `limit` (12), `team` (a team code such as `MTL`, to only show its games), `highlight` (team code), `show_names` (`false`: use team codes), `group_by_date` (`true`), `title`.

### Standings card

`custom:pwhl-standings-card`: league or conference standings, your team highlighted. Late in the season, the clinch letter (`x`, `e`…) the league adds to team names is shown next to the logo. Below 560 px the card uses team codes, below 440 px it drops goals for and against, and below 330 px it also drops the goal difference and the streak.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/en/standings.png" width="440" alt="Standings card">

```yaml
type: custom:pwhl-standings-card
entity: sensor.montreal_victoire_match
view: tabs
columns: [gp, w, l, otl, pts, gf, ga, diff, strk]
```

Options: `view` (`tabs`, `league` or `conference`), `columns`, `highlight` (team code), `show_name` (`true`), `title`.

### Roster card

`custom:pwhl-roster-card`: the roster grouped into forwards, defence and goalies, with photo, number, age, hometown, height, handedness and a rookie badge.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/en/roster.png" width="440" alt="Roster card">

```yaml
type: custom:pwhl-roster-card
entity: sensor.montreal_victoire_match
```

Options: `show_photo`, `show_age`, `show_hometown` (all `true`), `title`.

### Skaters card

`custom:pwhl-skaters-card`: season statistics of your team's skaters. Tap a column header to sort.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/en/skaters.png" width="440" alt="Skaters card">

```yaml
type: custom:pwhl-skaters-card
entity: sensor.montreal_victoire_match
columns: [gp, g, a, pts, pm, pim, sog, shp]
sort: pts
limit: 10
```

Available columns: `gp`, `g`, `a`, `pts`, `pm`, `pim`, `sog`, `shp`, `hits`, `blk`, `fo`, `ppg`, `toi`.

### Goalies card

`custom:pwhl-goalies-card`: season statistics of your team's goalies. Tap a column header to sort.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/en/goalies.png" width="440" alt="Goalies card">

```yaml
type: custom:pwhl-goalies-card
entity: sensor.montreal_victoire_match
columns: [gp, w, l, otl, svp, gaa, so]
sort: svp
```

Available columns: `gp`, `w`, `l`, `otl`, `svp`, `gaa`, `so`, `sa`, `sv`, `ga`, `toi`.

### League leaders card

`custom:pwhl-leaders-card`: the top players of the league in several categories. Your team's players are highlighted.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/en/leaders.png" width="440" alt="League leaders card">

```yaml
type: custom:pwhl-leaders-card
entity: sensor.montreal_victoire_match
categories: [points, goals, assists, save_percentage]
limit: 5
```

Categories: `points`, `goals`, `assists`, `plus_minus`, `penalty_minutes`, `shots`, `hits`, `power_play_goals`, `wins`, `shutouts`, `save_percentage`, `goals_against_average`. Other options: `limit` (5), `min_games` (1, for goalies), `highlight` (team code).

## Add the calendar to iCloud or Google Calendar

Home Assistant does not publish its calendars in a form that a calendar app can read. The integration therefore publishes its own **iCalendar feed**, which iCloud, Google Calendar and Outlook can subscribe to. There is nothing to turn on: a secret is created with each team, so the feed is available at once.

### Find the address

**Settings → Devices & services → PWHL / LPHF → Configure**. The screen shows the full address:

```
https://<your Home Assistant>/api/pwhl/ics/<id>/<secret>.ics
```

Copy it. It stays the same after an update, a restart or a change of settings.

### Subscribe from an iPhone or an iPad

1. Settings → **Apps** → Calendar → Accounts *(iOS 17 and earlier: Settings → Calendar → Accounts)*
2. Add Account → **Other**
3. **Add Subscribed Calendar**
4. Paste the address

To have the subscription on all your Apple devices instead of this phone only, add it from the Calendar app on macOS and choose the **iCloud** location.

### Subscribe from Google Calendar or Outlook

In Google Calendar: **Other calendars** → **+** → **From URL**. In Outlook: **Add calendar** → **Subscribe from web**. Google refreshes a subscribed calendar at its own pace, often only every several hours, so a new result can show up late.

### Three points to know

**The address must be reachable from the device.** With a local address, the calendar only synchronizes at home. To follow you everywhere, Home Assistant needs an external URL in Settings → System → Network: Nabu Casa Cloud, or an HTTPS reverse proxy.

**This address works as a password.** The access is not authenticated, and it cannot be: a calendar app cannot present a Home Assistant token. Anyone who has the address can read the calendar, read-only. It holds public games and results, so the stake is small, but treat it as a secret. If you shared it by mistake, tick **Renew the secret** on the same screen: the existing subscriptions stop working at once, and you subscribe again with the new address.

**The times are local.** They are written in the time zone of Home Assistant, with no zone and no "Z", so Apple Calendar shows them as they are, without a "GMT" line. A subscriber in another time zone sees the same time on their watch.

### What the feed contains

One event per game of the season, with the same titles as the Home Assistant calendar: `Team vs Opponent` at home and `Team @ Opponent` away, with the result once the game is final. The location is the arena and its city, and the description holds the notes of the game, when there are some. A game lasts 3 hours. The events are marked as free, so the games do not make you look busy.

## Automation example

```yaml
triggers:
  - trigger: state
    entity_id: event.montreal_victoire_game_events
conditions:
  - condition: template
    value_template: "{{ trigger.to_state.attributes.event_type == 'team_goal' }}"
actions:
  - action: notify.notify
    data:
      message: "GOAL! {{ trigger.to_state.attributes.scorer }} ({{ trigger.to_state.attributes.score }})"
```

## Troubleshooting

| Symptom | What to do |
|---|---|
| A card is blank, or Home Assistant says "Custom element doesn't exist" | Reload the page with a forced refresh (Ctrl+Shift+R, or Cmd+Shift+R). The browser may still hold an older copy of the cards after an update or a restart |
| "PWHL entity not found" in a card | Set `entity` to any entity of your team, for example the game sensor |
| The game stays "Upcoming" after the scheduled time | The league feed declares a game started when the league opens it, which can be later than the scheduled time (a pre-game ceremony, for example). The card shows "Starting soon", then "Waiting for puck drop", and switches to the live view by itself |
| The clock stays still for a minute or more | It comes from the league feed, which updates it mostly at stoppages in play. The integration reads the feed every 15 seconds |
| Logos or photos are missing | They load from `assets.leaguestat.com` in your browser: check that it is not blocked by an ad blocker or a DNS filter |
| Something looks wrong in the data | Turn on **Enable debug logging** on the integration page (**Settings → Devices & services → PWHL / LPHF**), reproduce the problem, then download the log from the same place and attach it to your issue |

## Data source and limits

The PWHL has no official public API. This integration reads the HockeyTech feed that powers the league website, with the public key embedded in that site. It is undocumented and may change without notice.

- The live feed is only requested from 15 minutes before a game until it ends, every 15 seconds by default (configurable in the integration options). That is about 40 KB per request.
- Everything else (team and league schedules, standings, roster, statistics) is read once a day. From 2 hours before a game of your team until 5 hours after it starts, the schedules and standings are read every 5 minutes and the roster and statistics every hour, plus one last full read when that window closes. Games of other teams therefore update the league schedule and the standings once a day, or at the end of a day when your team plays.
- The clock comes from the league feed, which does not update it continuously: it moves in jumps, mostly at stoppages in play.
- Goal, penalty and game events are not replayed when Home Assistant restarts during a game.
- Team colours are taken from the team logos, because the feed has none.
- Player statistics stay empty until the season starts.
- The logos and the league name belong to the PWHL and its teams.
- Some texts come from the feed as is, in English, in both languages: arena names, broadcasters and hand-typed notes. Common penalty names are translated.

## Development

Contributions are welcome: the project layout, the commit convention, how releases are made and what to keep in step are in [CONTRIBUTING.md](https://github.com/Simardd77/pwhl-ha/blob/HEAD/CONTRIBUTING.md).

```
pip install -r requirements.txt
pytest tests/
```

## Support

Open an [issue](https://github.com/Simardd77/pwhl-ha/issues) for:

- A wrong or missing value in the data
- A card that does not display correctly (include a screenshot and the width of your screen)
- A missing translation

Otherwise, check that the topic has not already been covered.

- [Discussions](https://github.com/Simardd77/pwhl-ha/discussions)

## License

MIT, see [LICENSE](https://github.com/Simardd77/pwhl-ha/blob/HEAD/LICENSE). The league and team logos and names belong to the PWHL and its teams.
