# Contributing

Thank you for helping. A bug report, a screenshot of a card that looks wrong or a missing translation is already a contribution.

## Before you start

- A question or an idea: open a [discussion](https://github.com/Simardd77/pwhl-ha/discussions).
- A bug or a feature request: open an [issue](https://github.com/Simardd77/pwhl-ha/issues/new/choose), the form asks for what is needed.
- A change to the code: open an issue first if it is large, so that we agree on the direction.

## Branches and pull requests

`main` is the only long-lived branch. Work on a branch that starts from it, and come back by pull request. The pull request template lists what to check.

Name the branch after the change: `feat/`, `fix/`, `docs/`, `ci/` or `chore/`. The name only labels the change: a merge publishes only if it raises the version (see below).

## Commit messages

The release notes are built from the commit subjects, so every commit of a pull request appears in them. Start each subject with a prefix, then write the description in English, with no emoji:

```
feat: add a league leaders card
fix: stop the clock from freezing on a null payload
```

The prefixes are `feat`, `fix`, `docs`, `ci`, `build`, `chore`, `refactor`, `style`, `perf` and `test`. Dependabot uses `ci(deps)` and `build(deps)`. Commits that start with `bump:` are left out of the release notes. A subject without a prefix lands in "Other". Add a body that says what changed and why.

## Setup and tests

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest tests
```

The tests need only `pytest`: they load the pure parts of the code (`helpers.py`) without Home Assistant. Install `homeassistant` as well if you want to import the platforms. The CI also runs `black --check custom_components tests` and `flake8 custom_components tests --select=E9,F63,F7,F82`.

## Layout

| Path | Content |
|---|---|
| `custom_components/pwhl/api.py` | Async client of the HockeyTech feed |
| `custom_components/pwhl/helpers.py` | Pure functions that turn the feed into views: `build_game` (the game sensor), schedules, standings. This is where most logic and most tests are |
| `custom_components/pwhl/coordinator.py` | Two coordinators: schedule, standings and statistics (daily, or every 5 minutes around a game), and the live game feed (every 15 seconds during a game) |
| `custom_components/pwhl/sensor.py` and the other platforms | Entities |
| `custom_components/pwhl/teams.py` | Team colours, taken from the logos |
| `custom_components/pwhl/www/` | The cards. `pwhl-cards.js` imports `cards/*.js`, which share `lib/base.js` (labels, entity lookup, base class). No build step |
| `custom_components/pwhl/brand/` | Logo and icon: `icon.png` (256 px), `logo.png` (200 px high), their `@2x` versions (512 px, 400 px high) and `dark_` variants. Home Assistant (2026.3 and later) and HACS read them from there. They come from the league logo on the PWHL website and belong to the PWHL |
| `docs/images/en/`, `docs/images/fr/` | README screenshots, one folder per language |

## Things to keep in step

- **Version:** bump it in `manifest.json` and in `const.py` (`VERSION`, used in the URL that loads the cards).
- **Translations:** `strings.json` and `translations/en.json` are identical; `translations/fr.json` has the same keys. The card labels are in `STRINGS` in `www/lib/base.js`, with the same keys in `en` and `fr`. The tests check all of this.
- **A new card:** add `www/cards/<name>.js` that calls `define("pwhl-<name>-card", ...)`, import it in `www/pwhl-cards.js`, add its labels to both languages, and describe it in both READMEs with a screenshot. A card does not set `getCardSize()`: the base class measures the rendered height, and `static sizeHint` is only the estimate before the first render.

## Continuous integration and releases

`.github/workflows/ci.yml` runs flake8, black, a syntax check of the card files, the tests, the HACS validation and Hassfest.

| Event | Result |
|---|---|
| Pull request to `main` | Validation only |
| Push to `main` (a merge) | Validation, then the stable release `X.Y.Z` if the tag does not exist yet |
| Manual run on `main` (**Actions → CI → Run workflow**) | Same, and fails if the tag already exists |

Only stable releases are published: there is no prerelease and no beta, and a merge publishes a release only when it raises the version.

To release, raise the version in `manifest.json` and in `const.py` (the same number, a test checks it), in the pull request that makes the change worth releasing or in a dedicated one: its merge publishes it. If the tag of that version already exists, a merge publishes nothing and a manual run fails, so a version is never published twice. The comments at the top of `ci.yml` explain the rest.

## About the feed

It is undocumented, so the code expects surprises. Known ones:

- Before the puck drop, lists such as the three stars or the officials are padded with `null` or `[]` entries. Use `_dicts()` to read lists from the feed.
- Late in the season, standings write `x - MTL` for clinched teams (`strip_clinch()`).
- The game clock moves in jumps, mostly at stoppages.
- The feed marks a game as started before the real puck drop (clock frozen at 20:00).

## Trying the cards without Home Assistant

The cards only read `hass.states`, `hass.entities`, `hass.language`, `hass.locale` and `hass.themes`. To try one, serve `custom_components/pwhl/www` from a local web server, build a page that passes a fake `hass` object (states taken from real sensor attributes) to the card's `setConfig()` and `hass` setter, and open it in a browser. A card lives in a shadow DOM, so a screenshot tool must run in a real browser.
