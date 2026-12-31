# Test spec

## Strategy
| Level | What it covers | When it runs |
|---|---|---|
| Unit (Python, pytest) | download, parsing, validation, writing data files | every push and pull request, and before the monthly commit |
| Unit (JavaScript, `node --test`) | view state and coverage calculation | same |
| UI (pytest-playwright) | the page in a real browser | same |
| Manual | the real sources and the published site | before first release, and when a source changes |

Setup: `python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt`. Local browser tests use the installed Brave; no browser is downloaded. GitHub Actions installs Playwright's Chromium.

Verify command: `.venv/bin/ruff check . && .venv/bin/pytest && node --test tests/js/`

## Coverage targets
Every requirement has at least one automated test. No line-coverage percentage.

## Test data and devices
- Small saved samples of each source format, including broken ones. Tests never call Google or StatCounter.
- UI tests serve `site/` locally with sample data, in Brave (Chromium in GitHub Actions), at 360 px and 1280 px widths.

## Cases
Status is empty, `manual` or `pending`.

| ID | Level | Cases | Status |
|---|---|---|---|
| VIEW-001 | UI | no parameters shows Worldwide, phone, minSdk 24 | |
| VIEW-002 | UI, Unit | exactly Worldwide and the 20 countries are offered; choosing one changes versions and screens | |
| VIEW-003 | UI | switching to tablet changes StatCounter figures, not Google's; switching back restores them | |
| VIEW-004 | UI, Unit | each choice appears in the link; reopening the link restores all three | |
| VIEW-005 | Unit, UI | unknown region, device, minSdk; non-numeric and empty values; markup in a value; other valid choices are kept | |
| SDK-001 | Unit, UI | lowest and highest minSdk; version equal to minSdk is counted; "8.1" and "12.3" map to the right API level | |
| SDK-002 | UI | country shows both figures, labelled, Google marked global; neither is an average | |
| SDK-003 | UI | Worldwide shows both figures, labelled | |
| SDK-004 | Unit, UI | "Other" and an unknown new version are not covered and their size is shown | |
| SDK-005 | UI | each version listed with API level and share, per source | |
| SCR-001 | UI, Unit | most common first with shares; changes with country and device | |
| SCR-002 | UI, Unit | the browser-size note and the unlisted share are visible with the screen list | |
| DATA-001 | UI | every figure has source name, working link address and period; StatCounter licence credited | |
| DATA-002 | Unit | run mid-month and in January picks the previous full month (and year) | |
| DATA-003 | Unit, UI | valid empty response is stored as no data; page says so for that selection, not zero or other figures | |
| DATA-004 | Unit | new source data replaces old files; 84 StatCounter requests; unchanged data gives no changes | |
| DATA-005 | Unit | unreachable, wrong header, implausible total, failure on the last request: that source's old files stay, the other source updates; both fail: nothing changes; exit code differs for each | |
| UI-001 | UI | no horizontal page scrolling and all controls usable at 360 px and 1280 px | |

## Manual checks
- The script runs against the real sources and the figures match the source websites.
- A scheduled or manual workflow run publishes the site, and a forced failure sends a notification.
