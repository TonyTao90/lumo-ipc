#!/usr/bin/env python3
"""Curated reading files picks/pains (user spec 2026-12-29 11:10).

- Base = user-provided picks.json/pains.json; manual=true content is
  never overwritten or deleted. Sole exception (newer explicit rule):
  picks image_url only holds a real UI screenshot of THIS change;
  otherwise image_url="" and image_note="无" — store illustration
  images are cleared even on manual items, and reported.
- picks: no 10-item cap, last 6 months, camera-App feature/interaction/
  UI changes only, bug-fix-only excluded. Curated entries live in
  collector/picks_curated.json (manual Word seed + Muse-curated).
  Daily promotion (2027-01-01): new app versions / official-blog
  items not yet in picks are screened deterministically; only lines
  matching a known feature keyword (or already-Chinese notes) are
  promoted with a labelled rule-template Chinese summary, unknown
  lines are reported uncurated, never guessed. No new content is
  labelled as such; heartbeat never masquerades as content.
- pains: count_30d == len(items) exactly (items are the distinct
  original posts of the last 30 days; same author repeating the same
  issue counts once). count_prev_30d is the verified distinct-post
  count of the previous 30 days (posts not listed). A group needs
  >=2 distinct posts; manual seed groups are preserved even if only
  the manual post currently matches (flagged manual_exception).
"""
import hashlib
import html
import json
import re
import urllib.request
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
FEATURES = {"直播", "回放", "检测", "通知", "隐私", "配网", "其他",
            "跨镜追踪", "基站", "安全报告"}
THEME_FEATURES = ("基站", "跨镜追踪", "安全报告")  # 重点抓取三类
FOCUS_BRANDS = ("eufy", "aosu", "Reolink", "Tapo", "Arlo", "Google Home", "Wyze")  # 品牌优先
# Official blog/help sources for hub themes (App Store What's New rarely
# announces cross-camera tracking / hub / daily-report features).
THEME_SOURCES = [
 {"brand":"eufy","url":"https://us.eufy.com/blogs/security-camera/eufy-nvr-vs-homebase","kind":"official_blog"},
 {"brand":"Reolink","url":"https://support.reolink.com/articles/57217747457305-Introduction-to-Reolink-Cross-Camera-Events/","kind":"official_help"},
 {"brand":"Tapo","url":"https://www.tapo.com/us/faqs/how-to-enable-and-use-aireal-features-in-the-tapo-app","kind":"official_faq"},
 {"brand":"SwitchBot","url":"https://support.switch-bot.com/hc/en-us/articles/46064906022295-How-to-Add-Non-SwitchBot-Cameras-to-SwitchBot-AI-Hub","kind":"official_help"},
 {"brand":"Arlo","url":"https://blog.arlo.com/arlo-innovations/arlo-secure-7/","kind":"official_blog"},
 {"brand":"Wyze","url":"https://support.wyze.com/hc/en-us/articles/55093423050139-What-are-Wyze-Stories","kind":"official_help"},
]
EXCLUDED_TOPICS = re.compile(r"vacuum|mop|扫地|拖地|door lock|smart lock|门锁|"
                             r"breast pump|curtain|blind tilt", re.I)
PICKS_WINDOW_DAYS = 183  # 近6个月

# Strict issue patterns for the manual seed groups: items must actually
# be about the named issue, not the broad category total.
SEED_PATTERNS = {
    "detection": r"no clip to play|misses motion|stops recording|doesn't record|not recording|no recording|clip wasn't saved|why a clip",
    "alerts": r"alarm.{0,80}(trigger|source|started|what set|which device)|which device.{0,50}alarm|started an alarm",
    "pair": r"add cameras to|how to add|adding a camera|add a camera|no cameras showing|only shows my nvr|cannot add|can't add|unable to add",
    "storage": r"(sd card|micro ?sd|storage card).{0,80}format|format.{0,50}(sd|card)",
    "multi_device": r"(?:[89]|\d{2,}) cameras.{0,160}(phone|pain|view|look at)|multiview|need app for pc",
    "battery": r"battery life is very poor|recharge.{0,40}24|battery draining|battery dies|battery dead",
}
VIDEO_SHARE = re.compile(r"VIDEO_URL|video_id=", re.I)


