#!/usr/bin/env python3
"""Round-3 thematic collector for Lumo IPC competitor data.

Themes: cross-camera tracking, AI enhancement, security daily report,
local storage, hub binding, add-camera-via-hub.
Public sources only: Discourse search.json, Zendesk help-center/community
search APIs, official sitemaps filtered by theme keywords, and a curated
seed list of verified official/community pages (themes_seeds.json).
Rate-limited; failures recorded. Short excerpts + URLs only.
Usage: python3 themes_collector.py  -> themes_new.json + themes-report.json
"""
import hashlib, html, json, re, time, urllib.error, urllib.parse, urllib.request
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
DELAY = 0.35

THEMES = {
    "cross_camera_tracking": {
        "label": "跨镜追踪",
        "pattern": r"\bcross[- ]?(camera|cam|trigger)|multi[- ]?camera (track|event)|camera[- ]to[- ]camera|跨镜|跨摄像头|接力追踪|多机.*(追踪|拼接|合并事件)|cross[- ]trigger",
        "queries": ["cross-camera tracking", "cross camera tracking", "cross tracking HomeBase", "multi camera tracking"],
    },
    "ai_enhancement": {
        "label": "AI增强",
        "pattern": r"\bAI\b|BionicMind|Aireal|face recognition|facial recognition|vehicle detection|package detection|pet detection|person detection|human detection|smart detection|AI (search|summary|agent|tracking|detection)|generative|Gemini|人脸识别|车辆识别|包裹识别|宠物识别|AI识别|智能识别|AI增强|AI搜索",
        "queries": ["AI detection face recognition", "AI search summary", "BionicMind AI", "AI agent camera", "face recognition subscription"],
    },
    "security_daily_report": {
        "label": "安全日报",
        "pattern": r"security report|daily (security )?(report|summary|recap|digest)|weekly report|smart report|安全日报|每日(报告|总结|摘要)|日报|周报",
        "queries": ["security report", "daily summary report", "daily recap", "weekly report", "smart report"],
    },
    "local_storage": {
        "label": "本地存储",
        "pattern": r"local storage|micro ?sd|sd card|no subscription|without (a )?subscription|expandable storage|usb storage|本地存储|本地录像|内存卡|存储卡|无订阅|免月费.*存储",
        "queries": ["local storage no subscription", "microSD card storage", "HomeBase storage expand", "USB local storage", "hub local recording"],
    },
    "hub_binding": {
        "label": "绑定基站",
        "pattern": r"(homebase|base station|sync module|smart ?hub|hub|基站|网关).{0,40}(pair|bind|connect|setup|set up|add|fail|offline|not connect|绑定|配对|添加|连接|失败)|pair(ing)? (with|to) (the )?(homebase|hub|base station)|绑定基站|基站绑定|添加基站",
        "queries": ["HomeBase pair fail", "base station setup connect", "Sync Module setup", "hub pairing failed", "add HomeBase"],
    },
    "add_camera_via_hub": {
        "label": "从基站添加摄像机",
        "pattern": r"add(ing)? (a |the )?(camera|doorbell|device).{0,30}(homebase|hub|base station|sync module|nvr|system)|camera.{0,20}add(ed)? to (the )?(homebase|hub|nvr)|how many cameras.{0,30}(homebase|hub|sync)|compatible.{0,20}(homebase|hub)|从基站.*添加|基站.*添加摄像|添加摄像.*基站",
        "queries": ["add camera to HomeBase", "add camera to hub", "how many cameras hub", "camera compatible HomeBase", "add camera NVR"],
    },
}
THEME_RX = {k: re.compile(v["pattern"], re.I) for k, v in THEMES.items()}
OMIT = re.compile(r"warranty|refund|shipping|payment|return policy|保修|退款|物流", re.I)
MODEL_RX = re.compile(r"(HomeBase (?:Professional )?S?\d*|HomeBase 3|S380|Sync Module \d|SmartHub|Base Station|Tapo H\d+|Home Hub(?: Pro)?|AI Hub|Hub M\d|Hub 2|NVR|W2[DH])", re.I)

def themes_for(text):
    return [k for k, rx in THEME_RX.items() if rx.search(text or "")]

def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def fetch_json(url):
    return json.loads(fetch(url).decode("utf-8", "ignore"))

