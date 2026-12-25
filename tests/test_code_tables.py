"""The tables of the library must match the device files."""

import pathlib
import sys

ROOT = pathlib.Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_code_tables as tables  # noqa: E402


def test_up_to_date():
    """If this fails, run python3 tools/build_code_tables.py."""
    for name, text in tables.pages().items():
        assert (ROOT / "docs" / name).read_text(encoding="utf-8") == text, name


def test_totals_of_the_readme():
    """The README says how many files there are of each type."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    totals = {kind: len(rows) for kind, rows in tables.load().items()}
    assert f"The library has {sum(totals.values())}" in readme
    assert f": {sum(totals.values())} device files" in readme
    for kind, (_, name) in tables.KINDS.items():
        assert f"(docs/{name}) ({totals[kind]})" in readme


def test_protocols():
    """Known files of each family."""
    found = {
        f"{kind}/{row['code']}": row["protocol"]
        for kind, rows in tables.load().items()
        for row in rows
    }
    for name, protocol in {
        "climate/1000": "Gree",
        "climate/1100": "Daikin",
        "climate/9344": "Gree",
        "climate/9345": "Whirlpool / Hisense",
        "media_player/1000": "RC5",
        "media_player/1002": "RC6",
        "media_player/1680": "NEC",
        "media_player/3074": "Sony",
        "fan/1000": "Radio",
        "fan/1080": "Radio",
        "fan/1040": "Symphony",
    }.items():
        assert found[name] == protocol, name
