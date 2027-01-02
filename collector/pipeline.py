#!/usr/bin/env python3
"""Daily Lumo data pipeline: collect -> theme merge -> enrich images -> classify priority/category -> daily digest -> validate -> publish data/*.json + docs/daily-digest.md.

Run from repo root:  python3 collector/pipeline.py
Validation failures exit non-zero and leave data/ untouched, so bad data is never committed.
Only public sources; no login/captcha/paywall bypass (see collector.py).
"""
import json, os, subprocess, sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
sys.path.insert(0, str(Path(__file__).resolve().parent))
from classify import (classify_items, build_digest, render_digest_md,
                      apply_freshness, split_counted_archive, build_manifest, parse_date,
                      dump_dataset, load_dataset, COUNTED_MAX_AGE_DAYS)
from analyze_zh import analysis_coverage
from concept_tags import retag_item, search_counts, load_synonyms
from dedupe import dedupe_items
from backfill_quality import provenance_audit
from image_provenance import enforce_image_provenance
from picks import write_curated
from topics_validate import validate_topics

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = HERE / ".work"
DATA = ROOT / "data"
THEME_KEYS = ["cross_camera_tracking", "ai_enhancement", "security_daily_report",
              "local_storage", "hub_binding", "add_camera_via_hub"]

def run(script, *args):
    print(f"== {script} {' '.join(args)}", flush=True)
    subprocess.run([sys.executable, str(HERE / script), *args], check=True, cwd=ROOT)

def coverage(sub):
    real = sum(1 for i in sub if i.get("image_url") and "fallback" not in i.get("image_type", ""))
    fb = sum(1 for i in sub if "fallback" in i.get("image_type", ""))
    return {"total": len(sub), "real": real, "fallback": fb, "none": len(sub) - real - fb,
            "real_pct": round(100 * real / len(sub), 1) if sub else 0}

