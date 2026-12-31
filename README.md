# Android Dashboard

Android version share and screen sizes, worldwide and by country, to help choose a `minSdk`. Under construction.

## Setup

Needs Python 3.12, Node 20 and, for the browser tests, Brave.

    python3 -m venv .venv
    .venv/bin/pip install -r requirements-dev.txt

Python packages go only into `.venv/`. No browser is downloaded locally; without Brave, run
`.venv/bin/playwright install chromium` only if your network policy allows it.

## Verify

    .venv/bin/ruff check . && .venv/bin/pytest && node --test tests/js/
    python3 scripts/check_spec_ids.py   # fails until every requirement is built

## Run locally

    python3 -m http.server --bind 127.0.0.1 --directory site 8000

## Documents

Requirements, design and test spec are in `docs/spec/`; open work is in `docs/tasks/`.

## Data

`python3 scripts/update_data.py` rewrites `site/data/`.

- Country and screen data: [StatCounter Global Stats](https://gs.statcounter.com/),
  [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The files in `site/data/sc/` are adapted from it
  (versions grouped by API level) and shared under the same licence.
- Global version data: Google's
  [distribution file](https://dl.google.com/android/studio/metadata/distributions.json).
