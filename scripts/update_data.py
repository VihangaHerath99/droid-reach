"""Download Android version and screen data and write site/data/*.json.

Exit code: 0 everything updated, 2 one source failed and the other updated, 1 nothing updated.
"""
import csv
import http.client
import io
import json
import os
import re
import sys
import tempfile
import time
import urllib.request
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlencode

UPDATED, NOTHING_UPDATED, PARTLY_UPDATED = 0, 1, 2

GOOGLE_URL = "https://dl.google.com/android/studio/metadata/distributions.json"
STATCOUNTER_URL = "https://gs.statcounter.com/chart.php"
DATA_DIR = Path(__file__).resolve().parents[1] / "site" / "data"
PAUSE, ATTEMPTS = 2, 3

# The regions the page offers: Worldwide and 20 countries.
REGIONS = [
    ("ww", "Worldwide"), ("BR", "Brazil"), ("CN", "China"), ("FR", "France"), ("DE", "Germany"), ("IN", "India"),
    ("ID", "Indonesia"), ("IR", "Iran"), ("IT", "Italy"), ("JP", "Japan"), ("MX", "Mexico"), ("PH", "Philippines"),
    ("RU", "Russia"), ("KR", "South Korea"), ("ES", "Spain"), ("LK", "Sri Lanka"), ("TH", "Thailand"),
    ("TR", "Turkey"), ("GB", "United Kingdom"), ("US", "United States"), ("VN", "Vietnam"),
]
DEVICES = [("phone", "Mobile"), ("tablet", "Tablet")]

API_LEVELS = {
    "2.3": 10, "4.0": 15, "4.1": 16, "4.2": 17, "4.3": 18, "4.4": 19, "5.0": 21, "5.1": 22, "6.0": 23,
    "7.0": 24, "7.1": 25, "8.0": 26, "8.1": 27, "9.0": 28, "10": 29, "11": 30, "12": 31, "12.1": 32,
    "13": 33, "14": 34, "15": 35, "16": 36, "17": 37,
}
VERSION_NAMES = {api: name.removesuffix(".0") for name, api in API_LEVELS.items()}
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
ERRORS = (OSError, http.client.HTTPException, ValueError, KeyError, TypeError, csv.Error)


def previous_month(today):
    return (today.year - 1, 12) if today.month == 1 else (today.year, today.month - 1)


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "droid-reach-updater"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def fetch_with_retries(url, fetch, pause):
    for attempt in range(1, ATTEMPTS + 1):
        try:
            body = fetch(url)
            pause(PAUSE)
            return body
        except (OSError, http.client.HTTPException):
            if attempt == ATTEMPTS:
                raise
            pause(PAUSE * 5 * attempt)


def check_total(total, expected, what):
    if not expected * 0.98 <= total <= expected * 1.02:
        raise ValueError(f"{what}: shares add up to {total}, expected about {expected}")


def parse_csv(body, label, month):
    """Return [(name, share)] from a StatCounter CSV, checking that it is the month asked for."""
    rows = list(csv.reader(io.StringIO(body.decode("utf-8-sig"))))
    if not rows or len(rows[0]) != 2 or rows[0][0] != label:
        raise ValueError(f"unexpected header, wanted {label!r}")
    found = re.search(r"\((\w+) (\d{4})\)", rows[0][1])
    name = found[1][:3].lower() if found else ""
    if name not in MONTHS or (int(found[2]), MONTHS.index(name) + 1) != month:
        raise ValueError(f"wrong period: {rows[0][1]!r}")
    result = [(key, float(value)) for key, value in (row for row in rows[1:] if row)]
    if result:
        check_total(sum(share for _, share in result), 100, label)
    return result


def api_level(name):
    """API level for a StatCounter version label such as "8.1 Oreo" or "16.0"; None if unknown."""
    number = name.split(" ")[0]
    if number in API_LEVELS:
        return API_LEVELS[number]
    major = number.split(".")[0]
    # From Android 10 a minor release counts as its major one, which never overstates coverage.
    return API_LEVELS.get(major) if major.isdigit() and int(major) >= 10 else None


