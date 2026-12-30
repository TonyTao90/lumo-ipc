# Lumo 更新验收清单（喂 Codex 时一起发，部署前逐项自检）

背景基线（2026-12-28 19:23 实测线上站）：版本更新 20、官方资料 3,272、社区讨论 915；首页品牌筛选 8 个（缺 Tapo/Arlo/Ring/米家/乐橙）；列表卡大多无图、无兜底图标注；六专题无入口。专题补充包接入后，以下全部通过才算完成，不要只报“已更新”。

## 数据对账
- [ ] 页脚/关于写明计入总数（以 manifest.total 为准）= 官方 + 吐槽，专题为计入子集，
      归档数单列，含导入日期、去重口径与 180 天新鲜度口径。
- [ ] 前台展示数与全量数的差额有解释（抽样/分页/过滤），不再出现无说明的 3,272 / 915。
- [ ] 品牌统一字典生效：萤石=EZVIZ海外、eufy=Eufy海外各合并为一家；新变化/怎么做/用户吐槽三页品牌筛选一致，且含 Tapo、Arlo、Ring、米家、乐橙。

## 六专题与中文搜索（逐词实测，结果必须 >0 且相关）
- [ ] 跨镜追踪、安全报告、本地存储、绑定基站、误报、AI增强：六个中文词站内搜索均有结果。
- [ ] 同义词映射生效：误报=false alert、本地存储=local storage/microSD/NAS、日报=daily report/Home Brief。
- [ ] 搜 Tapo 不混入 Wyze 等无关品牌；搜 AI 不被 fails/available 等英文子串污染（词边界匹配）。
- [ ] 六专题有入口或标签：跨镜追踪 / AI增强 / 安全报告 / 本地存储 / 绑定基站 / 从基站添加摄像机；“添加摄像机”区分从基站入口添加与首页直连添加。

## 图片
- [ ] 每张列表卡有缩略图，详情弹窗有大图+摘要+日期+来源+原文链接。
- [ ] 兜底图明确标注“示意图 · 非本条截图”，页脚有真图/兜底图例；无图卡有统一占位、卡高一致。
- [ ] 首屏右侧卡图片不再被窄列裁掉一半（检查 object-position / 图比例）。

## 路由与细节
- [ ] 分享/刷新子路径不 404（GitHub Pages 404 回退或统一 hash 链接）。
- [ ] 粘性品牌栏不遮挡小节标题；官方资料分页可调每页条数或按最新排序。
- [ ] 标题清洗：无 Tapokasa 式粘连、无全小写 slug 标题。

## 交付回报格式（要求 Codex 按此回复）
逐项报：通过/未通过 + 实测数字（如六个搜索词各几条、三页品牌数、展示总数）。未通过项说明原因，不要用“基本完成”代替。

## 分类、优先级与每日阅读（schema 1.1.0）
- [ ] 每条有 category/categories/subcategory/priority/priority_score/designer_tags/
      reading_summary_zh/why_it_matters_zh；11 类分类在筛选/分组中可见。
- [ ] 阅读视图默认按 P0→P1→P2 排序；P0 仅含近期重大发布/展会/安全/核心功能变化，
      帮助中心批量更新不进 P0/P1 头部；manifest 的 by_priority/by_category 与前台对账。
- [ ] 每日摘要可读：今日必读、按类别分组、痛点升温、基站专题、展会预告、数据对账齐全；
      展会日期与 data/events.json 一致，未核验展会不显示具体日期。
- [ ] Codex 回报含实测数字：P0/P1 各几条、11 类各几条、今日必读 Top 标题与品牌分布。

## 新鲜度与归档（schema 1.2.0，旧文档不算数）
- [ ] 头条总数只报计入数据（≤180 天或已核验未来展会），与 manifest.total 一致；
      归档数 archive_count 单列，不与总数相加。
- [ ] 默认视图（新变化/今日必读/每日摘要）无 stale（>180 天）与 undated 条目；
      可按 freshness_status（fresh/recent/aging）筛选排序。
- [ ] 归档条目如展示，明确标注“归档/过期”，不混入今日必读/新变化。
- [ ] 帮助中心批量更新、sitemap lastmod 未被当作新动态刷屏
      （change_status=unchanged 的条目不进今日必读头部）。
- [ ] 回报含实测数字：计入总数、归档数、fresh/recent/aging 分布、P0/P1（仅计入）。

## 详情富集（schema 1.3.0）
- [ ] 详情弹窗展示 reading_summary_zh + detail_outline 结构 + images[] 画廊（多图可切换/网格），
      不再出现只有品牌图标+“仅有标题与链接信息”的详情（is_thin 条目除外且须标注“详情待补全”）。
