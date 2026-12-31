import json
from datetime import date
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

import update_data as ud

SAMPLES = Path(__file__).parent / "samples"
TODAY = date(2026, 12, 31)


def sample(name):
    return (SAMPLES / name).read_bytes()


class FakeSources:
    """Serves the samples. `change(url, body)` may alter a response or raise."""

    def __init__(self, change=None):
        self.urls = []
        self.change = change

    def __call__(self, url):
        self.urls.append(url)
        if url == ud.GOOGLE_URL:
            body = sample("google.json")
        else:
            kind = parse_qs(urlsplit(url).query)["statType_hidden"][0]
            body = sample("screens.csv" if kind == "resolution" else "versions.csv")
        return self.change(url, body) if self.change else body


def run(data_dir, fetch, today=TODAY):
    return ud.update(data_dir, fetch=fetch, today=today, pause=lambda seconds: None)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def snapshot(data_dir):
    return {p.relative_to(data_dir).as_posix(): p.read_bytes() for p in data_dir.rglob("*") if p.is_file()}


def empty_response(url):
    return sample("empty_screens.csv" if "statType_hidden=resolution" in url else "empty.csv")


def is_google(url):
    return url == ud.GOOGLE_URL


def mark_old(data_dir):
    for path in data_dir.rglob("*.json"):
        path.write_text('{"old": true}', encoding="utf-8")
    return snapshot(data_dir)


@pytest.mark.parametrize(
    ("today", "expected"),
    [(date(2026, 12, 15), (2026, 11)), (date(2027, 1, 5), (2026, 12)), (date(2027, 3, 1), (2027, 2))],
)
def test_DATA_002_previous_full_month(today, expected):
    assert ud.previous_month(today) == expected


def test_DATA_002_requests_and_stores_the_previous_month(tmp_path):
    fetch = FakeSources()
    run(tmp_path, fetch)
    queries = [parse_qs(urlsplit(u).query) for u in fetch.urls if not is_google(u)]
    assert {(q["fromInt"][0], q["toInt"][0]) for q in queries} == {("202611", "202611")}
    assert read(tmp_path / "index.json")["period"] == "2026-11"
    assert read(tmp_path / "sc" / "LK.json")["period"] == "2026-11"


@pytest.mark.parametrize("label", ["June 2026", "Sept 2026"])
def test_DATA_002_accepts_statcounter_month_names(label):
    month = 6 if label.startswith("June") else 9
    text = f'"Android Version","Market Share Perc. ({label})"\n"16.0",100\n'
    assert ud.parse_csv(text.encode(), "Android Version", (2026, month)) == [("16.0", 100.0)]


def test_DATA_003_empty_response_is_stored_as_no_data(tmp_path):
    def change(url, body):
        return empty_response(url) if "region_hidden=LK" in url and "device=Tablet" in url else body

    assert run(tmp_path, FakeSources(change)) == ud.UPDATED
    tablet = read(tmp_path / "sc" / "LK.json")["tablet"]
    assert tablet == {"versions": None, "other": None, "screens": None, "screensOther": None}
    assert read(tmp_path / "sc" / "LK.json")["phone"]["versions"]


def test_DATA_004_writes_the_published_data(tmp_path):
    fetch = FakeSources()
    assert run(tmp_path, fetch) == ud.UPDATED
    assert sum(not is_google(u) for u in fetch.urls) == 84
    index = read(tmp_path / "index.json")
    assert len(index["regions"]) == 21
    assert index["regions"][0] == {"code": "ww", "name": "Worldwide"}
    assert {p.stem for p in (tmp_path / "sc").iterdir()} == {r["code"] for r in index["regions"]}

    phone = read(tmp_path / "sc" / "ww.json")["phone"]
    assert phone["versions"][0] == {"version": "17", "api": 37, "share": 11.26}
    by_api = {v["api"]: v for v in phone["versions"]}
    assert by_api[31] == {"version": "12", "api": 31, "share": 7.12}  # 12.0, 12.3 and 12.4
    assert by_api[27]["version"] == "8.1"
    assert phone["other"] == 0.06  # "Other" and 26.1, which is not an Android release
    assert phone["screens"][0] == {"size": "414x896", "share": 12.3}
    assert all(s["size"] != "Other" for s in phone["screens"])


def test_SCR_002_unlisted_screen_share_is_stored(tmp_path):
    run(tmp_path, FakeSources())
    assert read(tmp_path / "sc" / "ww.json")["phone"]["screensOther"] == 37.05

    google = read(tmp_path / "google.json")
    assert google["updated"] == "2026-10-01"
    assert google["source"] == ud.GOOGLE_URL
    assert {"version": "16", "api": 36, "share": 25.4} in google["versions"]


