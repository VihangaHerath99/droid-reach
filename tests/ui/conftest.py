import json
import shutil
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

import update_data as ud

SITE = Path(__file__).parents[2] / "site"


def versions(*items):
    return [{"version": name, "api": api, "share": share} for name, api, share in items]


def figures(version_list, other, screens, screens_other):
    return {
        "versions": version_list,
        "other": other,
        "screens": [{"size": size, "share": share} for size, share in screens] if screens else None,
        "screensOther": screens_other,
    }


WW_PHONE = figures(versions(("17", 37, 10), ("16", 36, 40), ("12", 31, 30), ("5.0", 21, 20)), 0,
                   [("414x896", 30), ("360x800", 20)], 50)
WW_TABLET = figures(versions(("14", 34, 100)), 0, [("1280x800", 60)], 40)
LK_PHONE = figures(versions(("16", 36, 50), ("13", 33, 25.5), ("8.1", 27, 14.5)), 10,
                   [("360x806", 45), ("384x832", 15)], 40)
LK_TABLET = figures(versions(("11", 30, 80), ("7.0", 24, 20)), 0, [("601x1007", 70)], 30)
NO_DATA = figures(None, None, None, None)
GOOGLE = {
    "updated": "2026-10-01",
    "source": ud.GOOGLE_URL,
    "versions": versions(("17", 37, 1), ("16", 36, 25), ("13", 33, 30), ("10", 29, 24), ("7.0", 24, 20)),
}


def write_sample_data(data):
    (data / "sc").mkdir(parents=True)
    regions = [{"code": code, "name": name} for code, name in ud.REGIONS]
    (data / "index.json").write_text(json.dumps({"period": "2026-11", "regions": regions}))
    (data / "google.json").write_text(json.dumps(GOOGLE))
    for code, _ in ud.REGIONS:
        phone = LK_PHONE if code == "LK" else WW_PHONE
        tablet = {"LK": LK_TABLET, "US": NO_DATA}.get(code, WW_TABLET)
        content = {"period": "2026-11", "phone": phone, "tablet": tablet}
        (data / "sc" / f"{code}.json").write_text(json.dumps(content))


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope="session")
def site_url(tmp_path_factory):
    """The real page files with sample data, served locally."""
    root = tmp_path_factory.mktemp("site")
    shutil.copytree(SITE, root, ignore=shutil.ignore_patterns("data"), dirs_exist_ok=True)
    write_sample_data(root / "data")
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=root))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/"
    server.shutdown()


@pytest.fixture(autouse=True)
def no_script_errors(page):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    yield
    assert errors == []


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    """Use the installed Brave; fall back to Playwright's Chromium where there is none (CI)."""
    brave = shutil.which("brave-browser")
    return {**browser_type_launch_args, **({"executable_path": brave} if brave else {})}
