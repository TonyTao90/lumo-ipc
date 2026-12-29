#!/usr/bin/env python3
"""Curated reading files for IPC camera App designers (2026-12-29 spec).

Library (official/voice/themes/archive) is retained; the front end reads
only:
  data/picks.json  competitor App new changes, max 10, hand-curated in
                   collector/picks_curated.json from COMPLETE original text
                   (App Store What's New via iTunes Lookup releaseNotes).
                   One version with several changes = several picks.
                   Excluded: robot vacuums, door locks, pure sensors,
                   bug-fix-only versions, chit-chat/video shares, and
                   anything whose date is a scrape/help-doc update date.
  data/pains.json  user complaints grouped by issue with 30d vs prev-30d
                   counts; generated from counted voice records.
Manual protection: picks_curated.json is the source of truth and is never
overwritten by the pipeline; if data/picks.json was hand-edited
(manual_edited=true) and differs from the generated content, the existing
file is kept. Daily runs update only when content actually changes.
Pre-push self-check (validate_picks/validate_pains) fails closed.
"""
import hashlib
import json
import re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
FEATURES = {"直播", "回放", "检测", "通知", "隐私", "配网", "其他"}
BUG_ONLY = re.compile(r"bug fix|fixed some bugs|修复.*已知问题|known issues|"
                      r"stability.*improvements?\.?$|general.*improvements?\.?$", re.I)
EXCLUDED_TOPICS = re.compile(r"vacuum|mop|扫地|拖地|door lock|smart lock|门锁|"
                             r"breast pump|curtain|blind tilt", re.I)

ISSUE_ZH = {
    "detection": ("检测误报/漏报", "看灵敏度与活动区域设置是否给出误报反馈闭环，用户能否自己调准而不是关掉检测。"),
    "connection": ("离线断连", "看离线时是否给出可行动归因（信号/基站/云端）与自愈进度，而不是只显示离线。"),
    "pair": ("配网/添加设备", "看添加失败是否按步骤定位卡点，基站添加与直连添加入口是否分清。"),
    "subscription": ("订阅收费", "看付费墙位置与套餐档位是否按摄像机台数细分，取消路径是否透明。"),
    "battery": ("续航供电", "看电量页是否有耗电归因，配网时是否预估续航并引导改善安装位置。"),
    "storage": ("存储录像", "看本地存储剩余天数、满盘策略与回放限制是否在设置页明示。"),
    "replay": ("回放卡顿", "看回放是否先出低清预览，卡顿时是否提示本地还是网络瓶颈。"),
    "alerts": ("通知提醒", "看通知送达是否有自检与聚合静默策略，重要告警是否多通道兜底。"),
    "night": ("夜视画质", "看安装引导是否有夜视预览与反光检测，夜视模式切换原因是否可见。"),
    "audio": ("双向语音", "看对讲延迟与音量状态是否可见，按住说话与免提模式是否可切换可记忆。"),
    "crash": ("App闪退卡顿", "看崩溃后是否恢复到上次页面并一键上报，大版本是否灰度可回滚。"),
    "firmware": ("固件更新后问题", "看更新前是否明示影响范围，更新后异常是否提供一键回退。"),
    "privacy": ("隐私安全", "看登录与共享权限是否可审计，异常登录是否主动提醒。"),
    "ads": ("广告推广打扰", "看营销内容是否与告警流隔离，关闭推广的开关是否尊重用户选择。"),
    "connected": ("在线但看不到画面", "看在线状态是否以码流可用为准，恢复过程是否分层自检可见。"),
    "overlap": ("界面遮挡", "看关键状态信息是否避开视频安全区，横竖屏是否分别验收遮挡。"),
}


def load_curated():
    path = HERE / "picks_curated.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"manual": False, "picks": []}


def validate_picks(picks):
    errors = []
    if len(picks) > 10:
        errors.append(f"picks >10: {len(picks)}")
    seen = set()
    for p in picks:
        for f in ("id", "brand", "version", "date", "feature", "change_zh",
                  "check_zh", "image_note", "source_url", "original_text"):
            if not p.get(f):
                errors.append(f"pick missing {f}: {p.get('id')}")
        if p.get("feature") not in FEATURES:
            errors.append(f"bad feature {p.get('feature')}")
        if len(p.get("change_zh") or "") > 20:
            errors.append(f"change_zh >20 chars: {p.get('change_zh')}")
        if p.get("image_note") not in ("真实界面", "应用商店示意图", "无"):
            errors.append(f"bad image_note {p.get('image_note')}")
        if p.get("image_note") == "无" and p.get("image_url"):
            errors.append("image_note 无 but image_url present")
        if EXCLUDED_TOPICS.search(p.get("change_zh") or ""):
            errors.append(f"excluded topic in pick: {p.get('change_zh')}")
        key = (p.get("brand"), p.get("version"), p.get("change_zh"))
        if key in seen:
            errors.append(f"duplicate pick {key}")
        seen.add(key)
        # original_text must be complete release notes, not store description
        if re.search(r"Download .+ on the App Store|在 App Store 下载",
                     p.get("original_text") or ""):
            errors.append(f"original_text is store description: {p.get('id')}")
    return errors


