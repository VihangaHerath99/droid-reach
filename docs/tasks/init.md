# Tasks: init

Request: A free dashboard that helps Android developers decide which devices and users to target (version share, API features, screen sizes, by country).
IDs: none yet

Delete this file only after every item is ticked and the user confirms.

## Settled in the initial conversation

- Users: Android developers choosing a `minSdk` and target audience
- Hosting: static site on GitHub Pages (`github.io`, public repository); no backend or database
- Updates: monthly GitHub Actions job saves data as JSON and publishes the site
- Global version share and API features: https://dl.google.com/android/studio/metadata/distributions.json (irregular updates, no reuse terms found)
- Country version share and screen resolution: StatCounter CSV (monthly, web traffic, CC BY-SA 3.0, credit and link required)
- Show sources separately, never averaged; every chart shows source and "last updated"
- A failed or changed source keeps its last good data and marks the job failed; the other source still updates
- No trustworthy hardware (RAM) usage data was found
- No keys, private data or employer data in the repository

## Spec and setup

- [x] Interview: users, core flows, data, offline behavior, target devices, out of scope
- [x] Draft `docs/spec/requirements.md` and get approval
- [x] Ask about technical constraints, draft `docs/spec/technical-design.md` and get approval
- [x] Draft `docs/spec/test-spec.md` and get approval
- [x] Copy `scripts/check_spec_ids.py` and extend it for Python and JavaScript
- [x] Add spec rules to `AGENTS.md`; import it from `CLAUDE.md`
- [x] Add the build plan here, by milestone, and get approval

## Milestone 1: skeleton

- [x] `git init`, `.gitignore` (`.venv/`, caches)
- [x] `requirements-dev.txt` with pinned versions; create `.venv` and install
- [x] Folders, empty page, one smoke test per test level, ruff and pytest settings
- [x] CI workflow: venv, lint, tests (spec check is added to CI in the last milestone)
- [x] README with setup and verify commands

## Milestone 2: data update (DATA-002, DATA-003, DATA-004, DATA-005)

- [x] Read StatCounter's terms on automated downloads (2026-12-31: FAQ, About and legal pages state no rule on automated downloads or rate limits; robots.txt is 404; reuse is CC BY-SA 3.0 with credit; FAQ says monthly data is available from the 2nd)
- [x] Save small source samples; write failing tests
- [x] `scripts/update_data.py`
- [x] Run once against the real sources and compare figures with the websites (2026-11 data; Sri Lanka matches an earlier separate download)

## Milestone 3: view and coverage logic (VIEW-004, VIEW-005, SDK-001, SDK-004)

- [x] Failing tests, then `state.js` and `coverage.js`

## Milestone 4: page (VIEW-001, VIEW-002, VIEW-003, SDK-002, SDK-003, SDK-005, SCR-001, SCR-002, DATA-001, UI-001)

- [x] SCR-002 change: store and test the unlisted screen share, refresh data
- [x] Failing browser tests
- [x] `index.html`, `render.js`, `style.css`
- [x] Browser tests for the IDs from milestones 2 and 3 that also list UI

## Milestone 5: publishing

- [x] `update.yml`: monthly and manual update, commit, deploy to Pages
- [x] Add the spec check to CI
- [ ] User creates the GitHub repository and enables Pages; push only when asked
- [ ] Manual checks from the test spec

## Final checks

- [ ] Tests for new and changed IDs pass
- [ ] Verify command and spec check pass
- [ ] Checked on a device, if behavior or UI changed
- [ ] Three spec files match what was built