def load_curated():
    path = HERE / "picks_curated.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"manual": False, "picks": [], "pains_seed": []}


def _apply_image_rule(pick, cleared):
    """Rule 6: only a real screenshot of this change; else empty/无."""
    if pick.get("image_note") != "真实界面" or not pick.get("image_url"):
        if pick.get("image_url"):
            cleared.append(pick.get("id"))
        pick = dict(pick)
        pick["image_url"] = ""
        pick["image_note"] = "无"
    return pick


def build_picks(curated, ref):
    cleared = []
    picks, seen = [], set()
    for raw in (curated.get("picks", []) + curated.get("picks_extra", [])
                    + curated.get("picks_theme", [])
                    + curated.get("picks_patch", [])):
        p = _apply_image_rule(raw, cleared)
        if not p.get("manual") and p.get("seed") != "official_theme_sources":
            txt = p.get("change_zh") or ""  # change only: original_text is whole version notes
            if re.search(r"安防报告|每日摘要|AI摘要|故事摘要|daily summary|security report|home brief", txt, re.I):
                p = dict(p); p["feature"] = "安全报告"
                p["tags"] = sorted(set(p.get("tags") or []) | {"安全报告"})
            elif re.search(r"HomeBase|Home Hub|AI Hub|基站", txt, re.I):
                p = dict(p); p["feature"] = "基站"
                p["tags"] = sorted(set(p.get("tags") or []) | {"基站"})
            elif re.search(r"cross[- ]camera|跨镜", txt, re.I):
                p = dict(p); p["feature"] = "跨镜追踪"
                p["tags"] = sorted(set(p.get("tags") or []) | {"跨镜追踪"})
        try:
            d = date.fromisoformat((p.get("date") or "")[:10])
        except ValueError:
            continue
        if (ref - d).days > PICKS_WINDOW_DAYS and not p.get("manual"):
            continue
        key = (p.get("brand"), p.get("version"), p.get("change_zh"))
        if key in seen:
            continue
        seen.add(key)
        picks.append(p)
    picks.sort(key=lambda p: (p.get("date") or "", p.get("brand") or ""),
               reverse=True)
    return picks, cleared


def validate_picks(picks, ref):
    errors = []
    seen = set()
    for p in picks:
        for f in ("id", "brand", "version", "date", "feature", "change_zh",
                  "check_zh", "source_url", "original_text"):
            if not p.get(f):
                errors.append(f"pick missing {f}: {p.get('id')}")
        if p.get("feature") not in FEATURES:
            errors.append(f"bad feature {p.get('feature')}")
        if len(p.get("change_zh") or "") > 20:
            errors.append(f"change_zh >20: {p.get('change_zh')}")
        if p.get("image_note") not in ("真实界面", "无"):
            errors.append(f"bad image_note {p.get('image_note')} {p.get('id')}")
        if p.get("image_note") == "无" and p.get("image_url"):
            errors.append(f"image_note 无 but image_url present {p.get('id')}")
        if p.get("image_note") == "真实界面" and not p.get("image_url"):
            errors.append(f"真实界面 without image_url {p.get('id')}")
        if re.search(r"确认App|确认可|确认能|插入或拔出|点击确认|打开.+确认|进入.+确认",
                     p.get("check_zh") or ""):
            errors.append(f"check_zh is test-step style {p.get('id')}: {p.get('check_zh')}")
        if "安防报告" in (p.get("change_zh") or "") or p.get("feature") == "安全日报":
            errors.append(f"terminology must be 安全报告 {p.get('id')}")
        if EXCLUDED_TOPICS.search(p.get("change_zh") or ""):
            errors.append(f"excluded topic {p.get('change_zh')}")
        try:
            d = date.fromisoformat((p.get("date") or "")[:10])
            if (ref - d).days > PICKS_WINDOW_DAYS and not p.get("manual"):
                errors.append(f"pick older than 6 months {p.get('id')}")
        except ValueError:
            errors.append(f"bad date {p.get('id')}")
        key = (p.get("brand"), p.get("version"), p.get("change_zh"))
        if key in seen:
            errors.append(f"duplicate pick {key}")
        seen.add(key)
        if re.search(r"Download .+ on the App Store|在 App Store 下载",
                     p.get("original_text") or ""):
            errors.append(f"original_text is store description {p.get('id')}")
    return errors


