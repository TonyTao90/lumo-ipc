# Lumo 数据契约

# 字段定义

## data/*.json 顶层

| 字段 | 类型 | 说明 |
|---|---|---|
| collected_at | string (ISO 8601 UTC) | 采集时间 |
| count | int | items 条数 |
| items | array | 条目数组，按 date 降序 |

## items[] 每条

| 字段 | 类型 | 说明 |
|---|---|---|
| id | string | `off-`/`voi-` + 来源 URL 的 SHA1 前 12 位，稳定去重键 |
| type | string | `official` 官方动态 / `voice` 社区吐槽 |
| brand | string | 品牌名（与站内品牌名一致，如 `萤石`、`米家`、`乐橙 Imou`） |
| source | string | 来源名，如 `Wyze 帮助中心`、`App Store US`、`eufy 论坛` |
| title | string | 标题（sitemap 条目由 URL slug 生成） |
| url | string | 原文链接，每条必填、可追溯 |
| date | string | `YYYY-MM-DD`，可能为空（sitemap 无 lastmod 时）；不编造日期 |
| tags | string[] | 站内主题标签：安全报告/家庭共享/设备配网/故障恢复/消息与事件/录像回放/实时画面/智能联动/硬件状态/界面变化 |
| issue | string | 仅 voice：detection/ads/overlap/replay/alerts/connection/connected/pair/subscription/privacy/battery/night/audio/storage/crash/firmware/other |
| excerpt | string | 短摘录（≤约 240 字，已去除用户名/邮箱/链接）；无正文时回退为标题 |
| version | string? | App 版本号（仅 App Store 条目） |
| rating | number? | App 平均评分（仅 App Store 条目） |
| image_url | string | 图片 URL（热链，带来源标注；校验过存活） |
| image_type | string | product/app-screenshot/article/video-thumbnail/community 为真实条目图；brand-fallback/category-fallback 为兜底示意图，**不是本条截图** |
| image_source | string | 图片出处（文章正文/og:image/App Store/sitemap/兜底说明） |
| image_alt | string | 图片替代文本 |
| collected_at | string | 本条采集时间 |

CSV 与 JSON 同字段，tags 用 `;` 分隔，UTF-8 with BOM（Excel 可直接打开）。

## 映射到站内结构

RADAR item：`{id, kind:"official", brand, title, url, date, tags, source, notes:excerpt, version, image_url, image_type, image_source, image_alt, sig, seen, status, first, changed}`

LUMO_DAILY item：`{id, type:"voice", brand, url, date, issue, quote:excerpt, title, source, tags, image_url, image_type, image_source, image_alt}`

图片显示：卡片/详情用 `image_url` 懒加载（`loading="lazy"`，`onerror` 隐藏）；
`image_type` 含 `fallback` 时必须标注“品牌/品类示意图（非本条截图）”。

excerpts：`{ [id]: excerpt }`（短摘录，≤300 条烤入即可，其余用 item.quote）

## source-registry 字段

brand / source / url（接口或 feed 地址）/ type（official|voice）/ access_method（接入方式）/
last_checked / item_count（本次采集条数）/ status（ok|failed|blocked/skipped）/ error（失败原因）

## 第三轮新增字段
| 字段 | 类型 | 说明 |
|---|---|---|
| themes | string[] | cross_camera_tracking/ai_enhancement/security_daily_report/local_storage/hub_binding/add_camera_via_hub |
| theme_labels | string[] | 跨镜追踪/AI增强/安全报告/本地存储/绑定基站/从基站添加摄像机 |
| concept_tags | string[] | 中文概念标签（由 synonyms.json 匹配 title/excerpt + 主题标签），供中文搜索 |
| hub_model | string | 条目提到的基站/Hub 型号，未提及为空 |
| brand_canonical | string | 统一品牌名（brands.json），筛选/计数用此字段 |
| round | int? | 3 = 第三轮新增；空 = 前两轮存量 |
CSV 中 tags/themes/theme_labels/concept_tags 用 `;` 分隔。


## 仓库数据文件

- `data/official.json` / `data/voice.json`：计入条目（≤180天）按 type 拆分，合计为计入总数；
  过期/无日期条目在 `data/archive.json`，不计入总数（见「新鲜度与归档」）。