VIDEO_SHARE = re.compile(r"VIDEO_URL|video_id=", re.I)
MULTI_DEVICE = re.compile(r"\b(?:[89]|\d{2,}) cameras\b|multiview|"
                          r"pc and laptop|app for pc", re.I)


def _clean_voice(counted):
    """Complaints only: drop video shares/chit-chat and thin excerpts."""
    return [i for i in counted if i.get("type") == "voice"
            and len(i.get("excerpt") or "") >= 40
            and not VIDEO_SHARE.search(i.get("excerpt") or "")]


def build_pains(counted, ref, seed=None):
    voice = [i for i in _clean_voice(counted) if i.get("issue") in ISSUE_ZH]
    def in_window(i, lo, hi):
        try:
            d = date.fromisoformat((i.get("date") or "")[:10])
        except ValueError:
            return False
        return lo < d <= hi
    pains = []
    for issue, (label, check) in ISSUE_ZH.items():
        sub = [i for i in voice if i.get("issue") == issue]
        cur = [i for i in sub if in_window(i, ref - timedelta(days=30), ref)]
        prev = [i for i in sub if in_window(i, ref - timedelta(days=60),
                                            ref - timedelta(days=30))]
        if not cur:
            continue
        cur.sort(key=lambda i: i.get("date") or "", reverse=True)
        pains.append({
            "issue": issue, "issue_zh": label, "check_zh": check,
            "count_30d": len(cur), "count_prev_30d": len(prev),
            "brands": dict(Counter(i.get("brand_canonical") for i in cur).most_common()),
            "items": [{"title_zh": i.get("title_zh") or i.get("title"),
                       "brand": i.get("brand_canonical"), "date": i.get("date"),
                       "original_text": i.get("original_text") or i.get("excerpt"),
                       "source_url": i.get("url")} for i in cur[:10]],
        })
    if seed:
        # Word part-6 seed: curated groups/items are manual and never
        # overwritten; only 30d counts/brands refresh from cleaned voice.
        seeded = []
        for g in seed:
            issue = g["issue"]
            if issue == "multi_device":
                sub = [i for i in _clean_voice(counted)
                       if MULTI_DEVICE.search((i.get("title") or "") + " " +
                                              (i.get("excerpt") or ""))]
            else:
                sub = [i for i in voice if i.get("issue") == issue]
            cur = [i for i in sub if in_window(i, ref - timedelta(days=30), ref)]
            prev = [i for i in sub if in_window(i, ref - timedelta(days=60),
                                                ref - timedelta(days=30))]
            seeded.append({
                "issue": issue, "issue_zh": g["issue_zh"],
                "check_zh": g["check_zh"], "manual": True,
                "seed": g.get("seed", "word_part6"),
                "count_30d": len(cur), "count_prev_30d": len(prev),
                "brands": dict(Counter(i.get("brand_canonical")
                                       for i in cur).most_common()),
                "items": g["items"],
            })
        return seeded
    pains.sort(key=lambda p: -p["count_30d"])
    return pains


def validate_pains(pains):
    errors = []
    for p in pains:
        for f in ("issue_zh", "check_zh", "count_30d", "count_prev_30d",
                  "brands", "items"):
            if p.get(f) in (None, "", []):
                errors.append(f"pain missing {f}: {p.get('issue_zh')}")
        for it in p.get("items", []):
            for f in ("title_zh", "brand", "date", "original_text", "source_url"):
                if not it.get(f):
                    errors.append(f"pain item missing {f}: {p.get('issue_zh')}")
    return errors


def _hash(obj):
    return hashlib.sha1(json.dumps(obj, ensure_ascii=False, sort_keys=True)
                        .encode()).hexdigest()[:16]


def write_curated(counted, ref, now):
    """Generate data/picks.json + data/pains.json with manual protection.
    Returns (report, errors). Writes only when content changed."""
    curated = load_curated()
    picks = curated.get("picks", [])
    pains = build_pains(counted, ref, curated.get("pains_seed"))
    errors = validate_picks(picks) + validate_pains(pains)
    report = {"picks": len(picks), "pains_issues": len(pains),
              "picks_manual": bool(curated.get("manual")),
              "seed_source": curated.get("seed_source")}
    if errors:
        return report, errors
    for name, payload in (("picks.json", {"generated_at": now, "count": len(picks),
                                          "manual": bool(curated.get("manual")),
                                          "seed_source": curated.get("seed_source"),
                                          "items": picks}),
                          ("pains.json", {"generated_at": now, "count": len(pains),
                                          "manual": bool(curated.get("manual")),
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
                report[name] = "unchanged"
                continue
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=1),
                        encoding="utf-8")
        report[name] = "updated"
    return report, []
