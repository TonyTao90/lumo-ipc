#!/usr/bin/env python3
"""Lumo priority/category classification + daily reading digest.

Adds to every item (existing fields preserved):
  category / category_key / categories[] / subcategory
  priority (P0-P3) / priority_score (0-100) / priority_reasons[]
  designer_tags[] (Chinese) / reading_summary_zh / why_it_matters_zh
  event_name / event_date (only when explicitly stated in title/excerpt)

Rules are deterministic and documented in docs/DATA_CONTRACT.md.
Summaries are templated ONLY from the item's own title/excerpt/source;
nothing is invented. English excerpts are quoted as 原文摘录, not translated.

Standalone (classify staged data + digest + manifest, no network):
  python3 collector/classify.py --date 2026-12-28
Pipeline imports classify_items() / build_digest() / render_digest_md().
"""
import argparse, hashlib, json, re, sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_zh import analyze_items, analysis_coverage

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
DOCS = ROOT / "docs"

CATEGORIES = [
    ("product_launch", "产品发布"), ("product_update", "产品更新"),
    ("feature_update", "功能更新"), ("official_blog", "官方博客"),
    ("event_expo", "发布会/展会"), ("experience_pain", "体验痛点"),
    ("user_complaint", "用户吐槽"), ("hub_theme", "基站专题"),
    ("privacy_security", "隐私安全"), ("subscription_pricing", "订阅与价格"),
    ("industry", "行业动态"),
]
CAT_ZH = dict(CATEGORIES)
ISSUE_ZH = {
    "detection": "检测误报/漏报", "ads": "广告推广打扰", "overlap": "界面遮挡",
    "replay": "回放卡顿", "alerts": "通知提醒问题", "connection": "离线断连",
    "connected": "在线但看不到画面", "pair": "配网/添加设备", "subscription": "订阅收费",
    "privacy": "隐私安全", "battery": "续航供电", "night": "夜视画质",
    "audio": "双向语音", "storage": "存储录像", "crash": "App闪退卡顿",
    "firmware": "固件更新后问题", "other": "其他吐槽",
}
CORE_BRANDS = {"eufy", "Tapo", "Reolink", "Arlo", "Ring", "Wyze", "萤石（EZVIZ）",
               "乐橙 Imou", "米家", "Aqara", "Google Home"}
MID_BRANDS = {"Blink", "SwitchBot", "aosu", "Lorex", "Swann"}

EVENT_PAT = re.compile(r"\bCES\b|\bIFA\b|\bMWC\b|ISC West|ISC East|\bCPSE\b|安博会|"
                       r"trade show|expo\b|exhibition|keynote|发布会|展会|press conference", re.I)
EVENT_NAMES = [("CES", r"\bCES\b"), ("IFA", r"\bIFA\b"), ("MWC", r"\bMWC\b"),
               ("ISC West", r"ISC West"), ("ISC East", r"ISC East"),
               ("CPSE 安博会", r"\bCPSE\b|安博会")]
PRIVACY_PAT = re.compile(r"privacy (policy|incident|breach|concern)|data breach|security (breach|vulnerabilit|incident|flaw)|"
                         r"\bCVE\b|hacked|unauthorized access|encryption|end.to.end|隐私(政策|泄露|事件)|数据泄露|安全漏洞|被黑|加密", re.I)
SUBS_PAT = re.compile(r"subscription|cloud plan|protect plan|premium plan|price (increase|change|hike)|pricing change|"
                      r"paywall|订阅|会员价|涨价|收费调整|云存储套餐", re.I)
LAUNCH_PAT = re.compile(r"introducing|introduces|launch(es|ed|ing)?\b|unveil|debut|now available|new (camera|doorbell|hub|base|nvr|product)|"
                        r"首发|新品发布|正式发布|全新.*(摄像机|门铃|基站)", re.I)
FEATURE_PAT = re.compile(r"new feature|now supports?|adds? (support|the ability)|feature update|ai (detection|tracking|search|summary)|"
                         r"cross-camera|multi-camera|daily (report|summary|brief)|home brief|功能(更新|上线|新增)|新增.*功能|上线.*功能", re.I)
UPDATE_PAT = re.compile(r"firmware|release notes?|version \d|app update|software update|固件|版本更新|更新日志", re.I)
INDUSTRY_PAT = re.compile(r"partnership|partner(s|ship)? with|acqui(re|sition)|merger|matter\b|thread\b|onvif|standard|"
                          r"market (share|report)|合作|收购|行业标准|市场份额", re.I)
NOVEL_PAT = re.compile(r"introducing|launch|unveil|debut|first|new\b|now available|首发|全新|重大", re.I)
HOWTO_PAT = re.compile(r"^(how to|what to do|why|troubleshoot|reset|setup guide)|如何|怎么办|故障排除", re.I)

