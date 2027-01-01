#!/usr/bin/env python3
"""行业雷达原文配图采集：只取 data/news.json 每条 source_url 自身页面的图片。

优先级：正文产品实拍/渲染图/App 界面截图/展会现场图 > og:image/twitter:image。
禁止品牌 Logo、图标、头像、占位图、无关素材和其他文章图片。逐张验证
HTTPS 可访问、防盗链（以线上站 Referer 请求）与分辨率（宽>=600 才算高清；
正文图不足时仍可退回 og:image）。取不到保留文字卡（image_url=""、
image_note="无"），不影响新闻收录。已有有效图片与 manual 条目不覆盖。

Usage: python3 collector/news_images.py [--path data/news.json] [--dry-run]
Stdlib only (PIL used opportunistically for dimensions when present).
"""
import argparse, html, io, json, re, struct, sys, urllib.error, urllib.parse, urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "Mozilla/5.0 (compatible; LumoResearchCollector/1.0; public research)"}
# Hotlink check: request as the published site would.
HOTLINK_REFERER = "https://tonytao90.github.io/lumo-ipc/"
GENERIC = re.compile(r"logo|favicon|sprite|avatar|placeholder|default[-_]?og|og[-_]?default|"
                     r"social[-_]?share|share[-_]?image|banner[-_]?default|icon[-_]|[-_]icon|"
                     r"tracking|pixel|spacer|blank|badge|qr[-_]?code|wechat|weixin|authorize|accredited|"
                     r"certificate|payment|merchant|detail_form|iso[-_ ]?cert", re.I)
GOOD = re.compile(r"camera|cam\b|product|render|app|screen|screenshot|interface|homebase|hub|"
                  r"ces|expo|booth|tracklight|doorbell|sensor|device|security|smart|"
                  r"摄像|产品|展会|现场|界面|基站", re.I)
MIN_WIDTH = 600


def fetch(url, timeout=12, max_bytes=3_000_000, referer=None):
    headers = dict(UA)
    if referer:
        headers["User-Agent"] = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                                 "AppleWebKit/537.36 Chrome/130 Safari/537.36")
        headers["Referer"] = referer
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(max_bytes), (r.headers.get_content_type() or ""), r.status, r.geturl()


def dimensions(data, ct):
    try:
        from PIL import Image
        with Image.open(io.BytesIO(data)) as im:
            return im.size
    except Exception:
        pass
    try:
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", data[16:24])
        if data[:6] in (b"GIF87a", b"GIF89a"):
            return struct.unpack("<HH", data[6:10])
        if data[:2] == b"\xff\xd8":
            i = 2
            while i < len(data) - 9:
                if data[i] != 0xFF:
                    i += 1; continue
                marker = data[i + 1]
                if marker in (0xC0, 0xC1, 0xC2):
                    h, w = struct.unpack(">HH", data[i + 5:i + 9])
                    return w, h
                seg = struct.unpack(">H", data[i + 2:i + 4])[0]
                i += 2 + seg
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            if data[12:16] == b"VP8X":
                w = int.from_bytes(data[24:27], "little") + 1
                h = int.from_bytes(data[27:30], "little") + 1
                return w, h
    except Exception:
        pass
    return None


def verify_image(url):
    """Return (ok, width, height, reason). Checks hotlink with site referer."""
    if not url.startswith("https://"):
        return False, 0, 0, "非 HTTPS"
    try:
        data, ct, status, _ = fetch(url, referer=HOTLINK_REFERER)
    except urllib.error.HTTPError as e:
        return False, 0, 0, f"防盗链/HTTP {e.code}"
    except Exception as e:
        return False, 0, 0, f"不可访问: {type(e).__name__}"
    if status >= 400 or not (ct.startswith("image/") or ct == "application/octet-stream"):
        return False, 0, 0, f"非图片响应 {status} {ct}"
    dims = dimensions(data, ct)
    if not dims:
        return False, 0, 0, "无法解析分辨率"
    w, h = dims
    if w < MIN_WIDTH or h < 200:
        return False, w, h, f"分辨率不足 {w}x{h}"
    return True, w, h, ""


def srcset_best(srcset):
    best, best_w = "", 0
    for part in (srcset or "").split(","):
        bits = part.strip().split()
        if not bits:
            continue
        w = 0
        if len(bits) > 1 and bits[1].endswith("w"):
            try: w = int(bits[1][:-1])
            except ValueError: pass
        if w >= best_w:
            best, best_w = bits[0], w
    return best


