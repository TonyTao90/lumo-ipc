# Lumo 每日阅读摘要 · 2026-12-28

计入数据 3662 条 = 官方 3092 + 吐槽 570（另有过期/无日期归档 2213 条在 data/archive.json，不计入总数）；基站专题子集 398 条（计入数据的子集，不相加）。
优先级分布：{'P1': 67, 'P0': 1, 'P2': 1516, 'P3': 2078}。Codex 阅读顺序：manifest → 本摘要 → data/*.json 原始条目。

## 今日必读（P0/P1，品牌限流 Top 20）

- **[P1·85] Ring｜基站专题** Ring doorbell gen2 and EE smart hub 7 router connectivity（2026-12-27，Ring 社区 (en_GB)）
  - 英文摘要：I’ve had my ring doorbell gen2 battery powered for about 3 years. No issues. It’s located next to the router pretty much as router is in the doorway. Recently got a new EE smart hub 7 router and everything in my house connects bar the ring…
  - 中文摘要：Ring：响铃门铃 2 EE 智能基站 7 路由器连接。’ 响铃门铃 2 电池供电 3 . No . ’ 下一步路由器路由器 . Recently 新 EE 智能基站 7 路由器住宅响铃 …
  - 可能原因：基站相关体验问题，可能与绑定关系不透明、台数口径不清或基站离线时整套设备不可用有关。
  - 设计建议：基站页明示已绑台数/上限与每台状态，基站离线时摄像机降级策略对用户可见。
  - 为什么重要：绑定基站是整套系统的第一印象，失败归因是否清楚决定退货率与客服量。 原文：https://community.ring.com/en_GB/conversations/ring-video-doorbells/ring-doorbell-gen2-and-ee-smart-hub-7-router-connectivity/6b314fc3b27ae2e789a6202e
- **[P1·74] eufy｜基站专题** Need help on ho（2026-12-21，eufy 论坛）
  - 英文摘要：Need help on how to add cameras to my app only shows my NVR and I have no cameras showing up
  - 中文摘要：eufy：需要帮助。需要帮助如何 NVR 录像机
  - 可能原因：配网/添加流程受阻，可能与入口层级深、基站与直连路径混淆、二维码/声波配网失败后无兜底有关。
  - 设计建议：添加入口明确区分“经基站添加/直连添加”，失败页按步骤定位卡点并给替代配网方式。
  - 为什么重要：从基站加机的入口与台数口径，决定扩容体验是否顺畅、预期是否被管理好。 原文：https://community.eufy.com/t/need-help-on-ho/5835163
- **[P0·72] eufy｜基站专题** Anker eufy · 6.1.60（2026-12-26，App Store US）
  - 英文摘要：· Refreshed AI assistant welcome page on select devices · Data usage reminder before video on mobile networks · Custom welcome light duration on some devices · Alerts when a doorbell SD card is added or removed · Better no-go zone and carpe…
  - 中文摘要：eufy App 6.1.60 更新：部分设备刷新 AI 助手欢迎页；移动网络看视频前增加流量提醒；部分设备可自定义迎宾灯时长；门铃 SD 卡插入/移除时给出提醒；优化禁区与地毯区域检测（原文摘录在此截断，余项见英文原文）。
  - 设计启示：流量提醒与 SD 卡插拔提醒都是“事前/事中告知”型设计，把用户容易踩坑的时刻前置提醒，比事后报错更省客服与差评；迎宾灯时长自定义则说明氛围类参数也要给用户控制权。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://apps.apple.com/us/app/anker-eufy/id1424956516?uo=4
- **[P1·70] aosu｜基站专题** Aosu · 5.12.40（2026-12-25，App Store US）
  - 英文摘要：1. Added support for 2× MicroSD playback on more devices. 2. The app now remembers your mute setting across recording lists and playback, even after restarting the app. 3. Improved zoom controls and transitions between wide-angle and teleph…
  - 中文摘要：aosu：Aosu · 5.12.40。1. 已添加支持 2× MicroSD 回放设备。 2. 设置录像回放， 之后 . 3. 优化变焦角度 …
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://apps.apple.com/us/app/aosu/id1577324124?uo=4
- **[P1·69] Aqara｜体验痛点** FP300 in Garage（2026-12-27，Aqara 论坛）
  - 英文摘要：Anyone uses FP300 in their garage with parked cars? Wondering how the presence detection works with static parked cars in the garage. Any false positives? Was hoping to use these to automate some garage lights.
  - 中文摘要：Aqara：FP300 车库。有人 FP300 车库 ? Wondering 检测适用车库。 Any ? Was 车库灯光
  - 可能原因：检测准确性与预期落差，可能与灵敏度/区域设置或 AI 分类能力有关。
  - 设计建议：检测设置给出现场测试与误报/漏报反馈闭环，让用户能自己调准。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forum.aqara.com/t/fp300-in-garage/373924
- **[P1·67] Aqara｜用户吐槽** Camera G350 tracking and face recognition issues（2026-12-26，Aqara 论坛）
  - 英文摘要：Hello Since latest firmware updates i’ve issues for tracking person with my g350 camera and even the face recognition seems does’nt works. Everything is checked for porpouse but isn’t working Please help
  - 中文摘要：Aqara：摄像机 G350 追踪人脸识别。Hello Since 固件更新 ’ 追踪人 350 摄像机人脸识别 ’ 适用。 Everything ’ 请帮助
  - 可能原因：更新后出现回归问题，可能与固件/App 版本不匹配或灰度范围过大有关。
  - 设计建议：更新前明示变更与影响范围，更新后异常提供一键回退与问题收集入口。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://forum.aqara.com/t/camera-g350-tracking-and-face-recognition-issues/373554
- **[P1·67] Aqara｜体验痛点** Could camera events show why a clip wasn’t saved?（2026-12-27，Aqara 论坛）
  - 英文摘要：If a camera sends a motion alert and there is no clip to play, it can be hard to tell what to check first. Could the event details show the recording outcome for each enabled destination? For example, an event could show that recording was off for that schedule, that the camera c
  - 中文摘要：Aqara：Could 摄像机片段 ’ ?。摄像机移动提醒片段 , 困难检查第一。 Could 录像 ? 例如， 录像定时计划， 摄像机
  - 可能原因：通知延迟或丢失，可能与系统省电策略、推送通道、基站到云端链路延迟有关。
  - 设计建议：通知设置页做送达自检并引导关闭系统省电限制，重要告警多通道兜底。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forum.aqara.com/t/could-camera-events-show-why-a-clip-wasn-t-saved/373750
- **[P1·66] eufy｜用户吐槽** Eufy C35 Cam keeps telling me to format the SD CARD（2026-12-21，eufy 论坛）
  - 英文摘要：Mine was purchased new, and so was the PNY Pro Elite High Endurance microSDXC flash card 256 GB. I don’t have Homebase. Installed outside with the solar panel and formatted the SD card in the app. Installed 2 weeks ago, and every few days I receive an alert asking me to " format
  - 中文摘要：eufy：Eufy C35 Cam 格式化 SD 卡。Mine 新， PNY Pro Elite 高 Endurance 256 GB. ’ HomeBase 基站。 安装太阳能板 SD 卡 . 安装 2 , 每天 提醒 " 格式化
  - 可能原因：本地存储体验落差，可能与卡速/容量不足、满盘停止写入、回放受同网络限制或格式化提示反复出现有关；基站相关体验问题，可能与绑定关系不透明、台数口径不清或基站离线时整套设备不可用有关。
  - 设计建议：存储页明示剩余天数与满盘策略，格式化等破坏性操作给出原因与备份引导。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://community.eufy.com/t/eufy-c35-cam-keeps-telling-me-to-format-the-sd-card/5835194
- **[P1·66] SwitchBot｜订阅与价格** What is AI+ service?（2026-12-28，SwitchBot 帮助中心）
  - 英文摘要：AI+ service is a paid subscription that enhances your AI Hub with a cloud-based AI model. It allows you to: View real-time descriptions of detected events and a daily report summarizing important events in the app. Set up multiple cameras w…
  - 中文摘要：SwitchBot：What AI+ 服务 ?。AI+ 服务付费订阅增强 AI 基站云端 AI 型号。 : View 实时文字描述检测到安全日报重要事件 . Set 多台摄像机 …
  - 设计启示：日报价值在信息密度与噪音控制，生成失败/无事件时要有体面的空状态，而不是空白或报错。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.switch-bot.com/hc/en-us/articles/46132036487831-What-is-AI-service
- **[P1·65] Swann｜功能更新** NVR-EliteX™ series（2026-12-28，Swann 帮助中心）
  - 英文摘要：The Swann EliteX™ is a 24/7 wired security system designed for comprehensive property surveillance. Its key feature is proactive crime prevention, combining 6K/12MP video, smart AI detection, spotlights, and sirens to deter intruders. Choos…
  - 中文摘要：Swann：NVR 录像机 -EliteX™ 系列。Swann EliteX™ 24/7 有线安防系统设计房产监控。 功能主动犯罪预防， 结合 6K/12MP 视频， 智能 AI 检测， , 震慑入侵者。 …
  - 设计启示：AI 功能要给出判断依据与纠错入口，误报率比功能清单更决定价值感。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.swann.com/hc/en-us/articles/52162802091929-NVR-EliteX-series
- **[P1·64] Wyze｜用户吐槽** Son Upgraded my Wyze to the Wyze Battery Cam Pro（2026-12-27，Wyze 论坛）
  - 英文摘要：Battery life is very poor! I need to recharge the rechargeable batteries every 24 hrs or less. So frustrated with the Camera. Changed the settings to only capture from sidewalk to house but battery still drains. Missing a couple hours of activity a day because of the batteries.
  - 中文摘要：Wyze：Son 升级 Wyze Wyze 电池 Cam Pro。续航很差 ! 需要可充电每 24 . 沮丧摄像机。 已变化设置拍摄人行道住宅电池 . 小时活动天 .
  - 可能原因：续航远低于预期，可能与检测灵敏度过高、频繁唤醒或信号弱导致反复重连有关。
  - 设计建议：电量页给出“耗电归因”（唤醒次数/信号强度），并在配网时预估续航、引导调低灵敏度或改善安装位置。
  - 为什么重要：用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。 原文：https://forums.wyze.com/t/son-upgraded-my-wyze-to-the-wyze-battery-cam-pro/348851
- **[P1·63] Wyze｜订阅与价格** Keeps marking false events（2026-12-01，Wyze 论坛）
  - 英文摘要：Without subscription false events are frequent; user considers paying Cam Plus only for person filtering.
  - 中文摘要：Wyze 的订阅与价格条目，主题涉及AI增强、本地存储、订阅、订阅与价格。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因：订阅价值感与预期落差：核心功能被付费墙拦截，或套餐档位与摄像机数量不匹配。
  - 设计建议：付费墙前先让用户体验价值再谈价格；提供按台数细分的中间档位，取消路径透明不绕弯。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://forums.wyze.com/t/keeps-marking-false-events/348277
- **[P1·63] Wyze｜订阅与价格** Constant nickel-and-diming（2026-12-20，Wyze 论坛（专题搜索））
  - 英文摘要：Getting really tired of the constant nickel-and-diming I’ve stuck with Wyze because the hardware value used to be hard to beat, but lately the constant nickel-and-diming is wearing thin. Between subscription prompts, paywalled features, and basic playback/thumbnail hiccups on mul
  - 中文摘要：Wyze 的订阅与价格条目，主题涉及本地存储、订阅、订阅与价格。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因：订阅价值感与预期落差：核心功能被付费墙拦截，或套餐档位与摄像机数量不匹配；回放/加载卡顿，可能与本地存储读取、网络带宽、基站性能或云端转码延迟有关。
  - 设计建议：付费墙前先让用户体验价值再谈价格；提供按台数细分的中间档位，取消路径透明不绕弯。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://forums.wyze.com/t/constant-nickel-and-diming/348735
- **[P1·63] aosu｜体验痛点** Need app for PC and Laptop（2026-12-27，aosu 论坛）
  - 英文摘要：Using just on the phone does not cut it. I have 30 cameras installed in and around the apartment building. It is a pain to even try to look at them on the phone. Most times when you click on to open a camera to see the footage it says camera is offline. Or you will notice phone w
  - 中文摘要：aosu：需要 PC Laptop。使用手机 . 30 安装公寓楼。 麻烦查看手机。 Most 点击打开摄像机摄像机离线。 通知手机
  - 可能原因：设备频繁离线，可能与 Wi-Fi 信号弱、基站距离/遮挡、固件或云端服务波动有关；多摄像机用户缺少大屏管理端，手机逐台查看效率低。
  - 设计建议：离线状态给出可行动的归因（信号弱/基站离线/云端异常）和自愈进度，而不是只显示“离线”。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://community.aosulife.com/t/need-app-for-pc-and-laptop/7314
- **[P1·63] Lorex｜功能更新** 4k ultra hd security system with six 4k 8mp active deterrence cameras featuring smart motion detection face recognition and smart home voice control（2026-12-28，Lorex 官网/帮助）
  - 英文摘要：Equip your property with this six-camera 4K Ultra HD Active Deterrence security system from Lorex. Featuring exceptionally sharp and detailed 4K resolution recording, Color Night Vision, and 105° wide angle lenses, the cameras included here ensure top quality security video aroun
  - 中文摘要：Lorex：4 Ultra 安防系统 4 8 主动威慑智能移动侦测人脸识别智能家居语音控制。Equip 房产摄像机 4K Ultra HD 主动威慑安防系统 Lorex. Featuring 锐利 4K 分辨率录像， 全彩夜视， 105° 广角 , 确保顶部画质安防视频
  - 设计启示：关注功能入口层级与付费墙位置，这是用户感知差异的主战场。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://www.lorex.com/products/4k-ultra-hd-security-system-with-six-4k-8mp-active-deterrence-cameras-featuring-smart-motion-detection-face-recognition-and-smart-home-voice-control
- **[P1·63] Lorex｜功能更新** 2k wi fi video doorbell with person detection wired（2026-12-28，Lorex 官网/帮助）
  - 英文摘要：Speak to a sales agent regarding this product. Mon - Fri: 8:00 am - 8:00 pm EST Sat - Sun: 9:00 am - 6:00 pm EST With impressive 2K resolution you will have clear video quality.
  - 中文摘要：Lorex：2 可视门铃人形检测有线。联系销售顾问关于产品。 Mon - Fri: 8:00 - 8:00 EST Sat - Sun: 9:00 - 6:00 EST 2K 分辨率清晰视频画质
  - 设计启示：关注功能入口层级与付费墙位置，这是用户感知差异的主战场。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://www.lorex.com/products/2k-wi-fi-video-doorbell-with-person-detection-wired
- **[P1·62] Arlo｜产品更新** Ms1001 100nas（2026-12-27，Arlo 产品页）
  - 英文摘要：The first security sensor with 8 detection functions in one compact design gives you ultimate flexibility to place anywhere inside your home for better protection. Get notified when a door is opened or closed, when motion is detected in your home, or even when a water leak is det
  - 中文摘要：Arlo：Ms1001 100 NAS 存储。第一安防传感器 8 检测设计优化防护。 Get 门 , 移动检测到 ,
  - 设计启示：对照改版前后交互变化，判断竞品在补哪类短板。
  - 为什么重要：版本/固件变化能看出竞品在补什么短板、改什么交互，适合做改版前后对比。 原文：https://us.arlo.com/products/ms1001-100nas
- **[P1·62] ANNKE｜功能更新** Annke Vision -- How to Setup the 24 Hours Recording? (AI Detection DVR)（2026-12-28，ANNKE 帮助中心）
  - 英文摘要：Applies to: DW81KD/DW61LD/DW41JD/S500/S300/FC200 Purpose: The article will introduce how to continuous recording. Please note that this instruction only works for the AI Detection DVR. Before you start the setting: Kindly please confirm tha…
  - 中文摘要：ANNKE：Annke Vision -- 如何设置/安装 24 小时录像 ? ( AI 检测 DVR 录像机 )。Applies : DW81KD/DW61LD/DW41JD/S500/S300/FC200 目的 : 介绍如何全天连续录像。 请注意说明适用 AI 检测 DVR 录像机。 之前设置 : Kindly 请确认 …
  - 设计启示：AI 功能要给出判断依据与纠错入口，误报率比功能清单更决定价值感。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://help.annke.com/hc/en-us/articles/19364841620377-Annke-Vision-How-to-Setup-the-24-Hours-Recording-AI-Detection-DVR
- **[P1·61] Lorex｜基站专题** Security Camera Storage Hdd Microsd（2026-12-27，Lorex 官网/帮助（专题））
  - 英文摘要：Extend your recording time and ensure reliable, secure, and private local footage storage with surveillance-grade hard drives and microSD cards.
  - 中文摘要：Lorex：安防摄像机存储 Hdd Microsd。Extend 录像确保 , , 存储监控 - 困难 .
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://www.lorex.com/collections/security-camera-storage-hdd-microsd
- **[P1·60] Arlo｜产品发布** Arlo debuts essential solar security camera designed for year round low maintenance protection（2026-09-29，Arlo 官方新闻/文章）
  - 英文摘要：Powerful protection with an Integrated Solar Panel and Category-Leading Battery that Deliver up to Six Months of Power Even Without Sunlight CARLSBAD, Calif. — September 29, 2026 — Arlo Technologies, Inc. (NYSE: ARLO), a leading smart home security brand, today introduced the Ess
  - 中文摘要：Arlo 的产品发布条目，主题涉及产品发布。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：记录其定位、价格带与基站/订阅绑定方式，更新竞品矩阵。
  - 为什么重要：新品定义与定位信号：看它主打什么场景、砍掉什么、基站/订阅如何绑定，直接影响竞品矩阵。 原文：https://us.arlo.com/blogs/news/arlo-debuts-essential-solar-security-camera-designed-for-year-round-low-maintenance-protection

## 按类别分组

- **产品发布**：9 条（P0/P1 2 条）
  - [P1] Arlo Arlo debuts essential solar security camera designed for year round low maintenance protection（2026-09-29）https://us.arlo.com/blogs/news/arlo-debuts-essential-solar-security-camera-designed-for-year-round-low-maintenance-protection
  - [P1] Ring Ring announces smart lock expands 4k camera lineup and introduces new pan tilt 2k indoor camera（2026-10-10）https://ring.com/blog/products-innovation/ring-announces-smart-lock-expands-4k-camera-lineup-and-introduces-new-pan-tilt-2k-indoor-camera
  - [P2] Ring Introducing the ring dome cam 4k affordable professional security built for businesses of all sizes（2026-09-02）https://ring.com/blog/products-innovation/introducing-the-ring-dome-cam-4k-affordable-professional-security-built-for-businesses-of-all-sizes
- **产品更新**：2298 条（P0/P1 1 条）
  - [P1] Arlo Ms1001 100nas（2026-12-27）https://us.arlo.com/products/ms1001-100nas
  - [P2] 乐橙 Imou Imou Life · 10.10.2（2026-12-21）https://apps.apple.com/us/app/imou-life/id1071165451?uo=4
  - [P2] Ring Ring - Always Home · 5.122.0（2026-12-21）https://apps.apple.com/us/app/ring-always-home/id926252661?uo=4
- **功能更新**：175 条（P0/P1 10 条）
  - [P1] Swann NVR-EliteX™ series（2026-12-28）https://support.swann.com/hc/en-us/articles/52162802091929-NVR-EliteX-series
  - [P1] Lorex 4k ultra hd security system with six 4k 8mp active deterrence cameras featuring smart motion detection face recognition and smart home voice control（2026-12-28）https://www.lorex.com/products/4k-ultra-hd-security-system-with-six-4k-8mp-active-deterrence-cameras-featuring-smart-motion-detection-face-recognition-and-smart-home-voice-control
  - [P1] Lorex 2k wi fi video doorbell with person detection wired（2026-12-28）https://www.lorex.com/products/2k-wi-fi-video-doorbell-with-person-detection-wired
- **官方博客**：269 条（P0/P1 0 条）
  - [P2] Reolink Apple tv als steuerzentrale（2026-12-23）https://reolink.com/blog/apple-tv-als-steuerzentrale
  - [P2] Tapo Tapo sd card playback issues fix video playback problems on your camera（2026-12-23）https://www.tapo.com/us/faqs/tapo-sd-card-playback-issues-fix-video-playback-problems-on-your-camera
  - [P2] Arlo Arlo adopts new stock repurchase program（2026-10-28）https://us.arlo.com/blogs/news/arlo-adopts-new-stock-repurchase-program
- **发布会/展会**：3 条（P0/P1 1 条）
  - [P1] Aqara How to correctly use the gesture recognition function of Aqara cameras（2026-12-19）https://forum.aqara.com/t/how-to-correctly-use-the-gesture-recognition-function-of-aqara-cameras/371324
  - [P2] Aqara Welcome to the Gold Mine — Aqara, AI, Smart Home Engineering and Looking Ahead to CES 2027（2026-12-12）https://forum.aqara.com/t/welcome-to-the-gold-mine-aqara-ai-smart-home-engineering-and-looking-ahead-to-ces-2027/369100
  - [P2] Tapo From wi fi 7 to ai 5 must see innovations from tp link at ces 2025（2026-12-09）https://www.tapo.com/us/blog/from-wi-fi-7-to-ai-5-must-see-innovations-from-tp-link-at-ces-2025
- **体验痛点**：152 条（P0/P1 15 条）
  - [P1] Aqara FP300 in Garage（2026-12-27）https://forum.aqara.com/t/fp300-in-garage/373924
  - [P1] Aqara Could camera events show why a clip wasn’t saved?（2026-12-27）https://forum.aqara.com/t/could-camera-events-show-why-a-clip-wasn-t-saved/373750
  - [P1] Aqara New Feature Suggestion for G400（2026-12-21）https://forum.aqara.com/t/new-feature-suggestion-for-g400/372151
- **用户吐槽**：395 条（P0/P1 17 条）
  - [P1] Aqara Camera G350 tracking and face recognition issues（2026-12-26）https://forum.aqara.com/t/camera-g350-tracking-and-face-recognition-issues/373554
  - [P1] eufy Eufy C35 Cam keeps telling me to format the SD CARD（2026-12-21）https://community.eufy.com/t/eufy-c35-cam-keeps-telling-me-to-format-the-sd-card/5835194
  - [P1] eufy My Eufy C35 Cam keeps asking to format SD card ?（2026-12-22）https://community.eufy.com/t/my-eufy-c35-cam-keeps-asking-to-format-sd-card/5835353
- **基站专题**：154 条（P0/P1 15 条）
  - [P1] Ring Ring doorbell gen2 and EE smart hub 7 router connectivity（2026-12-27）https://community.ring.com/en_GB/conversations/ring-video-doorbells/ring-doorbell-gen2-and-ee-smart-hub-7-router-connectivity/6b314fc3b27ae2e789a6202e
  - [P1] eufy Need help on ho（2026-12-21）https://community.eufy.com/t/need-help-on-ho/5835163
  - [P0] eufy Anker eufy · 6.1.60（2026-12-26）https://apps.apple.com/us/app/anker-eufy/id1424956516?uo=4
- **隐私安全**：21 条（P0/P1 2 条）
  - [P1] eufy S4 doorbell camera 2 issues（2026-12-22）https://community.eufy.com/t/s4-doorbell-camera-2-issues/5835339
  - [P2] Aqara Aqara camera setup tutorial/explanation (for beginners). Part 3 : "Function Settings" (Cloud Storage, Local Storage, NAS Storage)（2026-09-16）https://forum.aqara.com/t/aqara-camera-setup-tutorial-explanation-for-beginners-part-3-function-settings-cloud-storage-local-storage-nas-storage/335834
  - [P1] Reolink Home hub mini（2026-12-25）https://reolink.com/ae/product/home-hub-mini/
- **订阅与价格**：94 条（P0/P1 5 条）
  - [P1] SwitchBot What is AI+ service?（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/46132036487831-What-is-AI-service
  - [P1] Wyze Keeps marking false events（2026-12-01）https://forums.wyze.com/t/keeps-marking-false-events/348277
  - [P1] Wyze Constant nickel-and-diming（2026-12-20）https://forums.wyze.com/t/constant-nickel-and-diming/348735
- **行业动态**：92 条（P0/P1 0 条）
  - [P2] SwitchBot SwitchBot Hub 2 Matter Setup (iOS)（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/35214812208023-SwitchBot-Hub-2-Matter-Setup-iOS
  - [P2] SwitchBot What should I do when the SwitchBot Bluetooth devices disconnects from SwitchBot Hubs?（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/7131887006231-What-should-I-do-when-the-SwitchBot-Bluetooth-devices-disconnects-from-SwitchBot-Hubs
  - [P2] SwitchBot Use SwitchBot Universal Remote to Control Your Homekit/Matter Devices（2026-12-27）https://support.switch-bot.com/hc/en-us/articles/25822043912727-Use-SwitchBot-Universal-Remote-to-Control-Your-Homekit-Matter-Devices

## 痛点升温（近30天 vs 前30天，按问题类型）

- **检测误报/漏报**：近30天 21 条（前30天 9，变化 +12），主要品牌 {'Aqara': 8, 'Wyze': 7, 'eufy': 5, 'aosu': 1}
- **配网/添加设备**：近30天 19 条（前30天 8，变化 +11），主要品牌 {'Aqara': 6, 'Wyze': 5, 'eufy': 4, 'aosu': 3, 'Ring': 1}
- **通知提醒问题**：近30天 12 条（前30天 1，变化 +11），主要品牌 {'eufy': 4, 'Aqara': 3, 'Wyze': 2, 'aosu': 2, 'Ring': 1}
- **存储录像**：近30天 17 条（前30天 7，变化 +10），主要品牌 {'eufy': 5, 'Aqara': 5, 'ANNKE': 3, 'aosu': 3, '综合论坛': 1}
- **离线断连**：近30天 12 条（前30天 2，变化 +10），主要品牌 {'Wyze': 4, 'Ring': 3, 'Aqara': 3, 'eufy': 1, '综合论坛': 1}
- **夜视画质**：近30天 11 条（前30天 2，变化 +9），主要品牌 {'eufy': 8, 'Aqara': 1, 'Wyze': 1, 'aosu': 1}
- **在线但看不到画面**：近30天 8 条（前30天 0，变化 +8），主要品牌 {'Aqara': 3, 'Wyze': 3, 'eufy': 1, 'Ring': 1}
- **固件更新后问题**：近30天 10 条（前30天 3，变化 +7），主要品牌 {'Wyze': 8, 'Aqara': 1, '乐橙 Imou': 1}

## 基站专题动态

专题共 398 条，近30天 159 条；分布 {'绑定基站': 20, '从基站添加摄像机': 17, '本地存储': 208, 'AI增强': 175, '安全日报': 15, '跨镜追踪': 2}。

- [P1] Ring 绑定基站 Ring doorbell gen2 and EE smart hub 7 router connectivity https://community.ring.com/en_GB/conversations/ring-video-doorbells/ring-doorbell-gen2-and-ee-smart-hub-7-router-connectivity/6b314fc3b27ae2e789a6202e
- [P1] eufy 从基站添加摄像机 Need help on ho https://community.eufy.com/t/need-help-on-ho/5835163
- [P0] eufy 本地存储 Anker eufy · 6.1.60 https://apps.apple.com/us/app/anker-eufy/id1424956516?uo=4
- [P1] aosu 本地存储 Aosu · 5.12.40 https://apps.apple.com/us/app/aosu/id1577324124?uo=4
- [P1] Aqara AI增强 Camera G350 tracking and face recognition issues https://forum.aqara.com/t/camera-g350-tracking-and-face-recognition-issues/373554

## 即将到来的发布会/展会

- **CES 2027**：2027-01-06 ~ 2027-01-09，Las Vegas。展会 1月6-9日；媒体日 1月4-5日（品牌发布会集中期，IPC/智能家居新品重点窗口）。日期经 CTA 公布信息核验（2026-12-28 查）。 来源：https://www.theshortcut.com/p/ces
- **ISC 2027（原 ISC West）**：2027-04-05 ~ 2027-04-09，The Venetian Expo, Las Vegas。安防行业展，展厅 4月7-9日；摄像机/门禁/报警厂商集中发布。SIA 官方公布日期。 来源：https://www.securityindustry.org/2026/04/20/sia-and-isc-open-call-for-proposals-for-isc-east-2026-and-isc-west-2027/
- **IFA Berlin 2027**：2027-09-03 ~ 2027-09-07，Messe Berlin。消费电子展，智能家居/安防新品窗口。IFA 官网公布日期。 来源：https://www.ifa-berlin.com/faq
- 持续监控源：CES 官网 ces.tech（CTA）；IFA Berlin 官网 ifa-berlin.com；MWC 官网 mwcbarcelona.com；ISC 官网 iscevents.com（原 ISC West）；CPSE 安博会官网；各品牌 newsroom/press/blog RSS 与 sitemap

---
本摘要只含计入数据（<=180天或已核验未来展会）；过期/无日期条目在 data/archive.json，不计入总数、不进今日必读。优先级为规则评分（见 docs/DATA_CONTRACT.md）；英文摘录为原文引用，其下中文摘要/可能原因/设计建议为 Muse 数据层分析（analysis_source 标明 curated/glossary_rule/template，规则生成不是人工翻译，可能原因为推断）；兜底图 image_type 含 fallback，必须标注“示意图·非本条截图”；不得编造条目/日期/计数。
