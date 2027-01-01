# 行业雷达（data/news.json）配图规则

栏目：首页「行业雷达」，副标题“IPC 摄像机行业动态与新闻”，路由 `#news`（Codex 界面，Muse 只维护数据）。

## 配图采集（collector/news_images.py，每日流水线自动跑）
- 只取每条新闻**自身原文页**（source_url）的图片：正文产品实拍/渲染图/App 界面截图/展会现场图优先，其次该页 og:image/twitter:image。
- 禁止品牌 Logo、图标、头像、占位图、支付/认证徽章、无关素材、其他文章图片（相关推荐栏图片按文章 slug/品牌相关性降权）。
- 逐张验证：HTTPS、宽 ≥600px、以线上站 Referer + 浏览器 UA 请求通过（防盗链检查）。
- 字段：`image_url` 高清直链；`image_note` = 真实截图 / 原文配图 / 无。
- 取不到保留文字卡（image_url=""、image_note="无"），不影响收录；已有有效图片与 `manual:true` 条目不覆盖。
- 校验 collector/check_news.py；流水线中配图或校验失败只退回上一版 news.json，其他数据照常提交。

## 2027-01-01 回溯结果（18 条）
- 有图 13 条，覆盖率 72.2%；无图 5 条。
- 无图原因：Wyze Business Wire 原文页超时；Tapo AP 转述页 og:image 超时；eufy TrackLight 原文为 PDF 新闻稿（非 HTML，无可提取图片）；eufy 澳新 SmartScene 页 JS 渲染、正文无图片标签；Matter Devices og:image 对浏览器请求 403（防盗链）。
- 已目检全部入选图与新闻内容相关；首轮误选的支付徽章图与他文配图已修正选图评分后重跑。