def main():
    WORK.mkdir(exist_ok=True); DATA.mkdir(exist_ok=True)
    # Topics are manual/curated: pipeline never clears or rewrites
    # data/topics.json. Snapshot it so a failed check_topics run can
    # restore the previous version while other data commits normally.
    topics_path = DATA / "topics.json"
    topics_snapshot = topics_path.read_bytes() if topics_path.exists() else None
    if os.environ.get("LUMO_SKIP_COLLECT") == "1":
        # Resume mode: reuse collector/.work/dataset.json from a previous
        # interrupted run (local recovery; CI always collects fresh).
        print("LUMO_SKIP_COLLECT=1: reusing .work/dataset.json", flush=True)
    else:
        run("collector.py")
        run("themes_collector.py")
        run("round3_merge.py")
        run("enrich_details.py", "--work", "--max-fetch", "400")
    run("enrich_images.py", "--max-fetch", "800")

    items = json.loads((WORK / "dataset.json").read_text(encoding="utf-8"))["items"]
    ref = datetime.now(ZoneInfo("Asia/Shanghai")).date()
    # Near-duplicate removal + strict retag before classification, so counts,
    # priorities and search/topic numbers are computed on deduped records.
    items, _removed, dedupe_report = dedupe_items(items)
    print("dedupe:", json.dumps(dedupe_report, ensure_ascii=False))
    _syn = load_synonyms()
    for _it in items:
        retag_item(_it, _syn)
    items = classify_items(items, ref)
    # Previous published snapshot (counted + archive) for hash-change detection:
    # help-center bulk updated_at / sitemap lastmod churn without a body change
    # must not refresh an item's date (see classify.apply_freshness).
    previous = {}
    for name in ("official.json", "voice.json", "archive.json"):
        path = DATA / name
        if path.exists():
            for old_it in load_dataset(path):
                previous[old_it["id"]] = old_it
                previous[(old_it.get("url") or "").split("?")[0].rstrip("/").lower()] = old_it
    items = apply_freshness(items, ref, previous=previous, baseline=not previous)
    counted, archive = split_counted_archive(items)
    official = [i for i in counted if i["type"] == "official"]
    voice = [i for i in counted if i["type"] == "voice"]
    themes = [i for i in counted if i.get("themes")]

    # --- validation: fail loudly, publish nothing on error ---
    errors = []
    ids = [i["id"] for i in items]
    if len(ids) != len(set(ids)): errors.append("duplicate ids")
    urls = [(i["url"] or "").split("?")[0].rstrip("/").lower() for i in items]
    if len(urls) != len(set(urls)): errors.append("duplicate urls")
    counted_ids = {i["id"] for i in counted}
    if counted_ids & {i["id"] for i in archive}: errors.append("counted/archive overlap")
    for i in items:
        if not i.get("url"): errors.append(f"missing url {i.get('id')}"); break
        # No-image records are valid text cards (user rule: 没有配图就
        # 展示卡片). Brands without an app icon (e.g. 综合论坛) have
        # no fallback icon; that must not fail the whole daily run
        # (2026-12-29 manual run died on exactly one such record).
        if not i.get("image_url") and i.get("image_status") != "none_text_card":
            i["image_status"] = "none_text_card"
            i.setdefault("image_note", "无")
        if not i.get("category") or i.get("priority") not in ("P0", "P1", "P2", "P3"):
            errors.append(f"missing category/priority {i.get('id')}"); break
        if "is_counted" not in i or not i.get("freshness_status") or not i.get("date_type"):
            errors.append(f"missing freshness fields {i.get('id')}"); break
    for i in counted:
        d = parse_date(i.get("date"))
        if d is None and not i.get("freshness_exception"):
            errors.append(f"undated item counted {i.get('id')}"); break
        if d is not None and (ref - d).days > COUNTED_MAX_AGE_DAYS:
            errors.append(f"stale item counted {i.get('id')} date={i.get('date')}"); break
    for i in archive:
        if i.get("is_counted") or not i.get("archive_reason"):
            errors.append(f"archive item miscounted {i.get('id')}"); break
    thin = [i for i in counted if i.get("is_thin")]
    thin_themes = [i for i in themes if i.get("is_thin")]
    thin_must = [i for i in counted if i.get("is_thin") and i["priority"] in ("P0", "P1")]
    must = [i for i in counted if i["priority"] in ("P0", "P1")]
    print(f"thin records: counted {len(thin)}/{len(counted)} "
          f"themes {len(thin_themes)}/{len(themes)} P0P1 {len(thin_must)}/{len(must)}")
    if counted and len(thin) / len(counted) > 0.45:
        errors.append(f"thin-record rate too high: {len(thin)}/{len(counted)}")
    if themes and len(thin_themes) / len(themes) > 0.50:
        errors.append(f"theme thin-record rate too high: {len(thin_themes)}/{len(themes)}")
    if must and len(thin_must) / len(must) > 0.20:
        errors.append(f"P0/P1 thin-record rate too high: {len(thin_must)}/{len(must)}")
    # Chinese analysis layer (schema 1.4.0): coverage targets 100% for
    # P0/P1, six themes and complaints; overall reported in manifest.
    cov = analysis_coverage(counted)
    print(f"analysis_zh coverage: all {cov['all_counted']['summary_zh_pct']}% "
          f"P0P1 {cov['p0_p1']['summary_zh_pct']}% themes {cov['themes']['summary_zh_pct']}% "
          f"voice cause {cov['voice']['cause_zh_voice_pct']}% "
          f"by_source {cov['by_analysis_source']}")
    for seg_name in ("p0_p1", "themes", "voice"):
        seg = cov[seg_name]
        if seg["total"] and seg["summary_zh_pct"] < 100:
            errors.append(f"summary_zh coverage {seg_name} {seg['summary_zh_pct']}% < 100%")
        if seg["voice_total"] and seg["cause_zh_voice_pct"] < 100:
            errors.append(f"cause_zh coverage {seg_name} {seg['cause_zh_voice_pct']}% < 100%")
    if counted and cov["all_counted"]["summary_zh_pct"] < 100:
        errors.append(f"summary_zh coverage all {cov['all_counted']['summary_zh_pct']}% < 100%")
    # Provenance + accuracy gates (fail closed): counted records must be
    # traceable to a public original; brand names must not be mistranslated;
    # every topic record must be findable by its Chinese search term.
    img_prov = enforce_image_provenance(counted)
    prov = provenance_audit(counted)
    if any(prov["missing_by_field"].values()):
        errors.append(f"provenance missing fields: {prov['missing_by_field']}")
    bad_brand = [i["id"] for i in counted
                 if i.get("brand_canonical") == "Ring"
                 and "响铃" in (i.get("title_zh") or "").replace("响铃器", "")]
    if bad_brand:
        errors.append(f"brand mistranslation Ring->响铃: {bad_brand[:5]}")
    sc = search_counts(counted, _syn)
    for term, v in sc.items():
        if not v["topic_subset_of_search"]:
            errors.append(f"topic not subset of search: {term} {v}")
    prio = Counter(i["priority"] for i in counted)
    if counted and prio["P0"] / len(counted) > 0.05: errors.append(f"P0 share too high: {prio}")
    if counted and (prio["P0"] + prio["P1"]) / len(counted) > 0.25: errors.append(f"P0+P1 share too high: {prio}")
    old = {}
    if (DATA / "manifest.json").exists():
        old = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    if old and old.get("schema_version", "") >= "1.2.0":
        # floors compare counted-vs-counted only; archive is excluded from totals
        floors = {"total": 0.90, "official": 0.85, "voice": 0.85, "themes": 0.80}
        new_counts = {"total": len(counted), "official": len(official),
                      "voice": len(voice), "themes": len(themes)}
        old_counts = {"total": old.get("total", 0), **old.get("counts", {})}
        for k, ratio in floors.items():
            if old_counts.get(k) and new_counts[k] < old_counts[k] * ratio:
                errors.append(f"counted count collapse {k}: {old_counts[k]} -> {new_counts[k]}")
    if errors:
        print("VALIDATION FAILED:", "; ".join(errors), file=sys.stderr)
        sys.exit(1)

    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    # --- 四栏目独立运行：单栏目失败只退回该栏目上一版，其他照常发布 ---
    # LUMO_ONLY_COLUMNS=news,topics 时只补跑指定栏目（漏跑/部分失败补跑）。
    only = {c for c in os.environ.get("LUMO_ONLY_COLUMNS", "").split(",") if c}
    columns = {}
    def snapshot(name):
        p = DATA / name
        return p.read_bytes() if p.exists() else None
    def restore(name, snap):
        if snap is not None:
            (DATA / name).write_bytes(snap)
    curated_report = {"picks": 0, "pains_issues": 0, "no_new_curated_content": True}
    if not only or only & {"picks", "pains"}:
        snaps = {n: snapshot(n) for n in ("picks.json", "pains.json")}
        def _prev_counts():
            out = {}
            for n, k in (("picks.json", "picks"), ("pains.json", "pains_posts")):
                try:
                    d = json.loads((DATA / n).read_text(encoding="utf-8"))
                    out[k] = len(d["items"]) if k == "picks" else sum(
                        len(g["items"]) for g in d["items"])
                except Exception:
                    out[k] = 0
            return out
        prev_counts = _prev_counts()
        try:
            curated_report, curated_errors = write_curated(counted, ref, now)
            # 新增量以发布文件前后差为准，避免种子重建把同一批原帖重复计新增
            new_counts = _prev_counts()
            curated_report["new_picks_promoted"] = max(
                0, new_counts["picks"] - prev_counts["picks"]) if prev_counts["picks"] else curated_report.get("new_picks_promoted", 0)
            curated_report["pains_posts_added"] = max(
                0, new_counts["pains_posts"] - prev_counts["pains_posts"]) if prev_counts["pains_posts"] else curated_report.get("pains_posts_added", 0)
            print("curated:", json.dumps(curated_report, ensure_ascii=False))
            if curated_errors:
                raise RuntimeError("; ".join(curated_errors))
            columns["picks"] = {"status": "ok", "added": curated_report.get("new_picks_promoted", 0),
                "updated": 0, "deduped": len(curated_report.get("uncurated_new_versions", [])),
                "total": curated_report.get("picks"), "last_success_at": now,
                "new_items": [{"title_zh": t} for t in curated_report.get("new_picks", [])]}
            columns["pains"] = {"status": "ok", "added": curated_report.get("pains_posts_added", 0),
                "updated": len(curated_report.get("new_pain_groups", [])), "deduped": 0,
                "total": curated_report.get("pains_issues"), "last_success_at": now,
                "new_items": [{"title_zh": g} for g in curated_report.get("new_pain_groups", [])]}
        except Exception as exc:
            for n, snap in snaps.items(): restore(n, snap)
            print("CURATED FAILED (previous version kept):", exc, file=sys.stderr)
            for c in ("picks", "pains"):
                columns[c] = {"status": "failed", "error": str(exc)[:300], "added": 0,
                              "updated": 0, "deduped": 0, "new_items": []}
    # 竞品做法：每周检查一次来源页（周一或距上次>=7天），其余日记录跳过
    if not only or "topics" in only:
        prev_status0 = {}
        if (DATA / "daily-status.json").exists():
            try: prev_status0 = json.loads((DATA / "daily-status.json").read_text(encoding="utf-8"))
            except Exception: prev_status0 = {}
        last_topics = (prev_status0.get("columns", {}).get("topics", {}) or {}).get("last_success_at", "")
        due = ref.weekday() == 0 or not last_topics
        if last_topics:
            try: due = due or (ref - datetime.fromisoformat(
                last_topics.replace("Z", "+00:00")).date()).days >= 7
            except Exception: due = True
        if due:
            topics_check = subprocess.run([sys.executable, str(HERE / "check_topics.py")],
                                          cwd=ROOT, capture_output=True, text=True)
            print(topics_check.stdout.strip())
            if topics_check.returncode != 0:
                if topics_snapshot is not None: topics_path.write_bytes(topics_snapshot)
                columns["topics"] = {"status": "failed", "error": topics_check.stdout.strip()[:300],
                                     "added": 0, "updated": 0, "deduped": 0, "new_items": []}
            else:
                columns["topics"] = {"status": "ok", "added": 0, "updated": 0, "deduped": 0,
                                     "last_success_at": now, "new_items": []}
        else:
            columns["topics"] = {"status": "skipped_weekly", "added": 0, "updated": 0,
                                 "deduped": 0, "last_success_at": last_topics, "new_items": []}
    # 行业雷达：每日新闻采集 -> 原文配图 -> 校验；失败只退回上一版 news.json
    if not only or "news" in only:
        news_snap = snapshot("news.json")
        try:
            from news_collector import collect as collect_news
            news_report = collect_news(ref)
            print("news:", json.dumps({k: news_report[k] for k in
                  ("added", "updated", "deduped", "total", "source_success_rate")},
                  ensure_ascii=False))
            img_run = subprocess.run([sys.executable, str(HERE / "news_images.py")],
                                     cwd=ROOT, capture_output=True, text=True)
            print(img_run.stdout.strip()[-1000:])
            news_check = subprocess.run([sys.executable, str(HERE / "check_news.py"),
                                         str(DATA / "news.json")],
                                        cwd=ROOT, capture_output=True, text=True)
            print(news_check.stdout.strip())
            if news_check.returncode != 0:
                raise RuntimeError(news_check.stdout.strip()[:300])
            columns["news"] = {"status": "ok", "added": news_report["added"],
                "updated": news_report["updated"], "deduped": news_report["deduped"],
                "total": news_report["total"], "last_success_at": now,
                "new_items": news_report["new_items"], "sources": news_report["sources"],
                "source_success_rate": news_report["source_success_rate"]}
        except Exception as exc:
            restore("news.json", news_snap)
            print("NEWS FAILED (previous version kept):", exc, file=sys.stderr)
            columns["news"] = {"status": "failed", "error": str(exc)[:300], "added": 0,
                               "updated": 0, "deduped": 0, "new_items": []}
    topics_report, topics_errors = validate_topics()
    print("topics:", json.dumps(topics_report, ensure_ascii=False))
    if topics_errors:
        print("TOPICS VALIDATION FAILED (previous version kept):",
              "; ".join(topics_errors), file=sys.stderr)
    def dump(name, subset):
        dump_dataset(DATA, name, subset, now)
    dump("official.json", official); dump("voice.json", voice); dump("themes.json", themes)
    dump("archive.json", archive)
    events = []
    if (HERE / "events.json").exists():
        events = json.loads((HERE / "events.json").read_text(encoding="utf-8")).get("events", [])
        (DATA / "events.json").write_text(json.dumps(
            {"generated_at": now, "events": events}, ensure_ascii=False, indent=2), encoding="utf-8")
    digest = build_digest(counted, ref, events, archive_count=len(archive))
    (DATA / "daily-digest.json").write_text(json.dumps(digest, ensure_ascii=False, indent=2), encoding="utf-8")
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "daily-digest.md").write_text(render_digest_md(digest), encoding="utf-8")
    for name in ("synonyms.json", "brands.json"):
        (DATA / name).write_text((HERE / name).read_text(encoding="utf-8"), encoding="utf-8")
    manifest = build_manifest(counted, archive, themes, digest, now, ref, quality={
        "dedupe": dedupe_report, "provenance": prov,
        "search_expected_counts": sc, "image_provenance": img_prov,
        "brand_translation_guard": "brand names placeholder-protected; Ring never 响铃",
    })
    (DATA / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    # Daily heartbeat: proves the scheduled check ran even when curated
    # content is unchanged. Front end may display last_checked_at as
    # 数据更新/检查日期. Workflow commits this file every run.
    prev_status = {}
    if (DATA / "daily-status.json").exists():
        try: prev_status = json.loads((DATA / "daily-status.json").read_text(encoding="utf-8"))
        except Exception: prev_status = {}
    missed_days = []
    try:
        from datetime import date as _date, timedelta as _td
        prev_ref = _date.fromisoformat(prev_status.get("reference_date") or "")
        d = prev_ref + _td(days=1)
        while d < ref:
            missed_days.append(d.isoformat()); d += _td(days=1)
    except Exception:
        pass
    total_new = sum(c.get("added", 0) for c in columns.values())
    streak = 0 if total_new else int(prev_status.get("no_new_streak_days", 0)) + 1 \
        if prev_status.get("reference_date") != ref.isoformat() else int(prev_status.get("no_new_streak_days", 0))
    alert = streak >= 3
    status_doc = {
        "last_checked_at": now, "reference_date": ref.isoformat(),
        "content_updated_at": now if total_new
            else prev_status.get("content_updated_at", prev_status.get("last_checked_at")),
        "missed_days_detected": missed_days, "backfilled": bool(missed_days),
        "schedule_slots_asia_shanghai": ["06:37", "07:07", "07:37"],
        "status": "partial" if any(c.get("status") == "failed" for c in columns.values()) else "ok",
        "total": len(counted), "archive_count": len(archive),
        "curated": curated_report, "columns": columns,
        "no_new_streak_days": streak,
        "alert_no_new_3d": alert,
        "source_audit": ([{"column": k, "status": v.get("status"),
                           "error": v.get("error")} for k, v in columns.items()] if alert else []),
    }
    (DATA / "daily-status.json").write_text(
        json.dumps(status_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    # 每日采集报告 data/daily-report.json + docs/daily-report.md
    blocked = []
    try:
        blocked = json.loads((HERE / "sources.json").read_text(encoding="utf-8")).get("known_blocked", [])
    except Exception:
        pass
    report = {"date": ref.isoformat(), "generated_at": now,
              "last_checked_at": now, "content_updated_at": status_doc["content_updated_at"],
              "columns": columns, "total_new": total_new,
              "no_new_streak_days": streak, "alert_no_new_3d": alert,
              "missed_days_detected": missed_days,
              "restricted_sources": blocked,
              "commit_status": "pending_workflow_commit",
              "deploy_status": "pending_github_pages_after_commit",
              "note": "提交/部署状态由工作流在 commit 后回写日志；手动运行不算自动更新验收。"}
    (DATA / "daily-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [f"# Lumo 每日采集报告 {ref.isoformat()}", "",
             f"- 最近检查：{now}", f"- 内容更新：{status_doc['content_updated_at']}",
             f"- 今日新增合计：{total_new}；连续无新增：{streak} 天"
             + ("；⚠️ 已达 3 天，自动排查数据源并预警" if alert else ""), ""]
    for name, c in columns.items():
        lines.append(f"## {name}：{c.get('status')}，新增 {c.get('added',0)}，"
                     f"更新 {c.get('updated',0)}，去重/未精选 {c.get('deduped',0)}")
        for it in c.get("new_items", []):
            lines.append(f"- {it.get('date','')} {it.get('title_zh','')} {it.get('source_url','')}")
        if c.get("error"):
            lines.append(f"- 失败原因：{c['error']}")
        for src in c.get("sources", []):
            lines.append(f"- 源 {src['name']}：{'成功' if src['ok'] else '失败 '+str(src['error'])}"
                         f"，抓取 {src['fetched']}，入选 {src['kept']}")
    (ROOT / "docs" / "daily-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"total": len(counted), "archive_count": len(archive), "counts": manifest["counts"],
                      "by_theme": manifest["by_theme"]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