def candidates(page_url, item=None):
    """(url, kind, score_hint) from the item's own page only."""
    try:
        body, ct, status, final = fetch(page_url, max_bytes=2_500_000)
    except urllib.error.HTTPError as e:
        return [], f"原文页 HTTP {e.code}"
    except Exception as e:
        return [], f"原文页不可访问: {type(e).__name__}"
    if "html" not in ct:
        return [], f"原文非 HTML（{ct or '未知类型'}）"
    text = body.decode("utf-8", "ignore")
    out, seen = [], set()

    def add(raw, kind, hint=""):
        if not raw:
            return
        url = html.unescape(raw.strip())
        if url.startswith("//"):
            url = "https:" + url
        url = urllib.parse.urljoin(final, url)
        if url.startswith("http://"):
            url = "https://" + url[7:]
        if not url.startswith("https://") or url in seen:
            return
        if GENERIC.search(url) or GENERIC.search(hint):
            return
        if re.search(r"\.(svg|ico)(\?|$)", url, re.I):
            return
        seen.add(url)
        out.append((url, kind, hint))

    # Body images first: product/render/App/expo shots live in the article.
    for m in re.finditer(r"<img\b[^>]*>", text, re.I):
        tag = m.group(0)
        def attr(name):
            mm = re.search(name + r"\s*=\s*[\"']([^\"']+)[\"']", tag, re.I)
            return mm.group(1) if mm else ""
        hint = attr("alt") + " " + attr("class")
        url = srcset_best(attr("srcset") or attr("data-srcset")) or \
            attr("data-src") or attr("data-original") or attr("src")
        add(url, "body", hint)
    for pat in (r'<meta[^>]+property=["\']og:image(?::url)?["\'][^>]+content=["\']([^"\']+)',
                r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image',
                r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\']([^"\']+)',
                r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']twitter:image'):
        for m in re.finditer(pat, text, re.I):
            add(m.group(1), "og", "og:image")
    # Rank: body before og; keyword-relevant alt/filename first within kind.
    slug_tokens = set(re.findall(r"[a-z0-9]{3,}", urllib.parse.urlparse(page_url).path.lower()))
    brand_tokens = {b.lower() for b in (item or {}).get("brands", [])}
    def score(c):
        url, kind, hint = c
        text = (url + " " + hint).lower()
        s = 0 if kind == "body" else 100
        if not GOOD.search(text):
            s += 10
        # Prefer images naming this article/brand; demote other-article
        # thumbnails that share the page (related-post rails).
        hits = sum(1 for t in slug_tokens if t in text)
        s -= min(hits, 6) * 8
        if any(b in text for b in brand_tokens):
            s -= 15
        return s
    out.sort(key=score)
    return out, ""


def enrich(path, dry_run=False):
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    items = payload.get("items", [])
    report = {"total": len(items), "with_image": 0, "no_image": 0,
              "preserved": 0, "added": 0, "failures": []}
    changed = False
    for it in items:
        if it.get("manual") or (it.get("image_url") and it.get("image_note") != "无"):
            if it.get("image_url"):
                report["preserved"] += 1
                report["with_image"] += 1
            else:
                report["no_image"] += 1
                report["failures"].append({"id": it["id"], "reason": "manual 条目无图，不自动补"})
            continue
        cands, err = candidates(it["source_url"], it)
        picked, reasons = None, []
        for url, kind, hint in cands[:20]:
            ok, w, h, reason = verify_image(url)
            if ok:
                picked = (url, kind, w, h)
                break
            reasons.append(f"{kind} {reason}")
        if picked:
            url, kind, w, h = picked
            it["image_url"] = url
            it["image_note"] = "真实截图" if re.search(r"screenshot|screen|app[-_ ]?ui|interface|界面截图",
                                                       url, re.I) else "原文配图"
            report["added"] += 1
            report["with_image"] += 1
            changed = True
            print(f"OK {it['id']} {kind} {w}x{h} {url}")
        else:
            it["image_url"] = ""
            it["image_note"] = "无"
            report["no_image"] += 1
            reason = err or ("原文页无合格图片候选" if not cands else
                             "候选均未通过验证: " + "; ".join(reasons[:4]))
            report["failures"].append({"id": it["id"], "reason": reason})
            print(f"NO {it['id']} {reason}")
    now = datetime.now(ZoneInfo("Asia/Shanghai")).replace(microsecond=0).isoformat()
    payload["last_checked_at"] = now
    if changed:
        payload["content_updated_at"] = now
    payload["count"] = len(items)
    if not dry_run:
        Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                              encoding="utf-8")
    report["coverage_pct"] = round(100 * report["with_image"] / len(items), 1) if items else 0
    print(json.dumps(report, ensure_ascii=False))
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", default=str(ROOT / "data" / "news.json"))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    enrich(a.path, a.dry_run)
