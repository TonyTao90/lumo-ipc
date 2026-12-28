#!/usr/bin/env python3
"""Backfill image fields for every dataset item.

Order of preference (real, item-specific first):
  1. image already captured by collector.py (article body, forum topic,
     sitemap image:loc, App Store screenshot, RSS thumbnail)
  2. og:image / twitter:image fetched from the item's own source page
  3. brand fallback: the brand's App Store app icon (image_type=brand-fallback)
  4. category fallback: a generic camera product image (image_type=category-fallback)

Fallbacks are always labeled as fallback in image_type/image_source and must
never be presented as a screenshot/photo of the item itself. Image URLs are
stored (hotlinked with attribution), not downloaded. URLs are validated
(HEAD, falling back to a ranged GET); broken real images are replaced by the
brand fallback.

Usage: python3 enrich_images.py [--max-fetch N] [--skip-validate]
Writes dataset.json/csv back, plus image-report.json and images-manifest.json.
"""
import argparse, csv, html, json, re, threading, time, urllib.error, urllib.parse, urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = HERE / ".work"
WORK.mkdir(exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (compatible; LumoResearchCollector/1.0; public research)"}
GENERIC = re.compile(r"logo|default[-_]?og|og[-_]?default|social[-_]?share|placeholder|"
                     r"favicon|sprite|avatar|banner[-_]?default|share[-_]?image", re.I)
TARGET_BRANDS = {"Tapo", "Reolink", "Arlo", "Ring"}
_host_sems = defaultdict(lambda: threading.Semaphore(5))

def fetch(url, timeout=8, max_bytes=196608):
    host = urllib.parse.urlparse(url).netloc
    with _host_sems[host]:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read(max_bytes), r.headers.get_content_type()

def og_image(url):
    try:
        body, ct = fetch(url)
    except Exception:
        return ""
    if ct and "html" not in ct:
        return ""
    text = body.decode("utf-8", "ignore")
    for pat in (r'<meta[^>]+property=["\']og:image(?::url)?["\'][^>]+content=["\']([^"\']+)',
                r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image',
                r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\']([^"\']+)',
                r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']twitter:image'):
        m = re.search(pat, text, re.I)
        if m:
            src = html.unescape(m.group(1)).strip()
            if src.startswith("//"):
                src = "https:" + src
            elif src.startswith("/"):
                src = urllib.parse.urljoin(url, src)
            if src.startswith("http") and not GENERIC.search(src):
                return src
    return ""

def validate(url):
    """True if URL serves an image (HEAD, else ranged GET)."""
    host = urllib.parse.urlparse(url).netloc
    with _host_sems[host]:
        for method in ("HEAD", "GET"):
            try:
                headers = dict(UA)
                if method == "GET":
                    headers["Range"] = "bytes=0-2047"
                req = urllib.request.Request(url, headers=headers, method=method)
                with urllib.request.urlopen(req, timeout=5) as r:
                    ct = r.headers.get_content_type() or ""
                    if r.status < 400 and (ct.startswith("image/") or ct == "application/octet-stream"):
                        return True
                    if method == "GET":
                        return False
            except Exception:
                continue
    return False

def brand_app_images(cfg):
    """brand -> {icon, screenshot} from iTunes Lookup (public metadata)."""
    out = {}
    by_region = defaultdict(dict)
    for a in cfg["apps"]:
        for region in a["regions"][:2]:
            by_region[region][str(a["id"])] = a["brand"]
    for region, idmap in by_region.items():
        try:
            body, _ = fetch(f"https://itunes.apple.com/lookup?id={','.join(idmap)}&country={region}",
                            max_bytes=4_000_000)
            for r in json.loads(body.decode("utf-8", "ignore")).get("results", []):
                brand = idmap.get(str(r["trackId"]))
                if brand and brand not in out:
                    out[brand] = {"icon": r.get("artworkUrl512") or r.get("artworkUrl100", ""),
                                  "screenshot": (r.get("screenshotUrls") or [""])[0]}
        except Exception as e:
            print(f"app image lookup {region} failed: {e}")
        time.sleep(0.35)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-fetch", type=int, default=6000, help="max og:image page fetches")
    ap.add_argument("--skip-validate", action="store_true")
    args = ap.parse_args()
    data = json.loads((WORK / "dataset.json").read_text(encoding="utf-8"))
    items = data["items"]
    cfg = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    for it in items:
        it.setdefault("image_url", ""); it.setdefault("image_type", "")
        it.setdefault("image_source", ""); it.setdefault("image_alt", "")
    before = Counter(("real" if it["image_url"] and "fallback" not in it["image_type"]
                      else "fallback" if it["image_url"] else "none") for it in items)

    app_images = brand_app_images(cfg)
    # category fallback: a real camera product image already in the dataset
    category_img = next((it["image_url"] for it in items
                         if it.get("image_type") == "product" and it["image_url"]), "")

    # --- og:image for items without a real image (target brands first) ---
    todo = [it for it in items if not it["image_url"]]
    todo.sort(key=lambda x: (x["brand"] not in TARGET_BRANDS, x["type"] != "voice",
                             x["date"] == "", ), reverse=False)
    todo = todo[:args.max_fetch]
    print(f"og:image fetch for {len(todo)} items without images...", flush=True)
    cache_path = WORK / "og-cache.json"
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    todo_urls = [it["url"] for it in todo if it["url"] not in cache]
    from concurrent.futures import as_completed
    with ThreadPoolExecutor(max_workers=28) as pool:
        futs = {pool.submit(og_image, u): u for u in todo_urls}
        for n, fut in enumerate(as_completed(futs), 1):
            cache[futs[fut]] = fut.result() or ""
            if n % 400 == 0:
                cache_path.write_text(json.dumps(cache), encoding="utf-8")
                print(f" og {n}/{len(todo_urls)}", flush=True)
    cache_path.write_text(json.dumps(cache), encoding="utf-8")
    for it in todo:
        img = cache.get(it["url"], "")
        if img:
            it["image_url"] = img
            it["image_type"] = "article" if it["type"] == "official" else "community"
            it["image_source"] = "og:image of source page"
            it["image_alt"] = it["title"][:120]
    # demote site-generic og images (same image repeated across a source)
    og_counts = Counter((it["source"], it["image_url"]) for it in items
                        if it["image_source"] == "og:image of source page" and it["image_url"])
    og_totals = Counter(it["source"] for it in items
                        if it["image_source"] == "og:image of source page" and it["image_url"])
    for it in items:
        if it["image_source"] == "og:image of source page" and it["image_url"]:
            n = og_counts[(it["source"], it["image_url"])]
            if n >= 5 and n > 0.5 * og_totals[it["source"]]:
                it["image_url"] = it["image_type"] = it["image_source"] = it["image_alt"] =  ""

    # --- validate unique image URLs; broken real images fall back ---
    validation = {"checked": 0, "ok": 0, "broken": 0}
    if not args.skip_validate:
        unique = sorted({it["image_url"] for it in items if it["image_url"]})
        print(f"validating {len(unique)} unique image URLs...")
        with ThreadPoolExecutor(max_workers=32) as pool:
            results = dict(zip(unique, pool.map(validate, unique)))
        validation = {"checked": len(unique),
                      "ok": sum(results.values()), "broken": len(unique) - sum(results.values())}
        for it in items:
            if it["image_url"] and not results.get(it["image_url"], True):
                it["image_url"] = it["image_type"] = it["image_source"] = it["image_alt"] = ""

    brand_product = {}
    for it in items:
        if it.get("image_type") == "product" and it["image_url"] and it["brand"] not in brand_product:
            brand_product[it["brand"]] = it["image_url"]
    # --- labeled fallbacks for everything still imageless ---
    for it in items:
        if it["image_url"]:
            continue
        icon = (app_images.get(it["brand"]) or {}).get("icon", "")
        prod = brand_product.get(it["brand"], "")
        if prod:
            it["image_url"] = prod
            it["image_type"] = "brand-fallback"
            it["image_source"] = "brand product image (brand fallback, not item-specific)"
        elif icon:
            it["image_url"] = icon
            it["image_type"] = "brand-fallback"
            it["image_source"] = "App Store app icon (brand fallback, not item-specific)"
        elif category_img:
            it["image_url"] = category_img
            it["image_type"] = "category-fallback"
            it["image_source"] = "generic camera product image (category fallback, not item-specific)"
        it["image_alt"] = it["title"][:120] if it["image_url"] else ""

    items.sort(key=lambda x: x["date"], reverse=True)
    data["items"] = items
    data["count"] = len(items)
    (WORK / "dataset.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(WORK / "dataset.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["id", "type", "brand", "source", "title", "url", "date",
                                          "tags", "issue", "excerpt", "version", "rating",
                                          "image_url", "image_type", "image_source", "image_alt",
                                          "collected_at"], extrasaction="ignore")
        w.writeheader()
        for it in items:
            w.writerow({**it, "tags": ";".join(it["tags"])})

    def coverage(subset):
        n = len(subset) or 1
        real = sum(1 for i in subset if i["image_url"] and "fallback" not in i["image_type"])
        fb = sum(1 for i in subset if "fallback" in i["image_type"])
        return {"total": len(subset), "real": real, "fallback": fb, "none": len(subset) - real - fb,
                "real_pct": round(100 * real / n, 1), "fallback_pct": round(100 * fb / n, 1)}
    report = {
        "enriched_at": datetime.now(timezone.utc).isoformat(),
        "before": dict(before), "after": coverage(items),
        "by_type": {t: coverage([i for i in items if i["type"] == t]) for t in ("official", "voice")},
        "by_brand": {b: coverage([i for i in items if i["brand"] == b])
                     for b in sorted({i["brand"] for i in items})},
        "by_image_type": dict(Counter(i["image_type"] or "none" for i in items).most_common()),
        "validation": validation,
        "note": "Fallback images are labeled brand-fallback/category-fallback and are NOT "
                "screenshots/photos of the item. Image URLs are hotlinked with source attribution.",
    }
    (WORK / "image-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    manifest = {it["id"]: {"image_url": it["image_url"], "image_type": it["image_type"],
                           "image_source": it["image_source"], "image_alt": it["image_alt"],
                           "item_url": it["url"], "brand": it["brand"]}
                for it in items if it["image_url"]}
    (WORK / "images-manifest.json").write_text(
        json.dumps({"count": len(manifest), "images": manifest}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(json.dumps({"before": dict(before), "after": report["after"],
                      "by_type": report["by_type"], "validation": validation}, ensure_ascii=False))

if __name__ == "__main__":
    main()