WHY = {
    "product_launch": "新品定义与定位信号：看它主打什么场景、砍掉什么、基站/订阅如何绑定，直接影响竞品矩阵。",
    "product_update": "版本/固件变化能看出竞品在补什么短板、改什么交互，适合做改版前后对比。",
    "feature_update": "功能上线节奏与付费墙位置，决定用户感知到的‘智能’差异，是体验设计的主战场。",
    "official_blog": "官方叙事口径：竞品想让用户相信什么，往往比参数表更能预示下一步产品方向。",
    "event_expo": "发布会/展会是新品与路线图集中释放的窗口，提前排期能抢到第一手对比素材。",
    "experience_pain": "真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。",
    "user_complaint": "用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。",
    "hub_theme": "基站是生态锁定与跨设备体验的中枢，绑定/加机/追踪/存储流程决定整套系统的口碑。",
    "privacy_security": "隐私与安全事件会瞬间改变品牌信任与合规要求，设计上要预置透明与可控的表达。",
    "subscription_pricing": "订阅与价格策略直接改变功能可用性与用户预期，付费墙位置是关键体验决策。",
    "industry": "合作/标准/并购信号预示生态走向（如 Matter/ONVIF），影响长期兼容与定位。",
}
THEME_WHY = {
    "cross_camera_tracking": "跨镜追踪考验多机协同与轨迹拼接的理解成本，是基站差异化的核心演示点。",
    "ai_enhancement": "AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。",
    "security_daily_report": "安全日报把事件流变成可读叙事，信息密度与噪音控制决定它会不会被关掉。",
    "local_storage": "本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。",
    "hub_binding": "绑定基站是整套系统的第一印象，失败归因是否清楚决定退货率与客服量。",
    "add_camera_via_hub": "从基站加机的入口与台数口径，决定扩容体验是否顺畅、预期是否被管理好。",
}


def parse_date(s):
    try:
        return date.fromisoformat((s or "")[:10])
    except ValueError:
        return None


# ---- freshness policy (schema 1.2.0) ----
# Counted/active = <=180 days old (by a real published/updated/lastmod date),
# plus future-dated verified events. Stale (>180d) and undated-unverified items
# go to data/archive.json and are excluded from manifest total, digest,
# priority counts and site default views. Help-center bulk updated_at and
# sitemap lastmod are weak signals: they only count as a fresh *update* when
# the content hash changed vs the previous snapshot (or the item is new).
COUNTED_MAX_AGE_DAYS = 180

def content_hash(it):
    basis = "\n".join([it.get("title", ""), it.get("excerpt", ""), it.get("url", ""),
                       "|".join(it.get("detail_outline") or [])])
    return hashlib.sha1(basis.encode("utf-8")).hexdigest()[:16]

def infer_date_type(it):
    """Date provenance for legacy items that predate explicit date_type."""
    if it.get("date_type"):
        return it["date_type"]
    if not it.get("date"):
        return "unknown"
    src = it.get("source", "")
    if "sitemap" in src:
        return "lastmod"
    if "帮助中心" in src or "帮助" in src and it.get("type") == "official":
        return "updated"
    return "published"

def apply_freshness(items, ref=None, previous=None, baseline=False):
    """Set date_type/freshness_status/is_counted/archive_reason/content_hash/
    change_status on every item. previous: {id or normalized url: old item}
    from the last published snapshot, for hash-change detection.
    baseline=True means no previous snapshot exists (first reprocess):
    change_status is 'unverified', never claimed new/changed."""
    ref = ref or date.today()
    previous = previous or {}
    for it in items:
        it["content_hash"] = content_hash(it)
        it["date_type"] = infer_date_type(it)
        key = (it.get("url") or "").split("?")[0].rstrip("/").lower()
        old = previous.get(it.get("id")) or previous.get(key)
        if baseline or old is None:
            it["change_status"] = "unverified" if baseline else "new"
        elif old.get("content_hash") == it["content_hash"] or (
                not old.get("content_hash") and content_hash(old) == it["content_hash"]):
            it["change_status"] = "unchanged"
            # Bulk updated_at / lastmod churn is not newness: keep the old
            # date so an untouched help article ages out on schedule.
            if it["date_type"] in ("updated", "lastmod") and old.get("date"):
                it["date"] = old["date"]
                it["date_type"] = old.get("date_type") or it["date_type"]
        else:
            it["change_status"] = "changed"
        d = parse_date(it.get("date"))
        it["freshness_exception"] = ""
        if d is None:
            it["freshness_status"] = "undated"
            it["is_counted"] = False
            it["archive_reason"] = "undated_unverified"
            continue
        age = (ref - d).days
        if age < 0:
            # Future-dated: counted only as a verified event/expo item.
            if it.get("category_key") == "event_expo" or it.get("event_date"):
                it["freshness_status"] = "fresh"
                it["is_counted"] = True
                it["archive_reason"] = ""
                it["freshness_exception"] = "future_verified_event"
            else:
                it["freshness_status"] = "undated"
                it["is_counted"] = False
                it["archive_reason"] = "future_date_unverified"
            continue
        it["freshness_status"] = ("fresh" if age <= 30 else "recent" if age <= 90
                                  else "aging" if age <= COUNTED_MAX_AGE_DAYS else "stale")
        it["is_counted"] = age <= COUNTED_MAX_AGE_DAYS
        it["archive_reason"] = "" if it["is_counted"] else "stale_over_180_days"
    return items

