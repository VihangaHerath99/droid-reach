import re

import pytest
from playwright.sync_api import expect

COUNTRIES = [
    "Worldwide", "Brazil", "China", "France", "Germany", "India", "Indonesia", "Iran", "Italy", "Japan", "Mexico",
    "Philippines", "Russia", "South Korea", "Spain", "Sri Lanka", "Thailand", "Turkey", "United Kingdom",
    "United States", "Vietnam",
]


@pytest.fixture
def show(page, site_url):
    def open_page(query=""):
        page.goto(site_url + query)
        expect(page.locator("html")).to_have_attribute("data-ready", "true")

    return open_page


def part(page, name):
    return page.get_by_test_id(name)


def expect_choices(page, region, device, min_sdk):
    expect(page.get_by_label("Country")).to_have_value(region)
    expect(page.get_by_label(device)).to_be_checked()
    expect(page.get_by_label("minSdk")).to_have_value(str(min_sdk))


def test_VIEW_001_starts_on_worldwide_phones(page, show):
    show()
    expect_choices(page, "ww", "Phone", 24)
    expect(part(page, "screens")).to_contain_text("414x896")


def test_VIEW_002_offers_worldwide_and_the_20_countries(page, show):
    show()
    assert page.get_by_label("Country").locator("option").all_inner_texts() == COUNTRIES


def test_VIEW_002_choosing_a_country_changes_versions_and_screens(page, show):
    show()
    page.get_by_label("Country").select_option("LK")
    expect(part(page, "versions-statcounter")).to_contain_text("25.5%")
    expect(part(page, "screens")).to_contain_text("360x806")
    expect(part(page, "screens")).not_to_contain_text("414x896")


def test_VIEW_003_tablet_changes_statcounter_only(page, show):
    show("?region=LK")
    google = part(page, "coverage-google").inner_text()
    page.get_by_label("Tablet").check()
    expect(part(page, "screens")).to_contain_text("601x1007")
    expect(part(page, "versions-statcounter")).to_contain_text("80.0%")
    assert part(page, "coverage-google").inner_text() == google
    page.get_by_label("Phone").check()
    expect(part(page, "screens")).to_contain_text("360x806")


def test_VIEW_004_the_link_restores_the_choices(page, show):
    show()
    page.get_by_label("Country").select_option("LK")
    page.get_by_label("Tablet").check()
    page.get_by_label("minSdk").select_option("29")
    expect(page).to_have_url(re.compile(r"\?region=LK&device=tablet&minSdk=29$"))
    page.goto(page.url)
    expect_choices(page, "LK", "Tablet", 29)


def test_VIEW_005_unknown_choices_fall_back_to_defaults(page, show):
    show("?region=ZZ&device=tv&minSdk=%3Cimg%3E")
    expect_choices(page, "ww", "Phone", 24)
    expect(part(page, "coverage-statcounter")).to_contain_text("80.0%")


def test_VIEW_005_valid_choices_are_kept(page, show):
    show("?region=ZZ&device=tablet&minSdk=29")
    expect_choices(page, "ww", "Tablet", 29)


@pytest.mark.parametrize(("level", "share"), [(21, "90.0%"), (37, "0.0%"), (33, "75.5%")])
def test_SDK_001_shows_the_share_at_or_above_minSdk(page, show, level, share):
    show("?region=LK")
    page.get_by_label("minSdk").select_option(str(level))
    expect(part(page, "coverage-statcounter")).to_contain_text(share)


def test_SDK_002_country_shows_both_sources_separately(page, show):
    show("?region=LK&minSdk=33")
    statcounter, google = part(page, "coverage-statcounter"), part(page, "coverage-google")
    expect(statcounter).to_contain_text("StatCounter")
    expect(statcounter).to_contain_text("Sri Lanka")
    expect(statcounter).to_contain_text("75.5%")
    expect(google).to_contain_text("Google")
    expect(google).to_contain_text("Global")
    expect(google).to_contain_text("56.0%")
    expect(page.locator("body")).not_to_contain_text("65.8%")