def versions_from(rows):
    if not rows:
        return None, None
    shares, other = {}, 0.0
    for name, share in rows:
        api = api_level(name)
        if api is None:
            other += share
        else:
            shares[api] = shares.get(api, 0.0) + share
    versions = [{"version": VERSION_NAMES[api], "api": api, "share": round(shares[api], 2)}
                for api in sorted(shares, reverse=True)]
    return versions, round(other, 2)


def screens_from(rows):
    screens = [{"size": size, "share": share} for size, share in rows if re.fullmatch(r"\d+x\d+", size)]
    if not screens:
        return None, None
    other = sum(share for size, share in rows if not re.fullmatch(r"\d+x\d+", size))
    return sorted(screens, key=lambda s: s["share"], reverse=True), round(other, 2)


def statcounter_url(region, device, stat, month):
    year, number = month
    stamp, dashed = f"{year}{number:02}", f"{year}-{number:02}"
    return STATCOUNTER_URL + "?" + urlencode({
        "device": device, "device_hidden": device.lower(), "statType_hidden": stat, "region_hidden": region,
        "granularity": "monthly", "fromInt": stamp, "toInt": stamp, "fromMonthYear": dashed,
        "toMonthYear": dashed, "csv": 1,
    })


def statcounter_files(month, fetch, pause):
    period = f"{month[0]}-{month[1]:02}"
    files = {"index.json": {"period": period, "regions": [{"code": c, "name": n} for c, n in REGIONS]}}
    for code, country in REGIONS:
        region = {"period": period}
        for device, parameter in DEVICES:
            def get(stat, label, device_name=parameter, region_code=code):
                url = statcounter_url(region_code, device_name, stat, month)
                return parse_csv(fetch_with_retries(url, fetch, pause), label, month)

            versions, other = versions_from(get("android_version", "Android Version"))
            screens, screens_other = screens_from(get("resolution", "Screen Resolution"))
            if code == "ww" and (versions is None or screens is None):
                raise ValueError(f"no Worldwide {device} data")
            region[device] = {"versions": versions, "other": other, "screens": screens, "screensOther": screens_other}
        files[f"sc/{code}.json"] = region
        print(f"StatCounter: {country} done", flush=True)
    return files


def google_files(fetch, pause):
    entries = json.loads(fetch_with_retries(GOOGLE_URL, fetch, pause))
    versions = [{"version": str(e["version"]), "api": int(e["apiLevel"]),
                 "share": round(e["distributionPercentage"] * 100, 2)} for e in entries]
    check_total(sum(v["share"] for v in versions), 100, "Google")
    for block in (b for e in entries for b in e["descriptionBlocks"]):
        found = re.search(r"Last updated: (\w+ \d{1,2}, \d{4})", block.get("body", ""))
        if found:
            updated = datetime.strptime(found[1], "%B %d, %Y").date().isoformat()
            versions.sort(key=lambda v: v["api"], reverse=True)
            return {"google.json": {"updated": updated, "source": GOOGLE_URL, "versions": versions}}
    raise ValueError("Google: no 'Last updated' date")


def publish(files, data_dir):
    """Write all files to a temporary folder first, then move them into place."""
    data_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=data_dir, prefix=".tmp-") as temporary:
        staging = Path(temporary)
        for name, content in files.items():
            path = staging / name
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps(content, indent=1) + "\n", encoding="utf-8")
        if (staging / "sc").is_dir():
            # Swap the whole folder, so removed regions do not stay behind.
            if (data_dir / "sc").exists():
                os.replace(data_dir / "sc", staging / "old-sc")
            os.replace(staging / "sc", data_dir / "sc")
        for name in files:
            if "/" not in name:
                os.replace(staging / name, data_dir / name)


def update(data_dir=DATA_DIR, fetch=download, today=None, pause=time.sleep):
    month = previous_month(today or date.today())
    sources = {"Google": lambda: google_files(fetch, pause),
               "StatCounter": lambda: statcounter_files(month, fetch, pause)}
    updated = 0
    for name, build in sources.items():
        try:
            publish(build(), Path(data_dir))
            updated += 1
        except ERRORS as error:
            print(f"error: {name} not updated: {error}", file=sys.stderr, flush=True)
    return {len(sources): UPDATED, 0: NOTHING_UPDATED}.get(updated, PARTLY_UPDATED)


if __name__ == "__main__":
    sys.exit(update())