- `data/themes.json`：带 `themes` 的子集，与 official/voice 重叠，**不要**与全量相加。
- `data/manifest.json`：生成时间、计数、品牌/主题分布与图片覆盖率，前台对账以此为准。
- `data/synonyms.json`：中文概念词 → 英文同义词，站内中文搜索必须使用。
- `data/brands.json`：统一品牌字典，筛选与计数使用 `brand_canonical`。
- `data/source-registry.json`：数据源注册表与最近状态。

## 分类与优先级（schema 1.1.0，collector/classify.py）

用户目标：每天最新采集全网 IPC 摄像机 + 基站动态，先按优先级分类好，
Codex 读取数据分析、打标签，呈现为可阅读的每日视图。

### category 主分类（11 类，categories[] 含全部适用类）

| category_key | category | 说明 |
|---|---|---|
| product_launch | 产品发布 | 新品/新系列发布（标题含发布信号） |
| product_update | 产品更新 | App/固件/版本更新；无更强信号的官方资料参考也归此 |
| feature_update | 功能更新 | 功能上线/增强（含 AI、安全报告类功能） |
| official_blog | 官方博客 | 官方博客/新闻稿 |
| event_expo | 发布会/展会 | CES/IFA/MWC/ISC West/CPSE 安博会/品牌发布会 |
| experience_pain | 体验痛点 | 交互摩擦类吐槽（检测/遮挡/回放/通知/配网/看不到画面） |
| user_complaint | 用户吐槽 | 其他社区吐槽 |
| hub_theme | 基站专题 | 六专题：跨镜追踪/AI增强/安全报告/本地存储/绑定基站/从基站添加摄像机 |
| privacy_security | 隐私安全 | 隐私政策/安全事件/漏洞/加密 |
| subscription_pricing | 订阅与价格 | 订阅套餐/价格/付费墙变化 |
| industry | 行业动态 | 合作/收购/标准（Matter/ONVIF）/市场信号 |

与既有字段映射不丢失：type（official/voice）、tags、issue、themes/theme_labels、
concept_tags 全部保留；category 是阅读层主分类，categories[] 是多标签全集。

### 新增字段

| 字段 | 类型 | 说明 |
|---|---|---|
| category / category_key | string | 主分类中文名 / 英文键 |
| categories | string[] | 全部适用分类（中文） |
| subcategory | string | 子类（如专题名、问题类型、展会名） |
| priority | string | P0 今日必读 / P1 本周重要 / P2 参考 / P3 存档 |
| priority_score | int | 0-100 规则评分 |
| priority_reasons | string[] | 得分理由（可解释，不黑盒） |
| designer_tags | string[] | 中文设计标签（分类+专题+概念+问题+基站型号，≤8） |
| reading_summary_zh | string | 中文阅读摘要：仅由标题/摘录/来源模板生成，英文摘录为原文引用不翻译编造 |
| why_it_matters_zh | string | 设计师视角“为什么重要”（分类/专题模板） |
| event_name / event_date | string | 仅条目明示展会时填写，不猜日期 |

### 优先级评分规则（priority_score）

- 新鲜度（≤1天30 / ≤3天26 / ≤7天22 / ≤14天17 / ≤30天12 / ≤90天7 / ≤180天4 / ≤365天2）
- 类别权重（发布/展会/隐私安全22、功能18、基站专题16、订阅15、更新/吐槽12、博客10、行业8）
- 品牌重要度（核心竞品12、中坚8、其他5）；基站强专题+10、弱专题+5；中文概念标签≤+6
- 吐槽同品牌同问题聚集热度≤+6；官方一手来源+8、官方+5、社区+4；真实图+3
- 发布信号词+8、安全事件信号+10；帮助中心批量更新日期降权-8、how-to 文档-8、
  仅标题/slug 无摘录-12、超过2年-10、无日期-3
- 阈值：P0≥72 且必须满足门槛（发布/展会/隐私安全，或带发布信号的官方功能/基站/订阅变化，
  且14天内；帮助中心与社区帖不进 P0，安全事件除外）；P1≥58；P2≥38；其余 P3。
  超过90天最高 P2（展会除外）。流水线校验 P0≤5%、P0+P1≤25%，超限不发布。

### 每日阅读摘要与展会日历

