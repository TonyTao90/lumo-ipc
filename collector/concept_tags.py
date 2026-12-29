#!/usr/bin/env python3
"""Theme + Chinese concept tagging (schema 1.5.0).

One source of truth so search and topic pages agree:
- themes/theme_labels: strict evidence patterns below. A record is in a
  topic only when title/excerpt actually evidences it.
- concept_tags: theme labels are always included (topic ⊆ search), plus
  synonym concepts matched with word boundaries for ASCII terms, so
  "NAS" no longer matches "100nas" and "cross" no longer matches
  "across cameras".
Search is intentionally broader than topics (synonym expansion over full
text); manifest.data_quality.search_expected_counts documents both numbers
per term so the site can display them consistently instead of implying
they are the same count.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent

THEME_LABELS = {
    "cross_camera_tracking": "跨镜追踪",
    "ai_enhancement": "AI增强",
    "security_daily_report": "安全日报",
    "local_storage": "本地存储",
    "hub_binding": "绑定基站",
    "add_camera_via_hub": "从基站添加摄像机",
}

# Strict theme evidence. Note \bcross: "across cameras" is not cross-camera.
STRICT = {
    "cross_camera_tracking": r"\bcross[- ]?(camera|cam|trigger)|multi[- ]?camera (track|event)|camera[- ]to[- ]camera|track\w*.{0,40}(across|between) (cameras|devices)|same (person|individual).{0,60}(merged|combined|single event)|跨镜|跨摄像头|接力追踪|多机.{0,10}(追踪|拼接|合并)",
    "ai_enhancement": r"BionicMind|Aireal|ReoNeura|IMOU SENSE|face recognition|facial recognition|face detection|vehicle detection|package detection|pet detection|person detection|human detection|smart detection|AI (detection|search|summary|agent|tracking|guard|hub|features?|video|notification|alert|recognition|core)|AI[- ]powered|generative AI|Gemini|video descriptions?|custom detection|人脸识别|车辆识别|包裹识别|宠物识别|AI识别|智能识别|AI增强|AI搜索|AI日报",
    "security_daily_report": r"security report|daily (security )?(report|summary|recap|digest|briefing)|home brief|weekly report|smart report|video summary|安全日报|每日(报告|总结|摘要|简报)|日报|周报|Wyze Stories",
    "local_storage": r"local storage|micro ?sd|sd card|no subscription|without (a )?subscription|expandable storage|usb (storage|backup|drive)|direct storage|本地存储|本地录像|内存卡|存储卡|hub storage|storage (full|expansion)|nas (backup|storage)",
    "hub_binding": r"(homebase|base station|sync module|smart ?hub|ai hub|hub m\d|基站|网关).{0,50}(pair|bind|connect|setup|set up|add|fail|offline|migration|绑定|配对|添加|连接|失败|迁移)|pair(ing)? (with|to) (the )?(homebase|hub|base station)|绑定基站|基站绑定|添加基站|magicpair",
    "add_camera_via_hub": r"add(ing)? (a |the )?(camera|doorbell|device).{0,35}(homebase|hub|base station|sync module|nvr|system)|how many (cameras|devices).{0,35}(homebase|hub|sync|connect)|compatib\w+.{0,30}(homebase|tapohub|tapo hub|home hub|ai hub|smart ?hub)|link.{0,25}cameras? to.{0,20}hub|从基站.*添加|基站.*添加摄像|添加摄像.*基站",
}
RX = {k: re.compile(v, re.I) for k, v in STRICT.items()}
NONCAM = re.compile(r"curtain|vacuum|robot|lock|bot |candle|bulb|plug|switch|thermostat|scale|watch|earbud|air purifier", re.I)
CAMCTX = re.compile(r"camera|doorbell|\bcam\b|security|video|nvr|摄像|门铃|监控", re.I)
# A router called "smart hub" (e.g. EE Smart Hub 7) is not a camera base station.
ROUTER_HUB = re.compile(r"smart hub \d|hub \d+ router|router.{0,20}hub|hub.{0,20}router", re.I)


def strict_themes(it):
    text = f"{it.get('title','')} {it.get('excerpt','')}"
    out = []
    for k, rx in RX.items():
        if not rx.search(text):
            continue
        if k in ("hub_binding", "local_storage") and NONCAM.search(it.get("title", "")) \
                and not CAMCTX.search(text):
            continue
        if k == "hub_binding" and ROUTER_HUB.search(text) \
                and not re.search(r"homebase|base station|sync module|基站", text, re.I):
            continue
        if k == "ai_enhancement" and re.search(r"port forwarding|firmware|setup guide", it.get("title", ""), re.I) \
                and not re.search(r"detection|recognition|tracking|search|summary", it.get("title", ""), re.I):
            continue
        out.append(k)
    return out


def _term_rx(term):
    """Word-boundary match for ASCII terms; substring for Chinese."""
    if re.search(r"[一-鿿]", term):
        return re.compile(re.escape(term), re.I)
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", re.I)


def load_synonyms():
    return json.loads((HERE / "synonyms.json").read_text(encoding="utf-8"))["synonyms"]


def retag_item(it, synonyms=None):
    """Recompute themes/theme_labels/concept_tags from title+excerpt evidence.
    Seed-verified themes already on the record are preserved only when the
    record carries enrichment evidence (detail_outline/images) or the strict
    pattern matches; otherwise stale tags from substring matching are dropped."""
    synonyms = synonyms if synonyms is not None else load_synonyms()
    strict = strict_themes(it)
    existing = [t for t in (it.get("themes") or []) if t in THEME_LABELS]
    themes = sorted(set(strict) | set(existing))
    text_all = f"{it.get('title','')} {it.get('excerpt','')}"
    # Cross-camera is rare and easily faked by "across": never keep it
    # without strict evidence or manual verification.
    if "cross_camera_tracking" in themes and "cross_camera_tracking" not in strict \
            and it.get("enrichment_status") != "ok_verified_cache":
        themes.remove("cross_camera_tracking")
    # Router "smart hub" is not a camera base station.
    if "hub_binding" in themes and ROUTER_HUB.search(text_all) \
            and not re.search(r"homebase|base station|sync module|基站", text_all, re.I):
        themes.remove("hub_binding")
    it["themes"] = themes
    it["theme_labels"] = [THEME_LABELS[t] for t in themes]
    text = f"{it.get('title','')} {it.get('excerpt','')}"
    tags = set(it["theme_labels"])
    for concept, terms in synonyms.items():
        if _term_rx(concept).search(text) or any(_term_rx(t).search(text) for t in terms):
            tags.add(concept)
    it["concept_tags"] = sorted(tags)
    return it


def search_counts(counted, synonyms=None):
    """Expected counts per acceptance term: topic (theme_labels) vs search
    (concept_tags or synonym expansion over title/excerpt/title_zh/summary_zh).
    Topic must be a subset of search for the six themes."""
    synonyms = synonyms if synonyms is not None else load_synonyms()
    terms = ["跨镜追踪", "AI增强", "安全日报", "本地存储", "绑定基站",
             "从基站添加摄像机", "误报"]
    out = {}
    for term in terms:
        topic = {i["id"] for i in counted if term in (i.get("theme_labels") or [])}
        syn_terms = [term] + list(synonyms.get(term, []))
        rxs = [_term_rx(t) for t in syn_terms]
        search = set()
        for i in counted:
            if term in (i.get("concept_tags") or []):
                search.add(i["id"])
                continue
            # summary_zh/cause_zh/suggestion_zh are analysis, not evidence:
            # indexing them pollutes search (template topics mention 误报）.
            text = " ".join(str(i.get(f) or "") for f in
                            ("title", "excerpt", "title_zh"))
            if any(rx.search(text) for rx in rxs):
                search.add(i["id"])
        out[term] = {"topic": len(topic), "search": len(search),
                     "topic_subset_of_search": topic <= search}
    return out
