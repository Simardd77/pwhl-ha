<!--
The comments of this template do not appear in the published PR. Delete the
sections that do not apply, but keep the order of the others.

TARGET BRANCH
  Aim at `main`, the only long-lived branch. A merge publishes a release only
  if it raises `version` (see VERSION below). Name your branch after the
  change (`feat/`, `fix/`, `docs/`, `ci/`, `chore/`).

PR TITLE
  Same form as the commits: a prefix, then a short description in English.
    feat: show the team logos as the scoreboard background
  The title is not used in the release notes (see below).

COMMIT MESSAGES
  The release notes are generated from the commit messages. The
  "Merge pull request #N" merges, "chore: bump version to X" and "bump: ..."
  commits are left out.
  So EVERY commit of the PR appears in the release notes, as written.
  The prefix classifies the commit into a section:
    feat:                                              🚀 New features
    fix:                                               🐛 Fixes
    docs:                                              📝 Documentation
    ci:                                                📦 Continuous integration
    chore: build: refactor: style: perf: test:         🧹 Maintenance
    (any other prefix)                                 📌 Other
  Write the description in English. Do not write an emoji in the message: the
  emoji above are added by the CI to the section headings. The CI reads the
  start of the line to classify the commit, and an emoji at the start would
  send it to "📌 Other".
    feat: add a league leaders card         yes
    Add a league leaders card               no prefix, lands in "Other"

VERSION
  Only stable releases are published. Raise `version` in `manifest.json` and in
  `const.py` (the same number, a test checks it) in the PR that makes the change
  worth releasing, or in a dedicated PR: its merge publishes that version. Leave
  it alone otherwise, and the merge publishes nothing.
-->

## Short title of the PR

What the PR brings and why, in one or two paragraphs. Link the related PR or
issue if there is one.

## What it does

<!-- Keep only the sections that apply. Emoji go here, not in commit
     messages. -->

### 🚀 New features
- **Point:** …

### 🐛 Fixes
- **Point:** …

### 📝 Documentation
- **Point:** …

### 📦 Continuous integration
- **Point:** …

### 🧹 Maintenance
- **Point:** …

## Design

The choices that cannot be read in the diff: the structure chosen, the pitfalls
found, what was set aside and why.

## Things to know

What the person who reviews or updates must know: change of behaviour, an
automation or a dashboard that may be affected, a known limit, what could not
be checked (for example in a real Home Assistant instance).

## Out of this PR

What is left aside on purpose, and where it will be handled.

## Checks

<!-- Tick what was run locally and give the result. Delete the lines for the parts the PR does not touch. -->

- [ ] Commit messages follow the convention (prefix, English description, no emoji)
- [ ] `pytest tests/`: … tests pass (they also check that the version, `strings.json` and the translations stay in step)
- [ ] `black --check custom_components/ tests/`
- [ ] `flake8 custom_components/ tests/ --count --select=E9,F63,F7,F82 --show-source --statistics`

**If a card changed** (`custom_components/pwhl/www/`). Nothing automated shows how a card looks, and that is where most defects have been.

- [ ] Syntax of every card file: `for f in $(find custom_components/pwhl/www -name '*.js'); do node --check --input-type=module < "$f"; done`
- [ ] Looked at in English and in French, on a light and on a dark theme, and at about 300, 450 and 700 px wide: no scrollbar, no cut-off name, no unreadable icon, no image that flashes when the card refreshes
- [ ] Every new label exists in `en` and in `fr` in `www/lib/base.js`

**If the feed code changed** (`api.py`, `helpers.py`, `coordinator.py`). The feed is undocumented and has surprised us before.

- [ ] Tried on a real response, and the game is named below (a game that has not started yet, where lists are padded with `null`, and a finished game)
- [ ] A new test covers the case, with a minimal payload

**If an entity changed** (sensor, attribute, name).

- [ ] `strings.json`, `translations/en.json` and `translations/fr.json` updated
- [ ] A large attribute is kept out of the recorder
- [ ] The dashboards that use the entity still work

**Documentation**

- [ ] `README.md` and `README.fr.md` updated if a visible behaviour, option or card changes, with screenshots regenerated in `docs/images/en` and `docs/images/fr`

**In Home Assistant**

- [ ] Copied into a real instance and restarted: the entities load and the log has no error from `pwhl`. If this was not done, say so under "Things to know"

The CI checks (flake8, black, card syntax, tests, HACS, Hassfest) will confirm on the runner.
