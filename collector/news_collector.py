#!/usr/bin/env python3
"""行业雷达每日新闻采集：品牌官网博客/新闻中心 RSS·Atom + 科技媒体 feed。

只收公开 feed 中与 IPC 摄像机/基站/智能安防直接相关、带真实发布日期的条目；
去重（URL+标题）、分类、P0 置顶有效期、中文摘要/设计启示（规则模板如实标注
analysis_source=rule_template，不冒充人工翻译）。manual 条目永不覆盖；
已有有效图片保留（配图由 news_images.py 从原文页提取）。
单源失败只记录原因，不影响其他源。无合格新条目时如实标注，不编造。
"""
import hashlib, json, re, sys, urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
NS = {"a": "http://www.w3.org/2005/Atom"}
RELEVANT = re.compile(
    r"security camera|surveillance camera|doorbell camera|video doorbell|"
    r"home ?base|base station|smart hub|home hub|ipc camera|安防摄像|监控摄像|"
    r"智能摄像|基站|门铃|floodlight cam|outdoor cam|indoor cam|pet cam|"
    r"baby monitor|nvr|home security", re.I)
BRANDS = ["eufy", "aosu", "Reolink", "Tapo", "Arlo", "Ring", "Wyze", "Google Home",
          "Nest", "EZVIZ", "萤石", "乐橙", "Aqara", "Blink", "Lorex", "Amcrest",
          "SwitchBot", "ANNKE", "Swann", "米家", "TP-Link"]
CATEGORY_RULES = [
    ("行业展会", r"\bCES\b|\bIFA\b|\bMWC\b|ISC West|安博会|expo|trade show"),
    ("政策法规", r"regulation|privacy law|FTC|FCC|ban\b|法规|政策|禁令|合规"),
    ("合作并购", r"acqui|merger|partner|合作|收购|并购"),
    ("市场数据", r"market (size|share|report|growth)|市场规模|出货|份额|报告显示"),
    ("公司动态", r"CEO|layoff|funding|revenue|earnings|人事|融资|营收|裁员"),
    ("技术趋势", r"\bAI\b|matter|thread|on-device|local storage|本地存储|跨镜|识别"),
    ("产品发布", r"launch|introduc|announc|unveil|new .*camera|发布|推出|上市"),
]
WHY = {
    "产品发布": "新品定义了用户对摄像机形态与功能的预期，设计需对照其卖点与入口组织方式。",
    "公司动态": "公司层变化会影响产品路线与订阅策略，设计需预判功能取舍。",
    "行业展会": "展会是竞品集中亮相窗口，适合横向比较各家主推场景与叙事。",
    "政策法规": "法规变化直接约束数据存储、分享与告知设计，需提前核对合规文案。",
    "市场数据": "市场数据帮助判断投入优先级，避免只凭单条用户反馈决策。",
    "技术趋势": "技术趋势决定下一代交互上限，如本地 AI 与跨设备协议的入口设计。",
    "合作并购": "生态合作改变设备互通边界，添加与共享流程需预留兼容说明。",
}
P0_DAYS = 7          # P0 置顶有效期
WINDOW_DAYS = 183    # 保留近 6 个月


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 LumoCollector"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def parse_feed(raw):
    root = ET.fromstring(raw)
    out = []
    for e in root.findall(".//a:entry", NS):  # Atom
        link = e.find("a:link", NS)
        out.append({
            "title": (e.findtext("a:title", "", NS) or "").strip(),
            "url": link.get("href") if link is not None else "",
            "date": (e.findtext("a:published", "", NS) or e.findtext("a:updated", "", NS))[:10],
            "excerpt": re.sub(r"<[^>]+>", " ", e.findtext("a:summary", "", NS) or
                              e.findtext("a:content", "", NS) or "")[:600],
        })
    for e in root.findall(".//item"):  # RSS
        d = e.findtext("pubDate", "") or ""
        try:
            d = parsedate_to_datetime(d).date().isoformat()
        except Exception:
            d = d[:10]
        out.append({
            "title": (e.findtext("title", "") or "").strip(),
            "url": (e.findtext("link", "") or "").strip(),
            "date": d,
            "excerpt": re.sub(r"<[^>]+>", " ", e.findtext("description", "") or "")[:600],
        })
    return out


def classify(text):
    for cat, pat in CATEGORY_RULES:
        if re.search(pat, text, re.I):
            return cat
    return "技术趋势"


def priority(cat, text, age_days):
    if age_days <= P0_DAYS and (cat in ("产品发布", "行业展会", "政策法规") or
                                re.search(r"home ?base|base station|基站|跨镜|安全报告", text, re.I)):
        return "P0"
    if age_days <= 30:
        return "P1"
    return "P2" if age_days <= 90 else "P3"


