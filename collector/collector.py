#!/usr/bin/env python3
"""Lumo IPC competitor-data collector (public sources only, stdlib only).

Usage:
  python3 collector.py                 # collect -> .work/dataset.json etc. (run pipeline.py from repo root for data/*.json)

Sources are configured in sources.json. No login, captcha or paywall bypass;
requests are rate-limited and failures are recorded in collect-report.json.
Only short excerpts + source URLs are stored.
"""
import argparse, csv, hashlib, html, json, re, sys, time, urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = HERE / ".work"
WORK.mkdir(exist_ok=True)
UA = {"User-Agent": "LumoResearchCollector/1.0 (+public competitor research; rate-limited)"}
NOW = datetime.now(timezone.utc).isoformat()

TOPICS = {  # site's existing taxonomy (radarConfig.topics)
    "安全报告": r"security report|daily report|summary|recap",
    "家庭共享": r"共享|分享设备|成员权限|sharing|share[ds]? |guest|permission",
    "设备配网": r"配网|蓝牙|添加设备|扫码|initial setup|setup|pairing|qr code|wi-?fi|network|onboard",
    "故障恢复": r"can't|reset|unable|offline|troubleshoot|fail|not work|missing|does not|not record|离线|掉线|故障",
    "消息与事件": r"消息|通知|事件|告警|notification|events?|push alert|alarm|siren|motion|detect",
    "录像回放": r"录像|回放|存储|play ?back|recording|micro ?sd|sd card|download|storage",
    "实时画面": r"直播|实况|云台|夜视|live ?view|stream|night vision|ptz|pan.tilt|zoom|two.way",
    "智能联动": r"自动化|联动|追踪|基站|automation|hub|tracking|smart track|homebase|ai agent|triggers?",
    "硬件状态": r"status light|firmware|battery|charging|status led|固件|电池|充电",
    "界面变化": r"封面|时间戳|首页|界面|深色模式|redesign|dark mode|interface|dashboard|navigation",
}
ISSUES = [  # existing 8 groups first, then expanded categories; rule-based keyword tagging
    ("ads", r"\bads?\b|advertis|promotion|upsell|广告|推广|弹窗"),
    ("overlap", r"overlap|cover(s|ed)? (the|my) (face|screen)|status bar|挡住|遮住|重叠"),
    ("privacy", r"privacy|hacked|security (breach|risk)|隐私|被黑|安全漏洞"),
    ("subscription", r"subscription|paywall|cloud plan|premium|订阅|会员|收费|付费"),
    ("detection", r"false (alarm|alert|detection|positive)|missed|not detect|motion|detect|pir sensor|person detection|误报|漏报|乱报|检测|移动侦测"),
    ("alerts", r"notification|alert|push|推送|通知|告警|提醒"),
    ("connection", r"offline|disconnect|keeps? (going|dropping)|not working|stopped working|掉线|离线|断连|断网|不能用|用不了"),
    ("connected", r"online but|connected but|can'?t view|no video|live view|stream|看不到.*(画面|视频)|直播|实时画面"),
    ("replay", r"playback|play ?back|lag.*clip|fast.?forward|回放|快进"),
    ("storage", r"sd card|storage|recording|record|cloud|存储|录像|内存卡"),
    ("night", r"night vision|night|blurry|image quality|dark|夜视|画质|模糊|看不清"),
    ("battery", r"battery|charging|charge|power|续航|耗电|充电|电池|供电"),
    ("audio", r"two.?way|audio|microphone|speaker|sound|对讲|声音|麦克风"),
    ("crash", r"app (crash|freeze|closes|slow|lag)|crashes|闪退|崩溃|卡死|卡顿"),
    ("firmware", r"firmware|after (the )?update|固件|更新后|升级后"),
    ("pair", r"set ?up|pairing|add(ing)? (a )?(camera|device)|install|connect|wi-?fi|how (to|do)|配网|添加设备|连接|安装|设置"),
]
RELEVANT = re.compile(r"camera|doorbell|\bcam\b|nvr|dvr|security|video|motion|detection|surveillance|门铃|摄像|监控|录像|云台|夜视", re.I)
OMIT = re.compile(r"warranty|refund|shipping|payment|return policy|\border\b|replacement policy|fraud|password reset|compatibility chart|保修|退款|物流", re.I)
BRAND_KEYWORDS = {
    "Wyze": r"\bwyze\b", "Reolink": r"reolink", "eufy": r"eufy", "Tapo": r"\btapo\b|tp-link",
    "Arlo": r"\barlo\b", "Ring": r"\bring\b", "Blink": r"\bblink\b", "Amcrest": r"amcrest",
    "ANNKE": r"annke", "Foscam": r"foscam", "Lorex": r"lorex", "Swann": r"swann",
    "aosu": r"aosu", "Aqara": r"aqara", "EZVIZ": r"ezviz|萤石", "乐橙 Imou": r"imou|乐橙|dahua|大华",
    "米家": r"mi home|xiaomi|米家|小米", "Google Home": r"google home|nest cam", "SwitchBot": r"switchbot",
    "海康": r"hikvision|海康",
}

