#!/usr/bin/env python3
"""Cross-check P0/P1/theme records against their original public page.

For each record fetch its own URL (robots-respecting sites may 403; that is
reported, not bypassed) and verify: page title shares key words with the
record title, and the record image URL (or its filename) appears in the
page HTML. Mismatches are reported for correction, never silently kept.
"""
import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = {"User-Agent": "LumoResearchCollector/1.0 (+public competitor research; rate-limited)"}


def _fetch(url):
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, r.read(600_000).decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return 0, ""


def _words(s):
    return {w for w in re.findall(r"[a-z0-9]{3,}", (s or "").lower())
            if w not in ("the", "and", "for", "with", "how", "what", "your")}


def verify_records(records, workers=8):
    urls = [r["url"] for r in records]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        fetched = dict(zip(urls, ex.map(_fetch, urls)))
    checked = reachable = title_ok = image_ok = 0
    mismatches = []
    for r in records:
        code, html = fetched.get(r["url"], (0, ""))
        checked += 1
        if code >= 400 or not html:
            mismatches.append({"id": r["id"], "issue": f"page_http_{code}",
                               "title": r.get("title", "")[:80]})
            continue
        reachable += 1
        m = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
        page_title = re.sub(r"<[^>]+>", " ", m.group(1)) if m else ""
        overlap = _words(r.get("title")) & _words(page_title + " " + html[:20000])
        if overlap:
            title_ok += 1
        else:
            mismatches.append({"id": r["id"], "issue": "title_no_overlap",
                               "title": r.get("title", "")[:80],
                               "page_title": page_title.strip()[:80]})
        img = r.get("image_url") or ""
        if r.get("image_status") == "none_text_card" or not img:
            image_ok += 1
        elif img.split("?")[0] in html or img.rsplit("/", 1)[-1].split("?")[0] in html:
            image_ok += 1
        else:
            mismatches.append({"id": r["id"], "issue": "image_not_in_page_html",
                               "title": r.get("title", "")[:80],
                               "image_source": r.get("image_source", "")})
    return {"checked": checked, "reachable": reachable,
            "title_overlap_ok": title_ok, "image_in_page_ok": image_ok,
            "mismatch_count": len(mismatches),
            "mismatches_sample": mismatches[:20]}