def split_counted_archive(items):
    counted = [i for i in items if i.get("is_counted")]
    archive = [i for i in items if not i.get("is_counted")]
    return counted, archive

def coverage(sub):
    real = sum(1 for i in sub if i.get("image_url") and "fallback" not in i.get("image_type", ""))
    fb = sum(1 for i in sub if "fallback" in i.get("image_type", ""))
    return {"total": len(sub), "real": real, "fallback": fb, "none": len(sub) - real - fb,
            "real_pct": round(100 * real / len(sub), 1) if sub else 0}

def build_manifest(counted, archive, themes, digest, now, ref, quality=None):
    """Headline total = counted only. Archive is reported separately and
    never added into total/by_priority/by_category."""
    return {
        "schema_version": "1.5.0", "source_package_version": "daily-pipeline",
        "generated_at": now, "last_checked_at": now,
        "reference_date": ref.isoformat(),
        "total": len(counted), "archive_count": len(archive),
        "grand_total_including_archive": len(counted) + len(archive),
        "counts": {"official": sum(i["type"] == "official" for i in counted),
                   "voice": sum(i["type"] == "voice" for i in counted),
                   "themes": len(themes)},
        "archive_counts": {"official": sum(i["type"] == "official" for i in archive),
                           "voice": sum(i["type"] == "voice" for i in archive),
                           "themes": sum(1 for i in archive if i.get("themes"))},
        "freshness_policy": {
            "counted_max_age_days": COUNTED_MAX_AGE_DAYS,
            "counted": "date within 180 days, or future-dated verified event",
            "archive": "stale >180 days or undated-unverified -> data/archive.json, excluded from total/digest/site defaults",
            "bulk_update_rule": "help-center updated_at / sitemap lastmod only count as a fresh update when content_hash changed vs previous snapshot or item is new",
        },
        "by_freshness": dict(Counter(i["freshness_status"] for i in counted + archive)),
        "by_freshness_counted": dict(Counter(i["freshness_status"] for i in counted)),
        "by_archive_reason": dict(Counter(i["archive_reason"] for i in archive)),
        "by_brand_canonical": dict(Counter(i.get("brand_canonical") or i["brand"] for i in counted).most_common()),
        "by_brand": dict(Counter(i["brand"] for i in counted).most_common()),
        "by_theme": {t: sum(t in i.get("themes", []) for i in counted)
                     for t in ["cross_camera_tracking", "ai_enhancement", "security_daily_report",
                               "local_storage", "hub_binding", "add_camera_via_hub"]},
        "by_priority": dict(Counter(i["priority"] for i in counted)),
        "by_category": dict(Counter(i["category"] for i in counted).most_common()),
        "by_category_key": dict(Counter(i["category_key"] for i in counted).most_common()),
        "by_source": dict(Counter(i["source"] for i in counted).most_common()),
        "enrichment": {
            "thin_counted": sum(1 for i in counted if i.get("is_thin")),
            "thin_rate_counted": round(sum(1 for i in counted if i.get("is_thin")) / len(counted), 4) if counted else 0,
            "thin_themes": sum(1 for i in themes if i.get("is_thin")),
            "by_status": dict(Counter(i.get("enrichment_status") or "unknown" for i in counted)),
            "with_gallery_images": sum(1 for i in counted if i.get("images")),
            "note": "thin = sitemap/list-only record without a real body excerpt; "
                    "detail enrichment fetches the original page (robots honoured, "
                    "cached in collector/enrichment_cache.json). Fallback images "
                    "remain labelled and are never item screenshots.",
        },
        "analysis_zh": analysis_coverage(counted),
        "data_quality": quality or {},
        "digest": {"date": ref.isoformat(), "must_read_p0_p1": len(digest["must_read_all_ids"]),
                   "files": ["data/daily-digest.json", "docs/daily-digest.md"]},
        "image_coverage": {"all": coverage(counted), "archive": coverage(archive),
                           "official": coverage([i for i in counted if i["type"] == "official"]),
                           "voice": coverage([i for i in counted if i["type"] == "voice"]),
                           "themes": coverage(themes),
                           "by_image_type": dict(Counter(i.get("image_type") or "none" for i in counted).most_common())},
        "files": ["data/picks.json", "data/pains.json",
                  "data/official.json", "data/voice.json", "data/themes.json", "data/archive.json",
                  "data/synonyms.json", "data/brands.json", "data/source-registry.json",
                  "data/daily-digest.json", "data/events.json", "docs/daily-digest.md"]
                 + [f"data/{q.name}" for q in sorted(DATA.glob("official-*.json"))]
                 + [f"data/{q.name}" for q in sorted(DATA.glob("archive-*.json"))],
        "notes": "total counts ONLY fresh/recent/aging (<=180d) items plus verified future events. "
                 "archive.json holds stale/undated reference items and is NOT part of total. "
                 "themes.json is the counted subset of official+voice; do not add it to total. "
                 "Fallback images are labelled and are not item screenshots.",
    }


