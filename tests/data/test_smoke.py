from pathlib import Path

SITE = Path(__file__).parents[2] / "site"


def test_smoke_site_files_exist():
    assert (SITE / "index.html").is_file()
    assert (SITE / "js" / "main.js").is_file()