- `data/daily-digest.json` + `docs/daily-digest.md`：Codex 每天先读 manifest，
  再读 digest（今日必读 P0/P1 Top20 品牌限流、按类别分组、痛点升温近30天vs前30天、
  基站专题动态、即将到来的发布会/展会、数据对账），最后按需读 data/*.json 原始条目。
- `data/events.json`（源 `collector/events.json`）：只收已核验日期+来源的展会；
  未核验的（MWC/CPSE 等）只列监控源，不编造日期。
- `collector/sources.json` 的 `event_press_sources`：展会/品牌 newsroom 监控与
  公开 RSS/sitemap 接入点；只抓公开 feed/sitemap，遵守 robots/ToS，不抓展会站全站。

## 新鲜度与归档（schema 1.2.0，用户 2026-12-28 定：旧文档不算数）

抓取时必须区分日期性质，旧文档不得混入最新数据计数：

| 字段 | 类型 | 说明 |
|---|---|---|
| date_type | string | published（发布时间）/ updated（帮助中心 updated_at，弱信号）/ lastmod（sitemap，弱信号）/ seen（首次发现）/ unknown（无日期） |
| freshness_status | string | fresh ≤30天 / recent 31-90天 / aging 91-180天 / stale >180天 / undated 无日期 |
| is_counted | bool | 是否计入总数、每日摘要、优先级计数与站内默认视图 |
| archive_reason | string | stale_over_180_days / undated_unverified / future_date_unverified；计入条目为空 |
| freshness_exception | string | future_verified_event（已核验未来展会）等例外说明；无例外为空 |
| content_hash | string | title+excerpt+url 的 SHA1 前16位，用于变更检测 |
| change_status | string | new / changed / unchanged / unverified（无上一快照可比时） |

规则（collector/classify.py `apply_freshness`，流水线强制校验）：

- **计入（counted）**：日期在 180 天内；或未来日期且为已核验发布会/展会条目。
  现行产品页只有在有变更/新近发现证据支持其现行性时才可例外计入，无证据按不计入处理。
- **归档（archive）**：>180 天（stale）与无日期未核验（undated）条目移入
  `data/archive.json`，**不计入** manifest.total、每日摘要、优先级/分类计数与站内默认视图。
  归档仅供参考，Codex 不得把归档条目呈现为最新动态；如展示必须明确标注“归档/过期”。
- **批量更新不算新**：帮助中心 `updated_at` 与 sitemap `lastmod` 是弱信号。
  只有与上一发布快照相比 `content_hash` 变化（changed）或条目为新增（new），
  才算一次新鲜更新；内容未变（unchanged）时保留旧日期，条目按原日期自然过期归档，
  不得靠批量刷 updated_at/lastmod 续命。
- 无日期条目先隔离归档，待核验到真实日期或内容变更后再决定是否计入，不编造日期。
- 对账：`manifest.total` = 计入条数；`manifest.archive_count` 单列；
  `grand_total_including_archive` = 两者之和。`by_priority/by_category/by_brand*`
  只统计计入条目；`by_freshness` 含归档分布，`by_archive_reason` 说明归档原因。
- `data/official.json`/`voice.json`/`themes.json` 只含计入条目；
  themes 是计入条目的子集。归档条目的图片/链接/标签完整保留。

> 分片规则：单个数据文件超过 3.5MB 时拆为 `<stem>-1.json`、`<stem>-2.json`…，`<stem>.json` 变为索引（`chunked:true`、`parts:[...]`、`items:[]`）。读取方（网站/Codex）必须按 `parts` 顺序加载全部条目，不得只读索引。当前 `data/official.json` 已分片。

## 详情富集（schema 1.3.0）

sitemap/list 来源只提供 URL、slug 标题与 lastmod；第二遍富集
（`collector/enrich_details.py`，流水线在配图前自动执行）抓取原文页补齐详情。

| 字段 | 类型 | 说明 |
|---|---|---|
| is_thin | bool | 薄记录：只有标题/链接、无真实正文摘录（sitemap-only）；富集成功后为 false |
| enrichment_status | string | ok / ok_cache / ok_verified_cache（人工核验缓存）/ not_needed / failed / robots_disallowed / skipped_budget |
| enrichment_error | string | 失败原因，如 http_403、robots_unavailable_403_assume_disallowed、no_extractable_body |
| enriched_at | string | 富集时间 ISO 8601 UTC |
| detail_outline | string[] | 原文标题/步骤结构（≤12 条），详情页展示用 |
| images | object[] | 原文图片画廊 {url, alt, type, source}（≤8）；type=article/community 为真实条目图 |
| detail_published_at / detail_modified_at | string | 原文页核验到的发布/修改日期（YYYY-MM-DD，可空）；不覆盖既有 date 口径，无日期条目可用其补日期 |

规则：

- 只存短摘录（≤280 字）+ 结构大纲，不整篇转载；图片只存 URL 热链并标注来源。
- 遵守 robots.txt（401/403 的 robots 视为禁止抓取，RFC 9309）；不绕登录/CAPTCHA/付费墙；
  按域名限速，缓存于 `collector/enrichment_cache.json`，每日只抓新增/变更薄记录，
  专题与 P0-P2 优先，每日预算 400 条，超出标 skipped_budget 次日继续。
- 流水线校验：计入薄记录率 >45%、专题薄记录率 >50%、P0/P1 薄记录率 >20% 时不发布。
- manifest.enrichment 报告薄记录数/占比、按状态分布与画廊覆盖；Codex 详情页须展示
  摘要+detail_outline+images 画廊，is_thin 条目标注“详情待补全”，
  兜底图（image_type 含 fallback）必须标注“示意图 · 非本条截图”。

## 中文摘要与分析层（schema 1.4.0，用户 2026-12-29 定）

分工：**Muse 做内容/分析（数据层），Codex 只渲染**。英文 `title`/`excerpt`
保持原样作为事实来源，不得被中文摘要替代或隐藏；中文块显示在英文摘要下方。

| 字段 | 类型 | 说明 |
|---|---|---|
| summary_zh | string | 中文翻译摘要：忠实概括标题/摘录，产品与型号名保留英文，不编造原文没有的事实 |
| cause_zh | string | 仅用户吐槽/体验痛点：可能原因总结，以“可能原因：”开头，属推断；纯官方公告为空字符串 |
| suggestion_zh | string | 设计建议/启示（1-2 句），与事实分开呈现，不得写成原文结论 |
| analysis_source | string | curated 人工撰写（collector/analysis_curated.json）/ glossary_rule 领域术语表+规则生成 / template 薄记录主题级摘要 |
| analysis_confidence | string | high / medium / low |

规则（collector/analyze_zh.py，流水线 classify 阶段自动执行）：

- 术语表覆盖六专题与 IPC 常用词（跨镜追踪/安全报告/本地存储/绑定基站/误报/漏报/离线/订阅等）；
  规则生成**不是人工翻译**，analysis_source 必须如实标注，站内不得把 glossary_rule/template
  呈现为人工翻译。
- 吐槽 cause_zh 由问题类型+关键词规则归纳（续航/误报/离线/配网/订阅/存储/回放等），
  统一以“可能原因：”标注推断性质；suggestion_zh 给设计师可行动的建议。
- 覆盖目标：P0/P1、六专题、全部计入吐槽的 summary_zh 与吐槽 cause_zh 均为 100%，
  流水线校验不达标不发布；manifest.analysis_zh 报告各分段覆盖率与 analysis_source 分布。
- GitHub Actions 每日只跑术语表/规则版；Muse 在每日简报中复核并升级 P0/P1 中文分析，
  人工版写入 collector/analysis_curated.json（按 id 覆盖，analysis_source=curated）。
- `title_zh`：中文展示标题（完整概括标题/内容，碎片标题由摘录补全）；英文原标题完整保存在 `title`。
- `image_status`：real 真实条目图 / product 产品图（含产品示意图）/ app_screenshot App 截图（含界面示意）/
  none_text_card 无真实配图，站内渲染文字卡（品牌小图标仅卡头，无大占位、无示意图标注）。
  数据侧仍优先富集原文真实图，但不为填卡硬凑示意图；品牌图标只作最后兜底且不进图片区。

## 数据质量、公开性与图片溯源（schema 1.5.0，2026-12-29）

- 公开性：计入记录必须有公开原文 `url`、`source`、`date`+`date_type`、
  `collected_at`、`content_hash`；只用公开来源，不绕登录/CAPTCHA/付费墙，
  不收个人数据，用户名最小化。流水线溯源门禁失败即不发布。
- 准确性：不编造条目/日期/计数/翻译；推断标注（可能原因/通用推断/设计建议/
  规则生成/低置信）；品牌名永不翻译（Ring≠响铃）；去重、搜索预期计数、
  图片校验与溯源审计写入 `manifest.data_quality`；修正记录见 PR/摘要。
- 去重字段：`duplicate_urls` 保留被合并变体链接。规则见 collector/dedupe.py。
- 图片字段：`image_provenance`（same_page_verified/same_listing_app_store/
  brand_fallback）、`image_extracted_from`（提取页面 URL）、`image_label_zh`、
  `image_is_version_specific`、`hero_eligible`。
  **禁止从记录链接外找图**：图只能来自记录自身页面/商店页；外部示意图移除改文字卡；
  商店截图标注“应用商店示意图 · 非本版本截图”且不得作 hero。
- 搜索口径：专题 theme_labels ⊆ 搜索（concept_tags+同义词扩展
  title/excerpt/title_zh）；不索引 summary_zh/cause_zh/suggestion_zh；
  短词整词匹配。预期计数 manifest.data_quality.search_expected_counts。

## 精选文件 picks.json / pains.json（2026-12-29 11:10 更新规格）

前端只读这两个文件，资料库保留。以用户提供的 picks/pains 为基础更新，
`manual=true` 内容永不覆盖或删除；唯一例外是图片规则（见下）。

- **picks.json**：不再限 10 条，保留近 6 个月，按日期倒序。只收与摄像头
  App 有关的功能/交互/界面变化，只写“修复问题”的不收；排除扫地机/门锁/
  纯传感器。字段 id/brand/version/date/feature（直播/回放/检测/通知/隐私/
  配网/其他/跨镜追踪/基站/安全报告）/change_zh（≤20 字）/check_zh（针对本条）/image_url/
  image_note/source_url/original_text（完整原文）。
- **版本历史**：App Store 抓完整版本历史（产品页 Version History，
  collector/app_history.py，缓存 collector/app_version_history.json 只增不减），
  不只最新版本；Wyze 用官网 Release Notes 页（support.wyze.com 文章
  360024852172 的 iOS App 段落），不用 App Store。产品页抓取日期/帮助文档
  更新日期不得当发布日期。
- **pains.json**：`count_30d` 必须等于 `items` 里的原帖数量（近 30 天
  不同帖子，同一人重复发只算 1 条），不得用大类总数代替；
  `count_prev_30d` 为前 30 天不同帖子数（不列出，口径写在 count_basis）。
  同一问题至少 2 条不同帖子才单独成组；manual 种子组保留，
  若仅剩 manual 原帖则标 manual_exception 说明。
  issue_zh ≤16 字，check_zh ≤20 字且只写一个问题（validate_pains 拦截）。
- **图片**：picks 的 `image_url` 只放这次改动的真实界面截图
  （image_note=真实界面）；没有就留空，image_note=无，渲染文字卡。
  应用商店示意图一律不进 picks（manual 条目亦清除并报告）。
- 生成器 collector/picks.py，人工精选源 collector/picks_curated.json；
  每日检查，有新内容才更新，校验（字段/中文/链接/重复/count==items/
  分组≥2/图片规则/6 个月窗口）不过不发布、保留上一版。

- **基站专题精选**：跨镜追踪/基站/安全报告多由官方博客、帮助页、
  产品发布宣布，不在 App Whats New 里；picks 须同时收官方博客/帮助/
  发布页（date_type 标 published/updated/lastmod，帮助更新日期不作
  发布日期）。Codex 前端筛选须新增「跨镜追踪」「基站」「安全报告」
  三个 tab；picks 带 tags 数组可跨类检索。

## 怎么做专题 topics.json（2026-12-29）
- `data/topics.json`：5 专题（添加摄像机/事件列表与搜索/离线与恢复/存储管理/共享与权限）× 5 品牌（eufy/aosu/Reolink/Tapo/Arlo，Arlo 为特色品牌：SmartHub 双路添加、Feed 筛选与自然语言搜索、共享权限独立开关）。同一任务同结构横向对比。
- 添加摄像机分 `path=direct`（直接添加）与 `path=via_hub`（添加到基站）两条。
- 每条：steps_zh（官方步骤中文改写）/original_text（原文摘录）/screenshots[]（只取来源页官方界面截图，每图带 source_url；无则空数组且 screenshot_note=未找到）/source_urls/applicable_models/date+date_type/verification_status。查不到 found=false、steps_zh=["未找到"]，禁止推测。
- 每专题 comparison_notes_zh 只基于已收集步骤。校验 collector/topics_validate.py，流水线不过不发布。
