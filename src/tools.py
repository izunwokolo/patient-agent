import json
from datetime import datetime
from pathlib import Path

RECORDS = json.loads((Path(__file__).parent.parent / "data" / "records.json").read_text())

def _parse(d):
    return datetime.strptime(d, "%Y-%m-%d")

def search_records(query: str) -> dict:
    """Keyword search across record text, type, and provider."""
    if not query or not query.strip():
        return {"error": "query must be a non-empty string"}
    words = query.lower().split()
    hits = [r for r in RECORDS
            if any(w in (r["text"] + " " + r["type"] + " " + (r.get("provider") or "")).lower() for w in words)]
    return {"query": query, "count": len(hits), "records": hits}

def build_timeline(start_date: str = None, end_date: str = None, record_type: str = None) -> dict:
    """Sort dated records chronologically. Undated records are reported separately."""
    try:
        start = _parse(start_date) if start_date else None
        end = _parse(end_date) if end_date else None
    except ValueError:
        return {"error": "dates must be formatted YYYY-MM-DD"}
    pool = [r for r in RECORDS if not record_type or r["type"] == record_type]
    dated = [r for r in pool if r["date"]]
    undated = [r for r in pool if not r["date"]]
    if start: dated = [r for r in dated if _parse(r["date"]) >= start]
    if end:   dated = [r for r in dated if _parse(r["date"]) <= end]
    dated.sort(key=lambda r: _parse(r["date"]))
    return {"timeline": dated, "undated_records": undated}

def review_medications() -> dict:
    """Return medication list; flag conflicting doses and missing fields."""
    meds = [r for r in RECORDS if r["type"] == "medication"]
    by_name = {}
    for m in meds:
        by_name.setdefault(m["med_name"], []).append(m)
    issues = []
    for name, entries in by_name.items():
        doses = {e["dose"] for e in entries if e["dose"]}
        if len(doses) > 1:
            issues.append({"medication": name, "issue": "conflicting doses",
                           "doses": sorted(doses), "record_ids": [e["id"] for e in entries]})
        for e in entries:
            for field in ("dose", "frequency"):
                if not e.get(field):
                    issues.append({"medication": name, "issue": f"missing {field}", "record_id": e["id"]})
            if not e["date"]:
                issues.append({"medication": name, "issue": "missing date", "record_id": e["id"]})
    return {"medications": meds, "issues": issues}

TOOL_FUNCTIONS = {
    "search_records": search_records,
    "build_timeline": build_timeline,
    "review_medications": review_medications,
}