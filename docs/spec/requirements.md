# Requirements

## Overview
A free web dashboard that helps Android developers choose a `minSdk` and decide which devices to target. It shows Android version share and screen sizes, worldwide or by country, on desktop and mobile browsers.

## View selection

### VIEW-001: Default view
Given a visitor opens the dashboard without choices in the link, when it loads, then it shows Worldwide phone figures.

### VIEW-002: Country choice
Given the dashboard is open, when the visitor picks Worldwide or one of these 20 countries, then the version and screen figures change to that choice: Brazil, China, France, Germany, India, Indonesia, Iran, Italy, Japan, Mexico, Philippines, Russia, South Korea, Spain, Sri Lanka, Thailand, Turkey, United Kingdom, United States, Vietnam.

### VIEW-003: Phone or tablet
Given the dashboard is open, when the visitor switches between phone and tablet, then the StatCounter figures change to that device type.

### VIEW-004: Shareable link
Given the visitor has chosen a country, device type or `minSdk`, when the page link is opened again, then the same choices are shown.

### VIEW-005: Unknown choice in the link
Given a link with a country, device type or `minSdk` that does not exist, when it is opened, then the default is used for that choice and the rest of the page works.

## minSdk coverage

### SDK-001: Coverage for a minSdk
Given figures are shown, when the visitor picks a `minSdk`, then the dashboard shows the share of devices running that API level or higher.

### SDK-002: Two sources for a country
Given a country is selected, when coverage is shown, then the StatCounter figure for that country and Google's global figure appear side by side, each labelled, and are never combined.

### SDK-003: Worldwide
Given Worldwide is selected, when coverage is shown, then the StatCounter worldwide figure and Google's figure appear side by side, each labelled.

### SDK-004: Unclassified share
Given StatCounter reports share that cannot be assigned to an API level, when coverage is shown, then that share is not counted as covered and its size is stated.

### SDK-005: Version breakdown
Given figures are shown, when the visitor views the versions, then each Android version is listed with its API level and share, per source.

## Screen sizes

### SCR-001: Common screen sizes
Given a country and device type, when the visitor views screen sizes, then the most common resolutions are listed with their share.

### SCR-002: Meaning of the sizes
Given screen sizes are shown, when the visitor reads them, then the page states that they are sizes reported by browsers, not physical pixels, and shows the share not listed individually.

## Data and trust

### DATA-001: Source and date
Given any figure is shown, when the visitor reads it, then its source, a link to that source and the period it covers are visible with it.

### DATA-002: Period
Given StatCounter figures are shown, then they cover the last full month available.

### DATA-003: Missing data
Given a source has no data for the chosen country or device type, when the visitor selects it, then the page says so instead of showing zero or another selection's figures.

### DATA-004: Monthly update
Given a source has published new data, when the monthly update runs, then the dashboard shows the new figures without manual edits.

### DATA-005: Failed update
Given a source is unreachable or its format has changed, when the update runs, then the previously published figures stay, and the maintainer is told the update failed.

## Layout

### UI-001: Desktop and mobile
Given a phone-width or desktop-width browser, when the dashboard is used, then all content and controls are usable without horizontal page scrolling.

## Out of scope
- API level features ("what you gain by raising `minSdk`")
- Hardware statistics such as RAM or chipset
- History and trend charts
- Accounts, ads and any monetization
- Offline support

## Retired