def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def fetch_json(url):
    return json.loads(fetch(url).decode("utf-8", "ignore"))

def clean_text(s, limit=240):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    s = re.sub(r"@[\w.-]+|[\w.+-]+@[\w-]+\.[\w.]+|https?://\S+", " ", s)  # drop usernames/emails/urls
    s = re.sub(r"\s+", " ", s).strip()
    return s[:limit].rstrip() + ("…" if len(s) > limit else "")

def tags_for(text):
    return [k for k, pat in TOPICS.items() if re.search(pat, text, re.I)][:4] or ["消息与事件"]

def issue_for(text):
    for name, pat in ISSUES:
        if re.search(pat, text, re.I):
            return name
    return "other"

def detect_brand(text, default):
    for brand, pat in BRAND_KEYWORDS.items():
        if re.search(pat, text, re.I):
            return brand
    return default

def make_id(prefix, url):
    return prefix + "-" + hashlib.sha1(url.encode()).hexdigest()[:12]

def first_img(html_text, base=""):
    """First content image in an HTML body (skips avatars/icons/trackers)."""
    for m in re.finditer(r'<img[^>]+src=["\']([^"\']+)["\']', html_text or "", re.I):
        src = html.unescape(m.group(1)).strip()
        if src.startswith("//"): src = "https:" + src
        if base and src.startswith("/"): src = urllib.parse.urljoin(base, src)
        if not src.startswith("http"): continue
        if re.search(r"avatar|icon|logo|emoji|tracking|pixel|badge|spinner|placeholder", src, re.I): continue
        return src
    return ""

def item(type_, brand, source, title, url, date, excerpt, version=None, rating=None,
         image_url="", image_type="", image_source="", image_alt="", date_type="published",
         original_text=""):
    # date_type: published | updated (help-center updated_at, weak) |
    # lastmod (sitemap, weak) | seen | unknown (no date -> archive/quarantine).
    # Weak date types only count as a fresh update when content_hash changes
    # vs the previous snapshot (enforced in classify.apply_freshness).
    text = f"{title} {excerpt}"
    d = {
        "id": make_id("off" if type_ == "official" else "voi", url),
        "type": type_, "brand": brand, "source": source,
        "title": clean_text(title, 180), "url": url,
        "date": (date or "")[:10], "date_type": date_type if date else "unknown",
        "content_hash": hashlib.sha1(
            f"{clean_text(title, 180)}\n{clean_text(excerpt) or clean_text(title)}\n{url}".encode()
        ).hexdigest()[:16],
        "tags": tags_for(text),
        "issue": issue_for(text) if type_ == "voice" else "",
        "excerpt": clean_text(excerpt) or clean_text(title), "collected_at": NOW,
        "image_url": image_url or "", "image_type": image_type if image_url else "",
        "image_source": image_source if image_url else "",
        "image_alt": clean_text(image_alt or title, 120) if image_url else "",
    }
    if original_text: d["original_text"] = original_text
    if version: d["version"] = version
    if rating is not None: d["rating"] = rating
    return d

