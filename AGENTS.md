# Lumo 协作约定（Muse + Codex 共读）

这个仓库是 Lumo（IPC 摄像机竞品洞察网站）的共享工作台。Muse 和 Codex 不直接对话，
通过本仓库的文件、Issue 和 PR 协作。用户只做决策和批准，不做数据搬运。

## 分工

- **Muse**：数据。采集、清洗、打标、配图、洞察；维护 `data/`、`collector/`、`docs/`；
  数据异常、来源被拦截、新主题时开 Issue（标签 `muse-data`）。
- **Codex**：界面。维护 `index.html` 及前端代码；读 Issue（标签 `codex-ui`）干活；
  不直接改 `data/` 里的生成文件，数据问题开 Issue 给 Muse。
- **GitHub Actions**：每天 07:00（Asia/Shanghai）自动跑 `collector/pipeline.py` 更新 `data/`，
  校验不过不提交。见 `.github/workflows/daily-data.yml`。
- **用户**：批准 PR、做取舍决定。

## 数据契约

字段定义见 `docs/DATA_CONTRACT.md`，计数对账以 `data/manifest.json` 为准。

- `data/official.json` + `data/voice.json` = 计入数据（≤180天，见下「新鲜度规则」）；
  `data/themes.json` 是计入子集，不要相加；`data/archive.json` 是过期/无日期归档，不计入总数。
- 每条必须有原文 `url` 和 `image_url`。不编造条目、日期、计数。
- 品牌筛选与计数使用 `brand_canonical`（字典 `data/brands.json`）：
  萤石 = EZVIZ 海外、eufy = Eufy 海外，各合并为一家，三页筛选必须一致。
- 中文搜索必须使用 `data/synonyms.json` + 每条的 `concept_tags`：
  误报 = false alert、本地存储 = local storage / microSD / NAS、日报 = daily report / Home Brief。
  短词（如 AI）用词边界匹配，不做英文子串匹配；搜品牌不混入其他品牌。
- 六专题入口：跨镜追踪 / AI增强 / 安全报告 / 本地存储 / 绑定基站 / 从基站添加摄像机
  （`themes` 字段 + `theme_labels`）。“添加摄像机”要区分从基站入口添加与首页直连添加。
  洞察背景见 `docs/theme-insights.md`，已知站点问题见 `docs/SITE_FIXES.md`。

## 图片规则

- 每张列表卡有缩略图，详情有大图 + 摘要 + 日期 + 来源 + 原文链接；懒加载，坏图隐藏。
- `image_type` 含 `fallback` 的是兜底示意图，**不是本条截图**，必须标注
  “示意图 · 非本条截图”；页脚放真图/兜底图例。真实图与兜底图不得混淆呈现。
- 图片只存 URL 热链并标注 `image_source`，不下载转载大图。

## 验收

任何界面或数据变更，部署前按 `docs/acceptance-checklist.md` 逐项自检，
并在 PR 里回报实测数字（六个中文搜索词各几条、三页品牌数、展示总数与 manifest 对账），
不要用“基本完成”代替。未通过项说明原因。

## Codex 第一个任务（本 PR 合并后）

把 `index.html` 从“数据打包进 HTML”改成运行时读取 `data/*.json`，并完成：

1. 每卡缩略图 + 详情大图，兜底图标注“示意图 · 非本条截图”，修复首屏右卡裁切。
2. 三页品牌筛选统一（用 `brand_canonical`），含 Tapo / Arlo / Ring / 米家 / 乐橙。
3. 中文同义词搜索（`synonyms.json` + `concept_tags`），品牌精确匹配，AI 词边界匹配。
4. 六专题入口/标签；“添加摄像机”区分基站入口与直连。
5. 页脚数据对账：全量 = 官方 + 吐槽、专题子集、导入日期与去重口径，以 manifest 为准。
6. 修子路径刷新/分享 404、粘性栏遮挡标题、标题粘连（如 Tapokasa）与 slug 标题。

完成后按验收清单回报实测数字，Muse 再验收线上站。

## 每日目标与阅读工作流（用户 2026-12-28 定）

目标：每天最新采集全网 IPC 摄像机 + 基站动态——产品发布、产品更新、功能更新、
官方博客、发布会/展会（CES/IFA/MWC/ISC West/CPSE 安博会等）、体验痛点、
用户吐槽、隐私安全、订阅与价格、行业动态——**先按优先级分类好**，
Codex 读取数据分析、打标签，呈现为用户可直接阅读的每日视图。