- [ ] 抽查 Reolink Cross Camera Events 条目（off-d4b5852cc8f1）：有真实摘录、步骤结构与原文截图画廊，
      主图不是品牌兜底图标。
- [ ] 兜底图仍标注“示意图 · 非本条截图”；真图/兜底图计数与 manifest.image_coverage 对账。
- [ ] 回报含实测数字：计入薄记录数/占比、专题薄记录数、富集失败按 enrichment_error 分布
      （与 manifest.enrichment 一致）。

## 中文摘要与分析层（schema 1.4.0）
- [ ] 详情/卡片英文摘要为主，其下方小字弱化显示“中文摘要”（summary_zh），英文原文不被隐藏。
- [ ] 用户吐槽分行显示“可能原因”（cause_zh，推断标注）与“设计建议”（suggestion_zh），
      建议与事实视觉区分，不写成原文结论；移动端字号可读。
- [ ] 抽查 eufy 6.1.60（off-8b10e05d59c1）：中文摘要含 AI 助手欢迎页、流量提醒、
      迎宾灯时长、SD 卡插拔提醒、禁区/地毯区域优化。
- [ ] 回报实测覆盖率：P0/P1、六专题、吐槽 summary_zh 覆盖率与吐槽 cause_zh 覆盖率
      （与 manifest.analysis_zh 对账，目标 100%），及 analysis_source 分布。
- [ ] 无真实配图记录渲染为文字卡（title_zh+中文摘要+品牌/日期/标签，品牌小图标仅在卡头），
      无大面积图标占位、无多余“示意图”标注；有图卡按真实图>产品图>App截图优先级。
- [ ] 详情 images[] 非空时展示图片画廊；卡片标题为 title_zh 完整中文标题，无截断碎片。
- [ ] 回报文字卡数量、画廊覆盖数、title_zh 覆盖率（与 manifest.analysis_zh 对账）。

## 数据质量与图片溯源（schema 1.5.0，2026-12-29 验收修复）
- [ ] 无同题重复卡：抽查搜“误报”无同日同题多卡（Tapo C402 只剩一条）、
      安全报告无 SwitchBot 同题重复；总数与 manifest.total 对账，
      去重数见 manifest.data_quality.dedupe。
- [ ] 中文标题/摘要品牌名未被翻译（Ring 不出现“响铃”误译，Ring Chime 除外）；
      版本标题含变更要点（如 Aosu 5.12.40）；无截断碎片标题、无 URL 残留。
- [ ] 六专题+误报搜索数与专题数和 manifest.data_quality.search_expected_counts
      一致，专题 ⊆ 搜索；跨镜追踪能搜到专题全部条目。
- [ ] 吐槽可能原因/设计建议与原文证据匹配（绑定上限类不给路由器建议）；
      通用推断标注“可能原因（通用推断）”。
- [ ] 图片无灰块/死图；每图可溯源（image_provenance/image_extracted_from），
      无记录链接外找的图；商店截图标注“应用商店示意图 · 非本版本截图”。
- [ ] Hero 只用 hero_eligible=true 的本条真实图；eufy 6.1.60 商店图不作 hero、
      带非本版本标注。
- [ ] 官方页分类筛选无 0 条选项（或置灰标 0）；多图画廊可切换、坏图不留灰块。
- [ ] 回报实测数字：计入总数/官方/吐槽/专题、去重移除数、搜索与专题计数、
      图片溯源分布、文字卡数、溯源字段缺失数（应为 0）。

## 精选文件 picks/pains（2026-12-29 11:10 更新规格）
- [ ] 前端只读 data/picks.json + data/pains.json；picks 不限 10 条、
      近 6 个月、日期倒序，字段齐全，change_zh ≤20 字，
      check_zh 针对本条，original_text 为完整原文。
- [ ] manual=true 条目未被覆盖/删除（图片按新规则清除的逐条报告）。
- [ ] 无扫地机/门锁/纯传感器/纯修复版本/闲聊条目；日期为真实发布日期；
      Wyze 条目来源为官网 Release Notes。
- [ ] pains 每组 count_30d == len(items)，同作者重复只算 1 条，
      分组 ≥2 条不同帖子（manual_exception 除外并说明），链接可达。
- [ ] picks image_url 只含本次改动真实界面截图；无图 image_url 为空、
      image_note=无，渲染文字卡，不出现应用商店示意图。

- [ ] picks 筛选含「跨镜追踪」「基站」「安全报告」tab，计数与
      data/picks.json 的 feature 分布一致，每类最新日期可见。

## 怎么做专题验收
- [ ] 5 专题 × 5 品牌齐全，添加摄像机每品牌含直接添加/添加到基站两条；截图数与 topics.json completeness 一致，无图处显示未找到/文字卡。