class Collector:
    def __init__(self, cfg):
        self.cfg = cfg; self.items = []; self.report = []
        self.delay = cfg.get("request_delay_seconds", 0.35)

    def run_source(self, name, fn):
        before = len(self.items)
        try:
            fn()
            self.report.append({"source": name, "ok": True, "items": len(self.items) - before, "error": ""})
        except Exception as e:  # recorded, never silently swallowed
            self.report.append({"source": name, "ok": False, "items": len(self.items) - before,
                                "error": f"{type(e).__name__}: {e}"[:220]})
        time.sleep(self.delay)

    # --- App Store metadata / release notes (iTunes Lookup, public) ---
    def apps(self):
        seen_versions = set()  # same brand+version across regions = one item (keep US, plus CN notes)
        by_region = {}
        for a in self.cfg["apps"]:
            for region in a["regions"]:
                by_region.setdefault(region, {})[str(a["id"])] = a["brand"]
        for region, idmap in by_region.items():
            ids = ",".join(idmap)
            data = fetch_json(f"https://itunes.apple.com/lookup?id={ids}&country={region}")
            for r in data.get("results", []):
                brand = idmap.get(str(r["trackId"]), r.get("trackName", ""))
                vkey = (brand, r.get("version", ""), region == "cn")
                if vkey in seen_versions:
                    continue
                seen_versions.add(vkey)
                # Complete What's New only; NEVER fall back to the store
                # description (that polluted ~half the App Store records).
                notes = (r.get("releaseNotes") or "").strip()
                self.items.append(item(
                    "official", brand, f"App Store {region.upper()}",
                    f"{r.get('trackName','')} · {r.get('version','')}",
                    r.get("trackViewUrl", ""), r.get("currentVersionReleaseDate", ""),
                    notes, version=r.get("version"), original_text=notes,
                    rating=r.get("averageUserRating"),
                    image_url=(r.get("screenshotUrls") or [r.get("artworkUrl512", "")])[0],
                    image_type="app-screenshot",
                    image_source=f"App Store {region.upper()} listing", date_type="published"))
            time.sleep(self.delay)

    # --- Zendesk help centers (official articles) + community posts (voice) ---
    def zendesk(self, center, community=False):
        host, brand = center["host"], center["brand"]
        kind = "community/posts" if community else "help_center/articles"
        require = re.compile(center["require"], re.I) if center.get("require") else RELEVANT
        got = 0
        for page in range(1, center["max_pages"] + 1):
            if got >= center["cap"]: break
            url = f"https://{host}/api/v2/{kind}.json?per_page=100&page={page}"
            if not community:
                url += "&sort_by=updated_at&sort_order=desc"
            try:
                data = fetch_json(url)
            except urllib.error.HTTPError as e:
                if e.code == 400 and not community:  # sort unsupported -> retry plain
                    data = fetch_json(f"https://{host}/api/v2/{kind}.json?per_page=100&page={page}")
                else:
                    raise
            rows = data.get("posts" if community else "articles", [])
            if not rows: break
            for a in rows:
                if got >= center["cap"]: break
                title = a.get("title") or a.get("name") or ""
                body = a.get("details") or a.get("body") or ""
                text = f"{title} {clean_text(body, 400)}"
                if OMIT.search(title) or not require.search(text):
                    continue
                img = first_img(body, a.get("html_url", ""))
                self.items.append(item(
                    "voice" if community else "official", brand,
                    f"{brand} 社区" if community else f"{brand} 帮助中心",
                    title, a.get("html_url", ""),
                    (a.get("created_at") or a.get("updated_at", "")) if community
                    else (a.get("updated_at") or a.get("created_at", "")), body,
                    image_url=img, image_type="community" if community else "article",
                    image_source=f"{brand} {'community' if community else 'help center'} article body",
                    date_type="published" if community else "updated"))
                got += 1
            time.sleep(self.delay)

    # --- Discourse forums (voice) ---
    def discourse(self, forum):
        host, brand, got = forum["host"], forum["brand"], 0
        for page in range(forum["pages"]):
            if got >= forum["cap"]: break
            data = fetch_json(f"https://{host}/latest.json?page={page}")
            topics = data.get("topic_list", {}).get("topics", [])
            if not topics: break
            for t in topics:
                if got >= forum["cap"]: break
                title = t.get("title", "")
                excerpt = t.get("excerpt") or ""
                if OMIT.search(title) or not RELEVANT.search(f"{title} {excerpt}"):
                    continue
                url = f"https://{host}/t/{t.get('slug','topic')}/{t.get('id')}"
                self.items.append(item("voice", brand, f"{brand} 论坛", title, url,
                                       t.get("created_at", ""), excerpt or title,
                                       image_url=t.get("image_url") or "",
                                       image_type="community",
                                       image_source=f"{brand} forum topic image", date_type="published"))
                got += 1
            time.sleep(self.delay)

    # --- RSS forums (voice) ---
    def rss(self, feed):
        root = ET.fromstring(fetch(feed["url"]))
        got = 0
        for it in root.iter("item"):
            if got >= feed["cap"]: break
            title = it.findtext("title", ""); link = it.findtext("link", "")
            desc = it.findtext("description", ""); date = it.findtext("pubDate", "")
            try:
                date = datetime.strptime(date, "%a, %d %b %Y %H:%M:%S %z").date().isoformat()
            except Exception:
                date = ""
            img = ""
            for el in it.iter():
                if el.tag.rsplit("}", 1)[-1] in ("thumbnail", "content") and el.get("url"):
                    img = el.get("url"); break
                if el.tag.rsplit("}", 1)[-1] == "enclosure" and "image" in (el.get("type") or ""):
                    img = el.get("url", ""); break
            img = img or first_img(desc, link)
            brand = detect_brand(f"{title} {desc}", feed["brand"])
            if feed.get("type") != "official" and brand == feed["brand"] and not re.search(r"camera|doorbell|nvr|dvr", f"{title} {desc}", re.I): continue
            self.items.append(item(feed.get("type", "voice"), brand,
                                   feed["name"], title, link, date, desc,
                                   image_url=img, image_type="community",
                                   image_source=f"{feed['name']} RSS", date_type="published"))
            got += 1

    # --- Official sitemaps (official pages; title from slug, date from lastmod) ---
    def sitemap(self, sm, url=None, depth=0, sink=None):
        if depth == 0:
            sink = []
        url = url or sm["url"]
        root = ET.fromstring(fetch(url))
        for el in root.iter():  # strip namespaces (some sitemaps omit xmlns)
            el.tag = el.tag.rsplit("}", 1)[-1]
        include = re.compile(sm["include"], re.I)
        exclude = re.compile(sm["exclude"], re.I) if sm.get("exclude") else None
        generic = {"products", "product", "support", "home", "index", "onlinestore",
                   "online store", "category", "newsroom", "about", "contact"}
        for loc in root.findall(".//sitemap/loc"):
            try: self.sitemap(sm, loc.text.strip(), depth + 1, sink)
            except Exception: pass
        for entry in root.findall(".//url"):
            loc = entry.findtext("loc", "").strip()
            lastmod = entry.findtext("lastmod", "").strip()
            img = ""
            for im in entry.findall(".//image/loc"):
                if im.text and im.text.strip().startswith("http"):
                    img = im.text.strip(); break
            path = urllib.parse.urlparse(loc).path
            if exclude and exclude.search(loc):
                continue
            segments = [urllib.parse.unquote(x) for x in path.strip("/").split("/") if x]
            slug = ""
            for seg in reversed(segments):  # skip numeric ids / locale codes
                cleaned = re.sub(r"\.(html?|php)$", "", seg)
                cleaned = re.sub(r"^\d{6,}[-_]", "", cleaned)  # support-article numeric ids
                if len(cleaned) >= 8 and not cleaned.isdigit():
                    slug = cleaned; break
            title = re.sub(r"[-_]+", " ", slug).strip()
            if (len(title) < 10 or title.lower() in generic
                    or not include.search(loc) or OMIT.search(title)):
                continue
            sink.append(item("official", sm["brand"], sm["name"],
                             title[:1].upper() + title[1:], loc, lastmod, title,
                             image_url=img,
                             image_type=sm.get("image_type", "article"),
                             image_source=f"{sm['name']} sitemap image" if img else "",
                             date_type="lastmod"))
        if depth == 0:
            if sm.get("sort_recent", True):
                sink.sort(key=lambda x: x["date"], reverse=True)
            if sm.get("dedupe_slug"):
                seen_slug, uniq = set(), []
                for it in sink:
                    slug = it["url"].rstrip("/").rsplit("/", 1)[-1].lower()
                    if slug not in seen_slug:
                        seen_slug.add(slug); uniq.append(it)
                sink = uniq
            chosen = sink[:sm["cap"]]
            self.items.extend(chosen)
            return len(chosen)
        return 0

    # --- TP-Link Community thread lists (SSR HTML, voice) ---
    def tplink_community(self, cfg):
        brand, got = cfg["brand"], 0
        require = re.compile(cfg.get("require", "camera|tapo|doorbell"), re.I)
        for page in range(1, cfg["pages"] + 1):
            if got >= cfg["cap"]: break
            url = cfg["url"] + (f"?page={page}" if page > 1 else "")
            page_html = fetch(url).decode("utf-8", "ignore")
            blocks = re.split(r'class="item-wrap"', page_html)[1:]
            if not blocks: break
            for b in blocks:
                if got >= cfg["cap"]: break
                m = re.search(r'href="(/[^"]*/threads/topic/(\d+))"[^>]*>([^<]+)</a>', b)
                if not m: continue
                title = html.unescape(m.group(3)).strip()
                tm = re.search(r'class="text-wrap"><span>(.*?)</span>', b, re.S)
                excerpt = clean_text(tm.group(1)) if tm else title
                if OMIT.search(title) or not require.search(f"{title} {excerpt}"):
                    continue
                # relative times only in list view; leave date empty rather than fabricate
                self.items.append(item("voice", brand, cfg["name"], title,
                                       "https://community.tp-link.com" + m.group(1),
                                       "", excerpt,
                                       image_url=first_img(b, url),
                                       image_type="community",
                                       image_source="TP-Link Community thread list", date_type="unknown"))
                got += 1
            time.sleep(self.delay)

    # --- Ring Community (Sprinklr) topic pages: embedded conversation JSON ---
    def ring_community(self, cfg):
        brand, got = cfg["brand"], 0
        for topic_url in cfg["topics"]:
            if got >= cfg["cap"]: break
            page_html = fetch(topic_url).decode("utf-8", "ignore")
            # Conversation objects in embedded Apollo state
            for m in re.finditer(
                    r'"path":"([^"]+/[^"]+/([0-9a-f]{24}))","title":"((?:[^"\\]|\\.)*)"'
                    r'.*?"createdAt":(\d{13}).*?"content":"((?:[^"\\]|\\.)*)"',
                    page_html, re.S):
                if got >= cfg["cap"]: break
                path, title = m.group(1), json.loads(f'"{m.group(3)}"')
                try:
                    content = json.loads(f'"{m.group(5)}"')
                except Exception:
                    content = ""
                date = datetime.fromtimestamp(int(m.group(4)) / 1000, timezone.utc).date().isoformat()
                if OMIT.search(title) or not RELEVANT.search(f"{title} {clean_text(content)}"):
                    continue
                img = first_img(content, topic_url)
                self.items.append(item(
                    "voice", brand, cfg["name"], title,
                    f"https://community.ring.com/en_GB/conversations/{path}",
                    date, content, image_url=img, image_type="community",
                    image_source="Ring Community post body", date_type="published"))
                got += 1
            time.sleep(self.delay)

    # --- YouTube channel RSS (official videos; thumbnail = real image) ---
    def youtube_rss(self, cfg):
        root = ET.fromstring(fetch(cfg["url"]))
        got = 0
        for entry in root.iter():
            if entry.tag.rsplit("}", 1)[-1] != "entry" or got >= cfg["cap"]:
                continue
            fields = {}
            img = ""
            for el in entry.iter():
                tag = el.tag.rsplit("}", 1)[-1]
                if tag in ("title", "published", "description") and el.text:
                    fields.setdefault(tag, el.text)
                if tag == "thumbnail" and el.get("url"):
                    img = el.get("url")
                if tag == "link" and el.get("href"):
                    fields["link"] = el.get("href")
            title = fields.get("title", "")
            if not title or not RELEVANT.search(f"{title} {fields.get('description','')}"):
                continue
            self.items.append(item("official", cfg["brand"], cfg["name"], title,
                                   fields.get("link", ""), fields.get("published", ""),
                                   fields.get("description", "") or title,
                                   image_url=img, image_type="video-thumbnail",
                                   image_source="YouTube RSS media:thumbnail", date_type="published"))
            got += 1

    def collect(self):
        self.run_source("App Store (iTunes Lookup US/CN)", self.apps)
        for c in self.cfg["zendesk_centers"]:
            self.run_source(f"{c['brand']} 帮助中心 ({c['host']})", lambda c=c: self.zendesk(c))
        for c in self.cfg["zendesk_community"]:
            self.run_source(f"{c['brand']} 社区 ({c['host']})", lambda c=c: self.zendesk(c, community=True))
        for f in self.cfg["discourse"]:
            self.run_source(f"{f['brand']} 论坛 ({f['host']})", lambda f=f: self.discourse(f))
        for f in self.cfg["rss"]:
            self.run_source(f["name"], lambda f=f: self.rss(f))
        for s in self.cfg["sitemaps"]:
            self.run_source(s["name"], lambda s=s: self.sitemap(s))
        for c in self.cfg.get("tplink_community", []):
            self.run_source(c["name"], lambda c=c: self.tplink_community(c))
        for c in self.cfg.get("ring_community", []):
            self.run_source(c["name"], lambda c=c: self.ring_community(c))
        for c in self.cfg.get("youtube_rss", []):
            self.run_source(c["name"], lambda c=c: self.youtube_rss(c))
        for c in self.cfg.get("event_press_sources", []):
            if c.get("kind") == "rss":
                self.run_source(c["name"], lambda c=c: self.rss(c))
            elif c.get("kind") == "sitemap":
                self.run_source(c["name"], lambda c=c: self.sitemap(c))
            else:  # monitor-only: verified event dates live in events.json; no scraping of expo sites
                self.report.append({"source": c["name"], "ok": True, "items": 0,
                                    "error": "monitor-only (see collector/events.json)"})
        # dedupe by normalized URL, keep first
        by_key = {}
        for it in self.items:
            key = it["url"].split("?")[0].rstrip("/").lower()
            if not key:
                continue
            old = by_key.get(key)
            # keep the richer record: real image first, then longer excerpt
            if old is None or (bool(it.get("image_url")), len(it["excerpt"])) > \
                    (bool(old.get("image_url")), len(old["excerpt"])):
                by_key[key] = it
        deduped = list(by_key.values())
        deduped.sort(key=lambda x: x["date"], reverse=True)
        return deduped

