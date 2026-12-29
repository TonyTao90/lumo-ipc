#!/usr/bin/env python3
"""Detail-enrichment second pass for thin (sitemap/list-only) records.

Root cause this fixes: sitemap collectors only ever saw URL + slug title +
lastmod, so excerpt fell back to the title, reading_summary_zh said
"仅有标题与链接信息", and the image fell back to the brand icon -- even
though the original page has full body text and real screenshots.

This pass fetches the original URL of thin records and extracts, politely:
  meta description / og:description / og:image, JSON-LD, headings, step
  lines, first meaningful paragraphs (short excerpt only -- summaries and
  excerpts, never full republication), article images (gallery), and
  published/modified dates for verification.

Compliance: public pages only; no login/CAPTCHA/paywall bypass; robots.txt
is honoured (a 401/403 robots.txt means assume disallowed, per RFC 9309);
per-host rate limiting; results cached in collector/enrichment_cache.json
so daily runs only fetch new/changed thin records. A small number of
manually verified cache entries (status "ok_verified_cache") cover pages
that block scripted fetching but were verified by opening the original;
they are labelled as such and never fabricated.

Usage:
  python3 collector/enrich_details.py --backfill [--max-fetch N] [--workers 6]
      Enrich counted records in data/ in place, reclassify, rebuild
      themes/digest/manifest. Counted/archive split is preserved.
  Imported by pipeline.py: enrich_items(items) before classify/freshness.
"""
import argparse, hashlib, html, json, re, sys, threading, time
import urllib.error, urllib.parse, urllib.request, urllib.robotparser
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, date
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
CACHE_PATH = HERE / "enrichment_cache.json"
UA = {"User-Agent": "Mozilla/5.0 (compatible; LumoResearchCollector/1.0; public research)",
      "Accept": "text/html,application/json;q=0.9,*/*;q=0.5"}
GENERIC_IMG = re.compile(r"logo|favicon|sprite|avatar|placeholder|default[-_]?og|"
                         r"og[-_]?default|social[-_]?share|share[-_]?image|icon[-_]", re.I)
BOILER = re.compile(r"cookie|subscribe|sign in|log in|copyright|all rights reserved|"
                    r"privacy policy|terms of (use|service)|newsletter|follow us|"
                    r"skip to (main )?content|javascript is (disabled|required)|free shipping|"
                    r"browse posts|join in the discussion|% off|shop now|add to cart", re.I)
_host_lock = defaultdict(threading.Lock)
_host_last = {}
_robots = {}
_robots_lock = threading.Lock()


def clean(text, limit=0):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit].rstrip() if limit and len(text) > limit else text


def is_thin(it):
    """Thin = list/sitemap-only record with no real body excerpt."""
    title = (it.get("title") or "").strip().lower()
    excerpt = (it.get("excerpt") or "").strip()
    if "仅有标题" in (it.get("reading_summary_zh") or ""):
        return True
    if not excerpt or excerpt.lower() == title:
        return True
    return len(excerpt) < 80


def _throttle(host, delay=0.5):
    with _host_lock[host]:
        wait = _host_last.get(host, 0) + delay - time.time()
        if wait > 0:
            time.sleep(wait)
        _host_last[host] = time.time()


def fetch(url, timeout=15, max_bytes=1_500_000):
    host = urllib.parse.urlparse(url).netloc
    _throttle(host)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(max_bytes), r.headers.get_content_type() or "", r.geturl()


def robots_allows(url):
    """(allowed, reason). 401/403 robots.txt => assume disallowed (RFC 9309)."""
    p = urllib.parse.urlparse(url)
    origin = f"{p.scheme}://{p.netloc}"
    with _robots_lock:
        if origin not in _robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                body, _, _ = fetch(origin + "/robots.txt", timeout=10, max_bytes=200_000)
                rp.parse(body.decode("utf-8", "ignore").splitlines())
                _robots[origin] = rp
            except urllib.error.HTTPError as e:
                _robots[origin] = None if e.code in (401, 403) else "allow"
            except Exception:
                _robots[origin] = "allow"  # unreachable robots: proceed politely
        state = _robots[origin]
    if state is None:
        return False, "robots_unavailable_403_assume_disallowed"
    if state == "allow":
        return True, ""
    return (True, "") if state.can_fetch(UA["User-Agent"], url) else (False, "robots_disallowed")


