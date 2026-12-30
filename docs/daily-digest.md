# Lumo 每日阅读摘要 · 2026-12-30

计入数据 3136 条 = 官方 2563 + 吐槽 573（另有过期/无日期归档 2025 条在 data/archive.json，不计入总数）；基站专题子集 440 条（计入数据的子集，不相加）。
优先级分布：{'P0': 2, 'P1': 74, 'P2': 922, 'P3': 2138}。Codex 阅读顺序：manifest → 本摘要 → data/*.json 原始条目。

## 今日必读（P0/P1，品牌限流 Top 20）

- **[P0·76] eufy｜功能更新** eufy · 6.1.60（2026-12-26，App Store US 版本历史）
  - 英文摘要：· Refreshed AI assistant welcome page on select devices · Data usage reminder before video on mobile networks · Custom welcome light duration on some devices · Alerts when a doorbell SD card is added or removed · Better no-go zone and carpe…
  - 中文摘要：eufy：eufy · 6.1.60。刷新优化 AI 助手欢迎页部分设备；流量用量提醒之前视频移动网络；自定义迎宾灯时长部分设备；提醒门铃 SD 卡已添加被移除；优化禁区
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://apps.apple.com/us/app/id1424956516#version-6.1.60
- **[P1·75] eufy｜基站专题** Need help on how to add cameras to my app only shows my NVR and I have no cameras showing （2026-12-21，eufy 论坛（专题搜索））
  - 英文摘要：Need help on how to add cameras to my app only shows my NVR and I have no cameras showing up
  - 中文摘要：eufy：需要帮助如何 NVR 录像机。需要帮助如何 NVR 录像机
  - 可能原因：配网/添加流程受阻，可能与入口层级深、基站与直连路径混淆、二维码/声波配网失败后无兜底有关。
  - 设计建议：添加入口明确区分“经基站添加/直连添加”，失败页按步骤定位卡点并给替代配网方式。
  - 为什么重要：从基站加机的入口与台数口径，决定扩容体验是否顺畅、预期是否被管理好。 原文：https://community.eufy.com/t/need-help-on-ho/5835163
- **[P1·73] Wyze｜体验痛点** Firmware Update - Released 12/29/2026（2026-12-29，Wyze 论坛）
  - 英文摘要：We are releasing new firmware for Wyze Cam Floodlight v2 today. Here are the release notes. Wyze Cam Floodlight v2: Version: 4.53.13.8788 What’s New: Improved face detection accuracy. Updated security certificates. I…
  - 中文摘要：Wyze：固件更新 - Released 12/29/2026。We 新固件 Wyze Cam 泛光灯 2 . Here 更新日志。 Wyze Cam 泛光灯 2: 版本 : 4.53.13.8788 What’ 新 : 优化检测 . 已更新安防 . …
  - 可能原因：更新后出现回归问题，可能与固件/App 版本不匹配或灰度范围过大有关。
  - 设计建议：更新前明示变更与影响范围，更新后异常提供一键回退与问题收集入口。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forums.wyze.com/t/firmware-update-released-12-29-2026/348881
- **[P0·72] aosu｜功能更新** aosu · 5.12.40（2026-12-25，App Store US 版本历史）
  - 英文摘要：1. Added support for 2× MicroSD playback on more devices. 2. The app now remembers your mute setting across recording lists and playback, even after restarting the app. 3. Improved zoom controls and transitions between wide-angle and teleph…
  - 中文摘要：aosu：aosu · 5.12.40。1. 已添加支持 2× MicroSD 回放设备。 2. 设置录像回放， 之后 . 3. 优化变焦角度 …
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://apps.apple.com/us/app/id1577324124#version-5.12.40
- **[P1·72] eufy｜体验痛点** I have my camer（2026-12-29，eufy 论坛）
  - 英文摘要：I have my camera selected to store stuff on my homebase s380. I even cleared the storage and turned my settings to record on video or audio motion detection. It worked at first for a few weeks then stopped. I reset and c…
  - 中文摘要：eufy：摄像机 HomeBase 基站 380. 存储设置录制视频音频移动侦测。 第一 . 重置 …
  - 可能原因：双向语音体验差，可能与降噪/回声消除、扬声器音量或网络延迟有关；基站相关体验问题，可能与绑定关系不透明、台数口径不清或基站离线时整套设备不可用有关。
  - 设计建议：对讲界面显示延迟与音量状态，提供按住说话与免提两种模式并记住偏好。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://community.eufy.com/t/i-have-my-camer/5836044
- **[P1·72] Aqara｜体验痛点** G410 lingerer detection not working（2026-12-29，Aqara 论坛）
  - 英文摘要：Hi , my G410 was going crazy last night lingerer detection kept going off thought it was because the batteries where low. Fitted new batteries and Lingerer not working at all now Any ideas ?
  - 中文摘要：Aqara：G410 检测无法工作。Hi， G410 检测低。 Fitted 新 Lingerer 无法工作 Any ?
  - 可能原因：夜视效果不达预期，可能与红外补光距离、玻璃反光、安装角度或全彩夜视光源不足有关。
  - 设计建议：安装引导里加入夜视预览与反光检测，夜视模式切换原因对用户可见。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forum.aqara.com/t/g410-lingerer-detection-not-working/374557
- **[P1·71] Wyze｜基站专题** Release Notes & Firmware（2026-12-29，Wyze 帮助中心）
  - 英文摘要：Looking for the Wyze Cam v2 and Wyze Cam Pan webcam firmware? Download it here . Wyze App To update the Wyze app, go to the Google Play Store or the Apple App Store to download the update. Click here to learn more about updating the Wyze ap…
  - 中文摘要：Wyze 的基站专题条目，主题涉及AI增强、绑定基站、本地存储、安全日报、基站专题。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：更新日志按用户任务组织（新增/优化/修复），而不是按工程模块罗列，方便用户判断要不要更新。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.wyze.com/hc/en-us/articles/360024852172-Release-Notes-Firmware
- **[P1·67] Aqara｜发布会/展会** How to correctly use the gesture recognition function of Aqara cameras（2026-12-19，Aqara 论坛）
  - 英文摘要：At this year’s IFA, we demonstrated a scene where the G350 camera’s dynamic gesture recognition controls lighting adjustments. Many visitors were impressed. They were unaware that Aqara camera gesture recognition has adv…
  - 中文摘要：Aqara：如何识别 Aqara。年 ’ IFA, 场景 G350 摄像机 ’ 识别 . Many . They Aqara 摄像机识别 …
  - 可能原因（通用推断）：配网/添加流程受阻，失败归因不清。
  - 设计建议：区分基站添加与直连添加，失败按步骤定位。
  - 为什么重要：发布会/展会是新品与路线图集中释放的窗口，提前排期能抢到第一手对比素材。 原文：https://forum.aqara.com/t/how-to-correctly-use-the-gesture-recognition-function-of-aqara-cameras/371324
- **[P1·67] Aqara｜体验痛点** Could Aqara Home preview what will be affected before removing a hub?（2026-12-28，Aqara 论坛）
  - 英文摘要：When replacing a hub, it would help to see which child devices, scenes, and automations still depend on it before confirming removal. For example, if a Zigbee motion sensor is still paired to the old hub, the preview cou…
  - 中文摘要：Aqara：Could Aqara Home 之前基站 ?。基站， 帮助设备， 场景， 之前 . 例如， Zigbee 移动传感器旧 基站， …
  - 可能原因：配网/添加流程受阻，可能与入口层级深、基站与直连路径混淆、二维码/声波配网失败后无兜底有关。
  - 设计建议：添加入口明确区分“经基站添加/直连添加”，失败页按步骤定位卡点并给替代配网方式。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forum.aqara.com/t/could-aqara-home-preview-what-will-be-affected-before-removing-a-hub/374101
- **[P1·67] Ring｜用户吐槽** Ring doorbell keeps shutting down（2026-12-29，Ring 社区 (en_GB)）
  - 英文摘要：After recently charging ring doorbell, works fine for several minutes but then takes itself offline and seems to be 'dead'. After I take it off wall and then plug into charger it's like it 'wakes up' again, works for a few minutes but them…
  - 中文摘要：Ring：Ring 门铃。之后充电 Ring 门铃， 适用分钟离线 '. 之后墙面 ' , 适用分钟 …
  - 可能原因：设备频繁离线，可能与 Wi-Fi 信号弱、基站距离/遮挡、固件或云端服务波动有关。
  - 设计建议：离线状态给出可行动的归因（信号弱/基站离线/云端异常）和自愈进度，而不是只显示“离线”。
  - 为什么重要：用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。 原文：https://community.ring.com/en_GB/conversations/ring-video-doorbells/ring-doorbell-keeps-shutting-down/6b3417c061170459c94f68d0
- **[P1·66] Wyze｜订阅与价格** Keeps marking false events（2026-12-01，Wyze 论坛）
  - 英文摘要：Without subscription false events are frequent; user considers paying Cam Plus only for person filtering.
  - 中文摘要：Wyze 的订阅与价格条目，主题涉及AI增强、本地存储、订阅、订阅与价格。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因：订阅价值感与预期落差：核心功能被付费墙拦截，或套餐档位与摄像机数量不匹配。
  - 设计建议：付费墙前先让用户体验价值再谈价格；提供按台数细分的中间档位，取消路径透明不绕弯。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://forums.wyze.com/t/keeps-marking-false-events/348277
- **[P1·66] Ring｜用户吐槽** Ring doorbell gen2 and EE smart hub 7 router connectivity（2026-12-27，Ring 社区 (en_GB)）
  - 英文摘要：I’ve had my ring doorbell gen2 battery powered for about 3 years. No issues. It’s located next to the router pretty much as router is in the doorway. Recently got a new EE smart hub 7 router and everything in my house connects bar the ring…
  - 中文摘要：Ring：Ring 门铃 2 EE 智能基站 7 路由器连接。’ Ring 门铃 2 电池供电 3 . No . ’ 下一步路由器路由器 . Recently 新 EE 智能基站 7 路由器住宅 Ring…
  - 可能原因（通用推断）：连接稳定性不足，可能与信号、基站位置或云端波动有关。
  - 设计建议：离线归因可行动化，而非只报状态。
  - 为什么重要：用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。 原文：https://community.ring.com/en_GB/conversations/ring-video-doorbells/ring-doorbell-gen2-and-ee-smart-hub-7-router-connectivity/6b314fc3b27ae2e789a6202e
- **[P1·65] ANNKE｜体验痛点** Frustrated with Annke support: 1 month delay over a wrong NVR（2026-12-29，ANNKE 社区）
  - 英文摘要：Is it normal to still be waiting on a resolution a full month after placing an order? I ordered a 16-channel Annke NVR back on November 27th, but they sent me an 8-channel model instead. Now it’s December 27th and the issue still hasn’t bee…
  - 中文摘要：ANNKE：沮丧 Annke 支持 : 1 月延迟 NVR 录像机。Is 分辨率已满月 之后订单 ? 16- 通道 Annke NVR 录像机 November 27, 8- 通道型号 . Now ’ December 27 问题 ’ …
  - 可能原因（通用推断）：配网/添加流程受阻，失败归因不清。
  - 设计建议：区分基站添加与直连添加，失败按步骤定位。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://help.annke.com/hc/en-us/community/posts/65903817047577-Frustrated-with-Annke-support-1-month-delay-over-a-wrong-NVR
- **[P1·64] SwitchBot｜功能更新** If I Don't Subscribe to the AI+ Service, Will SwitchBot AI Hub Store Events Categorized by Facial Recognition, Vehicles, or Animals?（2026-12-24，SwitchBot 帮助中心（专题搜索））
  - 英文摘要：Related Product: SwitchBot AI Hub Yes, even if you do not purchase the AI+ service, you can still view events classified by humans, vehicles, animals, and more in the AI Hub’s event log (requied firmware V2.8 or newer).
  - 中文摘要：SwitchBot 的功能更新条目，主题涉及AI增强、安全日报、基站、功能更新。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：基站台数口径（可连接≠可连续录像）与绑定关系要在添加流程中明示，扩容预期提前管理。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.switch-bot.com/hc/en-us/articles/46065198445591-If-I-Don-t-Subscribe-to-the-AI-Service-Will-SwitchBot-AI-Hub-Store-Events-Categorized-by-Facial-Recognition-Vehicles-or-Animals
- **[P1·62] SwitchBot｜订阅与价格** What is AI+ service?（2026-12-28，SwitchBot 帮助中心）
  - 英文摘要：AI+ service is a paid subscription that enhances your AI Hub with a cloud-based AI model. It allows you to: View real-time descriptions of detected events and a daily report summarizing important events in the app. Set up multiple cameras w…
  - 中文摘要：SwitchBot：What AI+ 服务 ?。AI+ 服务付费订阅增强 AI 基站云端 AI 型号。 : View 实时文字描述检测到安全日报重要事件 . Set 多台摄像机 …
  - 设计启示：日报价值在信息密度与噪音控制，生成失败/无事件时要有体面的空状态，而不是空白或报错。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.switch-bot.com/hc/en-us/articles/46132036487831-What-is-AI-service
- **[P1·62] SwitchBot｜隐私安全** How do I control and schedule devices by voice?（2026-12-29，SwitchBot 帮助中心）
  - 英文摘要：Applies to: SwitchBot Hub 4 In the SwitchBot app, open Hub 4 → Settings → Voice Settings, agree to the privacy policy and enable AI Voice Dialogue. Turn on the Hub 4 microphone. Wake Hub 4, then say the device name and the action or mode yo…
  - 中文摘要：SwitchBot：How 定时计划设备 ?。Applies : SwitchBot 基站 4 SwitchBot , 打开基站 4 → 设置 → Voice 设置， 隐私政策启用 AI Voice Dialogue. 打开基站 4 麦克风。 Wake 基站 4, 设备模式 …
  - 设计启示：AI 功能要给出判断依据与纠错入口，误报率比功能清单更决定价值感。
  - 为什么重要：隐私与安全事件会瞬间改变品牌信任与合规要求，设计上要预置透明与可控的表达。 原文：https://support.switch-bot.com/hc/en-us/articles/45118738195095-How-do-I-control-and-schedule-devices-by-voice
- **[P1·62] 乐橙 Imou｜隐私安全** Hacked Dahua DH-IPC-HFW1320S-W - "CRACKED WITH PHANTOM" watermark（2026-12-29，IPCamTalk）
  - 英文摘要：Hacked Dahua DH-IPC-HFW1320S-W - "CRACKED WITH PHANTOM" watermark
  - 中文摘要：乐橙 Imou 的隐私安全条目：Hacked Dahua DH-IPC-HFW1320S-W - "CRACKED WITH PHANTOM"。详情待补全，要点见英文原文。
  - 可能原因：隐私/安全信任受损，可能与账号保护、共享权限不透明或事件通报不及时有关；多摄像机用户缺少大屏管理端，手机逐台查看效率低。
  - 设计建议：登录与共享权限做成可审计清单，异常登录主动提醒，隐私状态一页看懂。
  - 为什么重要：隐私与安全事件会瞬间改变品牌信任与合规要求，设计上要预置透明与可控的表达。 原文：https://ipcamtalk.com/threads/hacked-dahua-dh-ipc-hfw1320s-w-cracked-with-phantom-watermark.86600/
- **[P1·61] Swann｜基站专题** DVR-4685 series（2026-11-16，Swann 帮助中心）
  - 英文摘要：The Swann DVR-4685 is a wired security system designed for home and business protection. Its key feature is True Detect heat and motion sensing, which reduces false alarms while capturing video to the included microSD card. Choose Your Devi…
  - 中文摘要：Swann：DVR 录像机 -4685 系列。Swann DVR 录像机 -4685 有线安防系统设计防护。 功能 True Detect 移动 , 视频内存卡。 选择 Your Devi…
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://support.swann.com/hc/en-us/articles/5870094661401-DVR-4685-series
- **[P1·61] aosu｜体验痛点** Need app for PC and Laptop（2026-12-27，aosu 论坛）
  - 英文摘要：Using just on the phone does not cut it. I have 30 cameras installed in and around the apartment building. It is a pain to even try to look at them on the phone. Most times when you click on to open a camera to see the f…
  - 中文摘要：aosu：需要 PC Laptop。使用手机 . 30 安装公寓楼。 麻烦查看手机。 Most 点击打开摄像机 …
  - 可能原因：多摄像机用户缺少大屏管理端，手机逐台查看效率低。
  - 设计建议：提供 Web/桌面端多画面墙与批量操作，至少保证回放与导出在大屏可用。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://community.aosulife.com/t/need-app-for-pc-and-laptop/7314
- **[P1·61] Swann｜功能更新** NVR-EliteX™ series（2026-12-28，Swann 帮助中心）
  - 英文摘要：The Swann EliteX™ is a 24/7 wired security system designed for comprehensive property surveillance. Its key feature is proactive crime prevention, combining 6K/12MP video, smart AI detection, spotlights, and sirens to deter intruders. Choos…
  - 中文摘要：Swann：NVR 录像机 -EliteX™ 系列。Swann EliteX™ 24/7 有线安防系统设计房产监控。 功能主动犯罪预防， 结合 6K/12MP 视频， 智能 AI 检测， , 震慑入侵者。 …
  - 设计启示：AI 功能要给出判断依据与纠错入口，误报率比功能清单更决定价值感。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.swann.com/hc/en-us/articles/52162802091929-NVR-EliteX-series

## 按类别分组

- **产品发布**：9 条（P0/P1 0 条）
  - [P2] Wyze Introducing Wyze Battery Cam（2026-10-20）https://support.wyze.com/hc/en-us/articles/57172852976155-Introducing-Wyze-Battery-Cam
  - [P2] Wyze Introducing Wyze Solar Cam（2026-10-20）https://support.wyze.com/hc/en-us/articles/57172884186523-Introducing-Wyze-Solar-Cam
  - [P2] Ring Ring announces smart lock expands 4k camera lineup and introduces new pan tilt 2k indoor camera（2026-10-10）https://ring.com/blog/products-innovation/ring-announces-smart-lock-expands-4k-camera-lineup-and-introduces-new-pan-tilt-2k-indoor-camera
- **产品更新**：1960 条（P0/P1 1 条）
  - [P1] Ring Ring · 5.122.2（2026-12-28）https://apps.apple.com/us/app/id926252661#version-5.122.2
  - [P2] Swann How to Connect Cameras to an NVR (First-Time Setup Guide)（2026-12-10）https://support.swann.com/hc/en-us/articles/4747330541081-How-to-Connect-Cameras-to-an-NVR-First-Time-Setup-Guide
  - [P2] Swann Express Setup — How to Pair Your Recorder Using the Swann Security app（2026-12-22）https://support.swann.com/hc/en-us/articles/29231409855513-Express-Setup-How-to-Pair-Your-Recorder-Using-the-Swann-Security-app
- **功能更新**：156 条（P0/P1 7 条）
  - [P0] eufy eufy · 6.1.60（2026-12-26）https://apps.apple.com/us/app/id1424956516#version-6.1.60
  - [P0] aosu aosu · 5.12.40（2026-12-25）https://apps.apple.com/us/app/id1577324124#version-5.12.40
  - [P1] SwitchBot If I Don't Subscribe to the AI+ Service, Will SwitchBot AI Hub Store Events Categorized by Facial Recognition, Vehicles, or Animals?（2026-12-24）https://support.switch-bot.com/hc/en-us/articles/46065198445591-If-I-Don-t-Subscribe-to-the-AI-Service-Will-SwitchBot-AI-Hub-Store-Events-Categorized-by-Facial-Recognition-Vehicles-or-Animals
- **官方博客**：152 条（P0/P1 0 条）
  - [P3] Reolink Ai security cameras guide（2026-07-16）https://reolink.com/blog/ai-security-cameras-guide
  - [P3] Arlo Arlo adopts new stock repurchase program（2026-10-28）https://us.arlo.com/blogs/news/arlo-adopts-new-stock-repurchase-program
  - [P3] Arlo Arlo delivers personalization to front doors everywhere with new video doorbells available in four colorways（2026-11-11）https://us.arlo.com/blogs/news/arlo-delivers-personalization-to-front-doors-everywhere-with-new-video-doorbells-available-in-four-colorways
- **发布会/展会**：2 条（P0/P1 1 条）
  - [P1] Aqara How to correctly use the gesture recognition function of Aqara cameras（2026-12-19）https://forum.aqara.com/t/how-to-correctly-use-the-gesture-recognition-function-of-aqara-cameras/371324
  - [P3] Tapo From wi fi 7 to ai 5 must see innovations from tp link at ces 2025（2026-12-09）https://www.tapo.com/us/blog/from-wi-fi-7-to-ai-5-must-see-innovations-from-tp-link-at-ces-2025
- **体验痛点**：153 条（P0/P1 24 条）
  - [P1] Wyze Firmware Update - Released 12/29/2026（2026-12-29）https://forums.wyze.com/t/firmware-update-released-12-29-2026/348881
  - [P1] eufy I have my camer（2026-12-29）https://community.eufy.com/t/i-have-my-camer/5836044
  - [P1] Aqara G410 lingerer detection not working（2026-12-29）https://forum.aqara.com/t/g410-lingerer-detection-not-working/374557
- **用户吐槽**：399 条（P0/P1 29 条）
  - [P1] Ring Ring doorbell keeps shutting down（2026-12-29）https://community.ring.com/en_GB/conversations/ring-video-doorbells/ring-doorbell-keeps-shutting-down/6b3417c061170459c94f68d0
  - [P2] Wyze NEW OG cam - Records events for a while and then stops（2026-08-02）https://forums.wyze.com/t/new-og-cam-records-events-for-a-while-and-then-stops/344138
  - [P1] eufy Eufy C35 Cam keeps telling me to format the SD CARD（2026-12-21）https://community.eufy.com/t/eufy-c35-cam-keeps-telling-me-to-format-the-sd-card/5835194
- **基站专题**：159 条（P0/P1 8 条）
  - [P1] eufy Need help on how to add cameras to my app only shows my NVR and I have no cameras showing （2026-12-21）https://community.eufy.com/t/need-help-on-ho/5835163
  - [P1] Wyze Release Notes & Firmware（2026-12-29）https://support.wyze.com/hc/en-us/articles/360024852172-Release-Notes-Firmware
  - [P2] eufy You don't strictly need an SD card in the eufyCam C37 if you connect it to a compatible eu（2026-09-21）https://community.eufy.com/t/small-bird-whic/5822682
- **隐私安全**：16 条（P0/P1 3 条）
  - [P1] SwitchBot How do I control and schedule devices by voice?（2026-12-29）https://support.switch-bot.com/hc/en-us/articles/45118738195095-How-do-I-control-and-schedule-devices-by-voice
  - [P1] 乐橙 Imou Hacked Dahua DH-IPC-HFW1320S-W - "CRACKED WITH PHANTOM" watermark（2026-12-29）https://ipcamtalk.com/threads/hacked-dahua-dh-ipc-hfw1320s-w-cracked-with-phantom-watermark.86600/
  - [P1] eufy S4 doorbell camera 2 issues（2026-12-22）https://community.eufy.com/t/s4-doorbell-camera-2-issues/5835339
- **订阅与价格**：71 条（P0/P1 3 条）
  - [P1] Wyze Keeps marking false events（2026-12-01）https://forums.wyze.com/t/keeps-marking-false-events/348277
  - [P1] Wyze Constant nickel-and-diming（2026-12-20）https://forums.wyze.com/t/constant-nickel-and-diming/348735
  - [P1] SwitchBot What is AI+ service?（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/46132036487831-What-is-AI-service
- **行业动态**：59 条（P0/P1 0 条）
  - [P2] SwitchBot SwitchBot Hub 2 Matter Setup (iOS)（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/35214812208023-SwitchBot-Hub-2-Matter-Setup-iOS
  - [P2] SwitchBot What should I do when the SwitchBot Bluetooth devices disconnects from SwitchBot Hubs?（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/7131887006231-What-should-I-do-when-the-SwitchBot-Bluetooth-devices-disconnects-from-SwitchBot-Hubs
  - [P2] SwitchBot Where Should I Place My SwitchBot Hub?（2026-12-29）https://support.switch-bot.com/hc/en-us/articles/360037882334-Where-Should-I-Place-My-SwitchBot-Hub

## 痛点升温（近30天 vs 前30天，按问题类型）

- **检测误报/漏报**：近30天 26 条（前30天 8，变化 +18），主要品牌 {'Aqara': 11, 'Wyze': 8, 'eufy': 6, 'aosu': 1}
- **配网/添加设备**：近30天 19 条（前30天 8，变化 +11），主要品牌 {'Aqara': 7, 'eufy': 4, 'aosu': 3, 'Wyze': 3, 'ANNKE': 1}
- **通知提醒问题**：近30天 12 条（前30天 1，变化 +11），主要品牌 {'eufy': 3, 'Aqara': 3, 'Wyze': 2, 'aosu': 2, 'Ring': 1}
- **夜视画质**：近30天 12 条（前30天 2，变化 +10），主要品牌 {'eufy': 9, 'Aqara': 1, 'Wyze': 1, 'aosu': 1}
- **存储录像**：近30天 14 条（前30天 6，变化 +8），主要品牌 {'Aqara': 5, 'eufy': 4, 'aosu': 3, 'ANNKE': 1, '乐橙 Imou': 1}
- **固件更新后问题**：近30天 10 条（前30天 2，变化 +8），主要品牌 {'Wyze': 8, 'Aqara': 2}
- **在线但看不到画面**：近30天 8 条（前30天 0，变化 +8），主要品牌 {'Aqara': 3, 'Wyze': 3, 'eufy': 1, 'Ring': 1}
- **离线断连**：近30天 10 条（前30天 3，变化 +7），主要品牌 {'Wyze': 4, 'Ring': 3, 'Aqara': 3}

## 基站专题动态

专题共 440 条，近30天 233 条；分布 {'AI增强': 203, '本地存储': 236, '安全日报': 19, '从基站添加摄像机': 12, '绑定基站': 15, '跨镜追踪': 2}。

- [P0] eufy AI增强/本地存储/安全日报 eufy · 6.1.60 https://apps.apple.com/us/app/id1424956516#version-6.1.60
- [P1] eufy 从基站添加摄像机 Need help on how to add cameras to my app only shows my NVR and I have no cameras showing  https://community.eufy.com/t/need-help-on-ho/5835163
- [P0] aosu 本地存储/安全日报 aosu · 5.12.40 https://apps.apple.com/us/app/id1577324124#version-5.12.40
- [P1] Wyze AI增强/绑定基站/本地存储/安全日报 Release Notes & Firmware https://support.wyze.com/hc/en-us/articles/360024852172-Release-Notes-Firmware
- [P1] eufy AI增强 Ai alerted me t https://community.eufy.com/t/ai-alerted-me-t/5835977

## 即将到来的发布会/展会

- **CES 2027**：2027-01-06 ~ 2027-01-09，Las Vegas。展会 1月6-9日；媒体日 1月4-5日（品牌发布会集中期，IPC/智能家居新品重点窗口）。日期经 CTA 公布信息核验（2026-12-28 查）。 来源：https://www.theshortcut.com/p/ces
- **ISC 2027（原 ISC West）**：2027-04-05 ~ 2027-04-09，The Venetian Expo, Las Vegas。安防行业展，展厅 4月7-9日；摄像机/门禁/报警厂商集中发布。SIA 官方公布日期。 来源：https://www.securityindustry.org/2026/04/20/sia-and-isc-open-call-for-proposals-for-isc-east-2026-and-isc-west-2027/
- **IFA Berlin 2027**：2027-09-03 ~ 2027-09-07，Messe Berlin。消费电子展，智能家居/安防新品窗口。IFA 官网公布日期。 来源：https://www.ifa-berlin.com/faq
- 持续监控源：CES 官网 ces.tech（CTA）；IFA Berlin 官网 ifa-berlin.com；MWC 官网 mwcbarcelona.com；ISC 官网 iscevents.com（原 ISC West）；CPSE 安博会官网；各品牌 newsroom/press/blog RSS 与 sitemap

---
本摘要只含计入数据（<=180天或已核验未来展会）；过期/无日期条目在 data/archive.json，不计入总数、不进今日必读。优先级为规则评分（见 docs/DATA_CONTRACT.md）；英文摘录为原文引用，其下中文摘要/可能原因/设计建议为 Muse 数据层分析（analysis_source 标明 curated/glossary_rule/template，规则生成不是人工翻译，可能原因为推断）；兜底图 image_type 含 fallback，必须标注“示意图·非本条截图”；不得编造条目/日期/计数。