- 每条数据带 `category/categories/subcategory/priority(P0-P3)/priority_score/
  designer_tags/reading_summary_zh/why_it_matters_zh`，规则见 `docs/DATA_CONTRACT.md`。
- **Codex 每日阅读顺序**：`data/manifest.json`（对账）→ `data/daily-digest.json`
  或 `docs/daily-digest.md`（今日必读/类别分组/痛点升温/基站专题/展会预告）
  → 按需读 `data/official.json|voice.json|themes.json` 原始条目。
- Codex 呈现阅读视图时：按 P0→P1→P2 排序，保留品牌/分类/日期/原文链接与图片，
  兜底图标注“示意图·非本条截图”；摘要只能基于条目字段改写，
  **不得编造条目、日期、计数或展会时间**；发现分类/优先级明显错误开 Issue（`muse-data`）。
- 展会日期只认 `data/events.json` 中已核验条目；未核验展会只写监控中，不猜日期。
- Actions 每日流水线：采集（含展会/品牌 newsroom 监控源）→ 专题合并 → 配图 →
  分类打优先级 → 生成 daily digest → 校验（计数/图片/链接/优先级分布）→ 提交。

## 新鲜度规则（用户 2026-12-28 定：旧文档不算数）

- 头条总数只报计入数据（≤180 天，或已核验未来展会）：以 `data/manifest.json` 的
  `total` 为准。过期（>180 天）与无日期条目在 `data/archive.json`，单独报
  `archive_count`，**不得**与总数相加冒充最新数据量。
- 站内默认视图（新变化/今日必读/每日摘要）只用计入条目，按
  `freshness_status`（fresh/recent/aging）与日期排序筛选；
  归档如需展示必须明确标注“归档/过期”，不得混入今日必读或新变化。
- 抓取区分日期性质（`date_type`）：帮助中心批量 `updated_at` 与 sitemap `lastmod`
  不算新，只有内容哈希变化或新增才算新鲜更新；无日期条目隔离归档，不编造日期。
- Codex 验收回报须含：计入总数、归档数、fresh/recent/aging 分布，
  并确认默认视图无 stale/undated 条目。

> 分片规则：单个数据文件超过 3.5MB 时拆为 `<stem>-1.json`、`<stem>-2.json`…，`<stem>.json` 变为索引（`chunked:true`、`parts:[...]`、`items:[]`）。读取方（网站/Codex）必须按 `parts` 顺序加载全部条目，不得只读索引。当前 `data/official.json` 已分片。

> 工作流启用说明：Muse GitHub App 无 workflows 权限，无法直接写入 `.github/workflows/`。工作流副本在 `docs/daily-data-workflow.yml`，请 Codex 或用户将其复制为 `.github/workflows/daily-data.yml` 并提交，即可启用每日 07:00（Asia/Shanghai）自动采集。

## 详情富集（schema 1.3.0，用户 2026-12-29 反馈：点进原文有数据，站内却只有标题）

- 根因：sitemap 来源只有 URL+slug 标题+lastmod，采集器从未进详情页，所以摘录=标题、
  摘要写“仅有标题与链接信息”、图片用品牌兜底图。**这不是原文没数据，是没抓详情。**
- `collector/enrich_details.py` 是第二遍富集：对薄记录（`is_thin=true`）抓原文页，
  提取 meta/og 描述、正文首段短摘录、标题/步骤结构（`detail_outline`）、
  原文图片画廊（`images[]`，含真实 App 截图）、发布/修改日期核验。
  只存短摘录+结构，不整篇转载；遵守 robots（robots 返回 403 视为禁止抓取），
  不绕登录/CAPTCHA/付费墙；结果缓存 `collector/enrichment_cache.json`，
  每日流水线只抓新增/变更的薄记录（专题与 P0-P2 优先，每日预算 400）。
- 个别站点对脚本返回 403（如 support.reolink.com）：不得绕过；经人工打开原文核验的
  条目标 `enrichment_status=ok_verified_cache`，其余保持薄记录并标明原因
  （`enrichment_error`），不得编造摘录或图片。
- **Codex 详情视图**：展示 `reading_summary_zh` + `detail_outline` 结构 +
  `images[]` 画廊（多图轮播/网格，懒加载）；`is_thin=true` 的条目标注“详情待补全”，
  兜底图仍必须标注“示意图 · 非本条截图”，不得把品牌图标当截图呈现。
- 验收回报须含：计入薄记录数/占比、专题薄记录数、真图 vs 兜底图数、
  富集失败按原因分布（以 manifest.enrichment 为准）。