class PageParser(HTMLParser):
    SKIP = {"script", "style", "noscript", "nav", "footer", "header", "aside", "form", "svg"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta, self.headings, self.paras, self.images, self.jsonld = {}, [], [], [], []
        self._skip = 0
        self._cur = None  # (tag, [chunks])
        self._ld = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in self.SKIP:
            self._skip += 1
            if tag == "script" and "ld+json" in (a.get("type") or ""):
                self._ld = []
            return
        if tag == "meta":
            key = a.get("property") or a.get("name") or ""
            if key and a.get("content"):
                self.meta[key.lower()] = html.unescape(a["content"]).strip()
        elif tag == "time" and a.get("datetime"):
            self.meta.setdefault("time:datetime", a["datetime"])
        elif tag == "img":
            src = a.get("src") or a.get("data-src") or a.get("data-lazy-src") or ""
            srcset = a.get("srcset") or a.get("data-srcset") or ""
            if srcset:
                cands = []
                for part in srcset.split(","):
                    bits = part.strip().split()
                    if bits:
                        w = int(bits[1][:-1]) if len(bits) > 1 and bits[1].endswith("w") and bits[1][:-1].isdigit() else 0
                        cands.append((w, bits[0]))
                if cands:
                    src = max(cands)[1]
            if src and not src.startswith("data:"):
                self.images.append({"url": src, "alt": clean(a.get("alt") or "", 120),
                                    "w": a.get("width") or "", "h": a.get("height") or ""})
        elif tag in ("h1", "h2", "h3", "p", "li"):
            self._cur = (tag, [])

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self._skip = max(0, self._skip - 1)
            if tag == "script" and self._ld is not None:
                self.jsonld.append("".join(self._ld)); self._ld = None
            return
        if self._cur and self._cur[0] == tag:
            text = clean(" ".join(self._cur[1]))
            if tag in ("h1", "h2", "h3"):
                if 4 <= len(text) <= 160:
                    self.headings.append(text)
            elif len(text) >= 40:
                self.paras.append(text)
            self._cur = None

    def handle_data(self, data):
        if self._ld is not None:
            self._ld.append(data)
        elif not self._skip and self._cur:
            self._cur[1].append(data)


def _jsonld_fields(blocks):
    out = {}
    def walk(o):
        if isinstance(o, dict):
            for k in ("description", "datePublished", "dateModified", "headline", "image"):
                if k in o and k not in out and isinstance(o[k], (str, list, dict)):
                    v = o[k]
                    if isinstance(v, list):
                        v = next((x for x in v if isinstance(x, str)), "")
                    elif isinstance(v, dict):
                        v = v.get("url", "")
                    if isinstance(v, str) and v:
                        out[k] = v
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for b in blocks:
        try:
            walk(json.loads(b))
        except Exception:
            pass
    return out


def extract_html(text, base_url):
    p = PageParser()
    try:
        p.feed(text)
    except Exception:
        pass
    ld = _jsonld_fields(p.jsonld)
    meta_desc = clean(re.sub(r"https?://\S+", "", p.meta.get("og:description") or p.meta.get("description")
                      or ld.get("description") or ""))
    if BOILER.search(meta_desc):
        meta_desc = ""
    paras = [t for t in p.paras if not BOILER.search(t)]
    # drop paras that merely repeat the meta description / title
    paras = [t for t in paras if t.lower() not in meta_desc.lower()]
    excerpt = meta_desc if len(meta_desc) >= 80 else ""
    if not excerpt and paras:
        excerpt = paras[0]
        for extra in paras[1:3]:
            if len(excerpt) >= 200:
                break
            excerpt = f"{excerpt} {extra}"
    excerpt = clean(excerpt, 280)
    steps = [t for t in paras if re.match(r"(step|method|option)\s*\d", t, re.I)]
    outline = []
    for h in p.headings[1:] + [clean(s, 120) for s in steps]:
        if h and h not in outline:
            outline.append(h)
    images, seen = [], set()
    og = p.meta.get("og:image") or p.meta.get("twitter:image") or ld.get("image") or ""
    raw = ([{"url": og, "alt": "", "og": True}] if og else []) + p.images
    for im in raw:
        url = urllib.parse.urljoin(base_url, html.unescape(im["url"]).strip())
        if not url.startswith("http") or url in seen:
            continue
        if GENERIC_IMG.search(url) or url.lower().split("?")[0].endswith(".svg"):
            continue
        try:
            if im.get("w") and int(im["w"]) < 200:
                continue
        except ValueError:
            pass
        seen.add(url)
        images.append({"url": url, "alt": im.get("alt", ""),
                       "type": "article", "source": "og:image" if im.get("og") else "article body"})
        if len(images) >= 8:
            break
    return {"excerpt": excerpt, "outline": outline[:12], "images": images,
            "published_at": (ld.get("datePublished") or p.meta.get("article:published_time") or "")[:10],
            "modified_at": (ld.get("dateModified") or p.meta.get("article:modified_time")
                            or p.meta.get("time:datetime") or "")[:10]}


def fetch_detail(url):
    """Return (detail dict, error). Tries Zendesk/Discourse JSON, then HTML."""
    allowed, reason = robots_allows(url)
    if not allowed:
        return None, reason
    p = urllib.parse.urlparse(url)
    origin = f"{p.scheme}://{p.netloc}"
    candidates = []
    m = re.search(r"/articles/(\d+)", p.path)
    if m:  # Zendesk help center (public API)
        candidates.append((f"{origin}/api/v2/help_center/articles/{m.group(1)}.json", "zendesk"))
    m = re.search(r"/t/(?:[^/]+/)?(\d+)", p.path)
    if m:  # Discourse topic JSON
        candidates.append((f"{origin}/t/{m.group(1)}.json", "discourse"))
    candidates.append((url, "html"))
    last_err = ""
    for cand, kind in candidates:
        body = None
        for attempt in range(2):
            try:
                body, ctype, final = fetch(cand)
                last_err = ""
                break
            except urllib.error.HTTPError as e:
                last_err = f"http_{e.code}"
                if e.code in (401, 403, 404, 410):
                    break  # do not retry / bypass blocks
                time.sleep(1.5)
            except Exception as e:
                last_err = type(e).__name__
                time.sleep(1.5)
        if body is None:
            continue
        text = body.decode("utf-8", "ignore")
        if kind == "zendesk":
            try:
                art = json.loads(text).get("article") or {}
                if art.get("body"):
                    d = extract_html(art["body"], url)
                    d["published_at"] = (art.get("created_at") or "")[:10]
                    d["modified_at"] = (art.get("updated_at") or "")[:10]
                    if d["excerpt"] or d["images"]:
                        return d, ""
            except Exception:
                pass
            continue
        if kind == "discourse":
            try:
                topic = json.loads(text)
                posts = (topic.get("post_stream") or {}).get("posts") or []
                if posts:
                    d = extract_html(posts[0].get("cooked") or "", url)
                    if topic.get("image_url"):
                        d["images"] = [{"url": urllib.parse.urljoin(url, topic["image_url"]),
                                        "alt": "", "type": "community",
                                        "source": "forum topic image"}] + d["images"][:7]
                    d["published_at"] = (topic.get("created_at") or "")[:10]
                    if d["excerpt"] or d["images"]:
                        return d, ""
            except Exception:
                pass
            continue
        if "html" not in ctype and "<html" not in text[:2000].lower():
            return None, f"non_html:{ctype}"
        d = extract_html(text, final)
        if d["excerpt"] or d["images"]:
            return d, ""
        return None, "no_extractable_body"
    return None, last_err or "fetch_failed"


def load_cache():
    if CACHE_PATH.exists():
        try:
            return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_cache(cache):
    CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")


def apply_detail(it, detail, status):
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    if detail.get("excerpt") and len(detail["excerpt"]) > len(it.get("excerpt") or ""):
        it["excerpt"] = detail["excerpt"]
    it["detail_outline"] = detail.get("outline") or []
    imgs = detail.get("images") or []
    if imgs:
        it["images"] = imgs
        if "fallback" in (it.get("image_type") or "") or not it.get("image_url"):
            it["image_url"] = imgs[0]["url"]
            it["image_type"] = imgs[0].get("type") or "article"
            it["image_source"] = f"{it.get('source','')} 原文{imgs[0].get('source','article image')}"
            it["image_alt"] = imgs[0].get("alt") or it.get("title", "")
    elif it.get("image_url") and "fallback" not in (it.get("image_type") or ""):
        it.setdefault("images", [{"url": it["image_url"], "alt": it.get("image_alt", ""),
                                  "type": it.get("image_type", "article"),
                                  "source": it.get("image_source", "")}])
    it["detail_published_at"] = detail.get("published_at") or ""
    it["detail_modified_at"] = detail.get("modified_at") or ""
    if not it.get("date") and (it["detail_published_at"] or it["detail_modified_at"]):
        it["date"] = it["detail_published_at"] or it["detail_modified_at"]
        it["date_type"] = "published" if it["detail_published_at"] else "updated"
    it["enrichment_status"] = status
    it["enrichment_error"] = ""
    it["enriched_at"] = now
    basis = "\n".join([it.get("title", ""), it.get("excerpt", ""), it.get("url", ""),
                       "|".join(it.get("detail_outline") or [])])
    it["content_hash"] = hashlib.sha1(basis.encode("utf-8")).hexdigest()[:16]
    # A verified detail fetch means the record is no longer sitemap-thin,
    # even when the original post itself is short (forum one-liners).
    ex = (it.get("excerpt") or "").strip()
    it["is_thin"] = not ex or ex.lower() == (it.get("title") or "").strip().lower()
    if it["is_thin"]:
        it["enrichment_error"] = "detail_page_no_body_text"
    return it


def _priority_key(it):
    prio = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}.get(it.get("priority"), 2)
    return (0 if it.get("type") == "voice" else 1, 0 if it.get("themes") else 1,
            prio, -(len(it.get("excerpt") or "") == 0))