def clean(s, limit=240):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    s = re.sub(r"@[A-Za-z0-9_.-]+|[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[A-Za-z.]+|https?://\S+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[:limit].rstrip() + ("…" if len(s) > limit else "")

def first_img(body, base=""):
    for m in re.finditer(r'<img[^>]+src=["\']([^"\']+)["\']', body or "", re.I):
        src = html.unescape(m.group(1)).strip()
        if src.startswith("//"): src = "https:" + src
        if base and src.startswith("/"): src = urllib.parse.urljoin(base, src)
        if src.startswith("http") and not re.search(r"avatar|icon|logo|emoji|pixel|badge|spinner|placeholder", src, re.I):
            return src
    return ""

def make_item(type_, brand, source, title, url, date, excerpt, image_url="", image_type="", image_source="", date_type="published"):
    text = f"{title} {excerpt}"
    th = themes_for(text)
    if not th or OMIT.search(title or ""):
        return None
    m = MODEL_RX.search(text)
    return {
        "id": ("off-" if type_ == "official" else "voi-") + hashlib.sha1(url.encode()).hexdigest()[:12],
        "type": type_, "brand": brand, "source": source,
        "title": clean(title, 180), "url": url, "date": (date or "")[:10],
        "date_type": date_type if date else "unknown",
        "content_hash": hashlib.sha1(
            f"{clean(title, 180)}\n{clean(excerpt) or clean(title)}\n{url}".encode()).hexdigest()[:16],
        "tags": [], "issue": "", "excerpt": clean(excerpt) or clean(title),
        "themes": th, "theme_labels": [THEMES[t]["label"] for t in th],
        "hub_model": m.group(1) if m else "",
        "image_url": image_url or "", "image_type": image_type if image_url else "",
        "image_source": image_source if image_url else "",
        "image_alt": clean(title, 120) if image_url else "",
        "collected_at": NOW, "round": 3,
    }

class TC:
    def __init__(self):
        self.items = {}; self.report = []
    def add(self, it):
        if it and it["url"]:
            old = self.items.get(it["url"])
            if old:
                old["themes"] = sorted(set(old["themes"]) | set(it["themes"]))
                old["theme_labels"] = [THEMES[t]["label"] for t in old["themes"]]
            else:
                self.items[it["url"]] = it
    def run(self, name, fn):
        before = len(self.items)
        try:
            fn(); self.report.append({"source": name, "ok": True, "items": len(self.items)-before, "error": ""})
        except Exception as e:
            self.report.append({"source": name, "ok": False, "items": len(self.items)-before,
                                "error": f"{type(e).__name__}: {e}"[:220]})
        time.sleep(DELAY)

    def discourse_search(self, brand, host):
        queries = sorted({q for t in THEMES.values() for q in t["queries"]})
        for q in queries:
            try:
                data = fetch_json(f"https://{host}/search.json?" + urllib.parse.urlencode({"q": q}))
            except Exception:
                continue
            posts = {p.get("topic_id"): p for p in data.get("posts", [])}
            for t in data.get("topics", [])[:30]:
                p = posts.get(t.get("id"), {})
                excerpt = p.get("blurb") or t.get("excerpt") or ""
                url = f"https://{host}/t/{t.get('slug','topic')}/{t.get('id')}"
                self.add(make_item("voice", brand, f"{brand} 论坛（专题搜索）", t.get("title",""), url,
                                   t.get("created_at",""), excerpt or t.get("title",""),
                                   t.get("image_url") or "", "community", f"{brand} forum topic image", date_type="published"))
            time.sleep(DELAY)

    def zendesk_search(self, brand, host, community=False):
        kind = "community/posts/search" if community else "help_center/articles/search"
        queries = sorted({q for t in THEMES.values() for q in t["queries"]})
        for q in queries:
            try:
                data = fetch_json(f"https://{host}/api/v2/{kind}.json?" +
                                  urllib.parse.urlencode({"query": q, "per_page": 30}))
            except Exception:
                continue
            for a in data.get("results", []):
                title = a.get("title") or a.get("name") or ""
                body = a.get("details") or a.get("body") or a.get("snippet") or ""
                img = first_img(body, a.get("html_url",""))
                self.add(make_item("voice" if community else "official", brand,
                                   f"{brand} {'社区' if community else '帮助中心'}（专题搜索）",
                                   title, a.get("html_url",""),
                                   (a.get("created_at") or a.get("updated_at","")) if community
                                   else (a.get("updated_at") or a.get("created_at","")), body,
                                   img, "community" if community else "article",
                                   f"{brand} {'community' if community else 'help center'} article body",
                                   date_type="published" if community else "updated"))
            time.sleep(DELAY)

    def sitemap_themes(self, brand, name, url, depth=0):
        root = ET.fromstring(fetch(url))
        for el in root.iter():
            el.tag = el.tag.rsplit("}", 1)[-1]
        subs = [e.text.strip() for e in root.findall(".//sitemap/loc") if e.text]
        if subs and depth < 2:
            for s in subs[:12]:
                try: self.sitemap_themes(brand, name, s, depth+1)
                except Exception: pass
                time.sleep(DELAY)
            return
        for u in root.findall(".//url"):
            loc = (u.findtext("loc") or "").strip()
            if not loc: continue
            slug = urllib.parse.unquote(loc.rstrip("/").rsplit("/", 1)[-1])
            title = re.sub(r"[-_]+", " ", slug).strip()
            if not themes_for(f"{title} {loc}"):
                continue
            img = ""
            for e in u.iter():
                if e.tag == "loc" and e is not u.find("loc") and (e.text or "").startswith("http"):
                    img = e.text.strip()
            self.add(make_item("official", brand, f"{name}（专题）", title.title() if title.islower() else title,
                               loc, u.findtext("lastmod") or "", title,
                               img, "article", f"{name} sitemap image", date_type="lastmod"))

    def seeds(self):
        p = HERE / "themes_seeds.json"
        if not p.exists(): return
        for s in json.loads(p.read_text(encoding="utf-8")):
            it = make_item(s["type"], s["brand"], s.get("source","专题精选"), s["title"], s["url"],
                           s.get("date",""), s.get("excerpt",""),
                           s.get("image_url",""), s.get("image_type",""), s.get("image_source",""),
                           date_type=s.get("date_type","published"))
            if it:
                for t in s.get("themes", []):
                    if t in THEMES and t not in it["themes"]:
                        it["themes"].append(t)
                it["theme_labels"] = [THEMES[t]["label"] for t in it["themes"]]
                if s.get("hub_model"): it["hub_model"] = s["hub_model"]
                self.add(it)
            elif s.get("themes"):
                # seed explicitly themed even if regex missed (verified manually)
                it = {"id": ("off-" if s["type"]=="official" else "voi-") + hashlib.sha1(s["url"].encode()).hexdigest()[:12],
                      "type": s["type"], "brand": s["brand"], "source": s.get("source","专题精选"),
                      "title": clean(s["title"],180), "url": s["url"], "date": (s.get("date") or "")[:10],
                      "tags": [], "issue": "", "excerpt": clean(s.get("excerpt","")) or clean(s["title"]),
                      "themes": s["themes"], "theme_labels": [THEMES[t]["label"] for t in s["themes"]],
                      "hub_model": s.get("hub_model",""), "image_url": s.get("image_url",""),
                      "image_type": s.get("image_type",""), "image_source": s.get("image_source",""),
                      "date_type": s.get("date_type","published") if s.get("date") else "unknown",
                      "content_hash": hashlib.sha1(
                          f"{clean(s['title'],180)}\n{clean(s.get('excerpt','')) or clean(s['title'])}\n{s['url']}".encode()
                      ).hexdigest()[:16],
                      "image_alt": "", "collected_at": NOW, "round": 3}
                self.add(it)

def main():
    cfg = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    tc = TC()
    for f in cfg.get("discourse", []):
        tc.run(f"{f['brand']} 论坛专题搜索", lambda f=f: tc.discourse_search(f["brand"], f["host"]))
    for c in cfg.get("zendesk_centers", []):
        tc.run(f"{c['brand']} 帮助中心专题搜索", lambda c=c: tc.zendesk_search(c["brand"], c["host"]))
    for c in cfg.get("zendesk_community", []):
        tc.run(f"{c['brand']} 社区专题搜索", lambda c=c: tc.zendesk_search(c["brand"], c["host"], community=True))
    # extra hub-brand sitemaps (theme-filtered, so caps are naturally small)
    extra = [
        ("Tapo", "Tapo 官网 US", "https://www.tapo.com/sitemap/us.xml"),
        ("Blink", "Blink 帮助", "https://support.blinkforhome.com/sitemap.xml"),
        ("EZVIZ", "EZVIZ 官网", "https://www.ezviz.com/sitemap.xml"),
        ("乐橙 Imou", "Imou 官网", "https://www.imoulife.com/sitemap.xml"),
        ("Lorex", "Lorex 帮助", "https://help.lorex.com/sitemap.xml"),
    ]
    seen_sm = set()
    for sm in cfg.get("sitemaps", []):
        if sm["url"] in seen_sm: continue
        seen_sm.add(sm["url"])
        tc.run(f"{sm['name']} 专题过滤", lambda sm=sm: tc.sitemap_themes(sm["brand"], sm["name"], sm["url"]))
    for brand, name, url in extra:
        if url in seen_sm: continue
        tc.run(f"{name} 专题过滤", lambda b=brand,n=name,u=url: tc.sitemap_themes(b,n,u))
    tc.run("专题精选种子", tc.seeds)
    items = sorted(tc.items.values(), key=lambda x: x["date"], reverse=True)
    (WORK / "themes_new.json").write_text(json.dumps(
        {"collected_at": NOW, "count": len(items), "items": items}, ensure_ascii=False, indent=1), encoding="utf-8")
    (WORK / "themes-report.json").write_text(json.dumps(
        {"collected_at": NOW, "total": len(items),
         "by_theme": {t: sum(t in i["themes"] for i in items) for t in THEMES},
         "by_type": dict(Counter(i["type"] for i in items)),
         "by_brand": dict(Counter(i["brand"] for i in items).most_common()),
         "sources": tc.report}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("themes_new", len(items), Counter(i["type"] for i in items))
    print({t: sum(t in i["themes"] for i in items) for t in THEMES})
    print(Counter(i["brand"] for i in items).most_common())

if __name__ == "__main__":
    main()
