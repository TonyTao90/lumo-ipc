#!/usr/bin/env python3
"""检查 data/topics.json。用法：python3 collector/check_topics.py [文件路径]
有错误时退出码为 1，此时不要提交，保留上一版。只用 Python 标准库，不联网。"""
import json, re, sys
from pathlib import Path

BUILT_IN = {"live", "playback", "settings", "notifications", "privacy", "tracking", "report", "setup"}
TEXT = ("title", "summary", "take", "caution")
HTTPS = re.compile(r"^https://[^\s/]+\S*$")

def check(data):
    errors = []
    def need(ok, message):
        if not ok:
            errors.append(message)
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        return ["最外层必须是对象，items 必须是数组"]
    items = data["items"]
    need(data.get("schema_version") == 1, "schema_version 必须是 1；要改格式，先和 Codex 约好")
    need(data.get("count") == len(items), "count 必须等于专题数量")
    seen = set()
    for n, t in enumerate(items):
        if not isinstance(t, dict):
            errors.append(f"第 {n + 1} 个专题不是对象")
            continue
        name = t.get("id") or f"第 {n + 1} 个专题"
        need(bool(re.fullmatch(r"[a-z][a-z0-9-]*", str(t.get("id", "")))), f"{name}: id 只能用小写字母、数字和连字符")
        need(t.get("id") not in seen, f"{name}: id 重复")
        seen.add(t.get("id"))
        for key in TEXT:
            for lang in ("zh", "en"):
                value = t.get(f"{key}_{lang}")
                need(isinstance(value, str) and bool(value.strip()), f"{name}: 缺少 {key}_{lang}")
        need(isinstance(t.get("icon"), str) and bool(t.get("icon")), f"{name}: 缺少 icon")
        need(bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(t.get("checked_at", "")))), f"{name}: checked_at 写成 2026-12-29 这种格式")
        keywords = t.get("keywords", [])
        need(isinstance(keywords, list) and all(isinstance(k, str) and k for k in keywords), f"{name}: keywords 必须是文字数组")
        rows = t.get("rows") if isinstance(t.get("rows"), list) else []
        brands, pictured, scenes, images = set(), set(), set(), set()
        for r in rows:
            if not isinstance(r, dict):
                errors.append(f"{name}: rows 里有不是对象的内容")
                continue
            brand = r.get("brand") or "未写品牌"
            need(bool(r.get("brand")), f"{name}: 有一行没写品牌")
            brands.add(brand)
            scene = (brand, r.get("scene_zh"))
            need(bool(r.get("scene_zh")) and bool(r.get("scene_en")), f"{name}/{brand}: 缺少 scene_zh 或 scene_en")
            need(scene not in scenes, f"{name}/{brand}: 同品牌的场景重复")
            scenes.add(scene)
            urls = r.get("urls") if isinstance(r.get("urls"), list) else []
            need(bool(urls) and all(HTTPS.match(str(u)) for u in urls), f"{name}/{brand}: 至少要有一个 https 来源")
            steps = r.get("steps") if isinstance(r.get("steps"), list) else []
            need(bool(steps), f"{name}/{brand}: 没有步骤")
            for i, s in enumerate(steps, 1):
                where = f"{name}/{brand} 第 {i} 步"
                if not isinstance(s, dict):
                    errors.append(f"{where}: 不是对象")
                    continue
                need(bool(s.get("zh")) and bool(s.get("en")), f"{where}: 缺少中文或英文")
                need(isinstance(s.get("wide"), bool), f"{where}: wide 必须是 true 或 false")
                image = s.get("image")
                need(image == "" or bool(HTTPS.match(str(image))), f"{where}: image 要么留空，要么是 https 图片地址")
                if image:
                    pictured.add(brand)
                    images.add(image)
        need(t.get("cover") in images, f"{name}: cover 必须是本专题步骤里用到的图片")
        # 覆盖旧专题时同样要过门槛
        need(len(brands) >= 3, f"{name}: 少于 3 个品牌")
        need(len(pictured) >= 2, f"{name}: 有真实截图的品牌少于 2 个")
        need(t.get("example") in brands, f"{name}: example 必须是本专题里的品牌")
    return errors

if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "data/topics.json")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        sys.exit(f"读不了 {path}: {error}")
    problems = check(data)
    if problems:
        print("\n".join("✗ " + p for p in problems))
        sys.exit(1)
    replaced = sorted(t["id"] for t in data["items"] if t["id"] in BUILT_IN)
    print(f"✓ {len(data['items'])} 个专题通过" + (f"；覆盖网站自带的：{', '.join(replaced)}" if replaced else ""))