## 中文摘要与分析层（schema 1.4.0，用户 2026-12-29 定：英文下方加中文小字）

- 分工：**Muse 负责内容/分析，Codex 只负责渲染**，不要在前端自己翻译或生成建议。
- 每条计入数据带 `summary_zh`（中文翻译摘要）、`suggestion_zh`（设计建议/启示），
  吐槽另带 `cause_zh`（以“可能原因：”开头的推断）；英文 `title`/`excerpt` 保持原样为事实来源。
- **Codex 详情/卡片渲染**：英文摘要为主显示；其下方用更小、弱化的字号显示中文块，
  标注“中文摘要”；吐槽再分行显示“可能原因”与“设计建议”，建议与事实视觉上区分
  （如左边框/浅底色），不得把建议写成原文结论；不得隐藏英文原文；移动端可读（不小于 12px）。
- `analysis_source` 标明来源：curated 人工撰写 / glossary_rule 术语表规则生成 /
  template 薄记录主题摘要。规则生成不是人工翻译，界面如标注来源须如实；
  薄记录（is_thin）中文摘要只到主题级，仍标注“详情待补全”。
- 验收回报须含：P0/P1、六专题、吐槽的中文摘要覆盖率与吐槽可能原因覆盖率
  （以 manifest.analysis_zh 为准，目标 100%），并抽查 eufy 6.1.60 条目中文块完整显示。

## 配图与文字卡（用户 2026-12-29 定：如果没有配图，展示卡片也行）

- 卡片缩略图优先级：真实条目图 > 产品图 > App 截图 > 无图文字卡。
  只有品牌图标兜底的记录（`image_status=none_text_card`）渲染为**文字卡**：
  标题用 `title_zh`、中文摘要、品牌/日期/标签，品牌小图标只放卡头，
  **不要**大面积图标占位区，也不需要“示意图”标注；有真实/产品/App 图时才显示图片区。
- 详情页：`images[]` 非空必须展示画廊（详细图）；为空则纯文字详情，不放图标大图。
  产品/App 示意图（image_type 含 illustration）须标注“产品示意图/App 界面示意，非本条截图”。
- 卡片标题用 `title_zh`（中文完整标题），英文原标题完整保存在 `title` 并在详情展示；
  不得出现 "Yesterday my" 式截断碎片标题。
- 验收回报须含：icon-only/文字卡数量（manifest.analysis_zh.text_card_count）、
  画廊覆盖数、title_zh 覆盖率。

## 数据公开性与准确性（schema 1.5.0，用户 2026-12-29 定）

- **公开来源**：只采集公开页面；每条计入数据可溯源到公开原文 `url` + `source` +
  `date`/`date_type` + `collected_at`/`content_hash`。不绕登录/CAPTCHA/付费墙，
  不收私人/个人数据，用户名最小化。缺溯源字段的计入记录流水线校验直接失败、不发布。
- **准确性**：不编造条目、日期、计数、翻译。推断必须标注（可能原因/通用推断/
  设计建议/规则生成/低置信）；兜底图与文字卡如实呈现；去重与计数对账写入
  `manifest.data_quality`；修正了什么、为什么，写进 PR 与每日摘要。
- **品牌名永不翻译**：Ring/eufy/Tapo 等品牌名在中文标题/摘要中保留原文
  （Ring 不得译成“响铃”；Ring Chime 产品可称“Ring 响铃器”）。
- **去重**：同品牌内 URL slug（忽略文章 id/版本/包装/地区段）、同标题+同摘录、
  App Store 同 app 同版本跨区，合并为一条最完整记录，变体 URL 保留在
  `duplicate_urls` 可追溯。每日流水线自动去重，不得再出现同题多卡。
- **搜索与专题**：专题（theme_labels）是严格证据子集，搜索（concept_tags +
  同义词扩展 title/excerpt/title_zh）更宽；专题必须 ⊆ 搜索。预期计数见
  `manifest.data_quality.search_expected_counts`，界面展示搜索数与专题数时
  不得混为一谈；搜索不得索引 summary_zh/cause_zh/suggestion_zh（分析文本会污染）；
  NAS/NVR/AI 等短词整词匹配（NAS 不匹配 100nas，cross 不匹配 across）。

## 图片溯源（严格规则，用户 2026-12-29 定：禁止从记录链接外找图）