def enrich_items(items, max_fetch=None, workers=6, use_cache=True):
    """Enrich thin items in place. Returns stats dict. Cache is persisted."""
    cache = load_cache() if use_cache else {}
    stats = Counter()
    todo = []
    for it in items:
        needs_image = "fallback" in (it.get("image_type") or "") and not it.get("images")
        known_blocked = (it.get("enrichment_error") or "").startswith(("http_403", "robots"))
        if not is_thin(it) and not (needs_image and not known_blocked):
            it.setdefault("enrichment_status", "not_needed")
            it.setdefault("enrichment_error", "")
            it.setdefault("detail_outline", it.get("detail_outline") or [])
            if it.get("image_url") and "fallback" not in (it.get("image_type") or ""):
                it.setdefault("images", [{"url": it["image_url"], "alt": it.get("image_alt", ""),
                                          "type": it.get("image_type", "article"),
                                          "source": it.get("image_source", "")}])
            else:
                it.setdefault("images", [])
            it["is_thin"] = is_thin(it)
            stats["not_needed"] += 1
            continue
        entry = cache.get(it["url"])
        if entry and entry.get("detail"):
            # refetch only if the record claims a newer date than the cache
            if not it.get("date") or it["date"] <= (entry.get("fetched_at") or "")[:10] \
                    or entry.get("status") == "ok_verified_cache":
                apply_detail(it, entry["detail"], entry.get("status") or "ok_cache")
                stats[it["enrichment_status"]] += 1
                continue
        todo.append(it)
    todo.sort(key=_priority_key)
    if max_fetch is not None:
        for it in todo[max_fetch:]:
            it["enrichment_status"] = "skipped_budget"
            it["enrichment_error"] = "fetch budget reached; next run continues"
            it.setdefault("detail_outline", []); it.setdefault("images", [])
            it["is_thin"] = True
            stats["skipped_budget"] += 1
        todo = todo[:max_fetch]

    def work(it):
        detail, err = fetch_detail(it["url"])
        return it, detail, err

    if todo:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            for it, detail, err in ex.map(work, todo):
                if detail:
                    apply_detail(it, detail, "ok")
                    cache[it["url"]] = {"fetched_at": it["enriched_at"], "status": "ok",
                                        "detail": detail}
                    stats["ok"] += 1
                else:
                    it["enrichment_status"] = ("robots_disallowed" if err.startswith("robots")
                                               else "failed")
                    it["enrichment_error"] = err
                    it.setdefault("detail_outline", []); it.setdefault("images", [])
                    it["is_thin"] = is_thin(it)
                    stats[it["enrichment_status"]] += 1
                    stats[f"err:{err}"] += 1
    if use_cache:
        save_cache(cache)
    stats["thin_remaining"] = sum(1 for i in items if i.get("is_thin"))
    stats["total"] = len(items)
    return dict(stats)