def collect(ref=None):
    ref = ref or datetime.now(ZoneInfo("Asia/Shanghai")).date()
    cfg = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    feeds = cfg.get("news_feeds", [])
    path = DATA / "news.json"
    doc = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"items": []}
    existing = doc.get("items", [])
    seen_url = {(i.get("source_url") or "").split("?")[0].rstrip("/").lower() for i in existing}
    seen_title = {re.sub(r"\W+", "", (i.get("title_zh") or "").lower()) for i in existing}
    added, deduped, sources = [], 0, []
    for feed in feeds:
        stat = {"name": feed["name"], "url": feed["url"], "ok": False,
                "fetched": 0, "kept": 0, "error": None}
        try:
            entries = parse_feed(fetch(feed["url"]))
            stat["ok"], stat["fetched"] = True, len(entries)
            for e in entries:
                text = f"{e['title']} {e['excerpt']}"
                brand_hit = [b for b in BRANDS if b.lower() in text.lower()]
                if feed.get("brand") and feed["brand"] not in brand_hit:
                    brand_hit.insert(0, feed["brand"])
                if not RELEVANT.search(text) and not feed.get("brand"):
                    continue
                # 新闻栏目不是帮助中心：选购指南/how-to 不收（属竞品做法/资料库）
                if re.search(r"how to|guide|best \d|top \d|tips|vs\.? |选购|指南|deals?|sale|black friday|checklist|lever lock|door lock",
                             e["title"], re.I) and not re.search(
                        r"launch|introduc|announc|发布|推出", text, re.I):
                    continue
                if stat["kept"] >= 5:
                    continue
                if not e["url"] or not e["title"]:
                    continue
                try:
                    d = date.fromisoformat(e["date"][:10])
                except ValueError:
                    continue  # 无真实日期不收，不编造
                age = (ref - d).days
                if age < -30 or age > 35:  # 自动采集只补近 60 天，防首跑灌入旧闻
                    continue
                ukey = e["url"].split("?")[0].rstrip("/").lower()
                tkey = re.sub(r"\W+", "", e["title"].lower())
                if ukey in seen_url or tkey in seen_title:
                    deduped += 1
                    continue
                seen_url.add(ukey); seen_title.add(tkey)
                cat = classify(text)
                prio = priority(cat, text, age)
                zh_title = e["title"] if re.search(r"[\u4e00-\u9fff]", e["title"]) \
                    else f"{brand_hit[0] if brand_hit else '行业'}：{e['title']}"
                excerpt = re.sub(r"\s+", " ", e["excerpt"]).strip()
                added.append({
                    "id": "news-" + hashlib.sha1(ukey.encode()).hexdigest()[:12],
                    "title_zh": zh_title[:120], "title": e["title"],
                    "summary_zh": (excerpt[:220] if re.search(r"[\u4e00-\u9fff]", excerpt)
                                   else f"{feed['name']}发布：{e['title']}。原文摘要见链接，"
                                        f"中文为规则模板概括，非人工翻译。"),
                    "why_it_matters_zh": WHY[cat], "category": cat,
                    "brands": brand_hit[:3], "date": d.isoformat(),
                    "source": feed["name"], "source_url": e["url"],
                    "image_url": "", "image_note": "无",
                    "tags": [t for t in ("基站", "跨镜追踪", "安全报告", "本地存储")
                             if t in text or (t == "基站" and re.search(r"home ?base|base station", text, re.I))],
                    "priority": prio,
                    "pin_until": (d + timedelta(days=P0_DAYS)).isoformat() if prio == "P0" else None,
                    "manual": False, "analysis_source": "rule_template",
                })
                stat["kept"] += 1
        except Exception as exc:  # 单源失败隔离
            stat["error"] = f"{type(exc).__name__}: {exc}"[:200]
        sources.append(stat)
    # P0 过期降级（manual 不动）；超窗非 manual 移除
    expired_pins = 0
    kept = []
    for i in existing:
        try:
            age = (ref - date.fromisoformat((i.get("date") or "")[:10])).days
        except ValueError:
            age = 0
        if age > WINDOW_DAYS and not i.get("manual"):
            continue
        if i.get("priority") == "P0" and not i.get("manual"):
            pin = i.get("pin_until") or (date.fromisoformat(i["date"][:10]) +
                                         timedelta(days=P0_DAYS)).isoformat()
            i["pin_until"] = pin
            if ref.isoformat() > pin:
                i["priority"] = "P1"; expired_pins += 1
        kept.append(i)
    items = sorted(kept + added, key=lambda i: i.get("date") or "", reverse=True)
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    changed = bool(added or expired_pins or len(kept) != len(existing))
    doc.update({"count": len(items), "items": items, "last_checked_at": now,
                "content_updated_at": now if changed else doc.get("content_updated_at", now),
                "generated_at": now if changed else doc.get("generated_at", now)})
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"column": "news", "added": len(added), "updated": expired_pins,
            "deduped": deduped, "total": len(items),
            "new_items": [{"title_zh": a["title_zh"], "date": a["date"],
                           "source_url": a["source_url"]} for a in added],
            "sources": sources,
            "source_success_rate": round(
                sum(s["ok"] for s in sources) / len(sources), 3) if sources else 0}


if __name__ == "__main__":
    print(json.dumps(collect(), ensure_ascii=False))
