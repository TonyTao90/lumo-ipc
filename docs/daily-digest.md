# Lumo 每日阅读摘要 · 2027-01-02

计入数据 3107 条 = 官方 2575 + 吐槽 532（另有过期/无日期归档 1920 条在 data/archive.json，不计入总数）；基站专题子集 425 条（计入数据的子集，不相加）。
优先级分布：{'P0': 2, 'P1': 57, 'P2': 875, 'P3': 2173}。Codex 阅读顺序：manifest → 本摘要 → data/*.json 原始条目。

## 今日必读（P0/P1，品牌限流 Top 20）

- **[P0·76] eufy｜功能更新** eufy · 6.1.60（2026-12-26，App Store US 版本历史）
  - 英文摘要：· Refreshed AI assistant welcome page on select devices · Data usage reminder before video on mobile networks · Custom welcome light duration on some devices · Alerts when a doorbell SD card is added or removed · Better no-go zone and carpe…
  - 中文摘要：eufy：eufy · 6.1.60。刷新优化 AI 助手欢迎页部分设备；流量用量提醒之前视频移动网络；自定义迎宾灯时长部分设备；提醒门铃 SD 卡已添加被移除；优化禁区
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://apps.apple.com/us/app/id1424956516#version-6.1.60
- **[P0·76] aosu｜功能更新** aosu · 5.12.50（2026-12-31，App Store US 版本历史）
  - 英文摘要：Improvements in version 5.12.50 include: For select devices: • Easier device setup and pairing. • Smoother live viewing on unstable networks. • Fixed occasional missing recordings in the SD card list. • Smoother scrolling through recordings…
  - 中文摘要：aosu：aosu · 5.12.50。Improvements 版本 5.12.50 : 部分设备 :；Easier 设备设置/安装配网；Smoother .；已修复录像 SD 卡列表；Smoother 录像
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://apps.apple.com/us/app/id1577324124#version-5.12.50
- **[P1·75] eufy｜基站专题** Need help on how to add cameras to my app only shows my NVR and I have no cameras showing （2026-12-21，eufy 论坛（专题搜索））
  - 英文摘要：Need help on how to add cameras to my app only shows my NVR and I have no cameras showing up
  - 中文摘要：eufy：需要帮助如何 NVR 录像机。需要帮助如何 NVR 录像机
  - 可能原因：配网/添加流程受阻，可能与入口层级深、基站与直连路径混淆、二维码/声波配网失败后无兜底有关。
  - 设计建议：添加入口明确区分“经基站添加/直连添加”，失败页按步骤定位卡点并给替代配网方式。
  - 为什么重要：从基站加机的入口与台数口径，决定扩容体验是否顺畅、预期是否被管理好。 原文：https://community.eufy.com/t/need-help-on-ho/5835163
- **[P1·73] ANNKE｜基站专题** Annke Sight - How to Add Cameras to NVR?（For N48WHR New UI）（2026-11-08，ANNKE 帮助中心）
  - 英文摘要：Applies to: N48WHR/N48WEE/N98WHR Purpose: Wireless NVR should connect the IP cameras to get and record the video. In order to get a live view or record of the video, the IP cameras should be added to the connection list of the device. Pleas…
  - 中文摘要：ANNKE：Annke Sight - 如何 Add Cameras NVR 录像机 ?（ N48WHR 新 UI）。Applies : N48WHR/N48WEE/N98WHR 目的 : 无线 NVR 录像机 IP 录制视频。 订单实时画面录制视频， IP 已添加连接列表设备。 Pleas…
  - 设计启示：官方教程的步骤长度本身就是体验信号，步骤越长越说明流程需要产品内引导替代文档。
  - 为什么重要：从基站加机的入口与台数口径，决定扩容体验是否顺畅、预期是否被管理好。 原文：https://help.annke.com/hc/en-us/articles/36369037835545-Annke-Sight-How-to-Add-Cameras-to-NVR-For-N48WHR-New-UI
- **[P1·72] Wyze｜体验痛点** Fast forward on sd card and slow motion on pc（2026-12-31，Wyze 论坛）
  - 英文摘要：On the PC, when I watch the motion that I had to pay for (which I don’t think you should have to), it’s too fast. It needs to be able to be slowed down. On the app on my phone, you need to be able to speed it up like a YouTube video. You choose regular speed, 1.5, 2, etc.
  - 中文摘要：Wyze：快 SD 卡慢 移动。PC, 移动 ( ’ ), ’ 快。 需要 . 手机， 需要 YouTube 视频。 You 选择 , 1.5, 2, .
  - 可能原因：本地存储体验落差，可能与卡速/容量不足、满盘停止写入、回放受同网络限制或格式化提示反复出现有关；多摄像机用户缺少大屏管理端，手机逐台查看效率低。
  - 设计建议：存储页明示剩余天数与满盘策略，格式化等破坏性操作给出原因与备份引导。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://forums.wyze.com/t/fast-forward-on-sd-card-and-slow-motion-on-pc/348917
- **[P1·69] Wyze｜体验痛点** No Motion on Camera（2027-01-01，Wyze 论坛）
  - 英文摘要：I know this has been asked in the past, and though it didn’t receive hundreds of votes or even thousands, I want you to consider carefully. This makes a lot of sense and could be a selling feature for you.
  - 中文摘要：Wyze：No 移动摄像机。, ’ , 想要 . 功能 .
  - 可能原因（通用推断）：检测准确性与预期落差，可能与灵敏度/区域设置或 AI 分类能力有关。
  - 设计建议：检测设置给出现场测试与误报/漏报反馈闭环，让用户能自己调准。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forums.wyze.com/t/no-motion-on-camera/348938
- **[P1·69] Wyze｜体验痛点** Wyze Motion Sensor v.2 devices acting funny when batteries are changed（2027-01-01，Wyze 论坛）
  - 英文摘要：At the beginning of the year, I replace the batteries on any Wyze device that run on them. With the Wyze motion sensors v2. I noticed that upon changing the batteries they do not sense motion correctly and will randomly trigger the automation that I have tied to them. If this hap
  - 中文摘要：Wyze：Wyze 移动传感器 .2 设备已变化。开始年， Wyze 设备 . Wyze 移动 2. 移动自动化 .
  - 可能原因（通用推断）：检测准确性与预期落差，可能与灵敏度/区域设置或 AI 分类能力有关。
  - 设计建议：检测设置给出现场测试与误报/漏报反馈闭环，让用户能自己调准。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forums.wyze.com/t/wyze-motion-sensor-v-2-devices-acting-funny-when-batteries-are-changed/348935
- **[P1·69] Ring｜订阅与价格** Ring Video Doorbell 4 – Repeatedly Going Offline, Unreliable and No Longer Fit for Purpose（2027-01-01，Ring 社区 (en_GB)）
  - 英文摘要：Hi I'm hoping someone from Ring can assist me with a very frustrating ongoing issue with my Ring Video Doorbell 4, which I purchased from Amazon UK in February 2023 for £179.99. My doorbell is repeatedly going offline despite my having exha…
  - 中文摘要：Ring 的订阅与价格条目，主题涉及离线、订阅与价格。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因：设备频繁离线，可能与 Wi-Fi 信号弱、基站距离/遮挡、固件或云端服务波动有关。
  - 设计建议：离线状态给出可行动的归因（信号弱/基站离线/云端异常）和自愈进度，而不是只显示“离线”。
  - 为什么重要：订阅与价格策略直接改变功能可用性与用户预期，付费墙位置是关键体验决策。 原文：https://community.ring.com/en_GB/conversations/ring-video-doorbells/ring-video-doorbell-4-repeatedly-going-offline-unreliable-and-no-longer-fit-for-purpose/6b3829a69e09eb308e8db5d1
- **[P1·68] eufy｜体验痛点** Setup the C35 a（2026-12-30，eufy 论坛）
  - 英文摘要：Setup the C35 as a winter Bird Bath Cam, now we wait for something to capture :heart_exclamation::grinning_face_with_smiling_eyes:
  - 中文摘要：eufy：设置/安装 C35。设置/安装 C35 Bird Bath Cam, 拍摄 :_::____:
  - 可能原因：配网/添加流程受阻，可能与入口层级深、基站与直连路径混淆、二维码/声波配网失败后无兜底有关。
  - 设计建议：添加入口明确区分“经基站添加/直连添加”，失败页按步骤定位卡点并给替代配网方式。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://community.eufy.com/t/setup-the-c35-a/5836160
- **[P1·68] Ring｜用户吐槽** Can't connect Ring Doorbell to new Sky Broadband WiFi（2026-12-30，Ring 社区 (en_GB)）
  - 英文摘要：Hi everyone, I can't connect my Ring Doorbell to our new Sky Broadband WiFi. The messages "Something went wrong. Unable to select device" and "Hmm, something went wrong. We had a problem adding this Ring device to your account. Please start…
  - 中文摘要：Ring 的用户吐槽条目，主题涉及用户吐槽、存储录像。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因（通用推断）：本地存储/回放限制与免订阅预期落差。
  - 设计建议：剩余天数与满盘策略明示。
  - 为什么重要：用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。 原文：https://community.ring.com/en_GB/conversations/feature-request-board/cant-connect-ring-doorbell-to-new-sky-broadband-wifi/6b35555b7b5df4bcc1f29740
- **[P1·68] Aqara｜体验痛点** FP2 set as a fall monitor（2026-12-31，Aqara 论坛）
  - 英文摘要：The FP2 is setup and working as a fall monitor. A fall is detected in the history but it doesn’t send an alert to the app on iPhone app, please help? Note, the job is the door camera hub.
  - 中文摘要：Aqara：FP2。FP2 设置/安装 . 检测到历史记录 ’ 提醒 , 请帮助 ? 注意， 门摄像机基站
  - 可能原因：配网/添加流程受阻，可能与入口层级深、基站与直连路径混淆、二维码/声波配网失败后无兜底有关；通知延迟或丢失，可能与系统省电策略、推送通道、基站到云端链路延迟有关。
  - 设计建议：添加入口明确区分“经基站添加/直连添加”，失败页按步骤定位卡点并给替代配网方式。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forum.aqara.com/t/fp2-set-as-a-fall-monitor/375066
- **[P1·67] Aqara｜发布会/展会** How to correctly use the gesture recognition function of Aqara cameras（2026-12-19，Aqara 论坛）
  - 英文摘要：At this year’s IFA, we demonstrated a scene where the G350 camera’s dynamic gesture recognition controls lighting adjustments. Many visitors were impressed. They were unaware that Aqara camera gesture recognition has adv…
  - 中文摘要：Aqara：如何识别 Aqara。年 ’ IFA, 场景 G350 摄像机 ’ 识别 . Many . They Aqara 摄像机识别 …
  - 可能原因（通用推断）：配网/添加流程受阻，失败归因不清。
  - 设计建议：区分基站添加与直连添加，失败按步骤定位。
  - 为什么重要：发布会/展会是新品与路线图集中释放的窗口，提前排期能抢到第一手对比素材。 原文：https://forum.aqara.com/t/how-to-correctly-use-the-gesture-recognition-function-of-aqara-cameras/371324
- **[P1·66] Aqara｜体验痛点** No offline push notifications for smoke detectors and door sensors（2026-12-31，Aqara 论坛）
  - 英文摘要：When my Aqara smoke detectors and door/window sensors go offline, I do not receive any push notifications on my iPhone, even though all notification settings are enabled. Offline events are recorded in the Security Log,…
  - 中文摘要：Aqara：No 离线通知门。Aqara 门 / 窗离线， 通知 , 通知设置 . 离线安防 Log,…
  - 可能原因：设备频繁离线，可能与 Wi-Fi 信号弱、基站距离/遮挡、固件或云端服务波动有关；通知延迟或丢失，可能与系统省电策略、推送通道、基站到云端链路延迟有关。
  - 设计建议：离线状态给出可行动的归因（信号弱/基站离线/云端异常）和自愈进度，而不是只显示“离线”。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forum.aqara.com/t/no-offline-push-notifications-for-smoke-detectors-and-door-sensors/375033
- **[P1·65] SwitchBot｜功能更新** If I Don't Subscribe to the AI+ Service, Will SwitchBot AI Hub Store Events Categorized by Facial Recognition, Vehicles, or Animals?（2027-01-01，SwitchBot 帮助中心）
  - 英文摘要：Related Product: SwitchBot AI Hub Yes, even if you do not purchase the AI+ service, you can still view events classified by humans, vehicles, animals, and more in the AI Hub’s event log (requied firmware V2.8 or newer).
  - 中文摘要：SwitchBot 的功能更新条目，主题涉及AI增强、基站、功能更新。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：基站台数口径（可连接≠可连续录像）与绑定关系要在添加流程中明示，扩容预期提前管理。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.switch-bot.com/hc/en-us/articles/38655910492439-If-I-Don-t-Subscribe-to-the-AI-Service-Will-SwitchBot-AI-Hub-Store-Events-Categorized-by-Facial-Recognition-Vehicles-or-Animals
- **[P1·64] Ring｜体验痛点** Missing people motion（2027-01-01，Ring 社区 (en_GB)）
  - 英文摘要：My camera is picking up cars and cats, but it is missing people walking past often. Mainly when it is dark, but I have a lamppost outside my house and so, the fact the people are in dark clothing, should my camera not pick them up? It’s alm…
  - 中文摘要：Ring：人移动。My 摄像机 , 人经常。 Mainly , 住宅 , 人 , 摄像机 ? ’ …
  - 可能原因：夜视效果不达预期，可能与红外补光距离、玻璃反光、安装角度或全彩夜视光源不足有关。
  - 设计建议：安装引导里加入夜视预览与反光检测，夜视模式切换原因对用户可见。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://community.ring.com/en_GB/conversations/ring-security-cameras/missing-people-motion/6b380241a1d3b104e7570de1
- **[P1·62] 综合论坛｜用户吐槽** New RCA HSDB2A 3MP Doorbell IP Camera（2027-01-01，IPCamTalk）
  - 英文摘要：Has anyone gotten their hands on one yet? Is it a Hik rebrand as well? RTSP/ONVIF support? The specs look promising otherwise. 3MP, 5GHz wifi, and I really like the included up/down/side tilt mounting plates. RCA : Home Security : HSDB2A Moderator edit: Please see this post for a
  - 中文摘要：综合论坛 的用户吐槽条目，主题涉及用户吐槽、其他吐槽。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因（通用推断）：用户体验与预期存在落差，具体场景见英文原文。
  - 设计建议：同类反馈聚集时优先复现并公开处理进度。
  - 为什么重要：用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。 原文：https://ipcamtalk.com/threads/new-rca-hsdb2a-3mp-doorbell-ip-camera.31601/
- **[P1·61] 乐橙 Imou｜产品更新** 乐橙 Imou · 10.11.0（2026-12-31，App Store US 版本历史）
  - 英文摘要：Download Imou Life by Huacheng Network(hk) Technology Limited on the App Store. See screenshots, ratings and reviews, user tips, and more apps like Imou Life.
  - 中文摘要：乐橙 Imou 的产品更新条目，主题涉及产品更新。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：对照改版前后交互变化，判断竞品在补哪类短板。
  - 为什么重要：版本/固件变化能看出竞品在补什么短板、改什么交互，适合做改版前后对比。 原文：https://apps.apple.com/us/app/id1071165451#version-10.11.0
- **[P1·61] 综合论坛｜用户吐槽** Doorbell Camera and Memory（2027-01-01，IPCamTalk）
  - 英文摘要：I'm looking for confirmation this would be a good purchase for my situation: Reolink D340W Smart 2K+ Plug-in Wi-Fi Video Doorbell with Chime SanDisk MAX ENDURANCE microSD™ Card - 256GB Model Number: SDSQQVR-256G-GN6IA (I saw that many people use Samsung cards but any product of t
  - 中文摘要：综合论坛 的用户吐槽条目，主题涉及本地存储、用户吐槽。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因（通用推断）：用户体验与预期存在落差，具体场景见英文原文。
  - 设计建议：同类反馈聚集时优先复现并公开处理进度。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://ipcamtalk.com/threads/doorbell-camera-and-memory.87241/
- **[P1·60] SwitchBot｜功能更新** SwitchBot · 10.13（2026-12-10，App Store US 版本历史）
  - 英文摘要：1. Added a “Remember password” option to the sign-in screen. 2. On iOS 17 or later, you can add widgets directly from the Home Screen without opening the app’s widget settings. 3. You can now add and group new devices directly from the Blin…
  - 中文摘要：SwitchBot 的功能更新条目，主题涉及AI增强、安全日报、功能更新。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：关注功能入口层级与付费墙位置，这是用户感知差异的主战场。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://apps.apple.com/us/app/id1087374760#version-10.13
- **[P1·60] 综合论坛｜体验痛点** How to Access IP Camera's Web Interface?（2027-01-01，IPCamTalk）
  - 英文摘要：Follow along with the video below to see how to install our site as a web app on your home screen. Note: This feature may not be available in some browsers. Major CCTVMapper.com updates! Custom branding, personal inventory, expanding device catalogs, improved cable routing and mo
  - 中文摘要：综合论坛：如何访问 IP 摄像机 ' Web 界面 ?。按照视频下方如何首页。 注意 : 功能可用 . Major 更新 ! 自定义 , , 设备 , 优化
  - 可能原因：多摄像机用户缺少大屏管理端，手机逐台查看效率低。
  - 设计建议：提供 Web/桌面端多画面墙与批量操作，至少保证回放与导出在大屏可用。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://ipcamtalk.com/threads/how-to-access-ip-cameras-web-interface.87228/

## 按类别分组

- **产品发布**：9 条（P0/P1 0 条）
  - [P2] Wyze Introducing Wyze Battery Cam（2026-10-20）https://support.wyze.com/hc/en-us/articles/57172852976155-Introducing-Wyze-Battery-Cam
  - [P2] Wyze Introducing Wyze Solar Cam（2026-10-20）https://support.wyze.com/hc/en-us/articles/57172884186523-Introducing-Wyze-Solar-Cam
  - [P2] Ring Ring announces smart lock expands 4k camera lineup and introduces new pan tilt 2k indoor camera（2026-10-10）https://ring.com/blog/products-innovation/ring-announces-smart-lock-expands-4k-camera-lineup-and-introduces-new-pan-tilt-2k-indoor-camera
- **产品更新**：1951 条（P0/P1 1 条）
  - [P1] 乐橙 Imou 乐橙 Imou · 10.11.0（2026-12-31）https://apps.apple.com/us/app/id1071165451#version-10.11.0
  - [P2] Ring Ring · 5.122.2（2026-12-28）https://apps.apple.com/us/app/id926252661#version-5.122.2
  - [P2] Swann NVR-AdvancedX™ series（2026-11-11）https://support.swann.com/hc/en-us/articles/40250163777049-NVR-AdvancedX-series
- **功能更新**：168 条（P0/P1 5 条）
  - [P0] eufy eufy · 6.1.60（2026-12-26）https://apps.apple.com/us/app/id1424956516#version-6.1.60
  - [P0] aosu aosu · 5.12.50（2026-12-31）https://apps.apple.com/us/app/id1577324124#version-5.12.50
  - [P1] SwitchBot If I Don't Subscribe to the AI+ Service, Will SwitchBot AI Hub Store Events Categorized by Facial Recognition, Vehicles, or Animals?（2027-01-01）https://support.switch-bot.com/hc/en-us/articles/38655910492439-If-I-Don-t-Subscribe-to-the-AI-Service-Will-SwitchBot-AI-Hub-Store-Events-Categorized-by-Facial-Recognition-Vehicles-or-Animals
- **官方博客**：155 条（P0/P1 0 条）
  - [P3] Reolink Ai security cameras guide（2026-07-16）https://reolink.com/blog/ai-security-cameras-guide
  - [P3] Arlo Arlo adopts new stock repurchase program（2026-10-28）https://us.arlo.com/blogs/news/arlo-adopts-new-stock-repurchase-program
  - [P3] Arlo Arlo delivers personalization to front doors everywhere with new video doorbells available in four colorways（2026-11-11）https://us.arlo.com/blogs/news/arlo-delivers-personalization-to-front-doors-everywhere-with-new-video-doorbells-available-in-four-colorways
- **发布会/展会**：2 条（P0/P1 1 条）
  - [P1] Aqara How to correctly use the gesture recognition function of Aqara cameras（2026-12-19）https://forum.aqara.com/t/how-to-correctly-use-the-gesture-recognition-function-of-aqara-cameras/371324
  - [P3] Tapo From wi fi 7 to ai 5 must see innovations from tp link at ces 2025（2026-12-09）https://www.tapo.com/us/blog/from-wi-fi-7-to-ai-5-must-see-innovations-from-tp-link-at-ces-2025
- **体验痛点**：148 条（P0/P1 27 条）
  - [P1] Wyze Fast forward on sd card and slow motion on pc（2026-12-31）https://forums.wyze.com/t/fast-forward-on-sd-card-and-slow-motion-on-pc/348917
  - [P1] Wyze No Motion on Camera（2027-01-01）https://forums.wyze.com/t/no-motion-on-camera/348938
  - [P1] Wyze Wyze Motion Sensor v.2 devices acting funny when batteries are changed（2027-01-01）https://forums.wyze.com/t/wyze-motion-sensor-v-2-devices-acting-funny-when-batteries-are-changed/348935
- **用户吐槽**：372 条（P0/P1 17 条）
  - [P1] Ring Can't connect Ring Doorbell to new Sky Broadband WiFi（2026-12-30）https://community.ring.com/en_GB/conversations/feature-request-board/cant-connect-ring-doorbell-to-new-sky-broadband-wifi/6b35555b7b5df4bcc1f29740
  - [P1] eufy What's the Best Way to Save and Keep a Copy of Eufy Camera Videos?（2026-12-30）https://community.eufy.com/t/whats-the-best-way-to-save-and-keep-a-copy-of-eufy-camera-videos/5836179
  - [P1] eufy Random files ke（2026-12-30）https://community.eufy.com/t/random-files-ke/5836155
- **基站专题**：159 条（P0/P1 4 条）
  - [P1] eufy Need help on how to add cameras to my app only shows my NVR and I have no cameras showing （2026-12-21）https://community.eufy.com/t/need-help-on-ho/5835163
  - [P1] ANNKE Annke Sight - How to Add Cameras to NVR?（For N48WHR New UI）（2026-11-08）https://help.annke.com/hc/en-us/articles/36369037835545-Annke-Sight-How-to-Add-Cameras-to-NVR-For-N48WHR-New-UI
  - [P1] Wyze Release Notes & Firmware（2026-12-29）https://support.wyze.com/hc/en-us/articles/360024852172-Release-Notes-Firmware
- **隐私安全**：12 条（P0/P1 0 条）
  - [P2] SwitchBot How do I control and schedule devices by voice?（2026-12-29）https://support.switch-bot.com/hc/en-us/articles/45118738195095-How-do-I-control-and-schedule-devices-by-voice
  - [P2] ANNKE Annke Vision-How to find the verification code/encryption password for standalone camera without recorder.（2026-12-21）https://help.annke.com/hc/en-us/articles/48278247682969-Annke-Vision-How-to-find-the-verification-code-encryption-password-for-standalone-camera-without-recorder
  - [P2] Swann How can I tell if some other person is logged into my cameras（2026-12-29）https://support.swann.com/hc/en-us/articles/52947035083673-How-can-I-tell-if-some-other-person-is-logged-into-my-cameras
- **订阅与价格**：72 条（P0/P1 4 条）
  - [P1] Ring Ring Video Doorbell 4 – Repeatedly Going Offline, Unreliable and No Longer Fit for Purpose（2027-01-01）https://community.ring.com/en_GB/conversations/ring-video-doorbells/ring-video-doorbell-4-repeatedly-going-offline-unreliable-and-no-longer-fit-for-purpose/6b3829a69e09eb308e8db5d1
  - [P1] Wyze Keeps marking false events（2026-12-01）https://forums.wyze.com/t/keeps-marking-false-events/348277
  - [P1] SwitchBot What is AI+ service?（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/46132036487831-What-is-AI-service
- **行业动态**：59 条（P0/P1 0 条）
  - [P2] SwitchBot What should I do when the SwitchBot Bluetooth devices disconnects from SwitchBot Hubs?（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/7131887006231-What-should-I-do-when-the-SwitchBot-Bluetooth-devices-disconnects-from-SwitchBot-Hubs
  - [P2] SwitchBot SwitchBot Hub 2 Matter Setup (iOS)（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/35214812208023-SwitchBot-Hub-2-Matter-Setup-iOS
  - [P2] SwitchBot SwitchBot Hub 3 / Hub 4 Matter Setup (iOS)（2026-12-30）https://support.switch-bot.com/hc/en-us/articles/28615495530519-SwitchBot-Hub-3-Hub-4-Matter-Setup-iOS

## 痛点升温（近30天 vs 前30天，按问题类型）

- **检测误报/漏报**：近30天 31 条（前30天 4，变化 +27），主要品牌 {'Aqara': 14, 'Wyze': 10, 'eufy': 5, 'Ring': 1, 'aosu': 1}
- **配网/添加设备**：近30天 21 条（前30天 9，变化 +12），主要品牌 {'Aqara': 8, 'eufy': 3, 'aosu': 3, 'Wyze': 3, '综合论坛': 2}
- **存储录像**：近30天 13 条（前30天 2，变化 +11），主要品牌 {'eufy': 4, 'Aqara': 4, 'aosu': 3, 'Ring': 1, 'ANNKE': 1}
- **夜视画质**：近30天 11 条（前30天 2，变化 +9），主要品牌 {'eufy': 8, 'Aqara': 1, 'Wyze': 1, 'aosu': 1}
- **通知提醒问题**：近30天 10 条（前30天 1，变化 +9），主要品牌 {'Aqara': 3, 'eufy': 2, 'Wyze': 2, 'aosu': 2, 'Ring': 1}
- **固件更新后问题**：近30天 9 条（前30天 2，变化 +7），主要品牌 {'Wyze': 7, 'Aqara': 2}
- **离线断连**：近30天 9 条（前30天 2，变化 +7），主要品牌 {'Wyze': 4, 'Aqara': 3, 'Ring': 2}
- **在线但看不到画面**：近30天 6 条（前30天 0，变化 +6），主要品牌 {'Wyze': 3, 'Aqara': 2, 'Ring': 1}

## 基站专题动态

专题共 425 条，近30天 240 条；分布 {'AI增强': 209, '本地存储': 216, '安全日报': 16, '从基站添加摄像机': 12, '绑定基站': 15, '跨镜追踪': 1}。

- [P0] eufy AI增强/本地存储/安全日报 eufy · 6.1.60 https://apps.apple.com/us/app/id1424956516#version-6.1.60
- [P0] aosu 本地存储/安全日报 aosu · 5.12.50 https://apps.apple.com/us/app/id1577324124#version-5.12.50
- [P1] eufy 从基站添加摄像机 Need help on how to add cameras to my app only shows my NVR and I have no cameras showing  https://community.eufy.com/t/need-help-on-ho/5835163
- [P1] Wyze 本地存储 Fast forward on sd card and slow motion on pc https://forums.wyze.com/t/fast-forward-on-sd-card-and-slow-motion-on-pc/348917
- [P1] Wyze AI增强/绑定基站/本地存储/安全日报 Release Notes & Firmware https://support.wyze.com/hc/en-us/articles/360024852172-Release-Notes-Firmware

## 即将到来的发布会/展会

- **CES 2027**：2027-01-06 ~ 2027-01-09，Las Vegas。展会 1月6-9日；媒体日 1月4-5日（品牌发布会集中期，IPC/智能家居新品重点窗口）。日期经 CTA 公布信息核验（2026-12-28 查）。 来源：https://www.theshortcut.com/p/ces
- **ISC 2027（原 ISC West）**：2027-04-05 ~ 2027-04-09，The Venetian Expo, Las Vegas。安防行业展，展厅 4月7-9日；摄像机/门禁/报警厂商集中发布。SIA 官方公布日期。 来源：https://www.securityindustry.org/2026/04/20/sia-and-isc-open-call-for-proposals-for-isc-east-2026-and-isc-west-2027/
- **IFA Berlin 2027**：2027-09-03 ~ 2027-09-07，Messe Berlin。消费电子展，智能家居/安防新品窗口。IFA 官网公布日期。 来源：https://www.ifa-berlin.com/faq
- 持续监控源：CES 官网 ces.tech（CTA）；IFA Berlin 官网 ifa-berlin.com；MWC 官网 mwcbarcelona.com；ISC 官网 iscevents.com（原 ISC West）；CPSE 安博会官网；各品牌 newsroom/press/blog RSS 与 sitemap

---
本摘要只含计入数据（<=180天或已核验未来展会）；过期/无日期条目在 data/archive.json，不计入总数、不进今日必读。优先级为规则评分（见 docs/DATA_CONTRACT.md）；英文摘录为原文引用，其下中文摘要/可能原因/设计建议为 Muse 数据层分析（analysis_source 标明 curated/glossary_rule/template，规则生成不是人工翻译，可能原因为推断）；兜底图 image_type 含 fallback，必须标注“示意图·非本条截图”；不得编造条目/日期/计数。
