#!/usr/bin/env python3
"""Full App version history (2026-12-29 user spec).

App Store: parse the Version History shelf embedded in the public
apps.apple.com product page (serialized-server-data) — every listed
version with its complete What's New text and real release date, not
only the latest. Apple lists ~25 recent versions; daily runs append
new versions to collector/app_version_history.json so history only grows.
Wyze: official Release Notes & Firmware page (support.wyze.com Zendesk
article 360024852172), iOS App sections; firmware sections excluded.
Public pages only, rate-limited, no login/CAPTCHA/paywall bypass.
"""
import html
import json
import re
import time
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE / "app_version_history.json"
UA = {"User-Agent": "Mozilla/5.0 (compatible; LumoResearchCollector/1.0; public competitor research; rate-limited)"}
WYZE_URL = "https://support.wyze.com/hc/en-us/articles/360024852172-Release-Notes-Firmware"
WYZE_API = "https://support.wyze.com/api/v2/help_center/articles/360024852172.json"


def _fetch(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def parse_app_store_history(page_html):
    m = re.search(r'id="serialized-server-data"[^>]*>(.*?)</script>',
                  page_html, re.S)
    if not m:
        return []
    data = json.loads(html.unescape(m.group(1)))
    shelf = (data.get("data", [{}])[0].get("data", {})
             .get("shelfMapping", {}).get("mostRecentVersion") or {})
    items = ((shelf.get("seeAllAction") or {}).get("pageData", {})
             .get("shelves", [{}])[0].get("items", []))
    versions = []
    for it in items:
        notes = (it.get("text") or "").strip()
        version = (it.get("primarySubtitle") or "").replace("Version ", "").strip()
        raw_date = re.sub(r" GMT[+-]\d+ \(.*\)$", "",
                          it.get("secondarySubtitle") or "")
        try:
            day = datetime.strptime(raw_date, "%a %b %d %Y %H:%M:%S").date()
        except ValueError:
            continue
        if version:
            versions.append({"version": version, "date": day.isoformat(),
                             "notes": notes})
    return versions


def parse_wyze_history(article_html):
    """iOS App YYYY sections only; firmware sections excluded."""
    versions = []
    parts = re.split(r"<h2[^>]*>(.*?)</h2>", article_html, flags=re.S)
    for i in range(1, len(parts) - 1, 2):
        title = re.sub(r"<[^>]+>", "", parts[i]).strip()
        if not re.fullmatch(r"iOS App \d{4}", title):
            continue
        text = re.sub(r"<[^>]+>", "\n", parts[i + 1])
        text = html.unescape(text)
        text = re.sub(r"[ \t]+", " ", text)
        lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
        current = None
        for ln in lines:
            m = re.match(r"^([\d.]+) \(([A-Za-z]+ \d{1,2}, \d{4})\)\s*$", ln)
            if m:
                if current:
                    versions.append(current)
                day = datetime.strptime(m.group(2), "%B %d, %Y").date()
                current = {"version": m.group(1), "date": day.isoformat(),
                           "notes_lines": []}
            elif current is not None:
                current["notes_lines"].append(ln)
        if current:
            versions.append(current)
    for v in versions:
        v["notes"] = "\n".join(v.pop("notes_lines")).strip()
    versions.sort(key=lambda v: v["date"], reverse=True)
    return versions


def load_cache():
    if CACHE.exists():
        return json.loads(CACHE.read_text(encoding="utf-8"))
    return {"apps": {}, "wyze": {"source_url": WYZE_URL, "versions": []}}


def refresh_history(apps_cfg, delay=2.0, log=print):
    """Fetch full history per app, merge into cache (append-only)."""
    cache = load_cache()
    report = {}
    for a in apps_cfg:
        brand = a["brand"]
        if brand == "Wyze":
            continue
        region = "cn" if a["regions"] == ["cn"] else "us"
        key = f"{brand}|{a['id']}|{region}"
        url = f"https://apps.apple.com/{region}/app/id{a['id']}"
        try:
            versions = parse_app_store_history(_fetch(url))
        except Exception as e:  # keep cache, report, never fabricate
            report[key] = {"ok": False, "error": f"{type(e).__name__}: {e}"[:160]}
            log(f"app history FAIL {key}: {e}")
            if "429" in str(e):  # rate-limit hard stop for Apple this run
                log("Apple 429: stopping further App Store fetches, cache kept")
                break
            continue
        old = {v["version"]: v for v in
               cache["apps"].get(key, {}).get("versions", [])}
        for v in versions:
            old[v["version"]] = v
        merged = sorted(old.values(), key=lambda v: v["date"], reverse=True)
        cache["apps"][key] = {"brand": brand, "app_id": a["id"],
                              "region": region, "source_url": url,
                              "versions": merged}
        report[key] = {"ok": True, "versions": len(merged),
                       "latest": merged[0]["version"] if merged else None,
                       "oldest": merged[-1]["date"] if merged else None}
        time.sleep(delay)
    try:
        article = json.loads(_fetch(WYZE_API))["article"]
        versions = parse_wyze_history(article["body"])
        old = {v["version"]: v for v in cache["wyze"].get("versions", [])}
        for v in versions:
            old[v["version"]] = v
        merged = sorted(old.values(), key=lambda v: v["date"], reverse=True)
        cache["wyze"] = {"source_url": WYZE_URL, "versions": merged}
        report["Wyze|official"] = {"ok": True, "versions": len(merged),
                                   "latest": merged[0]["version"] if merged else None,
                                   "oldest": merged[-1]["date"] if merged else None}
    except Exception as e:
        report["Wyze|official"] = {"ok": False,
                                   "error": f"{type(e).__name__}: {e}"[:160]}
        log(f"wyze history FAIL: {e}")
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1),
                     encoding="utf-8")
    return cache, report


if __name__ == "__main__":
    cfg = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    _, rep = refresh_history(cfg["apps"])
    print(json.dumps(rep, ensure_ascii=False, indent=1))
