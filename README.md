# Droid Reach

Which `minSdk` should your app use? Droid Reach shows Android version share and common screen sizes, worldwide and
by country, so you can decide which devices to target.

**Open the dashboard: <https://vihangaherath99.github.io/droid-reach/>**

![The dashboard showing how many devices a minSdk of 29 covers](images/dashboard.png)

## Features

- See the share of devices your `minSdk` reaches (API 21 to 37)
- Compare two sources side by side
- Choose Worldwide or one of 20 countries, including Sri Lanka, India and the United States
- Switch between phone and tablet figures
- Browse the Android version breakdown and common screen sizes
- Share a view: your choices are kept in the page link

## How to read the figures

The two sources measure different things, so their numbers differ. They are never averaged or combined.

| Source | What it measures | Coverage | Updated |
|---|---|---|---|
| [StatCounter Global Stats](https://gs.statcounter.com/) | Web page views | By country, phone or tablet | Monthly |
| [Google's distribution file](https://dl.google.com/android/studio/metadata/distributions.json) | Active devices | Global only | Irregularly |

Use them as a guide, not an exact count of your users. If your app is already published, the figures in Google Play
Console describe your own audience better.

## Limitations

- Screen sizes are those reported by browsers, not physical pixels, and only the most common ones are listed.
- Share that cannot be matched to an Android version is shown separately and never counted as covered.
- There are no hardware figures (such as RAM) and no history charts.

## Development

A static site in plain HTML, CSS and JavaScript, with the data prepared by a Python script.

    site/                    the dashboard and its data
    scripts/update_data.py   downloads the data into site/data/
    tests/                   Python, JavaScript and browser tests

Needs Python 3.12 and Node 20.

    python3 -m venv .venv
    .venv/bin/pip install -r requirements-dev.txt
    .venv/bin/playwright install chromium    # not needed if Brave is installed

Run the tests:

    .venv/bin/ruff check . && .venv/bin/pytest && node --test tests/js/

Run the site at <http://127.0.0.1:8000>:

    python3 -m http.server --bind 127.0.0.1 --directory site 8000

### Publishing

GitHub Actions updates the data on the 5th of each month, runs the tests and deploys `site/` to GitHub Pages.
A push to `main` tests and deploys without downloading. If one source fails, its previous figures stay and the run
is marked failed. GitHub may disable the schedule after 60 days without repository activity.

## Licence

The code is under the [MIT License](LICENSE). That does not cover the source data: StatCounter data and the files
adapted from it stay under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), and Google's figures
remain subject to Google's terms.

This project is not affiliated with Google or StatCounter. Android is a trademark of Google LLC.
