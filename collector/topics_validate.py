"""Validate data/topics.json （怎么做 5 专题 × 5 品牌）。

Rules: same task across brands; 添加摄像机 split direct/via_hub;
steps/screenshots only from official source pages; missing = 未找到.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_TOPICS = ["add_camera", "events", "offline", "storage", "sharing"]
EXPECTED_BRANDS = ["eufy", "aosu", "Reolink", "Tapo", "Arlo"]


def validate_topics(path=None):
    path = Path(path) if path else ROOT / "data" / "topics.json"
    errors, report = [], {}
    if not path.exists():
        return {"topics": 0}, ["topics.json missing"]
    data = json.loads(path.read_text(encoding="utf-8"))
    topics = {t.get("id"): t for t in data.get("topics", [])}
    for tid in EXPECTED_TOPICS:
        if tid not in topics:
            errors.append(f"topic missing: {tid}")
            continue
        entries = topics[tid].get("brands", [])
        report[tid] = {}
        for brand in EXPECTED_BRANDS:
            paths = ["direct", "via_hub"] if tid == "add_camera" else [None]
            for p in paths:
                match = [e for e in entries if e.get("brand") == brand and e.get("path") == p]
                key = f"{brand}({p})" if p else brand
                if len(match) != 1:
                    errors.append(f"{tid}/{key}: expected 1 entry, got {len(match)}")
                    continue
                e = match[0]
                report[tid][key] = {"found": bool(e.get("found")),
                                    "screenshots": len(e.get("screenshots") or [])}
                if e.get("found"):
                    if not e.get("steps_zh") or e["steps_zh"] == ["未找到"]:
                        errors.append(f"{tid}/{key}: found but steps_zh empty/未找到")
                    if not e.get("source_urls"):
                        errors.append(f"{tid}/{key}: found but no source_urls")
                else:
                    if e.get("steps_zh") != ["未找到"]:
                        errors.append(f"{tid}/{key}: not found must have steps_zh=[未找到]")
                for s in e.get("screenshots") or []:
                    if s.get("source_url") not in (e.get("source_urls") or []):
                        errors.append(f"{tid}/{key}: screenshot source not in source_urls")
                if not e.get("screenshots") and e.get("screenshot_note") != "未找到":
                    errors.append(f"{tid}/{key}: no screenshots must note 未找到")
    return report, errors


if __name__ == "__main__":
    rep, errs = validate_topics()
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    if errs:
        raise SystemExit("TOPICS VALIDATION FAILED: " + "; ".join(errs))
    print("topics OK")
