# Lumo 线上站修复清单（https://tonytao90.github.io/lumo-ipc/）

> 来源：2026-12-28 线上站实测 + 第三轮专题数据。给 Codex 的执行清单，按优先级排。

## P0 数据与搜索

- [ ] **数量对账**：页脚/关于区写清数据版本与口径，例如“数据包 v3 共 5,875 条（官方 X / 吐槽 Y），站内烤入 N 条，更新于 YYYY-MM-DD；与数据包差额为烤入抽样/去重”。前端显示的 20+3,272+915 与数据包 5,058 对不上且无说明，必须消除。
- [ ] **中文概念搜索**：接入 `synonyms.json`，查询先扩展同义词再匹配（误报=false alert/false alarm、本地存储=local storage/microSD/NAS、日报=daily report/digest/Home Brief、跨镜追踪=cross-camera tracking、绑定基站=pair HomeBase/hub setup）。条目带 `concept_tags` + `theme_labels` 一起参与搜索。
- [ ] **英文短词整词匹配**：`AI` 不得命中 fails/available；品牌搜索不得串品牌（搜 Tapo 混入 Wyze）。
- [ ] **专题筛选**：新增六个主题筛选（跨镜追踪/AI增强/安全日报/本地存储/绑定基站/从基站添加摄像机），数据字段 `themes`/`theme_labels`，专题子集见 `themes.json`。

## P0 图片

- [ ] **图片真正接线**：每张列表卡片（版本更新、官方资料、社区讨论）和详情弹窗都显示 `image_url`（懒加载 `loading="lazy"`、`onerror` 隐藏或换兜底），不能只有 hero 和首行有图。
- [ ] **兜底标注**：`image_type` 含 `fallback` 时在图上/图下标“示意图 · 非本条截图”；真实图（article/product/community/app-screenshot）不标注。加一行图例说明两种图的区别。
- [ ] **裁切**：hero 右侧卡片图严重裁切，改 `object-fit: cover` + 合理宽高比或 `contain` 背景填充，检查移动端。

## P1 品牌与导航一致性

- [ ] **品牌筛选三页一致**：新变化/用户吐槽只有 8 个品牌（缺 Tapo/Arlo/Ring/米家/乐橙），怎么做约 25 个；统一用 `brands.json` 的 canonical 列表生成筛选，条目用 `brand_canonical` 归一。
- [ ] **品牌命名归一**：萤石 vs EZVIZ海外、eufy vs Eufy海外 合并为 canonical（萤石（EZVIZ）、eufy），不得重复计数。
- [ ] **路由**：hash 路由 #home/#compare/#voice 可用，但直达子路径 /compare/ 在 GitHub Pages 404；加 404.html 重定向回 hash 路由，或在分享链接里只用 hash 形式并在站内统一。

## P1 体验

- [ ] 详情弹窗补：来源链接、日期、主题标签、hub_model（基站型号）、图片来源 `image_source`。
- [ ] 空状态：主题/品牌筛选无结果时说明是“暂无数据”还是“该品牌无此功能（未核验）”，尤其跨镜追踪与安全日报。
- [ ] 移动端检查：卡片密度、筛选横滑、弹窗关闭、图片宽高比。
