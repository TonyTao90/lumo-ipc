# Lumo 每日阅读摘要 · 2027-01-01

计入数据 3108 条 = 官方 2573 + 吐槽 535（另有过期/无日期归档 1912 条在 data/archive.json，不计入总数）；基站专题子集 414 条（计入数据的子集，不相加）。
优先级分布：{'P0': 2, 'P1': 63, 'P2': 873, 'P3': 2170}。Codex 阅读顺序：manifest → 本摘要 → data/*.json 原始条目。

## 今日必读（P0/P1，品牌限流 Top 20）

- **[P0·80] aosu｜功能更新** aosu · 5.12.50（2026-12-31，App Store US 版本历史）
  - 英文摘要：Improvements in version 5.12.50 include: For select devices: • Easier device setup and pairing. • Smoother live viewing on unstable networks. • Fixed occasional missing recordings in the SD card list. • Smoother scrolling through recordings…
  - 中文摘要：aosu：aosu · 5.12.50。Improvements 版本 5.12.50 : 部分设备 :；Easier 设备设置/安装配网；Smoother .；已修复录像 SD 卡列表；Smoother 录像
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://apps.apple.com/us/app/id1577324124#version-5.12.50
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
- **[P1·75] Wyze｜体验痛点** Fast forward on sd card and slow motion on pc（2026-12-31，Wyze 论坛）
  - 英文摘要：On the PC, when I watch the motion that I had to pay for (which I don’t think you should have to), it’s too fast. It needs to be able to be slowed down. On the app on my phone, you need to be able to speed it up like a YouTube video. You choose regular speed, 1.5, 2, etc.
  - 中文摘要：Wyze：快 SD 卡慢 移动。PC, 移动 ( ’ ), ’ 快。 需要 . 手机， 需要 YouTube 视频。 You 选择 , 1.5, 2, .
  - 可能原因：本地存储体验落差，可能与卡速/容量不足、满盘停止写入、回放受同网络限制或格式化提示反复出现有关；多摄像机用户缺少大屏管理端，手机逐台查看效率低。
  - 设计建议：存储页明示剩余天数与满盘策略，格式化等破坏性操作给出原因与备份引导。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://forums.wyze.com/t/fast-forward-on-sd-card-and-slow-motion-on-pc/348917
- **[P1·72] Aqara｜体验痛点** FP2 set as a fall monitor（2026-12-31，Aqara 论坛）
  - 英文摘要：The FP2 is setup and working as a fall monitor. A fall is detected in the history but it doesn’t send an alert to the app on iPhone app, please help? Note, the job is the door camera hub.
  - 中文摘要：Aqara：FP2。FP2 设置/安装 . 检测到历史记录 ’ 提醒 , 请帮助 ? 注意， 门摄像机基站
  - 可能原因：配网/添加流程受阻，可能与入口层级深、基站与直连路径混淆、二维码/声波配网失败后无兜底有关；通知延迟或丢失，可能与系统省电策略、推送通道、基站到云端链路延迟有关。
  - 设计建议：添加入口明确区分“经基站添加/直连添加”，失败页按步骤定位卡点并给替代配网方式。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forum.aqara.com/t/fp2-set-as-a-fall-monitor/375066
- **[P1·70] Aqara｜体验痛点** No offline push notifications for smoke detectors and door sensors（2026-12-31，Aqara 论坛）
  - 英文摘要：When my Aqara smoke detectors and door/window sensors go offline, I do not receive any push notifications on my iPhone, even though all notification settings are enabled. Offline events are recorded in the Security Log,…
  - 中文摘要：Aqara：No 离线通知门。Aqara 门 / 窗离线， 通知 , 通知设置 . 离线安防 Log,…
  - 可能原因：设备频繁离线，可能与 Wi-Fi 信号弱、基站距离/遮挡、固件或云端服务波动有关；通知延迟或丢失，可能与系统省电策略、推送通道、基站到云端链路延迟有关。
  - 设计建议：离线状态给出可行动的归因（信号弱/基站离线/云端异常）和自愈进度，而不是只显示“离线”。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forum.aqara.com/t/no-offline-push-notifications-for-smoke-detectors-and-door-sensors/375033
- **[P1·69] Aqara｜体验痛点** G100 missing code（2026-12-31，Aqara 论坛）
  - 英文摘要：Hi all, I’ve removed my Camera G100 from Aqara Home and Apple Home, and I can’t add it back because I don’t have the setup code. Is there any way to add it without the code, or can Aqara look it up for me? I’ve emailed…
  - 中文摘要：Aqara：G100 验证码。Hi , ’ 被移除摄像机 G100 Aqara Home Apple Home, ’ ’ 设置/安装验证码。 Is 验证码， Aqara ? ’ …
  - 可能原因：配网/添加流程受阻，可能与入口层级深、基站与直连路径混淆、二维码/声波配网失败后无兜底有关。
  - 设计建议：添加入口明确区分“经基站添加/直连添加”，失败页按步骤定位卡点并给替代配网方式。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forum.aqara.com/t/g100-missing-code/374983
- **[P1·68] eufy｜体验痛点** I have my camer（2026-12-29，eufy 论坛）
  - 英文摘要：I have my camera selected to store stuff on my homebase s380. I even cleared the storage and turned my settings to record on video or audio motion detection. It worked at first for a few weeks then stopped. I reset and c…
  - 中文摘要：eufy：摄像机 HomeBase 基站 380. 存储设置录制视频音频移动侦测。 第一 . 重置 …
  - 可能原因：双向语音体验差，可能与降噪/回声消除、扬声器音量或网络延迟有关；基站相关体验问题，可能与绑定关系不透明、台数口径不清或基站离线时整套设备不可用有关。
  - 设计建议：对讲界面显示延迟与音量状态，提供按住说话与免提两种模式并记住偏好。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://community.eufy.com/t/i-have-my-camer/5836044
- **[P1·68] Ring｜用户吐槽** Can't connect Ring Doorbell to new Sky Broadband WiFi（2026-12-30，Ring 社区 (en_GB)）
  - 英文摘要：Hi everyone, I can't connect my Ring Doorbell to our new Sky Broadband WiFi. The messages "Something went wrong. Unable to select device" and "Hmm, something went wrong. We had a problem adding this Ring device to your account. Please start…
  - 中文摘要：Ring 的用户吐槽条目，主题涉及用户吐槽、存储录像。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因（通用推断）：本地存储/回放限制与免订阅预期落差。
  - 设计建议：剩余天数与满盘策略明示。
  - 为什么重要：用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。 原文：https://community.ring.com/en_GB/conversations/feature-request-board/cant-connect-ring-doorbell-to-new-sky-broadband-wifi/6b35555b7b5df4bcc1f29740
- **[P1·68] Wyze｜体验痛点** Train whistle detection（2026-12-31，Wyze 论坛）
  - 英文摘要：“It would be nice if the doorbell camera detected a train whistle. That way, I would know not to travel down the road that is blocked by the train.”
  - 中文摘要：Wyze：Train 检测。“ 门铃摄像机检测到 . , .”
  - 可能原因（通用推断）：检测准确性与预期落差，可能与灵敏度/区域设置或 AI 分类能力有关。
  - 设计建议：检测设置给出现场测试与误报/漏报反馈闭环，让用户能自己调准。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forums.wyze.com/t/train-whistle-detection/348916
- **[P1·67] Wyze｜基站专题** Release Notes & Firmware（2026-12-29，Wyze 帮助中心）
  - 英文摘要：Looking for the Wyze Cam v2 and Wyze Cam Pan webcam firmware? Download it here . Wyze App To update the Wyze app, go to the Google Play Store or the Apple App Store to download the update. Click here to learn more about updating the Wyze ap…
  - 中文摘要：Wyze 的基站专题条目，主题涉及AI增强、绑定基站、本地存储、安全日报、基站专题。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：更新日志按用户任务组织（新增/优化/修复），而不是按工程模块罗列，方便用户判断要不要更新。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.wyze.com/hc/en-us/articles/360024852172-Release-Notes-Firmware
- **[P1·67] 乐橙 Imou｜用户吐槽** Dahua NVR4108HS-EI fan stuck on after firmware update Eng_PN_V5.001.....（2026-12-31，IPCamTalk）
  - 英文摘要：Hi everyone, After updating Dahua NVR4108HS-EI to firmware Eng_PN_V5.001.0000000.1.R.20261111, automatic fan control seems to be broken. The fan now runs continuously even at low temperatures. What I have already tried: Switching fan mode from Auto to Manual and back to Auto (did
  - 中文摘要：乐橙 Imou 的用户吐槽条目，主题涉及用户吐槽、固件更新后问题。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因：更新后出现回归问题，可能与固件/App 版本不匹配或灰度范围过大有关。
  - 设计建议：更新前明示变更与影响范围，更新后异常提供一键回退与问题收集入口。
  - 为什么重要：用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。 原文：https://ipcamtalk.com/threads/dahua-nvr4108hs-ei-fan-stuck-on-after-firmware-update-eng_pn_v5-001.87174/
- **[P1·65] 乐橙 Imou｜产品更新** 乐橙 Imou · 10.11.0（2026-12-31，App Store US 版本历史）
  - 英文摘要：Download Imou Life by Huacheng Network(hk) Technology Limited on the App Store. See screenshots, ratings and reviews, user tips, and more apps like Imou Life.
  - 中文摘要：乐橙 Imou 的产品更新条目，主题涉及产品更新。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：对照改版前后交互变化，判断竞品在补哪类短板。
  - 为什么重要：版本/固件变化能看出竞品在补什么短板、改什么交互，适合做改版前后对比。 原文：https://apps.apple.com/us/app/id1071165451#version-10.11.0
- **[P1·63] Ring｜用户吐槽** Ring doorbell keeps shutting down（2026-12-29，Ring 社区 (en_GB)）
  - 英文摘要：After recently charging ring doorbell, works fine for several minutes but then takes itself offline and seems to be 'dead'. After I take it off wall and then plug into charger it's like it 'wakes up' again, works for a few minutes but them…
  - 中文摘要：Ring：Ring 门铃。之后充电 Ring 门铃， 适用分钟离线 '. 之后墙面 ' , 适用分钟 …
  - 可能原因：设备频繁离线，可能与 Wi-Fi 信号弱、基站距离/遮挡、固件或云端服务波动有关。
  - 设计建议：离线状态给出可行动的归因（信号弱/基站离线/云端异常）和自愈进度，而不是只显示“离线”。
  - 为什么重要：用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。 原文：https://community.ring.com/en_GB/conversations/ring-video-doorbells/ring-doorbell-keeps-shutting-down/6b3417c061170459c94f68d0
- **[P1·62] Ring｜用户吐槽** Ring doorbell gen2 and EE smart hub 7 router connectivity（2026-12-27，Ring 社区 (en_GB)）
  - 英文摘要：I’ve had my ring doorbell gen2 battery powered for about 3 years. No issues. It’s located next to the router pretty much as router is in the doorway. Recently got a new EE smart hub 7 router and everything in my house connects bar the ring…
  - 中文摘要：Ring：Ring 门铃 2 EE 智能基站 7 路由器连接。’ Ring 门铃 2 电池供电 3 . No . ’ 下一步路由器路由器 . Recently 新 EE 智能基站 7 路由器住宅 Ring…
  - 可能原因（通用推断）：连接稳定性不足，可能与信号、基站位置或云端波动有关。
  - 设计建议：离线归因可行动化，而非只报状态。
  - 为什么重要：用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。 原文：https://community.ring.com/en_GB/conversations/ring-video-doorbells/ring-doorbell-gen2-and-ee-smart-hub-7-router-connectivity/6b314fc3b27ae2e789a6202e
- **[P1·62] SwitchBot｜功能更新** Can SwitchBot Al Hub Connect to a 5GHz Network?（2026-12-31，SwitchBot 帮助中心）
  - 英文摘要：Related Product: SwitchBot Al Hub Yes, AI Hub supports connection to both 2.4GHz and 5GHz networks.
  - 中文摘要：SwitchBot 的功能更新条目，主题涉及AI增强、基站、功能更新。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：基站台数口径（可连接≠可连续录像）与绑定关系要在添加流程中明示，扩容预期提前管理。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.switch-bot.com/hc/en-us/articles/37794758669079-Can-SwitchBot-Al-Hub-Connect-to-a-5GHz-Network
- **[P1·62] SwitchBot｜订阅与价格** Does the AI Art Frame require a subscription for AI features?（2026-12-31，SwitchBot 帮助中心（专题搜索））
  - 英文摘要：Applies to: SwitchBot AI Art Frame, SwitchBot AI Art Frame 2 Yes. You need an active Art Studio plan to generate or transform images with AI. Displaying your original photos is free and uses no image credits. Words to Art creates an image f…
  - 中文摘要：SwitchBot 的订阅与价格条目，主题涉及AI增强、订阅、订阅与价格。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：订阅变更要提前告知影响范围与生效时间，付费墙位置决定用户感知到的功能完整度。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.switch-bot.com/hc/en-us/articles/36306692112279-Does-the-AI-Art-Frame-require-a-subscription-for-AI-features
- **[P1·61] ANNKE｜体验痛点** Frustrated with Annke support: 1 month delay over a wrong NVR（2026-12-29，ANNKE 社区）
  - 英文摘要：Is it normal to still be waiting on a resolution a full month after placing an order? I ordered a 16-channel Annke NVR back on November 27th, but they sent me an 8-channel model instead. Now it’s December 27th and the issue still hasn’t bee…
  - 中文摘要：ANNKE：沮丧 Annke 支持 : 1 月延迟 NVR 录像机。Is 分辨率已满月 之后订单 ? 16- 通道 Annke NVR 录像机 November 27, 8- 通道型号 . Now ’ December 27 问题 ’ …
  - 可能原因（通用推断）：配网/添加流程受阻，失败归因不清。
  - 设计建议：区分基站添加与直连添加，失败按步骤定位。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://help.annke.com/hc/en-us/community/posts/65903817047577-Frustrated-with-Annke-support-1-month-delay-over-a-wrong-NVR
- **[P1·61] 综合论坛｜用户吐槽** Help pick camera for facial recognition between 10-20ft（2026-12-31，IPCamTalk）
  - 英文摘要：Hi All, I have been reading this forum for months now and I am trying to make some choices concerning several cameras I would need for my apartment, located in a multi-floor building. I want to monitor all exterior (to the flat) spaces. I have read through the wiki, cliff notes a
  - 中文摘要：综合论坛：帮助摄像机识别 10-20。Hi All, 论坛需要 , . 想要 ( ) . ,
  - 可能原因（通用推断）：用户体验与预期存在落差，具体场景见英文原文。
  - 设计建议：同类反馈聚集时优先复现并公开处理进度。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://ipcamtalk.com/threads/help-pick-camera-for-facial-recognition-between-10-20ft.62988/
- **[P1·61] 综合论坛｜用户吐槽** Doorbell Camera and Memory（2027-01-01，IPCamTalk）
  - 英文摘要：I'm looking for confirmation this would be a good purchase for my situation: Reolink D340W Smart 2K+ Plug-in Wi-Fi Video Doorbell with Chime SanDisk MAX ENDURANCE microSD™ Card - 256GB Model Number: SDSQQVR-256G-GN6IA (I saw that many people use Samsung cards but any product of t
  - 中文摘要：综合论坛 的用户吐槽条目，主题涉及本地存储、用户吐槽。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因（通用推断）：用户体验与预期存在落差，具体场景见英文原文。
  - 设计建议：同类反馈聚集时优先复现并公开处理进度。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://ipcamtalk.com/threads/doorbell-camera-and-memory.87241/

## 按类别分组

- **产品发布**：9 条（P0/P1 0 条）
  - [P2] Wyze Introducing Wyze Battery Cam（2026-10-20）https://support.wyze.com/hc/en-us/articles/57172852976155-Introducing-Wyze-Battery-Cam
  - [P2] Wyze Introducing Wyze Solar Cam（2026-10-20）https://support.wyze.com/hc/en-us/articles/57172884186523-Introducing-Wyze-Solar-Cam
  - [P2] Ring Ring announces smart lock expands 4k camera lineup and introduces new pan tilt 2k indoor camera（2026-10-10）https://ring.com/blog/products-innovation/ring-announces-smart-lock-expands-4k-camera-lineup-and-introduces-new-pan-tilt-2k-indoor-camera
- **产品更新**：1965 条（P0/P1 1 条）
  - [P1] 乐橙 Imou 乐橙 Imou · 10.11.0（2026-12-31）https://apps.apple.com/us/app/id1071165451#version-10.11.0
  - [P2] ANNKE ANNKE VISION - General Guide of Watching Cameras on mobile phones by ANNKE VISION App (For New Users)（2026-12-24）https://help.annke.com/hc/en-us/articles/4404600368281-ANNKE-VISION-General-Guide-of-Watching-Cameras-on-mobile-phones-by-ANNKE-VISION-App-For-New-Users
  - [P2] Swann Express Setup — How to Pair Your Recorder Using the Swann Security app（2026-12-22）https://support.swann.com/hc/en-us/articles/29231409855513-Express-Setup-How-to-Pair-Your-Recorder-Using-the-Swann-Security-app
- **功能更新**：158 条（P0/P1 6 条）
  - [P0] aosu aosu · 5.12.50（2026-12-31）https://apps.apple.com/us/app/id1577324124#version-5.12.50
  - [P0] eufy eufy · 6.1.60（2026-12-26）https://apps.apple.com/us/app/id1424956516#version-6.1.60
  - [P1] SwitchBot Can SwitchBot Al Hub Connect to a 5GHz Network?（2026-12-31）https://support.switch-bot.com/hc/en-us/articles/37794758669079-Can-SwitchBot-Al-Hub-Connect-to-a-5GHz-Network
- **官方博客**：155 条（P0/P1 0 条）
  - [P3] Reolink Ai security cameras guide（2026-07-16）https://reolink.com/blog/ai-security-cameras-guide
  - [P3] Arlo Arlo adopts new stock repurchase program（2026-10-28）https://us.arlo.com/blogs/news/arlo-adopts-new-stock-repurchase-program
  - [P3] Arlo Arlo delivers personalization to front doors everywhere with new video doorbells available in four colorways（2026-11-11）https://us.arlo.com/blogs/news/arlo-delivers-personalization-to-front-doors-everywhere-with-new-video-doorbells-available-in-four-colorways
- **发布会/展会**：2 条（P0/P1 1 条）
  - [P1] Aqara How to correctly use the gesture recognition function of Aqara cameras（2026-12-19）https://forum.aqara.com/t/how-to-correctly-use-the-gesture-recognition-function-of-aqara-cameras/371324
  - [P3] Tapo From wi fi 7 to ai 5 must see innovations from tp link at ces 2025（2026-12-09）https://www.tapo.com/us/blog/from-wi-fi-7-to-ai-5-must-see-innovations-from-tp-link-at-ces-2025
- **体验痛点**：148 条（P0/P1 27 条）
  - [P1] Wyze Fast forward on sd card and slow motion on pc（2026-12-31）https://forums.wyze.com/t/fast-forward-on-sd-card-and-slow-motion-on-pc/348917
  - [P1] Aqara FP2 set as a fall monitor（2026-12-31）https://forum.aqara.com/t/fp2-set-as-a-fall-monitor/375066
  - [P1] Aqara No offline push notifications for smoke detectors and door sensors（2026-12-31）https://forum.aqara.com/t/no-offline-push-notifications-for-smoke-detectors-and-door-sensors/375033
- **用户吐槽**：376 条（P0/P1 22 条）
  - [P1] Ring Can't connect Ring Doorbell to new Sky Broadband WiFi（2026-12-30）https://community.ring.com/en_GB/conversations/feature-request-board/cant-connect-ring-doorbell-to-new-sky-broadband-wifi/6b35555b7b5df4bcc1f29740
  - [P1] Wyze Ad covered entire home screen in a security incident（2026-12-31）https://forums.wyze.com/t/ad-covered-entire-home-screen-in-a-security-incident/348915
  - [P1] 乐橙 Imou Dahua NVR4108HS-EI fan stuck on after firmware update Eng_PN_V5.001.....（2026-12-31）https://ipcamtalk.com/threads/dahua-nvr4108hs-ei-fan-stuck-on-after-firmware-update-eng_pn_v5-001.87174/
- **基站专题**：158 条（P0/P1 4 条）
  - [P1] eufy Need help on how to add cameras to my app only shows my NVR and I have no cameras showing （2026-12-21）https://community.eufy.com/t/need-help-on-ho/5835163
  - [P1] Wyze Release Notes & Firmware（2026-12-29）https://support.wyze.com/hc/en-us/articles/360024852172-Release-Notes-Firmware
  - [P2] eufy You don't strictly need an SD card in the eufyCam C37 if you connect it to a compatible eu（2026-09-21）https://community.eufy.com/t/small-bird-whic/5822682
- **隐私安全**：12 条（P0/P1 1 条）
  - [P1] SwitchBot How do I control and schedule devices by voice?（2026-12-29）https://support.switch-bot.com/hc/en-us/articles/45118738195095-How-do-I-control-and-schedule-devices-by-voice
  - [P2] ANNKE Annke Vision-How to find the verification code/encryption password for standalone camera without recorder.（2026-12-21）https://help.annke.com/hc/en-us/articles/48278247682969-Annke-Vision-How-to-find-the-verification-code-encryption-password-for-standalone-camera-without-recorder
  - [P2] Swann How can I tell if some other person is logged into my cameras（2026-12-29）https://support.swann.com/hc/en-us/articles/52947035083673-How-can-I-tell-if-some-other-person-is-logged-into-my-cameras
- **订阅与价格**：69 条（P0/P1 3 条）
  - [P1] SwitchBot Does the AI Art Frame require a subscription for AI features?（2026-12-31）https://support.switch-bot.com/hc/en-us/articles/36306692112279-Does-the-AI-Art-Frame-require-a-subscription-for-AI-features
  - [P1] Wyze Keeps marking false events（2026-12-01）https://forums.wyze.com/t/keeps-marking-false-events/348277
  - [P1] SwitchBot What is AI+ service?（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/46132036487831-What-is-AI-service
- **行业动态**：56 条（P0/P1 0 条）
  - [P2] SwitchBot SwitchBot Hub 2 Matter Setup (iOS)（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/35214812208023-SwitchBot-Hub-2-Matter-Setup-iOS
  - [P2] SwitchBot What should I do when the SwitchBot Bluetooth devices disconnects from SwitchBot Hubs?（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/7131887006231-What-should-I-do-when-the-SwitchBot-Bluetooth-devices-disconnects-from-SwitchBot-Hubs
  - [P2] SwitchBot SwitchBot Hub 3 / Hub 4 Matter Setup (iOS)（2026-12-30）https://support.switch-bot.com/hc/en-us/articles/28615495530519-SwitchBot-Hub-3-Hub-4-Matter-Setup-iOS

## 痛点升温（近30天 vs 前30天，按问题类型）

- **检测误报/漏报**：近30天 28 条（前30天 7，变化 +21），主要品牌 {'Aqara': 14, 'Wyze': 8, 'eufy': 5, 'aosu': 1}
- **配网/添加设备**：近30天 21 条（前30天 9，变化 +12），主要品牌 {'Aqara': 8, 'eufy': 3, 'aosu': 3, 'Wyze': 3, '综合论坛': 2}
- **存储录像**：近30天 14 条（前30天 2，变化 +12），主要品牌 {'Aqara': 5, 'eufy': 4, 'aosu': 3, 'Ring': 1, 'ANNKE': 1}
- **夜视画质**：近30天 11 条（前30天 2，变化 +9），主要品牌 {'eufy': 8, 'Aqara': 1, 'Wyze': 1, 'aosu': 1}
- **通知提醒问题**：近30天 10 条（前30天 1，变化 +9），主要品牌 {'Aqara': 3, 'eufy': 2, 'Wyze': 2, 'aosu': 2, 'Ring': 1}
- **固件更新后问题**：近30天 10 条（前30天 2，变化 +8），主要品牌 {'Wyze': 7, 'Aqara': 2, '乐橙 Imou': 1}
- **离线断连**：近30天 10 条（前30天 2，变化 +8），主要品牌 {'Wyze': 4, 'Ring': 3, 'Aqara': 3}
- **在线但看不到画面**：近30天 7 条（前30天 0，变化 +7），主要品牌 {'Aqara': 3, 'Wyze': 3, 'Ring': 1}

## 基站专题动态

专题共 414 条，近30天 230 条；分布 {'本地存储': 215, '安全日报': 17, 'AI增强': 199, '从基站添加摄像机': 12, '绑定基站': 15, '跨镜追踪': 1}。

- [P0] aosu 本地存储/安全日报 aosu · 5.12.50 https://apps.apple.com/us/app/id1577324124#version-5.12.50
- [P0] eufy AI增强/本地存储/安全日报 eufy · 6.1.60 https://apps.apple.com/us/app/id1424956516#version-6.1.60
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
