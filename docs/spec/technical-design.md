# Technical design

## Platform and constraints
- Static site on GitHub Pages from a public repository; no backend, database or secrets.
- Current desktop and mobile browsers. No offline support.
- Plain HTML, CSS and JavaScript (ES modules), no build step, no runtime libraries.
- Data script in Python 3.12, standard library only.
- Python dependencies are installed in a virtual environment (`.venv/`, not committed), never system-wide, locally and in GitHub Actions. Versions are pinned in `requirements-dev.txt`.
- The page loads data only from its own site, never from the sources directly.
- Text from data files is inserted as text, never as HTML.

## Architecture

    GitHub Actions (monthly or manual)
      scripts/update_data.py: download -> validate -> write site/data/*.json
      tests and checks -> commit data -> deploy site/ to Pages
    Browser
      site/index.html -> load JSON -> compute view -> render

    site/            index.html, style.css, js/, data/
    scripts/         update_data.py, check_spec_ids.py
    tests/           data/ (pytest), js/ (node --test), ui/ (browser)
    .github/workflows/

## Data model

    data/index.json       { "period": "2026-11", "regions": [{ "code": "LK", "name": "Sri Lanka" }] }
    data/google.json      { "updated": "2026-10-01", "source": url,
                            "versions": [{ "version": "16", "api": 36, "share": 25.4 }] }
    data/sc/<code>.json   { "period": "2026-11",
                            "phone":  { "versions": [...], "other": 0.1,
                                        "screens": [{ "size": "360x800", "share": 12.3 }],
                                        "screensOther": 37.05 },
                            "tablet": { ... } }

- Shares are percentages. Worldwide is region code `ww`.
- `null` for `versions` or `screens` means the source has no data.
- A StatCounter version with no known API level goes into `other`.
- `screensOther` is the screen share StatCounter does not list by size.
- Google's date comes from its "Last updated" text.

## Libraries
Runtime: none. Development: pytest, pytest-playwright (browser tests), ruff (lint), Node 20's built-in test runner.

## Components

### Data update (`scripts/update_data.py`)
Covers: DATA-002, DATA-003, DATA-004, DATA-005

Downloads Google's distribution file, then StatCounter versions and screen resolutions per region and device type, for the previous calendar month, for Worldwide and the 20 countries in VIEW-002 (84 StatCounter requests). The region list is defined in this script and written to `index.json`. Requests are sequential with a pause and a few retries. An unreachable source, unexpected header or implausible total is a failure; a valid response with no rows is "no data". Output goes to a temporary folder first. Google and StatCounter are replaced independently: a Google failure keeps the old `google.json`; any StatCounter failure keeps all old StatCounter files and `index.json`. The script exits with a different code for "partly updated" than for "nothing updated".

### Workflow (`.github/workflows/update.yml`)
Covers: DATA-004, DATA-005

Runs on the 5th of each month and on demand: update data, test, commit, deploy in the same workflow. A push deploys without downloading. If one source failed, the other source's new data is still committed and deployed, then the run is marked failed. If both failed, or tests fail, nothing is deployed. GitHub's workflow failure notification tells the maintainer.

### View state (`site/js/state.js`)
Covers: VIEW-001, VIEW-002, VIEW-003, VIEW-004, VIEW-005

Holds region, device type and `minSdk`. Reads and writes them as URL query parameters (`?region=LK&device=tablet&minSdk=29`). Unknown values fall back to Worldwide, phone and a fixed default `minSdk` of 24.

### Coverage (`site/js/coverage.js`)
Covers: SDK-001, SDK-002, SDK-003, SDK-004, SDK-005

Pure functions: sum the share of versions with API level at or above `minSdk`, separately per source. `other` is never counted.

### Rendering (`site/js/render.js`, `site/index.html`)
Covers: SDK-002, SDK-003, SDK-004, SDK-005, SCR-001, SCR-002, DATA-001, DATA-003

Draws the controls, the two labelled coverage figures, version and screen size bars, source links, periods and "no data" messages. Google's figures are marked as global and not split by device type. Credits StatCounter and its licence.

### Layout (`site/style.css`)
Covers: UI-001

One column on narrow screens, side by side on wide ones; HTML/CSS bars.

### Spec check (`scripts/check_spec_ids.py`)
The skill's script, extended to also read test names in Python (`test_SDK_001_...`) and JavaScript (`test("SDK-001 ...")`).

## Risks
- Google's file is not a documented API and no reuse terms were found.
- StatCounter's CSV links are not a documented API either, and no rule on automated downloads was found on its FAQ, About or legal pages (checked 2026-12-31). A run makes 84 requests to StatCounter.
- GitHub may disable the schedule after 60 days without repository activity.
