#!/usr/bin/env python3
"""Near-duplicate removal for Lumo records (schema 1.5.0).

Acceptance 2026-12-29 found the same card repeated: Tapo C402 product-page
variants (/v1, /v2.20, /1-pack), SwitchBot help articles re-issued under new
article ids, Amcrest help-center migration duplicates, Imou multi-locale
copies of one page, App Store US/CN copies of one app version.

Rules (same brand_canonical required in every case):
  A. URL slug key: path with numeric article id, version/pack suffix and
     locale segment stripped. Same slug = same document.
  B. Exact normalized title + identical normalized excerpt.
  C. App Store: same app id + same version across regions.
Keeper = richest record (real image, gallery, longer excerpt, not thin,
higher priority score, newer date). Removed records are reported, never
silently dropped: manifest.data_quality.dedupe carries the counts, and the
keeper gains `duplicate_urls` listing the merged variants for traceability.
"""
import re
import unicodedata
from collections import Counter, defaultdict
from urllib.parse import urlparse

LOCALES = {"us", "en", "en-us", "cn", "zh", "zh-cn", "de", "fr", "es", "it",
           "nl", "uk", "eu", "ru", "vn", "jp", "ja", "kr", "ko", "au", "ca",
           "global", "intl"}


def norm_text(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def slug_key(url):
    """Document identity from URL path, ignoring ids/versions/locales."""
    p = urlparse(url or "")
    path = p.path.lower()
    # Zendesk-style /articles/<numeric-id>-<slug>
    path = re.sub(r"/articles/\d+-", "/articles/", path)
    # Tapo-style version / pack variants: /v1, /v2.20, /v1/1-pack, /2-pack
    path = re.sub(r"(/v[\d.]+)?(/\d+-pack)?/?$", "", path)
    segs = [s for s in path.split("/") if s]
    # Strip one leading locale segment (imou.com/de/..., tapo.com/us/...)
    if segs and segs[0] in LOCALES:
        segs = segs[1:]
    return "/".join(segs)


def appstore_key(it):
    m = re.search(r"apps\.apple\.com/\w+/app/[^/]+/id(\d+)", it.get("url") or "")
    if not m:
        return None
    ver = re.search(r"·\s*([\d.]+)\s*$", it.get("title") or "")
    return (m.group(1), ver.group(1) if ver else "")


def _richness(it):
    score = 0
    if it.get("image_status") in ("real", "product", "app_screenshot"):
        score += 40
    elif "fallback" not in (it.get("image_type") or "") and it.get("image_url"):
        score += 40
    score += min(20, 4 * len(it.get("images") or []))
    score += min(20, len(it.get("excerpt") or "") // 40)
    if not it.get("is_thin"):
        score += 15
    if it.get("is_counted"):
        score += 10
    score += (it.get("priority_score") or 0) / 10
    return score


def dedupe_items(items):
    """Return (kept, removed, report). Keeper absorbs themes/concept_tags
    and records merged variant URLs in duplicate_urls."""
    parent = list(range(len(items)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    def group_by(keyfn, rule, rule_hits):
        groups = defaultdict(list)
        for idx, it in enumerate(items):
            k = keyfn(it)
            if k:
                groups[k].append(idx)
        for idxs in groups.values():
            if len(idxs) > 1:
                rule_hits[rule] += len(idxs) - 1
                for other in idxs[1:]:
                    union(idxs[0], other)

    rule_hits = Counter()
    group_by(lambda it: (it.get("brand_canonical") or it.get("brand"),
                         slug_key(it.get("url"))) if slug_key(it.get("url")) else None,
             "url_slug", rule_hits)
    group_by(lambda it: (it.get("brand_canonical") or it.get("brand"),
                         norm_text(it.get("title")),
                         norm_text(it.get("excerpt"))) if norm_text(it.get("title")) else None,
             "title_excerpt", rule_hits)
    group_by(lambda it: (it.get("brand_canonical") or it.get("brand"),
                         appstore_key(it)) if appstore_key(it) else None,
             "appstore_region", rule_hits)
    # Same title and identical excerpt opening (product-page variants whose
    # slug differs by a feature segment or -1 suffix).
    group_by(lambda it: (it.get("brand_canonical") or it.get("brand"),
                         norm_text(it.get("title")),
                         norm_text(it.get("excerpt"))[:120])
             if len(norm_text(it.get("excerpt"))) >= 120 else None,
             "title_excerpt_prefix", rule_hits)

    clusters = defaultdict(list)
    for idx in range(len(items)):
        clusters[find(idx)].append(idx)

    kept, removed = [], []
    for idxs in clusters.values():
        if len(idxs) == 1:
            kept.append(items[idxs[0]])
            continue
        ranked = sorted(idxs, key=lambda i: (_richness(items[i]),
                                             items[i].get("date") or ""),
                        reverse=True)
        keeper = items[ranked[0]]
        dup_urls = []
        for i in ranked[1:]:
            dup = items[i]
            removed.append(dup)
            if dup.get("url") and dup["url"] != keeper.get("url"):
                dup_urls.append(dup["url"])
            # Preserve any theme/concept evidence only the variant carried.
            for field in ("themes", "theme_labels", "concept_tags"):
                merged = sorted(set(keeper.get(field) or []) | set(dup.get(field) or []))
                if merged:
                    keeper[field] = merged
            if not keeper.get("images") and dup.get("images"):
                keeper["images"] = dup["images"]
        if dup_urls:
            keeper["duplicate_urls"] = sorted(
                set(keeper.get("duplicate_urls") or []) | set(dup_urls))
        kept.append(keeper)

    report = {
        "removed": len(removed),
        "removed_counted": sum(1 for i in removed if i.get("is_counted")),
        "removed_archive": sum(1 for i in removed if not i.get("is_counted")),
        "by_brand": dict(Counter(i.get("brand_canonical") or i.get("brand")
                                 for i in removed).most_common()),
        "by_rule_hits": dict(rule_hits),
        "rules": "same brand + (URL slug ignoring article id/version/pack/locale"
                 " | exact title+excerpt | App Store app id+version); "
                 "keeper = richest record, variants kept in duplicate_urls",
    }
    return kept, removed, report