- 每张展示图必须从**该条记录自己的链接页面**提取：原文正文图、该页 og:image、
  论坛附件、该页 sitemap image:loc；版本更新图只能来自该 App 的
  App Store/Google Play 商店页或官方博客/发布页。
- **禁止**从其他页面匹配产品示意图、通用类目图、图片搜索结果来填卡；
  这类 external_unverified 图一律移除，记录改文字卡。无图就文字卡，不凑图。
- 每条带 `image_provenance`（same_page_verified / same_listing_app_store /
  brand_fallback）与 `image_extracted_from`（提取页面 URL）；流水线校验拒绝
  external_unverified。
- App Store/Google Play 商店截图是营销图、不是本版本截图：必须标注
  `image_label_zh=应用商店示意图 · 非本版本截图`，
  `image_is_version_specific=false`，**不得用作 hero 大图**。
- **Hero 选图（Codex）**：hero 只用 `hero_eligible=true` 的本条真实图；
  版本更新记录无本版本图时用文字卡/小示意图并带标注，不得把商店营销图
  当最新版本界面大图展示（eufy 6.1.60 教训）。
- P0/P1/专题记录定期与原文页交叉核验（标题/图片，collector/verify_pages.py）；
  站点 403 的如实报告，不绕过。

## 界面待办（Codex，2026-12-29 验收）

- 官方页分类筛选去掉 0 条的分类选项（或置灰并标 0）。
- 多图画廊逐条验证可切换/网格展示，坏图隐藏不留灰块。
- 搜索结果数与专题数展示口径一致并可解释（见上 search_expected_counts）。
- Hero 只用 hero_eligible=true 的图；商店示意图带标注且不做 hero。

## 精选阅读文件 picks/pains（2026-12-29 11:10 更新规格）

Muse 只负责数据，不改 UI 代码。读者是 IPC 摄像机 App 设计师。资料库
（official/voice/themes/archive）保留，**前端只读两个精选文件**。
以用户提供的 picks.json/pains.json 为基础继续更新，
**manual=true 的内容不要覆盖或删除**（图片规则为唯一例外，见下）。

- `data/picks.json`：竞品 App 新变化，**不再限 10 条，保留近 6 个月**，
  日期倒序。只收与摄像头 App 有关的功能/交互/界面变化，
  只写“修复问题”的不收；排除扫地机/门锁/纯传感器/社区视频分享与闲聊。
  字段 id/brand/version/date/feature（直播/回放/检测/通知/隐私/配网/其他/跨镜追踪/基站/安全报告）/
  change_zh（≤20 字）/check_zh（一句针对本条）/image_url/image_note/
  source_url/original_text（完整原文）。
- **版本历史**：App Store 抓完整版本历史（产品页 Version History，
  collector/app_history.py，缓存 app_version_history.json 只增不减），
  不只抓最新版本；**Wyze 用官网 Release Notes 页面**
  （support.wyze.com 文章 360024852172 iOS App 段落）。
  产品页抓取日期、帮助文档更新日期不得当发布日期。
- `data/pains.json`：用户吐槽按问题分组 issue_zh/check_zh/count_30d/
  count_prev_30d/brands/items[]（title_zh/brand/date/original_text/
  source_url）。**count_30d 必须等于 items 里的原帖数量**，不能用大类
  总数代替；同一问题至少 2 条不同帖子才单独成组，同一人重复发只算 1 条；
  count_prev_30d 为前 30 天不同帖子数（口径见 count_basis）。
  manual 种子组保留，仅剩 manual 原帖时标 manual_exception。
- **图片**：picks 的 image_url 只放这次改动的真实界面截图
  （image_note=真实界面），没有就留空、image_note=无，Codex 渲染文字卡；
  应用商店示意图不进 picks，manual 条目亦清除并在 PR 逐条报告。
- 改写：读完整原文后流畅中文重写，禁止术语表逐词替换，型号/产品名
  不翻译；一版多变化拆多条；check_zh 必须针对本条；不推测，
  不确定条目不进 picks。每日检查，有新内容才更新、无则保持不变不凑数；
  人工内容（collector/picks_curated.json）永不被流水线覆盖；
  推送前自检（字段/中文/链接/重复/count==items/分组≥2/图片/6 个月），
  不过不推、保留上一版。
- 首批 seed_source=word_part6（用户 Word 第六部分，manual）。

- **基站专题精选**：跨镜追踪/基站/安全报告多由官方博客、帮助页、
  产品发布宣布，不在 App Whats New 里；picks 须同时收官方博客/帮助/
  发布页（date_type 标 published/updated/lastmod，帮助更新日期不作
  发布日期）。Codex 前端筛选须新增「跨镜追踪」「基站」「安全报告」
  三个 tab；picks 带 tags 数组可跨类检索。

