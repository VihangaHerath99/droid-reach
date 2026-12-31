import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize("width", [360, 1280])
def test_smoke_page_loads(page, site_url, width):
    page.set_viewport_size({"width": width, "height": 800})
    page.goto(site_url)
    expect(page.get_by_role("heading", name="Android Dashboard")).to_be_visible()
    expect(page.locator("html")).to_have_attribute("data-ready", "true")
