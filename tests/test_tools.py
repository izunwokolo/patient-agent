import sys
from pathlib import Path

# Lets the tests import from src/ no matter where pytest is run from
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from tools import search_records, build_timeline, review_medications


def test_headache_search_finds_all_planted_records():
    ids = {r["id"] for r in search_records("headache")["records"]}
    assert ids == {"R01", "R02", "R05", "R10", "R14"}


def test_empty_query_returns_error():
    assert "error" in search_records("   ")


def test_timeline_is_sorted_and_flags_undated():
    out = build_timeline()
    dates = [r["date"] for r in out["timeline"]]
    assert dates == sorted(dates)
    assert any(r["id"] == "R09" for r in out["undated_records"])


def test_timeline_date_filter():
    out = build_timeline(start_date="2024-01-01")
    assert all(r["date"] >= "2024-01-01" for r in out["timeline"])


def test_bad_date_returns_error():
    assert "error" in build_timeline(start_date="March 2023")


def test_medication_conflict_detected():
    issues = review_medications()["issues"]
    assert any(
        i["issue"] == "conflicting doses" and i["medication"] == "lisinopril"
        for i in issues
    )


def test_missing_dose_and_frequency_detected():
    issues = review_medications()["issues"]
    assert any(i["issue"] == "missing dose" and i["record_id"] == "R11" for i in issues)
    assert any(i["issue"] == "missing frequency" and i["record_id"] == "R15" for i in issues)