## 2026-12-29 用户补丁规则
- feature 三个重点值：基站、跨镜追踪、安全报告（统一写“安全报告”，不再写“安防报告/安全日报”；后两者仅作搜索同义词）。
- 重点抓这三类，品牌优先 eufy、aosu、Reolink、Tapo、Arlo、Google Home、Wyze。
- check_zh 写给设计师看，用观察/提问句，不要写成测试步骤（错误：“插入或拔出门铃 SD 卡，确认 App 收到提醒”；正确：“存储卡被拔出时，用户多久能知道”）。
- manual=true 内容不覆盖、不删除；pains.json 为用户提供原版，计数口径见文件内 count_basis。
- Codex 界面：筛选入口用「基站」「跨镜追踪」「安全报告」，安全日报改名为安全报告。


## 怎么做专题（topics.json）
- 「怎么做」页读 `data/topics.json`：5 专题 × 5 品牌同任务对比，添加摄像机分直接添加/添加到基站两条路径并排展示。
- 截图只用数据内 screenshots（官方来源页图）；screenshot_note=未找到 时不放图、不找外图。found=false 显示「未找到」，不编造步骤。

## 专题维护（2026-12-29 用户定）
- 只改 `data/topics.json`，不改 `studies.js`、`catalog.js`。要改网站自带的 8 个旧专题，就在 `topics.json` 里用同一个 id 写一份完整的，网站会优先用 Muse 的。旧专题 id：`live`、`playback`、`settings`、`notifications`、`privacy`、`tracking`、`report`、`setup`。
- 每周检查一次来源页。步骤变了才改，并更新 `checked_at`；没变就不动。
- `manual: true` 的专题，不自动重写结论、“值得借鉴”和“需要避免”。发现来源变了，先开 Issue 说明。
- 步骤只写官方页面上能看到的操作。查不到就不写这一行，不推测。
- `image` 只放来源页里的真实截图地址，不下载。没有就留空字符串。一张图里并排放了几个界面时，`wide` 写 `true`。
- 每个专题至少 3 个品牌，其中至少 2 个有真实截图。不够就先不放。
- 每一步的中文尽量不超过 20 个字，直接写用户点哪里、看到什么。
- 每日流水线结束前运行 `collector/check_topics.py`；没通过时只把 `data/topics.json` 退回上一版，其他数据照常提交。流水线不得清空或重写 `data/topics.json`。

## 专题数据与文件归属（2026-12-29）

本节与前文冲突时，以本节为准。

- Muse 只改：`data/`、`collector/`、`docs/`、`AGENTS.md`。
- Codex 只改：`index.html`、`404.html`、所有 `.js` 和 `.css`、`assets/`、`tests/`、`.github/`。
- 需要对方改时，开 Issue：数据问题标 `muse-data`，界面问题标 `codex-ui`。不直接改对方的文件。
- “竞品做法”的专题内容以 `data/topics.json` 为准。`studies.js` 里的 8 个旧专题只作备用，不再往里加内容。id 相同时，用 `topics.json` 的。
- 改 `topics.json` 的字段或含义时，先开 Issue 约定，等 Codex 的读取代码上线后再改数据。只加专题、改文字、换图片，不用通知 Codex。
- 开工前先拉取最新的 main，从 main 开新分支：Muse 用 `muse/…`，Codex 用 `codex/…`。提交 PR 前再同步一次 main。
- 一个 PR 只改自己负责的文件。PR 里出现对方的文件时，先移出去再合并。
- 数据检查没通过就不提交，网站继续用上一版。

## 每日自动更新可靠性（2026-12-30 事故修复）
- 2026-12-30 07:00 定时运行未触发，线上日期停在 12-29；此前唯一手动运行
  因一条无品牌图标的综合论坛帖子缺 image_url 被校验整批拒绝。
- 修复：无图记录是合法文字卡（image_status=none_text_card），不得因缺
  image_url 失败；picks/pains/manifest 每日写 last_checked_at 心跳，
  内容不变也更新时间戳；data/daily-status.json 每日提交证明检查已跑。
- 工作流副本 docs/daily-data-workflow.yml：cron 改为 "7 23 * * *"
  （07:07 Asia/Shanghai，避开整点调度拥堵丢弃），失败自动开 Issue
  （muse-data）告警，不再静默。Codex 须把副本同步到
  .github/workflows/daily-data.yml（Muse 无 workflows 权限），合并后
  在 Actions 页确认 schedule 已启用并手动 dispatch 一次回报 run URL。
