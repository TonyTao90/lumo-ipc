# Lumo 数据采集器

只抓公开来源，不绕登录、验证码或付费墙；短摘录 + 原文链接，图片只存 URL 并标注来源。

## 本地运行（仓库根目录）

```bash
python3 collector/pipeline.py
```

流水线顺序：`collector.py`（全量采集）→ `themes_collector.py`（六专题定向采集）→
`round3_merge.py`（专题合并 + 中文概念标签 + 品牌归一）→ `enrich_images.py`（配图与兜底标注）
→ 校验 → 写入 `data/official.json`、`data/voice.json`、`data/themes.json`、`data/manifest.json`。

校验不过（条数塌陷、重复、缺原文链接或图片）时流水线以非零状态退出，**不写 `data/`**，
避免坏数据被提交。中间文件在 `collector/.work/`，不入库。

## 配置

- `sources.json`：数据源（帮助中心、社区、论坛、sitemap、App Store 等）与每源上限。
- `themes_seeds.json`：人工核验的专题种子条目。
- `synonyms.json` / `brands.json`：中文同义词与统一品牌字典，流水线会同步到 `data/`。

无第三方依赖，Python 3.10+ 标准库即可。每日自动运行见 `.github/workflows/daily-data.yml`。

流水线后段新增：`classify.py`（11 类分类 + P0-P3 优先级 + 中文设计标签/摘要）
→ 生成 `data/daily-digest.json`、`docs/daily-digest.md`、`data/events.json`
（展会日历，源 `collector/events.json`，只收已核验日期）。
展会/品牌 newsroom 监控源在 `sources.json` 的 `event_press_sources`。
单独重跑分类（不联网）：`python3 collector/classify.py --date YYYY-MM-DD`。

## 新鲜度与归档（schema 1.2.0）

旧文档不算数：计入数据只含 180 天内条目（或已核验未来展会）；
>180 天与无日期未核验条目写入 `data/archive.json`，不计入 manifest.total、
每日摘要与站内默认视图。采集器为每条标注 `date_type`
（published/updated/lastmod/seen/unknown）与 `content_hash`；
流水线与上一发布快照比哈希——帮助中心批量 updated_at、sitemap lastmod
在内容未变时不刷新日期，条目按原日期过期归档。规则细节见
`docs/DATA_CONTRACT.md`「新鲜度与归档」。

> 分片规则：单个数据文件超过 3.5MB 时拆为 `<stem>-1.json`、`<stem>-2.json`…，`<stem>.json` 变为索引（`chunked:true`、`parts:[...]`、`items:[]`）。读取方（网站/Codex）必须按 `parts` 顺序加载全部条目，不得只读索引。当前 `data/official.json` 已分片。

## 详情富集（schema 1.3.0）

sitemap 来源只有标题+日期，详情靠第二遍富集 `enrich_details.py`：
对薄记录抓原文页提取短摘录、结构大纲、原文图片画廊与日期核验，
遵守 robots、按域名限速、缓存 `enrichment_cache.json`（每日只抓新增/变更，
专题与 P0-P2 优先，预算 400/日）。流水线在配图前自动执行；
存量回填：`python3 collector/enrich_details.py --backfill`。
support.reolink.com 对脚本与 robots 均返回 403，按 RFC 9309 视为禁止抓取，
不绕过；人工核验条目标 ok_verified_cache，其余标明失败原因。

## 中文摘要与分析层（schema 1.4.0）

`analyze_zh.py` 在 classify 阶段为每条生成 `summary_zh`（中文翻译摘要）、
吐槽的 `cause_zh`（可能原因，推断）与 `suggestion_zh`（设计建议），并标
`analysis_source`（curated/glossary_rule/template）与置信度。英文原文保持不变，
中文块供站内在英文下方小字显示。Actions 每日跑术语表/规则版；Muse 复核升级
P0/P1 人工版写入 `analysis_curated.json`。流水线校验 P0/P1、六专题、吐槽覆盖率 100%。
