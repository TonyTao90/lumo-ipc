#!/usr/bin/env python3
"""One-pass data-quality backfill (schema 1.5.0, acceptance 2026-12-29).

Loads counted+archive from data/, then: dedupe near-duplicates ->
retag themes/concepts (word-boundary) -> reclassify + Chinese analysis ->
freshness split -> optional image-URL validation -> rewrite data/*.json,
daily digest and manifest with data_quality audit numbers.
Provenance gate: counted records must carry public url/source/date/
date_type; anything missing is reported and fails the run.
Usage: python3 collector/backfill_quality.py --date 2026-12-29 [--check-images]
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from classify import (classify_items, build_digest, render_digest_md,
                      apply_freshness, split_counted_archive, build_manifest,
                      dump_dataset, load_dataset)
from concept_tags import retag_item, search_counts, load_synonyms
from dedupe import dedupe_items
from analyze_zh import label_image
from image_provenance import enforce_image_provenance
from verify_pages import verify_records

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
DOCS = ROOT / "docs"
UA = {"User-Agent": "LumoResearchCollector/1.0 (+public competitor research; rate-limited)"}


def provenance_audit(counted):
    fields = ("url", "source", "date", "date_type", "brand_canonical",
              "collected_at", "content_hash")
    missing = {f: sum(1 for i in counted if not i.get(f)) for f in fields}
    return {
        "counted_total": len(counted),
        "missing_by_field": missing,
        "url_public_http": sum(1 for i in counted
                               if (i.get("url") or "").startswith("http")),
        "by_date_type": dict(Counter(i.get("date_type") for i in counted)),
        "policy": "public sources only; every counted record traceable to a "
                  "public original URL + source name + date/date_type; no "
                  "login/CAPTCHA/paywall bypass; usernames minimized; "
                  "inference labelled （可能原因/设计建议/规则生成/低置信）",
    }


def _check_url(url):
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, headers={**UA, "Range": "bytes=0-1023"},
                                         method=method)
            with urllib.request.urlopen(req, timeout=12) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 501):
                continue
            return e.code
        except Exception:
            if method == "HEAD":
                continue
            return 0
    return 0


def validate_images(counted, workers=24):
    """Replace dead main images with a gallery alternative, else text card."""
    targets = [i for i in counted
               if i.get("image_status") in ("real", "product", "app_screenshot")
               and i.get("image_url")]
    urls = sorted({i["image_url"] for i in targets})
    with ThreadPoolExecutor(max_workers=workers) as ex:
        status = dict(zip(urls, ex.map(_check_url, urls)))
    # Brand fallback icon (for image_url contract) from existing text cards.
    fallback_by_brand = {}
    for i in counted:
        if i.get("image_status") == "none_text_card" and i.get("image_url"):
            fallback_by_brand.setdefault(i.get("brand_canonical"), i["image_url"])
    dead = fixed_gallery = to_text = 0
    by_status = Counter()
    for i in targets:
        code = status.get(i["image_url"], 0)
        by_status[code] += 1
        if code and code < 400:
            continue
        dead += 1
        gallery = [(g.get("url") if isinstance(g, dict) else g)
                   for g in (i.get("images") or [])]
        gallery = [u for u in gallery if u and u != i["image_url"]]
        alt = next((u for u in gallery if status.get(u, 200) < 400), None)
        if alt:
            i["image_url"] = alt
            fixed_gallery += 1
        else:
            i["image_status"] = "none_text_card"
            i["image_type"] = "brand-fallback"
            i["image_source"] = "dead image URL replaced; text card (no item image)"
            if fallback_by_brand.get(i.get("brand_canonical")):
                i["image_url"] = fallback_by_brand[i["brand_canonical"]]
            to_text += 1
    return {"checked_records": len(targets), "checked_urls": len(urls),
            "by_http_status": {str(k): v for k, v in sorted(by_status.items())},
            "dead": dead, "fixed_from_gallery": fixed_gallery,
            "moved_to_text_card": to_text}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=date.today().isoformat())
    ap.add_argument("--check-images", action="store_true")
    ap.add_argument("--verify-pages", action="store_true")
    args = ap.parse_args()
    ref = date.fromisoformat(args.date)

    by_id = {}
    for name in ("official.json", "voice.json", "archive.json"):
        for it in load_dataset(DATA / name):
            by_id.setdefault(it["id"], it)
    items = list(by_id.values())
    before_counted = sum(1 for i in items if i.get("is_counted"))
    print(f"loaded {len(items)} (counted {before_counted})")

    items, removed, dedupe_report = dedupe_items(items)
    print("dedupe:", json.dumps(dedupe_report, ensure_ascii=False))

    synonyms = load_synonyms()
    for it in items:
        retag_item(it, synonyms)

    items = classify_items(items, ref)
    items = apply_freshness(items, ref, baseline=True)
    counted, archive = split_counted_archive(items)
    official = [i for i in counted if i["type"] == "official"]
    voice = [i for i in counted if i["type"] == "voice"]
    themes = [i for i in counted if i.get("themes")]

    image_report = validate_images(counted) if args.check_images else {}
    provenance_report = enforce_image_provenance(counted)
    print("image provenance:", json.dumps(provenance_report, ensure_ascii=False))
    for i in counted:
        label_image(i)
    appstore = [i for i in counted if i.get("image_label_zh", "").startswith("应用商店")]
    image_report = {**image_report,
                    "appstore_listing_screenshots": len(appstore),
                    "appstore_by_brand": dict(Counter(i["brand_canonical"] for i in appstore)),
                    "hero_eligible": sum(1 for i in counted if i.get("hero_eligible"))}
    if image_report:
        print("images:", json.dumps(image_report, ensure_ascii=False))

    verify_report = {}
    if args.verify_pages:
        targets = [i for i in counted if i["priority"] in ("P0", "P1")]
        theme_rest = [i for i in counted if i.get("themes")
                      and i["priority"] not in ("P0", "P1")][:100]
        verify_report = verify_records(targets + theme_rest)
        print("page verification:", json.dumps(verify_report, ensure_ascii=False))
    prov = provenance_audit(counted)
    print("provenance:", json.dumps(prov, ensure_ascii=False))
    if any(prov["missing_by_field"].values()):
        print("PROVENANCE GATE FAILED", file=sys.stderr)
        sys.exit(1)

    quality = {
        "dedupe": dedupe_report,
        "provenance": prov,
        "search_expected_counts": search_counts(counted, synonyms),
        "image_validation": image_report,
        "image_provenance": provenance_report,
        "page_verification_p0p1_themes": verify_report,
        "brand_translation_guard": "brand names placeholder-protected in "
                                   "analyze_zh; Ring never renders as 响铃",
        "corrections": "2026-12-29 acceptance: dedupe variants, brand-name "
                       "translation, version titles, cause/suggestion "
                       "evidence matching, search/topic alignment, dead "
                       "images; see PR body for before/after",
    }

    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    for name, subset in [("official.json", official), ("voice.json", voice),
                         ("themes.json", themes), ("archive.json", archive)]:
        dump_dataset(DATA, name, subset, now)
    events = []
    if (HERE / "events.json").exists():
        events = json.loads((HERE / "events.json").read_text(encoding="utf-8")).get("events", [])
    digest = build_digest(counted, ref, events, archive_count=len(archive))
    (DATA / "daily-digest.json").write_text(
        json.dumps(digest, ensure_ascii=False, indent=2), encoding="utf-8")
    (DOCS / "daily-digest.md").write_text(render_digest_md(digest), encoding="utf-8")
    for name in ("synonyms.json", "brands.json"):
        (DATA / name).write_text((HERE / name).read_text(encoding="utf-8"), encoding="utf-8")
    manifest = build_manifest(counted, archive, themes, digest, now, ref, quality=quality)
    (DATA / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"total": len(counted), "official": len(official),
                      "voice": len(voice), "themes": len(themes),
                      "archive": len(archive),
                      "by_theme": manifest["by_theme"],
                      "search": quality["search_expected_counts"]},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