- 前端数据更新日期读 picks.json 的 last_checked_at（或 daily-status.json），
  不要只读 generated_at 的旧值。

## 定时未触发兜底（2026-12-31 事故）
- 2026-12-31 07:07 定时仍未触发（Actions 只有 2 次手动运行），单 cron 不可靠。
- 工作流副本改为三重定时 07:07/07:37/08:07（Asia/Shanghai）+ 心跳守卫：
  当天 daily-status.json 已是今日则后续定时自动跳过。Codex 同步副本到
  .github/workflows/daily-data.yml 后，须在 Actions 页确认 workflow 未被
  Disable（⋯ 菜单 Enable workflow），并手动 dispatch 一次回报 run URL。
- Muse 每日 09:00 检查兜底：定时未跑则当天补跑采集开 PR，不等用户发现。

## 内容链与时间字段（2027-01-01）
- 每日链路：自动采集→新增识别→筛选晋升→中文摘要/设计建议→
  更新 picks.json/pains.json→自动发布。picks 晋升来源为新 App 版本
  （完整 What's New）与近 7 天官方博客/发布 P0/P1；只晋升能确定
  分类的条目，规则模板中文标 analysis_source=rule_template，
  不确定的列入 uncurated_new_versions，不编造。pains 向既有组追加
  近 30 天匹配原帖（manual 条目不动），count_30d=len(items)。
- last_checked_at=最近检查时间（每日心跳）；content_updated_at=
  实际内容更新时间（精选/吐槽条目变化才更新）。前端须分开显示，
  无新增如实标注“今日无新增精选”，不得只刷日期冒充更新。
- 漏跑检测：daily-status.json 记录 missed_days_detected/backfilled；
  三重定时 07:07/07:37/08:07 守卫按 Asia/Shanghai 日期判断，
  已采集日跳过（2026-12-31 08:07 定时 17 秒即正确跳过），
  漏跑日由后续时段/Muse 09:00 检查自动补跑，失败开 Issue 告警。

## 行业雷达 news.json（2027-01-01）
- 首页栏目「行业雷达」（副标题 IPC 摄像机行业动态与新闻，#news），数据 `data/news.json` 由 Muse 维护，Codex 只渲染。
- 配图只取每条新闻自身原文页：正文产品/渲染/App/展会图 > og:image；禁 Logo/徽章/无关素材/他文图；验证 HTTPS、宽≥600、防盗链（线上 Referer+浏览器 UA）。`image_note`=真实截图/原文配图/无；无图文字卡；已有有效图与 manual 不覆盖。规则见 docs/news-radar.md。
- 每日流水线自动跑 collector/news_images.py + check_news.py，失败只退回上一版 news.json。

## 四栏目自动更新（2027-01-01 完整修复）
- 行业雷达每日采集 collector/news_collector.py：品牌官网博客/新闻中心 RSS·Atom + 科技媒体 feed（sources.json news_feeds），相关性过滤、去重、分类、中文摘要/设计启示（rule_template 如实标注）、P0 置顶 7 天过期降级、保留近 6 个月；配图仍只取原文页。指南/促销/门锁类不收。
- 产品更新 picks 每日晋升、用户吐槽 pains 追加原帖并可发现新痛点类别（近30天≥2条不同原帖成组，count==items）；Reddit/应用商店评论等受限源见 sources.json known_blocked 与每日报告 restricted_sources，不绕过。
- 竞品做法 topics 每周检查一次（周一或距上次≥7天），其余日记录 skipped_weekly。
- 四栏目独立运行与心跳（daily-status.json columns）：单栏目失败只退回该栏目上一版；守卫按栏目判断，部分失败只补跑失败栏目（LUMO_ONLY_COLUMNS）；三重定时 06:37/07:07/07:37 Asia/Shanghai，8 点前完成。
- 每日报告 data/daily-report.json + docs/daily-report.md：各栏目新增/更新/去重、源成功率与失败原因、新增条目链接、提交/部署状态；连续 3 天无新增自动开 Issue 预警并附数据源排查。
- last_checked_at 与 content_updated_at 分开；无新增如实标注，不只刷日期；manual 不覆盖。
- 验收：连续观察 3 天定时自行触发+机器人提交+线上更新，手动运行不算通过。Codex 同步 docs/daily-data-workflow.yml 到 .github/workflows/。