def classify_one(it, ref, cluster_sizes):
    title, excerpt, source = it.get("title", ""), it.get("excerpt", ""), it.get("source", "")
    text = f"{title} {excerpt} {source}"
    themes = it.get("themes") or []
    cats = []

    def add(key):
        if key not in cats:
            cats.append(key)

    is_event = bool(EVENT_PAT.search(text))
    is_privacy = bool(PRIVACY_PAT.search(text)) or it.get("issue") == "privacy"
    is_subs = bool(SUBS_PAT.search(text)) or it.get("issue") == "subscription"
    is_launch = it["type"] == "official" and bool(LAUNCH_PAT.search(title))
    is_blog = "博客" in source or "blog" in source.lower() or "新闻" in source
    is_feature = bool(FEATURE_PAT.search(text)) or "ai_enhancement" in themes \
        or "security_daily_report" in themes
    is_update = bool(UPDATE_PAT.search(text)) or source.startswith("App Store") or bool(it.get("version"))
    is_industry = bool(INDUSTRY_PAT.search(text))

    if is_event: add("event_expo")
    if is_privacy: add("privacy_security")
    if is_subs: add("subscription_pricing")
    if themes: add("hub_theme")
    if is_launch: add("product_launch")
    if is_feature: add("feature_update")
    if is_blog: add("official_blog")
    if is_update: add("product_update")
    if is_industry: add("industry")
    if it["type"] == "voice":
        add("user_complaint")
        if it.get("issue") not in ("", "other"):
            add("experience_pain")

    # primary category: strongest signal first
    if is_event:
        primary, sub = "event_expo", next((n for n, p in EVENT_NAMES if re.search(p, text, re.I)), "发布会/展会动态")
    elif is_privacy and (it["type"] == "official" or it.get("issue") == "privacy"):
        primary, sub = "privacy_security", "隐私/安全事件与政策"
    elif is_launch:
        primary, sub = "product_launch", "新品/新系列发布"
    elif "cross_camera_tracking" in themes or "hub_binding" in themes or "add_camera_via_hub" in themes:
        primary = "hub_theme"
        sub = "、".join(it.get("theme_labels") or ["基站专题"])
    elif is_subs:
        primary, sub = "subscription_pricing", "订阅套餐/价格变化"
    elif it["type"] == "voice":
        # interaction/flow friction = 体验痛点 (design-actionable); rest = 用户吐槽
        primary = "experience_pain" if it.get("issue") in (
            "detection", "overlap", "replay", "alerts", "pair", "connected") else "user_complaint"
        sub = ISSUE_ZH.get(it.get("issue") or "other", "其他吐槽")
    elif is_feature:
        primary, sub = "feature_update", "功能上线/增强"
    elif is_blog:
        primary, sub = "official_blog", "官方博客/新闻稿"
    elif is_industry:
        primary, sub = "industry", "合作/标准/行业信号"
    elif themes:
        primary, sub = "hub_theme", "、".join(it.get("theme_labels") or ["基站专题"])
    elif is_update:
        primary, sub = "product_update", "App/固件/版本更新"
    else:
        primary, sub = "product_update", "官方资料参考（帮助/产品页）"
    if primary not in cats:
        cats.insert(0, primary)
    else:
        cats.remove(primary); cats.insert(0, primary)

    # ---- priority scoring (0-100), rules documented in DATA_CONTRACT ----
    score, reasons = 0, []
    d = parse_date(it.get("date"))
    age = (ref - d).days if d else None
    if age is not None and age < 0:
        age = 0
    recency = [(1, 30), (3, 26), (7, 22), (14, 17), (30, 12), (90, 7), (180, 4), (365, 2)]
    r = next((v for limit, v in recency if age is not None and age <= limit), 0)
    if it.get("date_type") == "lastmod" and it.get("change_status") != "changed":
        r //= 2  # sitemap lastmod is a weak bulk signal, not a launch date
    score += r
    if r >= 22: reasons.append(f"新鲜度高（{age}天内）")
    cat_w = {"product_launch": 22, "event_expo": 22, "privacy_security": 22,
             "feature_update": 18, "hub_theme": 16, "subscription_pricing": 15,
             "product_update": 12, "user_complaint": 12, "experience_pain": 12,
             "official_blog": 10, "industry": 8}
    score += cat_w.get(primary, 8)
    brand = it.get("brand_canonical") or it.get("brand", "")
    score += 12 if brand in CORE_BRANDS else 8 if brand in MID_BRANDS else 5
    if brand in CORE_BRANDS: reasons.append("核心竞品品牌")
    if themes:
        strong = {"cross_camera_tracking", "hub_binding", "add_camera_via_hub", "security_daily_report"}
        score += 10 if strong & set(themes) else 5
        reasons.append("基站六专题相关")
    score += min(6, 2 * len(it.get("concept_tags") or []))
    if it["type"] == "voice" and it.get("issue") not in ("", "other"):
        score += 6
        heat = cluster_sizes.get((brand, it.get("issue")), 0)
        score += min(6, heat // 5)
        if heat >= 15: reasons.append(f"同品牌同类吐槽聚集（{heat}条）")
    if is_blog or "产品页" in source or source.startswith("App Store"):
        score += 8; reasons.append("官方一手来源")
    elif it["type"] == "official":
        score += 5
    else:
        score += 4
    if it.get("image_url") and "fallback" not in (it.get("image_type") or ""):
        score += 3
    if NOVEL_PAT.search(title):
        score += 8; reasons.append("含发布/新品信号词")
    if re.search(r"breach|vulnerabilit|leak|漏洞|泄露", text, re.I):
        score += 10; reasons.append("安全事件信号")
    if HOWTO_PAT.search(title) and it["type"] == "official":
        score -= 8
    if "帮助中心" in source or "帮助" in source:
        score -= 8  # help-center date is bulk updated_at, not a launch date
    if it.get("date_type") == "lastmod" and it["type"] == "official":
        score -= 10  # sitemap lastmod product/reference page, not a launch
        reasons.append("sitemap参考页（lastmod非发布日期）")
    if "产品页" in source or "FAQ" in source:
        score -= 15  # evergreen product/FAQ reference page; lastmod != launch
        reasons.append("产品/FAQ参考页（非发布动态）")
    if not excerpt or excerpt.strip().lower() == title.strip().lower():
        score -= 12  # slug-only product/support pages carry little reading value
    if age is not None and age > 730:
        score -= 10
    if age is None:
        score -= 3
    score = max(0, min(100, score))

    if score >= 72:
        priority = "P0"
    elif score >= 58:
        priority = "P1"
    elif score >= 38:
        priority = "P2"
    else:
        priority = "P3"
    if age is not None and age > 90 and priority in ("P0", "P1") and primary != "event_expo":
        priority = "P2"; reasons.append("超过90天降为P2（存档参考）")
    # P0 gate: must be recent + a must-read category; bulk help-center updates never P0
    p0_signal = primary in ("product_launch", "event_expo", "privacy_security") or (
        primary in ("feature_update", "hub_theme", "subscription_pricing")
        and (NOVEL_PAT.search(title) or source.startswith("App Store"))
        and not any(k in source for k in ("帮助", "产品页", "FAQ", "sitemap"))
        and it["type"] == "official")
    if priority == "P0" and (not p0_signal or age is None or age > 14):
        priority = "P1"
        reasons.append("P0门槛未满足（类别/时效）降为P1")

    # event name/date only when explicitly present
    event_name = next((n for n, p in EVENT_NAMES if re.search(p, text, re.I)), "")
    event_date = ""
    m = re.search(r"(20\d{2})[-/年](\d{1,2})[-/月](\d{1,2})", title + " " + excerpt)
    if event_name and m:
        event_date = f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"

    tags = []
    for t in [CAT_ZH[primary]] + (it.get("theme_labels") or []) + (it.get("concept_tags") or []) \
            + ([ISSUE_ZH[it["issue"]]] if it.get("issue") in ISSUE_ZH and it["type"] == "voice" else []) \
            + ([it["hub_model"]] if it.get("hub_model") else []) \
            + (["基站"] if themes or it.get("hub_model") else []):
        if t and t not in tags:
            tags.append(t)
    tags = tags[:8]

    brand_zh = brand
    if excerpt and excerpt.strip() != title.strip():
        summary = f"【{brand_zh}·{source}】{title}。原文摘录：{excerpt[:140]}"
        outline = [o for o in (it.get("detail_outline") or []) if o][:3]
        if outline:
            summary += " 结构：" + " / ".join(outline)
    else:
        summary = f"【{brand_zh}·{source}】{title}。仅有标题与链接信息，需打开原文确认细节。"
    why = next((THEME_WHY[t] for t in themes if t in THEME_WHY), WHY[primary])

    it.update({
        "category": CAT_ZH[primary], "category_key": primary,
        "categories": [CAT_ZH[c] for c in cats], "subcategory": sub,
        "priority": priority, "priority_score": score,
        "priority_reasons": reasons or ["常规参考"],
        "designer_tags": tags, "reading_summary_zh": summary,
        "why_it_matters_zh": why,
        "event_name": event_name, "event_date": event_date,
    })
    return it


def classify_items(items, ref=None):
    ref = ref or date.today()
    clusters = Counter((i.get("brand_canonical") or i.get("brand"), i.get("issue"))
                       for i in items if i["type"] == "voice")
    for it in items:
        classify_one(it, ref, clusters)
    # Chinese analysis layer (schema 1.4.0): summary_zh / cause_zh /
    # suggestion_zh below the English source; Muse owns content, Codex renders.
    analyze_items(items)
    return items


def _brief(it):
    return {k: it.get(k, "") for k in
            ("id", "priority", "priority_score", "category", "subcategory", "brand_canonical",
             "source", "title", "date", "url", "image_url", "image_type",
             "reading_summary_zh", "why_it_matters_zh", "designer_tags", "theme_labels",
             "summary_zh", "cause_zh", "suggestion_zh", "analysis_source",
             "analysis_confidence", "excerpt",
             "date_type", "freshness_status", "is_counted", "change_status",
             "images", "detail_outline", "enrichment_status", "is_thin")}


def build_digest(items, ref, events=None, archive_count=0):
    # items MUST be counted-only; archive items never enter the digest.
    items = sorted(items, key=lambda i: (-i["priority_score"], i.get("date") or ""), reverse=False)
    items = sorted(items, key=lambda i: i["priority_score"], reverse=True)
    must = [i for i in items if i["priority"] in ("P0", "P1")]
    # brand-diversified top list for reading (max 3 per brand in top 20)
    top, per_brand, seen_titles = [], Counter(), set()
    for i in must:
        b = i.get("brand_canonical") or i["brand"]
        tkey = re.sub(r"[^a-z0-9\u4e00-\u9fff]", "", i["title"].lower())[:60]
        if per_brand[b] >= 3 or tkey in seen_titles:
            continue
        seen_titles.add(tkey)
        top.append(i); per_brand[b] += 1
        if len(top) >= 20:
            break
    by_cat = {}
    for key, zh in CATEGORIES:
        sub = [i for i in items if i["category_key"] == key]
        if sub:
            by_cat[zh] = {"count": len(sub),
                          "p0_p1": sum(i["priority"] in ("P0", "P1") for i in sub),
                          "top": [_brief(i) for i in sub[:5]]}
    # pain clusters: last 30d vs prior 30d by issue
    def window(lo, hi):
        return Counter(i.get("issue") for i in items if i["type"] == "voice"
                       and parse_date(i.get("date")) and lo <= parse_date(i["date"]) <= hi)
    recent = window(ref - timedelta(days=29), ref)
    prior = window(ref - timedelta(days=59), ref - timedelta(days=30))
    pain = []
    for issue, n in recent.most_common():
        if issue in ("", "other"):
            continue
        samples = [i for i in items if i["type"] == "voice" and i.get("issue") == issue
                   and parse_date(i.get("date")) and ref - timedelta(days=29) <= parse_date(i["date"]) <= ref][:3]
        pain.append({"issue": issue, "issue_zh": ISSUE_ZH.get(issue, issue),
                     "last_30d": n, "prior_30d": prior.get(issue, 0),
                     "delta": n - prior.get(issue, 0),
                     "brands": dict(Counter(i.get("brand_canonical") or i["brand"] for i in items
                                            if i["type"] == "voice" and i.get("issue") == issue
                                            and parse_date(i.get("date"))
                                            and ref - timedelta(days=29) <= parse_date(i["date"]) <= ref).most_common(5)),
                     "samples": [_brief(i) for i in samples]})
    pain.sort(key=lambda p: (p["delta"], p["last_30d"]), reverse=True)
    hub = [i for i in items if i.get("themes")]
    hub_recent = [i for i in hub if parse_date(i.get("date"))
                  and ref - timedelta(days=29) <= parse_date(i["date"]) <= ref]
    upcoming = [e for e in (events or []) if parse_date(e.get("start_date"))
                and parse_date(e["start_date"]) >= ref]
    upcoming.sort(key=lambda e: e["start_date"])
    return {
        "date": ref.isoformat(),
        "generated_for": "Codex 每日阅读：先读 manifest.json，再读本 digest，最后按需读 data/*.json 原始条目",
        "counts": {"total": len(items), "archive_excluded": archive_count,
                   "official": sum(i["type"] == "official" for i in items),
                   "voice": sum(i["type"] == "voice" for i in items),
                   "themes_subset": len(hub),
                   "by_priority": dict(Counter(i["priority"] for i in items)),
                   "by_category": dict(Counter(i["category"] for i in items).most_common())},
        "must_read_top20": [_brief(i) for i in top],
        "must_read_all_ids": [i["id"] for i in must],
        "by_category": by_cat,
        "pain_clusters": pain[:8],
        "hub_themes": {"total": len(hub), "last_30d": len(hub_recent),
                       "by_theme": dict(Counter(t for i in hub for t in i.get("theme_labels", []))),
                       "top_recent": [_brief(i) for i in sorted(
                           hub_recent, key=lambda i: i["priority_score"], reverse=True)[:10]]},
        "upcoming_events": upcoming,
        "event_monitor_sources": [
            "CES 官网 ces.tech（CTA）", "IFA Berlin 官网 ifa-berlin.com", "MWC 官网 mwcbarcelona.com",
            "ISC 官网 iscevents.com（原 ISC West）", "CPSE 安博会官网", "各品牌 newsroom/press/blog RSS 与 sitemap"],
        "notes": "本摘要只含计入数据（<=180天或已核验未来展会）；过期/无日期条目在 data/archive.json，不计入总数、不进今日必读。"
                 "优先级为规则评分（见 docs/DATA_CONTRACT.md）；英文摘录为原文引用，"
                 "其下中文摘要/可能原因/设计建议为 Muse 数据层分析（analysis_source 标明 curated/glossary_rule/template，"
                 "规则生成不是人工翻译，可能原因为推断）；"
                 "兜底图 image_type 含 fallback，必须标注“示意图·非本条截图”；不得编造条目/日期/计数。",
    }


def render_digest_md(digest):
    c = digest["counts"]
    lines = [f"# Lumo 每日阅读摘要 · {digest['date']}", "",
             f"计入数据 {c['total']} 条 = 官方 {c['official']} + 吐槽 {c['voice']}"
             f"（另有过期/无日期归档 {c.get('archive_excluded', 0)} 条在 data/archive.json，不计入总数）；"
             f"基站专题子集 {c['themes_subset']} 条（计入数据的子集，不相加）。",
             f"优先级分布：{c['by_priority']}。Codex 阅读顺序：manifest → 本摘要 → data/*.json 原始条目。", "",
             "## 今日必读（P0/P1，品牌限流 Top 20）", ""]
    for i in digest["must_read_top20"]:
        lines.append(f"- **[{i['priority']}·{i['priority_score']}] {i['brand_canonical']}｜{i['category']}** "
                     f"{i['title']}（{i['date'] or '日期未标注'}，{i['source']}）")
        lines.append(f"  - 英文摘要：{i.get('excerpt') or i['title']}")
        lines.append(f"  - 中文摘要：{i.get('summary_zh') or i['reading_summary_zh']}")
        if i.get("cause_zh"):
            lines.append(f"  - {i['cause_zh']}")
        if i.get("suggestion_zh"):
            lines.append(f"  - {i['suggestion_zh']}")
        lines.append(f"  - 为什么重要：{i['why_it_matters_zh']} 原文：{i['url']}")
    lines += ["", "## 按类别分组", ""]
    for zh, g in digest["by_category"].items():
        lines.append(f"- **{zh}**：{g['count']} 条（P0/P1 {g['p0_p1']} 条）")
        for i in g["top"][:3]:
            lines.append(f"  - [{i['priority']}] {i['brand_canonical']} {i['title']}（{i['date'] or '无日期'}）{i['url']}")
    lines += ["", "## 痛点升温（近30天 vs 前30天，按问题类型）", ""]
    for p in digest["pain_clusters"]:
        lines.append(f"- **{p['issue_zh']}**：近30天 {p['last_30d']} 条（前30天 {p['prior_30d']}，变化 {p['delta']:+d}），"
                     f"主要品牌 {p['brands']}")
    lines += ["", "## 基站专题动态", "",
              f"专题共 {digest['hub_themes']['total']} 条，近30天 {digest['hub_themes']['last_30d']} 条；"
              f"分布 {digest['hub_themes']['by_theme']}。", ""]
    for i in digest["hub_themes"]["top_recent"][:5]:
        lines.append(f"- [{i['priority']}] {i['brand_canonical']} {'/'.join(i['theme_labels'])} {i['title']} {i['url']}")
    lines += ["", "## 即将到来的发布会/展会", ""]
    if digest["upcoming_events"]:
        for e in digest["upcoming_events"]:
            lines.append(f"- **{e['name']}**：{e['start_date']} ~ {e.get('end_date','')}，{e.get('location','')}。"
                         f"{e.get('note','')} 来源：{e.get('source_url','')}")
    else:
        lines.append("- 暂无已核验日期的 upcoming 展会（不编造日期）。")
    lines.append(f"- 持续监控源：{'；'.join(digest['event_monitor_sources'])}")
    lines += ["", "---", digest["notes"], ""]
    return "\n".join(lines)


MAX_FILE_BYTES = 3_500_000  # GitHub push/API body limits: chunk larger datasets

def dump_dataset(data_dir, name, subset, now):
    """Write {generated_at,count,items}; if >MAX_FILE_BYTES, split into
    <stem>-1.json, <stem>-2.json ... and make <name> an index with parts[].
    Readers must follow parts when present (see load_dataset)."""
    payload = {"generated_at": now, "count": len(subset), "items": subset}
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    stem = name[:-5] if name.endswith(".json") else name
    if len(text.encode("utf-8")) <= MAX_FILE_BYTES:
        (data_dir / name).write_text(text, encoding="utf-8")
        return [name]
    parts, chunk, size = [], [], 0
    for it in subset:
        n = len(json.dumps(it, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) + 1
        if chunk and size + n > MAX_FILE_BYTES:
            parts.append(chunk); chunk, size = [], 0
        chunk.append(it); size += n
    if chunk: parts.append(chunk)
    names = []
    for idx, part in enumerate(parts, 1):
        pname = f"{stem}-{idx}.json"; names.append(pname)
        (data_dir / pname).write_text(json.dumps(
            {"generated_at": now, "count": len(part), "part": idx,
             "parts_total": len(parts), "items": part},
            ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (data_dir / name).write_text(json.dumps(
        {"generated_at": now, "count": len(subset), "chunked": True,
         "parts": [f"data/{n}" for n in names], "items": []},
        ensure_ascii=False, indent=2), encoding="utf-8")
    return [name] + names

def load_dataset(path):
    """Load a dataset file, following chunk parts[] when present."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not data.get("chunked"):
        return data.get("items", [])
    items = []
    for rel in data.get("parts", []):
        part_path = Path(path).parent.parent / rel
        if not part_path.exists():
            part_path = Path(path).parent / Path(rel).name
        items += json.loads(part_path.read_text(encoding="utf-8")).get("items", [])
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=date.today().isoformat(), help="reference date YYYY-MM-DD")
    args = ap.parse_args()
    ref = date.fromisoformat(args.date)
    # Load counted + archive so re-running never loses archived items.
    by_id = {}
    for name in ("official.json", "voice.json", "archive.json"):
        path = DATA / name
        if path.exists():
            for it in load_dataset(path):
                by_id.setdefault(it["id"], it)
    items = classify_items(list(by_id.values()), ref)
    # No previous published snapshot in standalone mode: change unverified.
    items = apply_freshness(items, ref, baseline=True)
    counted, archive = split_counted_archive(items)
    official = [i for i in counted if i["type"] == "official"]
    voice = [i for i in counted if i["type"] == "voice"]
    themes = [i for i in counted if i.get("themes")]
    now = f"{ref.isoformat()}T00:00:00Z"
    for name, subset in [("official.json", official), ("voice.json", voice),
                         ("themes.json", themes), ("archive.json", archive)]:
        dump_dataset(DATA, name, subset, now)
    events = []
    ev_path = HERE / "events.json"
    if ev_path.exists():
        events = json.loads(ev_path.read_text(encoding="utf-8")).get("events", [])
        (DATA / "events.json").write_text(json.dumps(
            {"generated_at": now, "events": events}, ensure_ascii=False, indent=2), encoding="utf-8")
    digest = build_digest(counted, ref, events, archive_count=len(archive))
    (DATA / "daily-digest.json").write_text(
        json.dumps(digest, ensure_ascii=False, indent=2), encoding="utf-8")
    DOCS.mkdir(exist_ok=True)
    (DOCS / "daily-digest.md").write_text(render_digest_md(digest), encoding="utf-8")
    manifest = build_manifest(counted, archive, themes, digest, now, ref)
    # preserve source registry / package provenance fields if present
    old_path = DATA / "manifest.json"
    if old_path.exists():
        old = json.loads(old_path.read_text(encoding="utf-8"))
        if old.get("source_package_version"):
            manifest["source_package_version"] = old["source_package_version"]
    old_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"counted_total": len(counted), "archive_count": len(archive),
                      "counts": manifest["counts"], "by_freshness": manifest["by_freshness"],
                      "by_priority": manifest["by_priority"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