def write_outputs(items, report):
    (WORK / "dataset.json").write_text(json.dumps(
        {"collected_at": NOW, "count": len(items), "items": items}, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(WORK / "dataset.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["id", "type", "brand", "source", "title", "url", "date",
                                          "tags", "issue", "excerpt", "version", "rating",
                                          "image_url", "image_type", "image_source", "image_alt",
                                          "date_type", "content_hash", "collected_at"],
                           extrasaction="ignore")
        w.writeheader()
        for it in items:
            w.writerow({**it, "tags": ";".join(it["tags"])})
    summary = {
        "collected_at": NOW, "total": len(items),
        "by_type": dict(Counter(i["type"] for i in items)),
        "by_brand": dict(Counter(i["brand"] for i in items).most_common()),
        "by_source": dict(Counter(i["source"] for i in items).most_common()),
        "by_issue": dict(Counter(i["issue"] for i in items if i["issue"]).most_common()),
        "date_range": [min((i["date"] for i in items if i["date"]), default=""),
                       max((i["date"] for i in items if i["date"]), default="")],
        "image_coverage": {
            "with_image": sum(1 for i in items if i.get("image_url")),
            "real": sum(1 for i in items if i.get("image_url") and "fallback" not in i.get("image_type", "")),
            "fallback": sum(1 for i in items if "fallback" in i.get("image_type", "")),
            "none": sum(1 for i in items if not i.get("image_url")),
            "by_image_type": dict(Counter(i.get("image_type", "") or "none" for i in items).most_common()),
        },
        "sources": report,
    }
    (WORK / "collect-report.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    return summary

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    args = ap.parse_args()
    cfg = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    collector = Collector(cfg)
    items = collector.collect()
    summary = write_outputs(items, collector.report)
    print(json.dumps({k: summary[k] for k in ("total", "by_type", "date_range")}, ensure_ascii=False))
    for r in collector.report:
        print(("OK " if r["ok"] else "FAIL ") + f"{r['source']}: {r['items']} {r['error']}")
