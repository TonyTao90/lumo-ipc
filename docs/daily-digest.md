# Lumo 每日阅读摘要 · 2026-12-31

计入数据 3104 条 = 官方 2571 + 吐槽 533（另有过期/无日期归档 1918 条在 data/archive.json，不计入总数）；基站专题子集 420 条（计入数据的子集，不相加）。
优先级分布：{'P0': 2, 'P1': 90, 'P2': 886, 'P3': 2126}。Codex 阅读顺序：manifest → 本摘要 → data/*.json 原始条目。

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
- **[P0·72] aosu｜功能更新** aosu · 5.12.40（2026-12-25，App Store US 版本历史）
  - 英文摘要：1. Added support for 2× MicroSD playback on more devices. 2. The app now remembers your mute setting across recording lists and playback, even after restarting the app. 3. Improved zoom controls and transitions between wide-angle and teleph…
  - 中文摘要：aosu：aosu · 5.12.40。1. 已添加支持 2× MicroSD 回放设备。 2. 设置录像回放， 之后 . 3. 优化变焦角度 …
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://apps.apple.com/us/app/id1577324124#version-5.12.40
- **[P1·72] eufy｜体验痛点** Setup the C35 a（2026-12-30，eufy 论坛）
  - 英文摘要：Setup the C35 as a winter Bird Bath Cam, now we wait for something to capture :heart_exclamation::grinning_face_with_smiling_eyes:
  - 中文摘要：eufy：设置/安装 C35。设置/安装 C35 Bird Bath Cam, 拍摄 :_::____:
  - 可能原因：配网/添加流程受阻，可能与入口层级深、基站与直连路径混淆、二维码/声波配网失败后无兜底有关。
  - 设计建议：添加入口明确区分“经基站添加/直连添加”，失败页按步骤定位卡点并给替代配网方式。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://community.eufy.com/t/setup-the-c35-a/5836160
- **[P1·72] Ring｜用户吐槽** Can't connect Ring Doorbell to new Sky Broadband WiFi（2026-12-30，Ring 社区 (en_GB)）
  - 英文摘要：Hi everyone, I can't connect my Ring Doorbell to our new Sky Broadband WiFi. The messages "Something went wrong. Unable to select device" and "Hmm, something went wrong. We had a problem adding this Ring device to your account. Please start…
  - 中文摘要：Ring 的用户吐槽条目，主题涉及用户吐槽、存储录像。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因（通用推断）：本地存储/回放限制与免订阅预期落差。
  - 设计建议：剩余天数与满盘策略明示。
  - 为什么重要：用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。 原文：https://community.ring.com/en_GB/conversations/feature-request-board/cant-connect-ring-doorbell-to-new-sky-broadband-wifi/6b35555b7b5df4bcc1f29740
- **[P1·71] Wyze｜基站专题** Release Notes & Firmware（2026-12-29，Wyze 帮助中心）
  - 英文摘要：Looking for the Wyze Cam v2 and Wyze Cam Pan webcam firmware? Download it here . Wyze App To update the Wyze app, go to the Google Play Store or the Apple App Store to download the update. Click here to learn more about updating the Wyze ap…
  - 中文摘要：Wyze 的基站专题条目，主题涉及AI增强、绑定基站、本地存储、安全日报、基站专题。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：更新日志按用户任务组织（新增/优化/修复），而不是按工程模块罗列，方便用户判断要不要更新。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.wyze.com/hc/en-us/articles/360024852172-Release-Notes-Firmware
- **[P1·68] Wyze｜体验痛点** Firmware Update - Released 12/29/2026（2026-12-29，Wyze 论坛）
  - 英文摘要：We are releasing new firmware for Wyze Cam Floodlight v2 today. Here are the release notes. Wyze Cam Floodlight v2: Version: 4.53.13.8788 What’s New: Improved face detection accuracy. Updated security certificates. I…
  - 中文摘要：Wyze：固件更新 - Released 12/29/2026。We 新固件 Wyze Cam 泛光灯 2 . Here 更新日志。 Wyze Cam 泛光灯 2: 版本 : 4.53.13.8788 What’ 新 : 优化检测 . 已更新安防 . …
  - 可能原因：更新后出现回归问题，可能与固件/App 版本不匹配或灰度范围过大有关。
  - 设计建议：更新前明示变更与影响范围，更新后异常提供一键回退与问题收集入口。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forums.wyze.com/t/firmware-update-released-12-29-2026/348881
- **[P1·68] Aqara｜体验痛点** G400 is probably the worst device I've owned（2026-12-30，Aqara 论坛）
  - 英文摘要：I’ve got a G400 that only works if I reboot it every day. I get notifications constantly (motion detected, doorbell ringing, etc) which is a good thing, but the video clips are almost never there. On the home screen in…
  - 中文摘要：Aqara：G400 设备 I've。’ G400 适用重启每 天。 通知 ( 移动检测到， 门铃 , ) 好 , 视频片段从不 . 首页 …
  - 可能原因：通知延迟或丢失，可能与系统省电策略、推送通道、基站到云端链路延迟有关。
  - 设计建议：通知设置页做送达自检并引导关闭系统省电限制，重要告警多通道兜底。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forum.aqara.com/t/g400-is-probably-the-worst-device-ive-owned/374877
- **[P1·67] Aqara｜发布会/展会** How to correctly use the gesture recognition function of Aqara cameras（2026-12-19，Aqara 论坛）
  - 英文摘要：At this year’s IFA, we demonstrated a scene where the G350 camera’s dynamic gesture recognition controls lighting adjustments. Many visitors were impressed. They were unaware that Aqara camera gesture recognition has adv…
  - 中文摘要：Aqara：如何识别 Aqara。年 ’ IFA, 场景 G350 摄像机 ’ 识别 . Many . They Aqara 摄像机识别 …
  - 可能原因（通用推断）：配网/添加流程受阻，失败归因不清。
  - 设计建议：区分基站添加与直连添加，失败按步骤定位。
  - 为什么重要：发布会/展会是新品与路线图集中释放的窗口，提前排期能抢到第一手对比素材。 原文：https://forum.aqara.com/t/how-to-correctly-use-the-gesture-recognition-function-of-aqara-cameras/371324
- **[P1·67] Aqara｜体验痛点** G410 lingerer detection not working（2026-12-29，Aqara 论坛）
  - 英文摘要：Hi , my G410 was going crazy last night lingerer detection kept going off thought it was because the batteries where low. Fitted new batteries and Lingerer not working at all now Any ideas ?
  - 中文摘要：Aqara：G410 检测无法工作。Hi， G410 检测低。 Fitted 新 Lingerer 无法工作 Any ?
  - 可能原因：夜视效果不达预期，可能与红外补光距离、玻璃反光、安装角度或全彩夜视光源不足有关。
  - 设计建议：安装引导里加入夜视预览与反光检测，夜视模式切换原因对用户可见。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forum.aqara.com/t/g410-lingerer-detection-not-working/374557
- **[P1·67] 乐橙 Imou｜用户吐槽** Dahua NVR4108HS-EI fan stuck on after firmware update Eng_PN_V5.001.....（2026-12-30，IPCamTalk）
  - 英文摘要：Hi everyone, After updating Dahua NVR4108HS-EI to firmware Eng_PN_V5.001.0000000.1.R.20261111, automatic fan control seems to be broken. The fan now runs continuously even at low temperatures. What I have already tried: Switching fan mode from Auto to Manual and back to Auto (did
  - 中文摘要：乐橙 Imou 的用户吐槽条目，主题涉及用户吐槽、固件更新后问题。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因：更新后出现回归问题，可能与固件/App 版本不匹配或灰度范围过大有关。
  - 设计建议：更新前明示变更与影响范围，更新后异常提供一键回退与问题收集入口。
  - 为什么重要：用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。 原文：https://ipcamtalk.com/threads/dahua-nvr4108hs-ei-fan-stuck-on-after-firmware-update-eng_pn_v5-001.87174/
- **[P1·64] SwitchBot｜功能更新** If I Don't Subscribe to the AI+ Service, Will SwitchBot AI Hub Store Events Categorized by Facial Recognition, Vehicles, or Animals?（2026-12-24，SwitchBot 帮助中心（专题搜索））
  - 英文摘要：Related Product: SwitchBot AI Hub Yes, even if you do not purchase the AI+ service, you can still view events classified by humans, vehicles, animals, and more in the AI Hub’s event log (requied firmware V2.8 or newer).
  - 中文摘要：SwitchBot 的功能更新条目，主题涉及AI增强、安全日报、基站、功能更新。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：基站台数口径（可连接≠可连续录像）与绑定关系要在添加流程中明示，扩容预期提前管理。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.switch-bot.com/hc/en-us/articles/46065198445591-If-I-Don-t-Subscribe-to-the-AI-Service-Will-SwitchBot-AI-Hub-Store-Events-Categorized-by-Facial-Recognition-Vehicles-or-Animals
- **[P1·63] Wyze｜订阅与价格** Keeps marking false events（2026-12-01，Wyze 论坛）
  - 英文摘要：Without subscription false events are frequent; user considers paying Cam Plus only for person filtering.
  - 中文摘要：Wyze 的订阅与价格条目，主题涉及AI增强、本地存储、订阅、订阅与价格。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因：订阅价值感与预期落差：核心功能被付费墙拦截，或套餐档位与摄像机数量不匹配。
  - 设计建议：付费墙前先让用户体验价值再谈价格；提供按台数细分的中间档位，取消路径透明不绕弯。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://forums.wyze.com/t/keeps-marking-false-events/348277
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
- **[P1·62] SwitchBot｜订阅与价格** What is AI+ service?（2026-12-28，SwitchBot 帮助中心）
  - 英文摘要：AI+ service is a paid subscription that enhances your AI Hub with a cloud-based AI model. It allows you to: View real-time descriptions of detected events and a daily report summarizing important events in the app. Set up multiple cameras w…
  - 中文摘要：SwitchBot：What AI+ 服务 ?。AI+ 服务付费订阅增强 AI 基站云端 AI 型号。 : View 实时文字描述检测到安全日报重要事件 . Set 多台摄像机 …
  - 设计启示：日报价值在信息密度与噪音控制，生成失败/无事件时要有体面的空状态，而不是空白或报错。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.switch-bot.com/hc/en-us/articles/46132036487831-What-is-AI-service
- **[P1·62] 综合论坛｜用户吐槽** Sorting my cameras and adding new（2026-12-30，IPCamTalk）
  - 英文摘要：I started into the camera game with 2 cameras, ones at the front door and one at the garage. I started with the 5442. Originally I was extra wide, then I realized I wasn't monitoring the yard and neighbors driveway. Couple that with the idea that while i can detect, I was not ide
  - 中文摘要：综合论坛：Sorting 新。摄像机 2 , 前门车库。 5442. Originally , 车道。 Couple ,
  - 可能原因（通用推断）：用户体验与预期存在落差，具体场景见英文原文。
  - 设计建议：同类反馈聚集时优先复现并公开处理进度。
  - 为什么重要：用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。 原文：https://ipcamtalk.com/threads/sorting-my-cameras-and-adding-new.86795/
- **[P1·62] 综合论坛｜用户吐槽** Empiretech NVR Firmware Documentation Missing（2026-12-30，IPCamTalk）
  - 英文摘要：Andy - I'm trying to download the firmware notes on your Support page for NVR8CH-8P-2AI, but clicking on the icon just takes me back to the main firmware page. It doesn't download anything. Do you have the release notes available?
  - 中文摘要：综合论坛：Empiretech NVR 录像机固件 Documentation。Andy - I'm 下载固件支持页面 NVR 录像机 8CH-8P-2AI, 图标固件页面。 下载 . Do 更新日志可用 ?
  - 可能原因：更新后出现回归问题，可能与固件/App 版本不匹配或灰度范围过大有关。
  - 设计建议：更新前明示变更与影响范围，更新后异常提供一键回退与问题收集入口。
  - 为什么重要：用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。 原文：https://ipcamtalk.com/threads/empiretech-nvr-firmware-documentation-missing.87160/
- **[P1·61] Swann｜基站专题** No Hard Drive or Hard Disk or microSD Found（2026-12-19，Swann 帮助中心）
  - 英文摘要：Applies to the listed products DVR4-4480G, DVR4-4480RN, DVR4-4480V, DVR4-4580G, DVR4-4580RN, DVR4-4580V, DVR4-4680, DVR4-4680RN, DVR4-4685, DVR4-4685RN, DVR4-4780V, DVR4-4980V, DVR4-5580, DVR4-5580G, DVR4-5580RN, DVR4-5680, DVR4-5680RN, DVR…
  - 中文摘要：Swann 的基站专题条目，主题涉及本地存储、基站专题。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://support.swann.com/hc/en-us/articles/21610403763481-No-Hard-Drive-or-Hard-Disk-or-microSD-Found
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
- **产品更新**：1950 条（P0/P1 1 条）
  - [P1] Ring Ring · 5.122.2（2026-12-28）https://apps.apple.com/us/app/id926252661#version-5.122.2
  - [P2] 米家 米家 · 11.11.202（2026-12-24）https://apps.apple.com/us/app/id957323480#version-11.11.202
  - [P2] ANNKE ANNKE VISION - General Guide of Watching Cameras on mobile phones by ANNKE VISION App (For New Users)（2026-12-24）https://help.annke.com/hc/en-us/articles/4404600368281-ANNKE-VISION-General-Guide-of-Watching-Cameras-on-mobile-phones-by-ANNKE-VISION-App-For-New-Users
- **功能更新**：166 条（P0/P1 8 条）
  - [P0] eufy eufy · 6.1.60（2026-12-26）https://apps.apple.com/us/app/id1424956516#version-6.1.60
  - [P0] aosu aosu · 5.12.40（2026-12-25）https://apps.apple.com/us/app/id1577324124#version-5.12.40
  - [P1] SwitchBot If I Don't Subscribe to the AI+ Service, Will SwitchBot AI Hub Store Events Categorized by Facial Recognition, Vehicles, or Animals?（2026-12-24）https://support.switch-bot.com/hc/en-us/articles/46065198445591-If-I-Don-t-Subscribe-to-the-AI-Service-Will-SwitchBot-AI-Hub-Store-Events-Categorized-by-Facial-Recognition-Vehicles-or-Animals
- **官方博客**：154 条（P0/P1 0 条）
  - [P3] Reolink Ai security cameras guide（2026-07-16）https://reolink.com/blog/ai-security-cameras-guide
  - [P3] Arlo Arlo adopts new stock repurchase program（2026-10-28）https://us.arlo.com/blogs/news/arlo-adopts-new-stock-repurchase-program
  - [P3] Arlo Arlo delivers personalization to front doors everywhere with new video doorbells available in four colorways（2026-11-11）https://us.arlo.com/blogs/news/arlo-delivers-personalization-to-front-doors-everywhere-with-new-video-doorbells-available-in-four-colorways
- **发布会/展会**：2 条（P0/P1 1 条）
  - [P1] Aqara How to correctly use the gesture recognition function of Aqara cameras（2026-12-19）https://forum.aqara.com/t/how-to-correctly-use-the-gesture-recognition-function-of-aqara-cameras/371324
  - [P3] Tapo From wi fi 7 to ai 5 must see innovations from tp link at ces 2025（2026-12-09）https://www.tapo.com/us/blog/from-wi-fi-7-to-ai-5-must-see-innovations-from-tp-link-at-ces-2025
- **体验痛点**：143 条（P0/P1 22 条）
  - [P1] eufy Setup the C35 a（2026-12-30）https://community.eufy.com/t/setup-the-c35-a/5836160
  - [P1] Wyze Firmware Update - Released 12/29/2026（2026-12-29）https://forums.wyze.com/t/firmware-update-released-12-29-2026/348881
  - [P1] eufy I have my camer（2026-12-29）https://community.eufy.com/t/i-have-my-camer/5836044
- **用户吐槽**：379 条（P0/P1 50 条）
  - [P1] Ring Can't connect Ring Doorbell to new Sky Broadband WiFi（2026-12-30）https://community.ring.com/en_GB/conversations/feature-request-board/cant-connect-ring-doorbell-to-new-sky-broadband-wifi/6b35555b7b5df4bcc1f29740
  - [P1] eufy What's the Best Way to Save and Keep a Copy of Eufy Camera Videos?（2026-12-30）https://community.eufy.com/t/whats-the-best-way-to-save-and-keep-a-copy-of-eufy-camera-videos/5836179
  - [P1] eufy Random files ke（2026-12-30）https://community.eufy.com/t/random-files-ke/5836155
- **基站专题**：159 条（P0/P1 7 条）
  - [P1] eufy Need help on how to add cameras to my app only shows my NVR and I have no cameras showing （2026-12-21）https://community.eufy.com/t/need-help-on-ho/5835163
  - [P1] Wyze Release Notes & Firmware（2026-12-29）https://support.wyze.com/hc/en-us/articles/360024852172-Release-Notes-Firmware
  - [P2] eufy You don't strictly need an SD card in the eufyCam C37 if you connect it to a compatible eu（2026-09-21）https://community.eufy.com/t/small-bird-whic/5822682
- **隐私安全**：12 条（P0/P1 1 条）
  - [P1] SwitchBot How do I control and schedule devices by voice?（2026-12-29）https://support.switch-bot.com/hc/en-us/articles/45118738195095-How-do-I-control-and-schedule-devices-by-voice
  - [P2] ANNKE Annke Vision-How to find the verification code/encryption password for standalone camera without recorder.（2026-12-21）https://help.annke.com/hc/en-us/articles/48278247682969-Annke-Vision-How-to-find-the-verification-code-encryption-password-for-standalone-camera-without-recorder
  - [P2] Swann How can I tell if some other person is logged into my cameras（2026-12-29）https://support.swann.com/hc/en-us/articles/52947035083673-How-can-I-tell-if-some-other-person-is-logged-into-my-cameras
- **订阅与价格**：70 条（P0/P1 2 条）
  - [P1] Wyze Keeps marking false events（2026-12-01）https://forums.wyze.com/t/keeps-marking-false-events/348277
  - [P1] SwitchBot What is AI+ service?（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/46132036487831-What-is-AI-service
  - [P2] Wyze Bulb Cam and Motion Capture at night（2026-12-05）https://forums.wyze.com/t/bulb-cam-and-motion-capture-at-night/348416
- **行业动态**：60 条（P0/P1 0 条）
  - [P2] SwitchBot SwitchBot Hub 3 / Hub 4 Matter Setup (iOS)（2026-12-30）https://support.switch-bot.com/hc/en-us/articles/28615495530519-SwitchBot-Hub-3-Hub-4-Matter-Setup-iOS
  - [P2] SwitchBot Differences Between Hub Mini, Hub 2, Hub Mini Matter Enabled, Hub 3 and Hub 4（2026-12-26）https://support.switch-bot.com/hc/en-us/articles/13569889726743-Differences-Between-Hub-Mini-Hub-2-Hub-Mini-Matter-Enabled-Hub-3-and-Hub-4
  - [P2] SwitchBot What should I do when the SwitchBot Bluetooth devices disconnects from SwitchBot Hubs?（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/7131887006231-What-should-I-do-when-the-SwitchBot-Bluetooth-devices-disconnects-from-SwitchBot-Hubs

## 痛点升温（近30天 vs 前30天，按问题类型）

- **检测误报/漏报**：近30天 26 条（前30天 6，变化 +20），主要品牌 {'Aqara': 12, 'Wyze': 8, 'eufy': 5, 'aosu': 1}
- **配网/添加设备**：近30天 19 条（前30天 9，变化 +10），主要品牌 {'Aqara': 7, 'eufy': 3, 'aosu': 3, 'Wyze': 3, 'ANNKE': 1}
- **存储录像**：近30天 14 条（前30天 4，变化 +10），主要品牌 {'Aqara': 5, 'eufy': 4, 'aosu': 3, 'Ring': 1, 'ANNKE': 1}
- **固件更新后问题**：近30天 11 条（前30天 2，变化 +9），主要品牌 {'Wyze': 7, 'Aqara': 2, '乐橙 Imou': 1, '综合论坛': 1}
- **夜视画质**：近30天 11 条（前30天 2，变化 +9），主要品牌 {'eufy': 8, 'Aqara': 1, 'Wyze': 1, 'aosu': 1}
- **离线断连**：近30天 11 条（前30天 2，变化 +9），主要品牌 {'Aqara': 4, 'Wyze': 4, 'Ring': 3}
- **通知提醒问题**：近30天 10 条（前30天 1，变化 +9），主要品牌 {'Aqara': 3, 'eufy': 2, 'Wyze': 2, 'aosu': 2, 'Ring': 1}
- **在线但看不到画面**：近30天 7 条（前30天 0，变化 +7），主要品牌 {'Aqara': 3, 'Wyze': 3, 'Ring': 1}

## 基站专题动态

专题共 420 条，近30天 240 条；分布 {'AI增强': 205, '本地存储': 215, '安全日报': 17, '从基站添加摄像机': 12, '绑定基站': 15, '跨镜追踪': 1}。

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
