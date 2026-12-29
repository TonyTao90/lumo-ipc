"""Validate data/topics.json via collector/check_topics.py (user-supplied).

Topics maintenance rules (2026-12-29, see AGENTS.md): only edit
data/topics.json; weekly source check, update checked_at only when steps
changed; manual:true topics are never auto-rewritten (open an Issue if the
source changed); steps only from official pages, missing rows are omitted,
never speculated; image only real screenshots from the source page, not
downloaded, empty string when none, wide=true for multi-screen images;
each topic >=3 brands with >=2 pictured; each step Chinese <=20 chars.
The pipeline never clears or rewrites data/topics.json; on check failure it
restores the previous version and commits other data normally.
"""
import json
from pathlib import Path

from check_topics import check

ROOT = Path(__file__).resolve().parent.parent


def validate_topics(path=None):
    path = Path(path) if path else ROOT / "data" / "topics.json"
    if not path.exists():
        return {"topics": 0}, ["topics.json missing"]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        return {"topics": 0}, [f"topics.json unreadable: {error}"]
    errors = check(data)
    items = data.get("items", []) if isinstance(data, dict) else []
    return {"topics": len(items),
            "ids": [t.get("id") for t in items if isinstance(t, dict)]}, errors


if __name__ == "__main__":
    rep, errs = validate_topics()
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    if errs:
        raise SystemExit("TOPICS VALIDATION FAILED: " + "; ".join(errs))
    print(f"✓ {rep['topics']} 个专题通过")
