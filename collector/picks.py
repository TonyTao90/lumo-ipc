#!/usr/bin/env python3
"""Curated reading files picks/pains (user spec 2026-12-29 11:10).

- Base = user-provided picks.json/pains.json; manual=true content is
  never overwritten or deleted. Sole exception (newer explicit rule):
  picks image_url only holds a real UI screenshot of THIS change;
  otherwise image_url="" and image_note="无" — store illustration
  images are cleared even on manual items, and reported.
- picks: no 10-item cap, last 6 months, camera-App feature/interaction/
  UI changes only, bug-fix-only excluded. Curated entries live in
  collector/picks_curated.json (manual Word seed + Muse-curated from
  complete version history); daily pipeline never invents Chinese
  rewrites for new versions — it reports uncurated new versions.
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


def write_curated(counted, ref, now):
    curated = load_curated()
    picks, cleared = build_picks(curated, ref)
    pains = build_pains(counted, ref, curated.get("pains_seed"), curated.get("pains_user"))
    errors = validate_picks(picks, ref) + validate_pains(pains)
    report = {"picks": len(picks), "pains_issues": len(pains),
              "picks_manual": sum(1 for p in picks if p.get("manual")),
              "image_cleared": cleared,
              "picks_by_feature": dict(Counter(p.get("feature") for p in picks)),
              "theme_latest": {t: max((p.get("date") or "" for p in picks if p.get("feature")==t), default=None) for t in THEME_FEATURES},
              "seed_source": curated.get("seed_source")}
    if errors:
        return report, errors
    for name, payload in (
            ("picks.json", {"generated_at": now, "last_checked_at": now,
                            "count": len(picks),
                            "window": "近6个月", "manual": True,
                            "seed_source": curated.get("seed_source"),
                            "items": picks}),
            ("pains.json", {"generated_at": now, "last_checked_at": now,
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
                old["generated_at"] = now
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