def test_DATA_004_new_data_replaces_old_and_same_data_changes_nothing(tmp_path):
    run(tmp_path, FakeSources())
    first = snapshot(tmp_path)
    mark_old(tmp_path)
    run(tmp_path, FakeSources())
    assert snapshot(tmp_path) == first
    run(tmp_path, FakeSources())
    assert snapshot(tmp_path) == first


def unreachable(url, body):
    raise OSError("unreachable")


BROKEN_STATCOUNTER = {
    "unreachable": unreachable,
    "wrong header": lambda url, body: body.replace(b"Android Version", b"Version").replace(b"Screen Resolution", b"S"),
    "other month": lambda url, body: body.replace(b"Nov 2026", b"Dec 2026"),
    "implausible total": lambda url, body: body + b'"15.0",40\n',
    "not a number": lambda url, body: body + b'"15.0",abc\n',
    "not CSV": lambda url, body: b"<html>blocked</html>",
}


@pytest.mark.parametrize("problem", BROKEN_STATCOUNTER)
def test_DATA_005_statcounter_failure_keeps_old_files_and_updates_google(tmp_path, problem):
    run(tmp_path, FakeSources())
    old = mark_old(tmp_path)

    def change(url, body):
        return body if is_google(url) else BROKEN_STATCOUNTER[problem](url, body)

    assert run(tmp_path, FakeSources(change)) == ud.PARTLY_UPDATED
    new = snapshot(tmp_path)
    assert new.pop("google.json") != old.pop("google.json")
    assert new == old


def test_DATA_005_failure_on_the_last_request_keeps_all_statcounter_files(tmp_path):
    run(tmp_path, FakeSources())
    old = mark_old(tmp_path)

    def change(url, body):
        if "region_hidden=VN" in url and "device=Tablet" in url and "resolution" in url:
            raise OSError("unreachable")
        return body

    assert run(tmp_path, FakeSources(change)) == ud.PARTLY_UPDATED
    new = snapshot(tmp_path)
    del new["google.json"], old["google.json"]
    assert new == old


def test_DATA_005_empty_worldwide_data_is_a_failure(tmp_path):
    def change(url, body):
        return empty_response(url) if "region_hidden=ww" in url else body

    assert run(tmp_path, FakeSources(change)) == ud.PARTLY_UPDATED
    assert not (tmp_path / "sc").exists()


@pytest.mark.parametrize(
    "broken",
    [b"not json", b"[]", b'[{"apiLevel": 36}]', b'{"a": 1}', None],
)
def test_DATA_005_google_failure_keeps_old_file_and_updates_statcounter(tmp_path, broken):
    run(tmp_path, FakeSources())
    old = mark_old(tmp_path)

    def change(url, body):
        if not is_google(url):
            return body
        if broken is None:
            raise OSError("unreachable")
        return broken

    assert run(tmp_path, FakeSources(change)) == ud.PARTLY_UPDATED
    new = snapshot(tmp_path)
    assert new["google.json"] == old["google.json"]
    assert new["sc/ww.json"] != old["sc/ww.json"]


def test_DATA_005_both_fail_changes_nothing(tmp_path):
    run(tmp_path, FakeSources())
    old = mark_old(tmp_path)
    assert run(tmp_path, FakeSources(unreachable)) == ud.NOTHING_UPDATED
    assert snapshot(tmp_path) == old


def test_DATA_005_retries_a_passing_error(tmp_path):
    failed = set()

    def change(url, body):
        if url not in failed:
            failed.add(url)
            raise OSError("try again")
        return body

    assert run(tmp_path, FakeSources(change)) == ud.UPDATED


def test_DATA_005_exit_codes_differ():
    assert len({ud.UPDATED, ud.PARTLY_UPDATED, ud.NOTHING_UPDATED}) == 3
    assert ud.UPDATED == 0


@pytest.mark.parametrize(
    ("label", "api"),
    [("8.1 Oreo", 27), ("9.0 Pie", 28), ("10.0", 29), ("12.1", 32), ("12.3", 31), ("4.4 KitKat", 19)],
)
def test_SDK_001_version_labels_map_to_api_levels(label, api):
    assert ud.api_level(label) == api


def test_SDK_004_other_and_unknown_versions_are_kept_apart():
    rows = [("16.0", 90.0), ("18.0", 4.0), ("26.1", 3.0), ("Other", 3.0)]
    versions, other = ud.versions_from(rows)
    assert versions == [{"version": "16", "api": 36, "share": 90.0}]
    assert other == 10.0