def test_SDK_003_worldwide_shows_both_sources(page, show):
    show("?minSdk=33")
    expect(part(page, "coverage-statcounter")).to_contain_text("Worldwide")
    expect(part(page, "coverage-statcounter")).to_contain_text("50.0%")
    expect(part(page, "coverage-google")).to_contain_text("56.0%")


def test_SDK_004_unclassified_share_is_stated(page, show):
    show("?region=LK&minSdk=21")
    expect(part(page, "coverage-statcounter")).to_contain_text("90.0%")
    expect(part(page, "coverage-statcounter")).to_contain_text("10.0% could not be matched to an API level")


def test_SDK_005_lists_each_version_per_source(page, show):
    show("?region=LK&minSdk=33")
    rows = part(page, "versions-statcounter").locator("tbody tr")
    expect(rows).to_have_count(3)
    expect(rows.nth(0)).to_have_text(re.compile(r"Android 16\s*36\s*50\.0%\s*Yes"))
    expect(rows.nth(2)).to_have_text(re.compile(r"Android 8\.1\s*27\s*14\.5%\s*No"))
    expect(part(page, "versions-google").locator("tbody tr")).to_have_count(5)


def test_SCR_001_lists_sizes_most_common_first(page, show):
    show("?region=LK")
    rows = part(page, "screens").locator("tbody tr")
    expect(rows).to_have_count(2)
    expect(rows.nth(0)).to_have_text(re.compile(r"360x806\s*45\.0%"))
    expect(rows.nth(1)).to_have_text(re.compile(r"384x832\s*15\.0%"))


def test_SCR_002_explains_the_sizes_and_unlisted_share(page, show):
    show("?region=LK")
    expect(part(page, "screens")).to_contain_text("reported by browsers, not physical pixels")
    expect(part(page, "screens")).to_contain_text("40.0% is not listed individually")


@pytest.mark.parametrize(
    ("name", "link", "period"),
    [
        ("coverage-statcounter", "gs.statcounter.com/android-version-market-share", "November 2026"),
        ("coverage-google", "distributions.json", "October 1, 2026"),
        ("versions-statcounter", "gs.statcounter.com/android-version-market-share", "November 2026"),
        ("versions-google", "distributions.json", "October 1, 2026"),
        ("screens", "gs.statcounter.com/screen-resolution-stats", "November 2026"),
    ],
)
def test_DATA_001_every_figure_has_source_link_and_period(page, show, name, link, period):
    show("?region=LK")
    expect(part(page, name).locator(f'a[href*="{link}"]')).to_be_visible()
    expect(part(page, name)).to_contain_text(period)


def test_DATA_001_credits_the_statcounter_licence(page, show):
    show()
    expect(page.locator('footer a[href="https://creativecommons.org/licenses/by-sa/3.0/"]')).to_be_visible()


def test_DATA_003_no_data_is_said_not_shown_as_zero(page, show):
    show("?region=US")
    page.get_by_label("Tablet").check()
    for name in ("coverage-statcounter", "versions-statcounter", "screens"):
        expect(part(page, name)).to_contain_text("no data")
        expect(part(page, name)).not_to_contain_text("%")


def test_DATA_003_missing_google_data_is_said(page, show):
    page.route("**/data/google.json", lambda route: route.fulfill(status=404))
    show()
    expect(part(page, "coverage-google")).to_contain_text("no data")
    expect(part(page, "coverage-statcounter")).to_contain_text("80.0%")


@pytest.mark.parametrize("width", [360, 1280])
def test_UI_001_fits_the_width(page, show, width):
    page.set_viewport_size({"width": width, "height": 800})
    show("?region=GB&device=phone")
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
    for label in ("Country", "Phone", "Tablet", "minSdk"):
        expect(page.get_by_label(label)).to_be_in_viewport()