def backfill(max_fetch=None, workers=6, ref=None):
    sys.path.insert(0, str(HERE))
    from classify import (classify_items, build_digest, render_digest_md,
                          build_manifest, dump_dataset, load_dataset)
    ref = ref or date(2026, 12, 28)
    official = load_dataset(DATA / "official.json")
    voice = load_dataset(DATA / "voice.json")
    archive = load_dataset(DATA / "archive.json")
    counted = official + voice
    before = {"thin": sum(1 for i in counted if is_thin(i)),
              "real_img": sum(1 for i in counted if "fallback" not in (i.get("image_type") or "")),
              "fallback_img": sum(1 for i in counted if "fallback" in (i.get("image_type") or "")),
              "priority": dict(Counter(i["priority"] for i in counted))}
    print(f"counted={len(counted)} thin_before={before['thin']}", flush=True)
    stats = enrich_items(counted, max_fetch=max_fetch, workers=workers)
    print("enrichment:", json.dumps(stats, ensure_ascii=False), flush=True)
    # Reclassify so summaries/priorities use enriched excerpts+images.
    # Freshness fields and the counted/archive split are preserved as-is.
    preserved = {i["id"]: {k: i.get(k) for k in
                           ("date", "date_type", "freshness_status", "is_counted",
                            "archive_reason", "freshness_exception", "change_status")}
                 for i in counted}
    classify_items(counted, ref)
    for i in counted:
        i.update(preserved[i["id"]])
        if str(i.get("enrichment_status", "")).startswith("ok"):
            ex = (i.get("excerpt") or "").strip()
            i["is_thin"] = not ex or ex.lower() == (i.get("title") or "").strip().lower()
        else:
            i["is_thin"] = is_thin(i)
    official = [i for i in counted if i["type"] == "official"]
    voice = [i for i in counted if i["type"] == "voice"]
    themes = [i for i in counted if i.get("themes")]
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    dump_dataset(DATA, "official.json", official, now)
    dump_dataset(DATA, "voice.json", voice, now)
    dump_dataset(DATA, "themes.json", themes, now)
    events = []
    if (DATA / "events.json").exists():
        events = json.loads((DATA / "events.json").read_text(encoding="utf-8")).get("events", [])
    digest = build_digest(counted, ref, events, archive_count=len(archive))
    (DATA / "daily-digest.json").write_text(
        json.dumps(digest, ensure_ascii=False, indent=2), encoding="utf-8")
    (ROOT / "docs" / "daily-digest.md").write_text(render_digest_md(digest), encoding="utf-8")
    manifest = build_manifest(counted, archive, themes, digest, now, ref)
    manifest["source_package_version"] = "round3-2026-12-28+detail-enrichment"
    (DATA / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    after = {"thin": sum(1 for i in counted if i.get("is_thin")),
             "real_img": sum(1 for i in counted if "fallback" not in (i.get("image_type") or "")),
             "fallback_img": sum(1 for i in counted if "fallback" in (i.get("image_type") or "")),
             "priority": dict(Counter(i["priority"] for i in counted))}
    report = {"before": before, "after": after, "stats": stats,
              "counted": len(counted), "archive": len(archive), "themes": len(themes)}
    (HERE / ".work").mkdir(exist_ok=True)
    (HERE / ".work" / "enrichment-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--backfill", action="store_true")
    ap.add_argument("--work", action="store_true",
                    help="enrich collector/.work/dataset.json in place (pipeline)")
    ap.add_argument("--max-fetch", type=int, default=None)
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    if args.work:
        work = HERE / ".work" / "dataset.json"
        payload = json.loads(work.read_text(encoding="utf-8"))
        stats = enrich_items(payload["items"], max_fetch=args.max_fetch,
                             workers=args.workers)
        work.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        print("detail enrichment:", json.dumps(stats, ensure_ascii=False), flush=True)
    elif args.backfill:
        backfill(max_fetch=args.max_fetch, workers=args.workers)
    else:
        ap.print_help()