def _discourse_author_text(url, cache):
    """Author + full first-post text for Discourse topics (public .json)."""
    m = re.search(r"^(https://[^/]+/t/(?:[^/]+/)?(\d+))", url or "")
    if not m:
        return None, None
    key = m.group(1)
    if key in cache:
        return cache[key]
    author = text = None
    try:
        req = urllib.request.Request(
            key + ".json",
            headers={"User-Agent": "LumoResearchCollector/1.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=20).read())
        post = data["post_stream"]["posts"][0]
        author = post.get("username")
        raw = post.get("raw") or ""
        if not raw:
            raw = re.sub(r"<[^>]+>", " ", post.get("cooked") or "")
            raw = html.unescape(re.sub(r"\s+", " ", raw)).strip()
        text = raw.strip() or None
    except Exception:
        pass
    cache[key] = (author, text)
    return author, text


def _clean_voice(counted):
    return [i for i in counted if i.get("type") == "voice"
            and len(i.get("excerpt") or "") >= 40
            and not VIDEO_SHARE.search(i.get("excerpt") or "")
            and not re.search(r"love the ease|works? (so|very) (easily|great)|easy to set up", i.get("excerpt") or "", re.I)]


def _distinct_posts(posts, cache):
    """Same author + same issue counts once; near-identical titles once."""
    out, seen_author, seen_title = [], set(), set()
    for i in sorted(posts, key=lambda x: x.get("date") or ""):
        author, full = _discourse_author_text(i.get("url"), cache)
        title_key = re.sub(r"[^a-z0-9]+", "",
                           (i.get("title") or "").lower())[:60]
        if author and author in seen_author:
            continue
        if title_key and title_key in seen_title:
            continue
        if author:
            seen_author.add(author)
        if title_key:
            seen_title.add(title_key)
        out.append((i, author, full))
    return out


def build_pains(counted, ref, seed, user_pains=None):
    if user_pains:
        # User-provided pains.json restored verbatim (manual, never
        # overwritten); counts are the user's, documented in count_basis.
        return [dict(g) for g in user_pains]
    voice = _clean_voice(counted)
    cache = {}

    def in_window(i, lo, hi):
        try:
            d = date.fromisoformat((i.get("date") or "")[:10])
        except ValueError:
            return False
        return lo < d <= hi

    pains = []
    for g in seed or []:
        pat = SEED_PATTERNS.get(g["issue"])
        if pat:
            rx = re.compile(pat, re.I)
            sub = [i for i in voice
                   if rx.search((i.get("title") or "") + " " +
                                (i.get("excerpt") or ""))]
        else:
            sub = [i for i in voice if i.get("issue") == g["issue"]]
        cur = _distinct_posts(
            [i for i in sub if in_window(i, ref - timedelta(days=30), ref)],
            cache)
        prev = _distinct_posts(
            [i for i in sub if in_window(i, ref - timedelta(days=60),
                                         ref - timedelta(days=30))], cache)
        manual_items = g.get("items", [])
        manual_urls = {(it.get("source_url") or "").rstrip("/").lower()
                       for it in manual_items}
        items = []
        for it in manual_items:  # manual content preserved verbatim
            items.append(dict(it))
        for i, author, full in cur:
            if (i.get("url") or "").rstrip("/").lower() in manual_urls:
                continue
            items.append({
                "title_zh": (i.get("title") if any(c in (i.get("title_zh") or "") for c in "｜*") else (i.get("title_zh") or i.get("title"))),
                "brand": i.get("brand_canonical"), "date": i.get("date"),
                "original_text": full or i.get("original_text")
                or i.get("excerpt"),
                "source_url": i.get("url")})
        items.sort(key=lambda x: x.get("date") or "", reverse=True)
        group = {
            "issue": g["issue"], "issue_zh": g["issue_zh"],
            "check_zh": g["check_zh"], "manual": True,
            "seed": g.get("seed", "word_part6"),
            "count_30d": len(items),  # MUST equal len(items)
            "count_prev_30d": len(prev),
            "count_basis": "count_30d=len(items) distinct posts last 30d, "
                           "same author once; count_prev_30d=distinct "
                           "posts previous 30d (not listed)",
            "brands": dict(Counter(it.get("brand") for it in items)
                           .most_common()),
            "items": items,
        }
        if len(items) < 2:
            group["manual_exception"] = (
                "manual seed group preserved; only the manual post "
                "currently matches, no second distinct post in 30d")
        pains.append(group)
    return pains


def validate_pains(pains):
    errors = []
    for p in pains:
        for f in ("issue_zh", "check_zh", "brands", "items"):
            if p.get(f) in (None, "", []):
                errors.append(f"pain missing {f}: {p.get('issue_zh')}")
        if len(p.get("issue_zh") or "") > 16:
            errors.append(f"issue_zh >16: {p.get('issue_zh')}")
        if len(p.get("check_zh") or "") > 20:
            errors.append(f"check_zh >20: {p.get('check_zh')}")
        if len(re.findall(r"[？?]", p.get("check_zh") or "")) > 1:
            errors.append(f"check_zh must be one question: {p.get('check_zh')}")
        if p.get("manual") and p.get("count_basis"):
            pass  # user version counts win, documented in count_basis
        elif p.get("count_30d") != len(p.get("items", [])):
            errors.append(f"count_30d != len(items): {p.get('issue_zh')} "
                          f"{p.get('count_30d')} vs {len(p.get('items', []))}")
        if len(p.get("items", [])) < 2 and not p.get("manual_exception") and not p.get("manual"):
            errors.append(f"pain group <2 posts: {p.get('issue_zh')}")
        urls = [(it.get("source_url") or "").rstrip("/").lower()
                for it in p.get("items", [])]
        if len(urls) != len(set(urls)):
            errors.append(f"duplicate pain items: {p.get('issue_zh')}")
        for it in p.get("items", []):
            for f in ("title_zh", "brand", "date", "original_text",
                      "source_url"):
                if not it.get(f):
                    errors.append(f"pain item missing {f}: {p.get('issue_zh')}")
    return errors


def _hash(obj):
    return hashlib.sha1(json.dumps(obj, ensure_ascii=False, sort_keys=True)
                        .encode()).hexdigest()[:16]


# --- daily promotion: new library/app-history -> picks/pains ---
FEATURE_KEYWORDS = [
    ("安全报告", r"daily summary|security report|home brief|ai summary|每日摘要|安全报告|摘要"),
    ("跨镜追踪", r"cross[- ]camera|跨镜|multi[- ]camera track"),
    ("基站", r"homebase|home hub|ai hub|base station|基站"),
    ("回放", r"playback|回放|录像.*倍速|2×|2x"),
    ("直播", r"live view|live video|直播|双摄|dual[- ]lens|zoom"),
    ("检测", r"detection|detect|检测|识别|no-go zone"),
    ("通知", r"notification|alert|提醒|通知"),
    ("隐私", r"privacy|隐私|共享|share|permission"),
    ("配网", r"pairing|setup|add device|配网|添加设备|蓝牙设备"),
]
CHANGE_TEMPLATES = [
    (r"daily summary|每日摘要", "每日摘要汇总当天关键事件"),
    (r"security report|安全报告", "安全报告汇总重点事件"),
    (r"cross[- ]camera|跨镜", "多台摄像机串联同一人经过"),
    (r"playback.*2|2×|2x|倍速", "更多设备支持存储卡倍速回放"),
    (r"mute|静音", "回放静音设置会被记住"),
    (r"dark mode|暗黑|深色", "更多页面支持深色模式"),
    (r"bluetooth|蓝牙", "支持自动检索蓝牙设备"),
    (r"timestamp|时间戳", "首页封面时间戳显示优化"),
]
CHECK_BY_FEATURE = {
    "安全报告": "没报告时，用户知道原因吗", "跨镜追踪": "一眼能看清人从哪来吗",
    "基站": "接不上时，用户知道原因吗", "回放": "找关键画面要翻多久",
    "直播": "打开画面要等多久", "检测": "认错时，用户能纠正吗",
    "通知": "提醒说清是谁触发的吗", "隐私": "分享范围用户看得懂吗",
    "配网": "下一步该做什么，清楚吗", "其他": "变化用户感知得到吗",
}
BUGFIX_ONLY = re.compile(r"bug fix|fixed some bugs|performance improvement|stability improvement|修复.*问题|优化性能", re.I)

def _promote_line(brand, version, date_s, line, source_url):
    line = line.strip(" ·-•\t")
    if len(line) < 8 or BUGFIX_ONLY.search(line) and len(line) < 60:
        return None
    if EXCLUDED_TOPICS.search(line):
        return None
    feature = next((f for f, pat in FEATURE_KEYWORDS if re.search(pat, line, re.I)), None)
    change = next((c for pat, c in CHANGE_TEMPLATES if re.search(pat, line, re.I)), None)
    if change is None and re.search(r"[\u4e00-\u9fff]", line):
        change = re.sub(r"^\d+[.、]\s*", "", line)[:20]
        feature = feature or "其他"
    if not feature or not change:
        return None
    return {"id": "auto-" + hashlib.sha1(f"{brand}|{version}|{line}".encode()).hexdigest()[:12],
            "brand": brand, "version": version, "date": date_s,
            "feature": feature, "change_zh": change[:20],
            "check_zh": CHECK_BY_FEATURE[feature],
            "image_url": "", "image_note": "无",
            "source_url": source_url, "original_text": line,
            "manual": False, "seed": "daily_promotion",
            "analysis_source": "rule_template",
            "suggestion_zh": "设计建议（推断）：入口与状态说明跟随本次变化同步更新。"}

def promote_picks(existing, counted, ref):
    """Screen new app versions + recent official items into picks."""
    seen = {(p.get("brand"), p.get("version")) for p in existing}
    seen_src = {(p.get("source_url") or "").split("#")[0] for p in existing}
    added, uncurated = [], []
    hist_path = HERE / "app_version_history.json"
    if hist_path.exists():
        hist = json.loads(hist_path.read_text(encoding="utf-8"))
        apps = list(hist.get("apps", {}).values())
        if hist.get("wyze"):
            apps.append({"brand": "Wyze", "source_url": hist["wyze"].get("source_url"),
                         "versions": hist["wyze"].get("versions", [])})
        for app in apps:
            for v in app.get("versions", []):
                if (app.get("brand"), v.get("version")) in seen:
                    continue
                try:
                    d = date.fromisoformat((v.get("date") or "")[:10])
                except ValueError:
                    continue
                if (ref - d).days > 10 or (ref - d).days < 0:
                    continue
                lines = [l for l in re.split(r"\n", v.get("notes") or "") if l.strip()]
                promoted = [x for x in (_promote_line(app["brand"], v["version"],
                            v["date"], l, app.get("source_url")) for l in lines) if x]
                if promoted:
                    for x in promoted:
                        x["original_text"] = v.get("notes") or x["original_text"]
                    added += promoted
                elif lines and not all(BUGFIX_ONLY.search(l) for l in lines):
                    uncurated.append(f"{app['brand']} {v['version']} {v['date']}")
    for i in counted:
        if i.get("type") != "official" or i.get("priority") not in ("P0", "P1"):
            continue
        if i.get("category") not in ("官方博客", "产品发布", "功能更新"):
            continue
        try:
            d = date.fromisoformat((i.get("date") or "")[:10])
        except ValueError:
            continue
        if not (0 <= (ref - d).days <= 7):
            continue
        if (i.get("url") or "").split("#")[0] in seen_src:
            continue
        x = _promote_line(i.get("brand_canonical"), i.get("date"), i.get("date"),
                          i.get("title") or "", i.get("url"))
        if x and len(i.get("excerpt") or "") >= 80:
            x["original_text"] = i.get("excerpt")
            added.append(x)
    # dedupe vs existing change text
    exist_keys = {(p.get("brand"), p.get("version"), p.get("change_zh")) for p in existing}
    dedup, seen_k = [], set()
    for a in added:
        k = (a["brand"], a["version"], a["change_zh"])
        if k in exist_keys or k in seen_k:
            continue
        seen_k.add(k); dedup.append(a)
    return dedup, uncurated

PAIN_MATCH = [
    ("离线", r"offline|离线|disconnect|won't connect|not connecting"),
    ("认成人", r"false (person|detection)|detects? (animal|pet).*person|误报|认错"),
    ("不该提醒", r"too many (alerts|notifications)|notification overload|提醒太多"),
    ("平板", r"tablet|ipad|平板"),
    ("录像太短", r"clip (too short|length)|recording too short|录像太短"),
    ("找不到录像", r"no (clip|recording)|missing recording|找不到录像|没有录像"),
    ("谁触发", r"which device|what triggered|谁触发|触发来源"),
    ("广告", r"ads? (in|on) (the )?app|advertisement|广告"),
    ("电脑或电视", r"pc app|desktop|tv app|电脑|电视"),
    ("电池", r"battery (drain|dies|life)|电池.*没电|耗电"),
    ("格式化", r"format.*(sd|card)|(sd|card).*format|格式化"),
]

def promote_pains(pains, counted, ref):
    """Append new matching voice posts to existing groups (manual items
    untouched); counts stay == len(items). Returns added count."""
    voice = _clean_voice(counted)
    added = 0
    for g in pains:
        pat = next((p for k, p in PAIN_MATCH if k in (g.get("issue_zh") or "")), None)
        if not pat:
            continue
        rx = re.compile(pat, re.I)
        urls = {(it.get("source_url") or "").rstrip("/").lower() for it in g["items"]}
        cands = []
        for i in voice:
            try:
                d = date.fromisoformat((i.get("date") or "")[:10])
            except ValueError:
                continue
            if not (0 <= (ref - d).days <= 30):
                continue
            if (i.get("url") or "").rstrip("/").lower() in urls:
                continue
            if rx.search((i.get("title") or "") + " " + (i.get("excerpt") or "")):
                cands.append(i)
        cands.sort(key=lambda x: x.get("date") or "", reverse=True)
        for i in cands[:3]:
            g["items"].append({
                "title_zh": i.get("title_zh") or i.get("title"),
                "brand": i.get("brand_canonical"), "date": i.get("date"),
                "original_text": i.get("original_text") or i.get("excerpt"),
                "source_url": i.get("url"), "manual": False,
                "cause_zh": i.get("cause_zh"), "suggestion_zh": i.get("suggestion_zh")})
            added += 1
        if cands:
            g["items"].sort(key=lambda x: x.get("date") or "", reverse=True)
            g["count_30d"] = len(g["items"])
            g["brands"] = dict(Counter(it.get("brand") for it in g["items"]).most_common())
    return added


NEW_PAIN_PATTERNS = [
    ("订阅涨价，用户想退订", "涨价后，用户还觉得值吗", r"subscription.*(price|increase|expensive)|price increase|订阅.*涨价"),
    ("固件升级后设备异常", "升级前，用户知道风险吗", r"after (the )?(firmware )?update.*(broke|not work|offline|issue)|升级后.*(异常|不能用)"),
    ("夜视画面看不清", "夜里关键细节看得清吗", r"night vision.*(blurry|dark|poor|unclear)|夜视.*(模糊|看不清)"),
    ("双向通话延迟明显", "对话延迟，用户能忍多久", r"two[- ]way (audio|talk).*(delay|lag)|通话.*延迟"),
    ("太阳能充电跟不上", "电量见底前，用户知道吗", r"solar.*(not charging|won't charge)|太阳能.*(充不上|不充电)"),
    ("隐私担忧，不敢分享", "分享范围，用户看得懂吗", r"privacy concern|who can see|隐私.*担忧"),
]
def discover_pain_groups(pains, counted, ref):
    """新痛点类别：近30天>=2条不同原帖才成组，count==items，manual组不动。"""
    voice = _clean_voice(counted)
    used = {(it.get("source_url") or "").rstrip("/").lower()
            for g in pains for it in g["items"]}
    existing = {g.get("issue_zh") for g in pains}
    new_groups = []
    for issue_zh, check_zh, pat in NEW_PAIN_PATTERNS:
        if issue_zh in existing:
            continue
        rx = re.compile(pat, re.I); cands = []
        for i in voice:
            try: d = date.fromisoformat((i.get("date") or "")[:10])
            except ValueError: continue
            if not (0 <= (ref - d).days <= 30): continue
            if (i.get("url") or "").rstrip("/").lower() in used: continue
            if rx.search((i.get("title") or "") + " " + (i.get("excerpt") or "")):
                cands.append(i)
        cands = [c[0] for c in _distinct_posts(cands, {})][:10]
        if len(cands) < 2:
            continue
        items = [{"title_zh": i.get("title_zh") or i.get("title"),
                  "brand": i.get("brand_canonical"), "date": i.get("date"),
                  "original_text": i.get("original_text") or i.get("excerpt"),
                  "source_url": i.get("url"), "manual": False,
                  "cause_zh": i.get("cause_zh"),
                  "suggestion_zh": i.get("suggestion_zh")} for i in cands]
        new_groups.append({"issue": "auto_" + hashlib.sha1(issue_zh.encode()).hexdigest()[:8],
            "issue_zh": issue_zh[:16], "check_zh": check_zh[:20], "manual": False,
            "count_30d": len(items), "count_prev_30d": None,
            "brands": dict(Counter(it["brand"] for it in items).most_common()),
            "items": items})
    return pains + new_groups, new_groups

def write_curated(counted, ref, now):
    curated = load_curated()
    picks, cleared = build_picks(curated, ref)
    new_picks, uncurated = promote_picks(picks, counted, ref)
    picks = sorted(picks + new_picks, key=lambda p: (p.get("date") or "", p.get("brand") or ""), reverse=True)
    pains = build_pains(counted, ref, curated.get("pains_seed"), curated.get("pains_user"))
    pains_added = promote_pains(pains, counted, ref)
    pains, new_groups = discover_pain_groups(pains, counted, ref)
    pains_added += sum(g["count_30d"] for g in new_groups)
    errors = validate_picks(picks, ref) + validate_pains(pains)
    report = {"picks": len(picks), "pains_issues": len(pains),
              "picks_manual": sum(1 for p in picks if p.get("manual")),
              "image_cleared": cleared,
              "picks_by_feature": dict(Counter(p.get("feature") for p in picks)),
              "theme_latest": {t: max((p.get("date") or "" for p in picks if p.get("feature")==t), default=None) for t in THEME_FEATURES},
              "seed_source": curated.get("seed_source"),
              "new_picks_promoted": len(new_picks),
              "new_picks": [f"{p['brand']} {p['version']} {p['change_zh']}" for p in new_picks],
              "pains_posts_added": pains_added, "new_pain_groups": [g["issue_zh"] for g in new_groups],
              "uncurated_new_versions": uncurated,
              "no_new_curated_content": not new_picks and not pains_added}
    if errors:
        return report, errors
    for name, payload in (
            ("picks.json", {"generated_at": now, "last_checked_at": now,
                            "content_updated_at": now,
                            "count": len(picks),
                            "window": "近6个月", "manual": True,
                            "seed_source": curated.get("seed_source"),
                            "items": picks}),
            ("pains.json", {"generated_at": now, "last_checked_at": now,
                            "content_updated_at": now,
                            "count": len(pains),
                            "manual": True,
                            "seed_source": curated.get("seed_source"),
                            "reference_date": ref.isoformat(),
                            "items": pains})):
        path = DATA / name
        new_hash = _hash(payload["items"])
        if path.exists():
            old = json.loads(path.read_text(encoding="utf-8"))
            if old.get("manual_edited") and _hash(old.get("items")) != new_hash:
                report[name] = "kept manual edit, not overwritten"
                continue
            if _hash(old.get("items")) == new_hash:
                # Heartbeat: content unchanged, but the daily check DID
                # run. Refresh timestamps so the site date proves the
                # check happened (2026-12-30 stale-date incident).
                old["last_checked_at"] = now
                # content_updated_at stays at last real content change;
                # generated_at mirrors it, never the heartbeat.
                old.setdefault("content_updated_at", old.get("generated_at"))
                old["generated_at"] = old["content_updated_at"]
                if name == "pains.json":
                    old["reference_date"] = ref.isoformat()
                path.write_text(json.dumps(old, ensure_ascii=False, indent=1),
                                encoding="utf-8")
                report[name] = "unchanged items, heartbeat timestamp updated"
                continue
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=1),
                        encoding="utf-8")
        report[name] = "updated"
    return report, []
