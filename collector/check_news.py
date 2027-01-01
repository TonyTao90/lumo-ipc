#!/usr/bin/env python3
"""Validate data/news.json. Stdlib only."""
import json, sys, datetime
CATS = {"产品发布","公司动态","行业展会","政策法规","市场数据","技术趋势","合作并购"}
PRI = {"P0","P1","P2","P3"}
def main(path="data/news.json"):
    d = json.load(open(path, encoding="utf-8"))
    items = d.get("items", [])
    errs = []
    if d.get("count") != len(items): errs.append("count != items.length")
    ids, urls = set(), set()
    for it in items:
        for f in ["id","title_zh","summary_zh","why_it_matters_zh","category","brands","date","source","source_url","image_url","image_note","tags","priority","manual"]:
            if f not in it: errs.append(f"{it.get('id')} missing {f}")
        if it.get("category") not in CATS: errs.append(f"{it.get('id')} bad category")
        if it.get("priority") not in PRI: errs.append(f"{it.get('id')} bad priority")
        try: datetime.date.fromisoformat(it["date"])
        except Exception: errs.append(f"{it.get('id')} bad date")
        if not str(it.get("source_url","")).startswith("https://"): errs.append(f"{it.get('id')} bad source_url")
        if it["id"] in ids: errs.append(f"dup id {it['id']}")
        if it["source_url"] in urls: errs.append(f"dup url {it['source_url']}")
        ids.add(it["id"]); urls.add(it["source_url"])
        if it.get("image_note") not in ("真实截图","原文配图","无"): errs.append(f"{it['id']} bad image_note")
        if it.get("image_url") and it.get("image_note") == "无": errs.append(f"{it['id']} image_note mismatch")
        if it.get("image_url") and not it["image_url"].startswith("https://"): errs.append(f"{it['id']} image_url not https")
        if not it.get("image_url") and it.get("image_note") != "无": errs.append(f"{it['id']} no image but note != 无")
    if errs:
        print("FAIL"); [print("-", e) for e in errs]; return 1
    print(f"✓ {len(items)} 条行业动态通过")
    return 0
if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "data/news.json"))
