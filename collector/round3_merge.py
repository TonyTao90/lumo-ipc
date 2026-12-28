#!/usr/bin/env python3
"""Round 3: strict thematic reclassification + merge themes_new + seeds into dataset."""
import json, re, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = HERE / ".work"
WORK.mkdir(exist_ok=True)
sys.path.insert(0, str(HERE))
from collector import TOPICS, issue_for, tags_for  # noqa
from themes_collector import THEMES, TC

STRICT = {
 "cross_camera_tracking": r"cross[- ]?(camera|cam)|multi[- ]?camera (track|event)|跨镜|跨摄像头|接力追踪|cross[- ]trigger",
 "ai_enhancement": r"BionicMind|Aireal|ReoNeura|IMOU SENSE|face recognition|facial recognition|face detection|vehicle detection|package detection|pet detection|person detection|human detection|smart detection|AI (detection|search|summary|agent|tracking|guard|hub|features?|video|notification|alert|recognition|core)|AI[- ]powered|generative AI|Gemini|video descriptions?|custom detection|人脸识别|车辆识别|包裹识别|宠物识别|AI识别|智能识别|AI增强|AI搜索|AI日报",
 "security_daily_report": r"security report|daily (security )?(report|summary|recap|digest|briefing)|home brief|weekly report|smart report|video summary|安全日报|每日(报告|总结|摘要|简报)|日报|周报|Wyze Stories",
 "local_storage": r"local storage|micro ?sd|sd card|no subscription|without (a )?subscription|expandable storage|usb (storage|backup|drive)|direct storage|本地存储|本地录像|内存卡|存储卡|hub storage|storage (full|expansion)|nas (backup|storage)",
 "hub_binding": r"(homebase|base station|sync module|smart ?hub|ai hub|hub m\d|基站|网关).{0,50}(pair|bind|connect|setup|set up|add|fail|offline|migration|绑定|配对|添加|连接|失败|迁移)|pair(ing)? (with|to) (the )?(homebase|hub|base station)|绑定基站|基站绑定|添加基站|magicpair",
 "add_camera_via_hub": r"add(ing)? (a |the )?(camera|doorbell|device).{0,35}(homebase|hub|base station|sync module|nvr|system)|how many (cameras|devices).{0,35}(homebase|hub|sync|connect)|compatib\w+.{0,30}(homebase|tapohub|tapo hub|home hub|ai hub|smart ?hub)|link.{0,25}cameras? to.{0,20}hub|从基站.*添加|基站.*添加摄像|添加摄像.*基站",
}
RX = {k: re.compile(v, re.I) for k, v in STRICT.items()}
NONCAM = re.compile(r"curtain|vacuum|robot|lock|bot |candle|bulb|plug|switch|thermostat|scale|watch|earbud|air purifier", re.I)
CAMCTX = re.compile(r"camera|doorbell|\bcam\b|security|video|nvr|摄像|门铃|监控", re.I)
CANON = {"EZVIZ": "萤石（EZVIZ）", "萤石": "萤石（EZVIZ）", "Eufy": "eufy", "Nest": "Google Home", "小米": "米家"}

def strict_themes(it):
    text = f"{it.get('title','')} {it.get('excerpt','')}"
    out = []
    for k, rx in RX.items():
        if not rx.search(text):
            continue
        if k in ("hub_binding", "local_storage") and NONCAM.search(it.get("title","")) and not CAMCTX.search(text):
            continue
        if k == "ai_enhancement" and re.search(r"port forwarding|firmware|setup guide", it.get("title",""), re.I) \
           and not re.search(r"detection|recognition|tracking|search|summary", it.get("title",""), re.I):
            continue
        out.append(k)
    return out

def main():
    data = json.loads((WORK / "dataset.json").read_text(encoding="utf-8"))
    old = data["items"]
    old_urls = {i["url"] for i in old}
    syn = json.loads((HERE / "synonyms.json").read_text(encoding="utf-8"))["synonyms"]
    # existing retag (strict)
    existing_counts = Counter()
    for it in old:
        it["themes"] = strict_themes({**it, "themes": []})
        for t in it["themes"]:
            existing_counts[t] += 1
    # new candidates: collector output + seeds (re-run seeds to include child additions)
    cand = {}
    tn = json.loads((WORK / "themes_new.json").read_text(encoding="utf-8"))["items"]
    for it in tn:
        cand[it["url"]] = it
    tc = TC(); tc.seeds()
    seed_urls = set(tc.items.keys())
    for url, it in tc.items.items():
        if url in cand:
            cand[url]["themes"] = sorted(set(cand[url].get("themes", [])) | set(it.get("themes", [])))
            cand[url]["source"] = it["source"]
            if it.get("hub_model"): cand[url]["hub_model"] = it["hub_model"]
        else:
            cand[url] = it
    new_items, pruned = [], 0
    for url, it in cand.items():
        if url in old_urls:
            # merge theme info into existing record
            for o in old:
                if o["url"] == url:
                    o["themes"] = sorted(set(o["themes"]) | set(strict_themes(it)))
                    if it.get("hub_model") and not o.get("hub_model"):
                        o["hub_model"] = it["hub_model"]
                    break
            continue
        th = strict_themes(it)
        if url in seed_urls:  # manually verified seed: keep declared themes
            th = sorted(set(th) | set(it.get("themes", [])))
        if not th:
            pruned += 1
            continue
        it["themes"] = th
        if len(it["title"]) < 20 and len(it["excerpt"]) > len(it["title"]) + 10:
            it["title"] = it["excerpt"][:90]
        it["tags"] = tags_for(f"{it['title']} {it['excerpt']}")
        it["issue"] = issue_for(f"{it['title']} {it['excerpt']}") if it["type"] == "voice" else ""
        new_items.append(it)
    items = old + new_items
    for it in items:
        it.setdefault("themes", [])
        it["theme_labels"] = [THEMES[t]["label"] for t in it["themes"] if t in THEMES]
        it.setdefault("hub_model", "")
        it["brand_canonical"] = CANON.get(it["brand"], it["brand"])
        text = f"{it['title']} {it['excerpt']}".lower()
        it["concept_tags"] = sorted({k for k, vs in syn.items()
                                     if k.lower() in text or any(v.lower() in text for v in vs)}
                                    | set(it["theme_labels"]))
    items.sort(key=lambda x: x["date"], reverse=True)
    data["items"] = items; data["count"] = len(items)
    (WORK / "dataset.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    themes_items = [i for i in items if i["themes"]]
    report = {
        "total_before": len(old), "total_after": len(items), "new_added": len(new_items),
        "pruned_false_positive": pruned,
        "existing_retagged_by_theme": dict(existing_counts),
        "new_by_theme": {t: sum(t in i["themes"] for i in new_items) for t in THEMES},
        "themes_total_by_theme": {t: sum(t in i["themes"] for i in items) for t in THEMES},
        "themes_items_total": len(themes_items),
        "new_by_type": dict(Counter(i["type"] for i in new_items)),
        "new_by_brand": dict(Counter(i["brand"] for i in new_items).most_common()),
        "themes_by_brand": {t: dict(Counter(i["brand"] for i in items if t in i["themes"]).most_common(10)) for t in THEMES},
        "themes_by_type": {t: dict(Counter(i["type"] for i in items if t in i["themes"])) for t in THEMES},
    }
    (WORK / "themes-merge-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
