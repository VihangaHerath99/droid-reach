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
- A failed or changed source keeps the last good data and makes the job fail
- No trustworthy hardware (RAM) usage data was found
- No keys, private data or employer data in the repository

## Spec and setup

- [x] Interview: users, core flows, data, offline behavior, target devices, out of scope
- [ ] Draft `docs/spec/requirements.md` and get approval
- [ ] Ask about technical constraints, draft `docs/spec/technical-design.md` and get approval
- [ ] Draft `docs/spec/test-spec.md` and get approval
- [ ] Copy `scripts/check_spec_ids.py`
- [ ] Add spec rules to `AGENTS.md`; import it from `CLAUDE.md`
- [ ] Add the build plan here, by milestone, and get approval

## Final checks

- [ ] Tests for new and changed IDs pass
- [ ] Verify command and spec check pass
- [ ] Checked on a device, if behavior or UI changed
- [ ] Three spec files match what was built
