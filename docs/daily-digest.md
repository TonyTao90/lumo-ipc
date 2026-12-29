# Lumo 每日阅读摘要 · 2026-12-29

计入数据 3127 条 = 官方 2559 + 吐槽 568（另有过期/无日期归档 2011 条在 data/archive.json，不计入总数）；基站专题子集 461 条（计入数据的子集，不相加）。
优先级分布：{'P1': 106, 'P0': 1, 'P2': 1271, 'P3': 1749}。Codex 阅读顺序：manifest → 本摘要 → data/*.json 原始条目。

## 今日必读（P0/P1，品牌限流 Top 20）

- **[P1·75] eufy｜基站专题** Need help on ho（2026-12-21，eufy 论坛）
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
- **[P1·71] eufy｜用户吐槽** My Eufy C35 Cam keeps asking to format SD card ?（2026-12-22，eufy 论坛）
  - 英文摘要：I bought mine brand new, and so is the microSD card. It is PNY Pro Elite High Endurance 256 GB microSDXC Flash Card. I don’t use the Homebase. I formatted the card in the app during installation, and it records fine. It is set up in my backyard with the solar panel hooked up.
  - 中文摘要：eufy 的用户吐槽条目，主题涉及本地存储、基站、用户吐槽。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因：本地存储体验落差，可能与卡速/容量不足、满盘停止写入、回放受同网络限制或格式化提示反复出现有关；基站相关体验问题，可能与绑定关系不透明、台数口径不清或基站离线时整套设备不可用有关。
  - 设计建议：存储页明示剩余天数与满盘策略，格式化等破坏性操作给出原因与备份引导。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://community.eufy.com/t/my-eufy-c35-cam-keeps-asking-to-format-sd-card/5835353
- **[P1·68] Wyze｜订阅与价格** Constant nickel-and-diming（2026-12-20，Wyze 论坛（专题搜索））
  - 英文摘要：Getting really tired of the constant nickel-and-diming I’ve stuck with Wyze because the hardware value used to be hard to beat, but lately the constant nickel-and-diming is wearing thin. Between subscription prompts, paywalled features, and basic playback/thumbnail hiccups on mul
  - 中文摘要：Wyze 的订阅与价格条目，主题涉及本地存储、回放、订阅、订阅与价格。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因：订阅价值感与预期落差：核心功能被付费墙拦截，或套餐档位与摄像机数量不匹配；回放/加载卡顿，可能与本地存储读取、网络带宽、基站性能或云端转码延迟有关。
  - 设计建议：付费墙前先让用户体验价值再谈价格；提供按台数细分的中间档位，取消路径透明不绕弯。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://forums.wyze.com/t/constant-nickel-and-diming/348735
- **[P1·67] Aqara｜发布会/展会** How to correctly use the gesture recognition function of Aqara cameras（2026-12-19，Aqara 论坛）
  - 英文摘要：At this year’s IFA, we demonstrated a scene where the G350 camera’s dynamic gesture recognition controls lighting adjustments. Many visitors were impressed. They were unaware that Aqara camera gesture recognition has adv…
  - 中文摘要：Aqara：如何识别 Aqara。年 ’ IFA, 场景 G350 摄像机 ’ 识别 . Many . They Aqara 摄像机识别 …
  - 可能原因（通用推断）：配网/添加流程受阻，失败归因不清。
  - 设计建议：区分基站添加与直连添加，失败按步骤定位。
  - 为什么重要：发布会/展会是新品与路线图集中释放的窗口，提前排期能抢到第一手对比素材。 原文：https://forum.aqara.com/t/how-to-correctly-use-the-gesture-recognition-function-of-aqara-cameras/371324
- **[P1·67] 乐橙 Imou｜基站专题** Aov pt 5mp（2026-12-22，Imou 官网）
  - 英文摘要：Imou is a consumer IoT brand which provides smart security cameras and video doorbells with features ready for your home or business: 1080p HD, night vision, two-way audio, PIR detection, cloud or local storage and more.
  - 中文摘要：乐橙 Imou：Aov 5。Imou IoT 智能安防视频功能 : 1080 HD, 夜视， 双向语音， PIR 检测， 本地存储 .
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://www.imou.com/fr/product/detail/aov-pt-5mp
- **[P1·67] Aqara｜用户吐槽** Camera G350 tracking and face recognition issues（2026-12-26，Aqara 论坛）
  - 英文摘要：Hello Since latest firmware updates i’ve issues for tracking person with my g350 camera and even the face recognition seems does’nt works. Everything is checked for porpouse but isn’t working Please help
  - 中文摘要：Aqara：摄像机 G350 追踪人脸识别。Hello Since 固件更新 ’ 追踪人 350 摄像机人脸识别 ’ 适用。 Everything ’ 请帮助
  - 可能原因：更新后出现回归问题，可能与固件/App 版本不匹配或灰度范围过大有关。
  - 设计建议：更新前明示变更与影响范围，更新后异常提供一键回退与问题收集入口。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://forum.aqara.com/t/camera-g350-tracking-and-face-recognition-issues/373554
- **[P1·66] Wyze｜订阅与价格** Keeps marking false events（2026-12-01，Wyze 论坛）
  - 英文摘要：Without subscription false events are frequent; user considers paying Cam Plus only for person filtering.
  - 中文摘要：Wyze 的订阅与价格条目，主题涉及AI增强、本地存储、订阅、订阅与价格。英文要点见上方摘要，中文术语对照见标签。
  - 可能原因：订阅价值感与预期落差：核心功能被付费墙拦截，或套餐档位与摄像机数量不匹配。
  - 设计建议：付费墙前先让用户体验价值再谈价格；提供按台数细分的中间档位，取消路径透明不绕弯。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://forums.wyze.com/t/keeps-marking-false-events/348277
- **[P1·66] aosu｜基站专题** Aosu · 5.12.40（2026-12-25，App Store US）
  - 英文摘要：1. Added support for 2× MicroSD playback on more devices. 2. The app now remembers your mute setting across recording lists and playback, even after restarting the app. 3. Improved zoom controls and transitions between wide-angle and teleph…
  - 中文摘要：aosu：Aosu · 5.12.40。1. 已添加支持 2× MicroSD 回放设备。 2. 设置录像回放， 之后 . 3. 优化变焦角度 …
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://apps.apple.com/us/app/aosu/id1577324124?uo=4
- **[P1·66] SwitchBot｜订阅与价格** What is AI+ service?（2026-12-28，SwitchBot 帮助中心）
  - 英文摘要：AI+ service is a paid subscription that enhances your AI Hub with a cloud-based AI model. It allows you to: View real-time descriptions of detected events and a daily report summarizing important events in the app. Set up multiple cameras w…
  - 中文摘要：SwitchBot：What AI+ 服务 ?。AI+ 服务付费订阅增强 AI 基站云端 AI 型号。 : View 实时文字描述检测到安全日报重要事件 . Set 多台摄像机 …
  - 设计启示：日报价值在信息密度与噪音控制，生成失败/无事件时要有体面的空状态，而不是空白或报错。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.switch-bot.com/hc/en-us/articles/46132036487831-What-is-AI-service
- **[P1·65] Ring｜用户吐槽** Ring doorbell gen2 and EE smart hub 7 router connectivity（2026-12-27，Ring 社区 (en_GB)）
  - 英文摘要：I’ve had my ring doorbell gen2 battery powered for about 3 years. No issues. It’s located next to the router pretty much as router is in the doorway. Recently got a new EE smart hub 7 router and everything in my house connects bar the ring…
  - 中文摘要：Ring：Ring 门铃 2 EE 智能基站 7 路由器连接。’ Ring 门铃 2 电池供电 3 . No . ’ 下一步路由器路由器 . Recently 新 EE 智能基站 7 路由器住宅 Ring…
  - 可能原因（通用推断）：连接稳定性不足，可能与信号、基站位置或云端波动有关。
  - 设计建议：离线归因可行动化，而非只报状态。
  - 为什么重要：用户原声：看情绪强度与具体场景，判断是偶发故障还是体验设计缺陷。 原文：https://community.ring.com/en_GB/conversations/ring-video-doorbells/ring-doorbell-gen2-and-ee-smart-hub-7-router-connectivity/6b314fc3b27ae2e789a6202e
- **[P1·65] Swann｜功能更新** NVR-EliteX™ series（2026-12-28，Swann 帮助中心）
  - 英文摘要：The Swann EliteX™ is a 24/7 wired security system designed for comprehensive property surveillance. Its key feature is proactive crime prevention, combining 6K/12MP video, smart AI detection, spotlights, and sirens to deter intruders. Choos…
  - 中文摘要：Swann：NVR 录像机 -EliteX™ 系列。Swann EliteX™ 24/7 有线安防系统设计房产监控。 功能主动犯罪预防， 结合 6K/12MP 视频， 智能 AI 检测， , 震慑入侵者。 …
  - 设计启示：AI 功能要给出判断依据与纠错入口，误报率比功能清单更决定价值感。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.swann.com/hc/en-us/articles/52162802091929-NVR-EliteX-series
- **[P1·65] Lorex｜功能更新** 4k ultra hd security system with six 4k 8mp active deterrence cameras featuring smart motion detection face recognition and smart home voice control（2026-12-28，Lorex 官网/帮助）
  - 英文摘要：Equip your property with this six-camera 4K Ultra HD Active Deterrence security system from Lorex. Featuring exceptionally sharp and detailed 4K resolution recording, Color Night Vision, and 105° wide angle lenses, the cameras included here ensure top quality security video aroun
  - 中文摘要：Lorex：4 Ultra 安防系统 4 8 主动威慑智能移动侦测人脸识别智能家居语音控制。Equip 房产摄像机 4K Ultra HD 主动威慑安防系统 Lorex. Featuring 锐利 4K 分辨率录像， 全彩夜视， 105° 广角 , 确保顶部画质安防视频
  - 设计启示：关注功能入口层级与付费墙位置，这是用户感知差异的主战场。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://www.lorex.com/products/4k-ultra-hd-security-system-with-six-4k-8mp-active-deterrence-cameras-featuring-smart-motion-detection-face-recognition-and-smart-home-voice-control
- **[P1·65] Lorex｜功能更新** N884 16channel 4k pro series 4k nvr（2026-12-28，Lorex 官网/帮助）
  - 英文摘要：Speak to a sales agent regarding this product. Mon - Fri: 8:00 am - 8:00 pm EST Sat - Sun: 9:00 am - 6:00 pm EST Record and view impressive 4K Ultra HD security cameras with Lorex’s Professional Series Network Video Recorder. Featuring advanced person and vehicle detection, large
  - 中文摘要：Lorex 的功能更新条目，主题涉及AI增强、本地存储、功能更新。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：关注功能入口层级与付费墙位置，这是用户感知差异的主战场。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://www.lorex.com/products/n884-16channel-4k-pro-series-4k-nvr
- **[P1·65] Lorex｜功能更新** Lorex connect 4k 8 channel wired nvr system with 4k ip bullet security cameras 1tb（2026-12-28，Lorex 官网/帮助）
  - 英文摘要：Keep your home or business secure with this 8-channel NVR system and 4K weatherproof bullet IP (PoE) cameras. With AI detection, proactive deterrence, and expandable local storage, you’ll have reliable protection without any monthly fees.
  - 中文摘要：Lorex：Lorex 4 8 通道有线 NVR 录像机系统 4 安防 1。Keep 8- 通道 NVR 录像机系统 4K IP ( PoE 供电 ) . AI 检测， 主动 , 本地存储， ’ 防护每月 .
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://www.lorex.com/en-au/products/lorex-connect-4k-8-channel-wired-nvr-system-with-4k-ip-bullet-security-cameras-1tb
- **[P1·64] 乐橙 Imou｜基站专题** Aov track plus2 cam kit with hub（2026-12-15，Imou 官网）
  - 英文摘要：Imou is a consumer IoT brand which provides smart security cameras and video doorbells with features ready for your home or business: 1080p HD, night vision, two-way audio, PIR detection, cloud or local storage and more.
  - 中文摘要：乐橙 Imou：Aov Plus 2 套装基站。Imou IoT 智能安防视频功能 : 1080 HD, 夜视， 双向语音， PIR 检测， 本地存储 .
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://www.imou.com/fr/product/detail/aov-track-plus2-cam-kit-with-hub
- **[P1·64] 乐橙 Imou｜基站专题** Aov track plus4 cam kit with hub（2026-12-15，Imou 官网）
  - 英文摘要：Imou is a consumer IoT brand which provides smart security cameras and video doorbells with features ready for your home or business: 1080p HD, night vision, two-way audio, PIR detection, cloud or local storage and more.
  - 中文摘要：乐橙 Imou：Aov Plus 4 套装基站。Imou IoT 智能安防视频功能 : 1080 HD, 夜视， 双向语音， PIR 检测， 本地存储 .
  - 设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。
  - 为什么重要：本地存储是免订阅承诺的兑现方式，回放限制与扩容体验最容易引发落差感。 原文：https://www.imou.com/fr/product/detail/aov-track-plus4-cam-kit-with-hub
- **[P1·64] Aqara｜体验痛点** Camera Hub G2H Pro（2026-12-23，Aqara 论坛）
  - 英文摘要：Why does my Aqara Camera Hub G2H Pro trigger a motion alert whenever the infrared (IR) night vision activates?
  - 中文摘要：Aqara：摄像机基站 G2H Pro。Why Aqara 摄像机基站 G2H Pro 移动提醒 (IR) 夜视 ?
  - 可能原因：夜视效果不达预期，可能与红外补光距离、玻璃反光、安装角度或全彩夜视光源不足有关。
  - 设计建议：安装引导里加入夜视预览与反光检测，夜视模式切换原因对用户可见。
  - 为什么重要：真实使用中的摩擦点，是设计机会清单的直接来源；同类问题反复出现说明是系统性问题。 原文：https://forum.aqara.com/t/camera-hub-g2h-pro/372665
- **[P1·64] SwitchBot｜功能更新** If I Don't Subscribe to the AI+ Service, Will SwitchBot AI Hub Store Events Categorized by Facial Recognition, Vehicles, or Animals?（2026-12-24，SwitchBot 帮助中心（专题搜索））
  - 英文摘要：Related Product: SwitchBot AI Hub Yes, even if you do not purchase the AI+ service, you can still view events classified by humans, vehicles, animals, and more in the AI Hub’s event log (requied firmware V2.8 or newer).
  - 中文摘要：SwitchBot 的功能更新条目，主题涉及AI增强、安全日报、基站、功能更新。英文要点见上方摘要，中文术语对照见标签。
  - 设计启示：基站台数口径（可连接≠可连续录像）与绑定关系要在添加流程中明示，扩容预期提前管理。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://support.switch-bot.com/hc/en-us/articles/46065198445591-If-I-Don-t-Subscribe-to-the-AI-Service-Will-SwitchBot-AI-Hub-Store-Events-Categorized-by-Facial-Recognition-Vehicles-or-Animals
- **[P1·63] Reolink｜功能更新** Argus 3 ultra new version（2026-12-25，Reolink 产品页）
  - 英文摘要：The Argus 3 Ultra is a 4K wireless battery/solar-powered camera designed for reliable outdoor monitoring. The detachable solar panel, smart detection, and dual-band Wi-Fi help you protect your home with dependable performance.
  - 中文摘要：Reolink：Argus 3 Ultra 新版本。Argus 3 Ultra 4K 无线电池 / 太阳能 - 供电摄像机设计户外 . 太阳能板， 智能检测， 双 - Wi-Fi 帮助性能
  - 设计启示：更新日志按用户任务组织（新增/优化/修复），而不是按工程模块罗列，方便用户判断要不要更新。
  - 为什么重要：AI 增强的价值感取决于误报率与解释性，设计要让用户看懂 AI 为什么这样判断。 原文：https://reolink.com/ae/product/argus-3-ultra-new-version/

## 按类别分组

- **产品发布**：9 条（P0/P1 1 条）
  - [P1] Ring Ring announces smart lock expands 4k camera lineup and introduces new pan tilt 2k indoor camera（2026-10-10）https://ring.com/blog/products-innovation/ring-announces-smart-lock-expands-4k-camera-lineup-and-introduces-new-pan-tilt-2k-indoor-camera
  - [P2] Ring Introducing the ring dome cam 4k affordable professional security built for businesses of all sizes（2026-09-02）https://ring.com/blog/products-innovation/introducing-the-ring-dome-cam-4k-affordable-professional-security-built-for-businesses-of-all-sizes
  - [P2] Arlo Arlo debuts essential solar security camera designed for year round low maintenance protection（2026-09-29）https://us.arlo.com/blogs/news/arlo-debuts-essential-solar-security-camera-designed-for-year-round-low-maintenance-protection
- **产品更新**：1931 条（P0/P1 0 条）
  - [P2] 萤石（EZVIZ） 萤石云视频 · 7.9.11（2026-12-22）https://apps.apple.com/cn/app/%E8%90%A4%E7%9F%B3%E4%BA%91%E8%A7%86%E9%A2%91/id571195405?uo=4
  - [P2] Tapo TP-Link Tapo · 3.23.502（2026-12-23）https://apps.apple.com/us/app/tp-link-tapo/id1472718009?uo=4
  - [P2] Arlo Ms1001 100nas（2026-12-27）https://us.arlo.com/products/ms1001-100nas
- **功能更新**：167 条（P0/P1 30 条）
  - [P1] Swann NVR-EliteX™ series（2026-12-28）https://support.swann.com/hc/en-us/articles/52162802091929-NVR-EliteX-series
  - [P1] Lorex 4k ultra hd security system with six 4k 8mp active deterrence cameras featuring smart motion detection face recognition and smart home voice control（2026-12-28）https://www.lorex.com/products/4k-ultra-hd-security-system-with-six-4k-8mp-active-deterrence-cameras-featuring-smart-motion-detection-face-recognition-and-smart-home-voice-control
  - [P1] Lorex 4k ultra hd security system with six 4k 8mp active deterrence cameras featuring smart motion detection face recognition and smart home voice control 1（2026-12-28）https://www.lorex.com/products/4k-ultra-hd-security-system-with-six-4k-8mp-active-deterrence-cameras-featuring-smart-motion-detection-face-recognition-and-smart-home-voice-control-1
- **官方博客**：150 条（P0/P1 0 条）
  - [P2] Reolink Apple tv als steuerzentrale（2026-12-23）https://reolink.com/blog/apple-tv-als-steuerzentrale
  - [P2] Tapo Tapo sd card playback issues fix video playback problems on your camera（2026-12-23）https://www.tapo.com/us/faqs/tapo-sd-card-playback-issues-fix-video-playback-problems-on-your-camera
  - [P2] Arlo Arlo adopts new stock repurchase program（2026-10-28）https://us.arlo.com/blogs/news/arlo-adopts-new-stock-repurchase-program
- **发布会/展会**：3 条（P0/P1 1 条）
  - [P1] Aqara How to correctly use the gesture recognition function of Aqara cameras（2026-12-19）https://forum.aqara.com/t/how-to-correctly-use-the-gesture-recognition-function-of-aqara-cameras/371324
  - [P2] Aqara Welcome to the Gold Mine — Aqara, AI, Smart Home Engineering and Looking Ahead to CES 2027（2026-12-12）https://forum.aqara.com/t/welcome-to-the-gold-mine-aqara-ai-smart-home-engineering-and-looking-ahead-to-ces-2027/369100
  - [P2] Tapo From wi fi 7 to ai 5 must see innovations from tp link at ces 2025（2026-12-09）https://www.tapo.com/us/blog/from-wi-fi-7-to-ai-5-must-see-innovations-from-tp-link-at-ces-2025
- **体验痛点**：150 条（P0/P1 20 条）
  - [P1] eufy My dog but idk（2026-12-17）https://community.eufy.com/t/my-dog-but-idk/5834741
  - [P1] Aqara Camera Hub G2H Pro（2026-12-23）https://forum.aqara.com/t/camera-hub-g2h-pro/372665
  - [P1] Aqara Could camera events show why a clip wasn’t saved?（2026-12-27）https://forum.aqara.com/t/could-camera-events-show-why-a-clip-wasn-t-saved/373750
- **用户吐槽**：395 条（P0/P1 17 条）
  - [P1] eufy My Eufy C35 Cam keeps asking to format SD card ?（2026-12-22）https://community.eufy.com/t/my-eufy-c35-cam-keeps-asking-to-format-sd-card/5835353
  - [P1] Aqara Camera G350 tracking and face recognition issues（2026-12-26）https://forum.aqara.com/t/camera-g350-tracking-and-face-recognition-issues/373554
  - [P2] Wyze NEW OG cam - Records events for a while and then stops（2026-08-02）https://forums.wyze.com/t/new-og-cam-records-events-for-a-while-and-then-stops/344138
- **基站专题**：163 条（P0/P1 31 条）
  - [P1] eufy Need help on ho（2026-12-21）https://community.eufy.com/t/need-help-on-ho/5835163
  - [P0] eufy Anker eufy · 6.1.60（2026-12-26）https://apps.apple.com/us/app/anker-eufy/id1424956516?uo=4
  - [P1] 乐橙 Imou Aov pt 5mp（2026-12-22）https://www.imou.com/fr/product/detail/aov-pt-5mp
- **隐私安全**：14 条（P0/P1 2 条）
  - [P1] eufy S4 doorbell camera 2 issues（2026-12-22）https://community.eufy.com/t/s4-doorbell-camera-2-issues/5835339
  - [P1] Reolink Home hub mini（2026-12-25）https://reolink.com/ae/product/home-hub-mini/
  - [P2] Aqara Aqara camera setup tutorial/explanation (for beginners). Part 3 : "Function Settings" (Cloud Storage, Local Storage, NAS Storage)（2026-09-16）https://forum.aqara.com/t/aqara-camera-setup-tutorial-explanation-for-beginners-part-3-function-settings-cloud-storage-local-storage-nas-storage/335834
- **订阅与价格**：79 条（P0/P1 5 条）
  - [P1] Wyze Constant nickel-and-diming（2026-12-20）https://forums.wyze.com/t/constant-nickel-and-diming/348735
  - [P1] Wyze Keeps marking false events（2026-12-01）https://forums.wyze.com/t/keeps-marking-false-events/348277
  - [P1] SwitchBot What is AI+ service?（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/46132036487831-What-is-AI-service
- **行业动态**：66 条（P0/P1 0 条）
  - [P2] SwitchBot SwitchBot Hub 2 Matter Setup (iOS)（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/35214812208023-SwitchBot-Hub-2-Matter-Setup-iOS
  - [P2] SwitchBot What should I do when the SwitchBot Bluetooth devices disconnects from SwitchBot Hubs?（2026-12-28）https://support.switch-bot.com/hc/en-us/articles/7131887006231-What-should-I-do-when-the-SwitchBot-Bluetooth-devices-disconnects-from-SwitchBot-Hubs
  - [P2] Lorex N4kpl2 82wb 2 lorex classic 2tb wired nvr system（2026-12-28）https://www.lorex.com/en-au/products/n4kpl2-82wb-2-lorex-classic-2tb-wired-nvr-system

## 痛点升温（近30天 vs 前30天，按问题类型）

- **检测误报/漏报**：近30天 21 条（前30天 9，变化 +12），主要品牌 {'Aqara': 8, 'Wyze': 7, 'eufy': 5, 'aosu': 1}
- **配网/添加设备**：近30天 19 条（前30天 7，变化 +12），主要品牌 {'Aqara': 6, 'Wyze': 5, 'eufy': 4, 'aosu': 3, 'Ring': 1}
- **存储录像**：近30天 17 条（前30天 6，变化 +11），主要品牌 {'eufy': 5, 'Aqara': 5, 'ANNKE': 3, 'aosu': 3, '综合论坛': 1}
- **通知提醒问题**：近30天 12 条（前30天 1，变化 +11），主要品牌 {'eufy': 4, 'Aqara': 3, 'Wyze': 2, 'aosu': 2, 'Ring': 1}
- **夜视画质**：近30天 11 条（前30天 2，变化 +9），主要品牌 {'eufy': 8, 'Aqara': 1, 'Wyze': 1, 'aosu': 1}
- **离线断连**：近30天 11 条（前30天 3，变化 +8），主要品牌 {'Wyze': 4, 'Aqara': 3, 'Ring': 2, 'eufy': 1, '综合论坛': 1}
- **在线但看不到画面**：近30天 8 条（前30天 0，变化 +8），主要品牌 {'Aqara': 3, 'Wyze': 3, 'eufy': 1, 'Ring': 1}
- **固件更新后问题**：近30天 10 条（前30天 3，变化 +7），主要品牌 {'Wyze': 8, 'Aqara': 1, '乐橙 Imou': 1}

## 基站专题动态

专题共 461 条，近30天 255 条；分布 {'从基站添加摄像机': 12, '本地存储': 240, 'AI增强': 217, '安全日报': 14, '绑定基站': 15, '跨镜追踪': 3}。

- [P1] eufy 从基站添加摄像机 Need help on ho https://community.eufy.com/t/need-help-on-ho/5835163
- [P0] eufy 本地存储 Anker eufy · 6.1.60 https://apps.apple.com/us/app/anker-eufy/id1424956516?uo=4
- [P1] eufy 本地存储 My Eufy C35 Cam keeps asking to format SD card ? https://community.eufy.com/t/my-eufy-c35-cam-keeps-asking-to-format-sd-card/5835353
- [P1] Wyze 本地存储 Constant nickel-and-diming https://forums.wyze.com/t/constant-nickel-and-diming/348735
- [P1] 乐橙 Imou 本地存储 Aov pt 5mp https://www.imou.com/fr/product/detail/aov-pt-5mp

## 即将到来的发布会/展会

- **CES 2027**：2027-01-06 ~ 2027-01-09，Las Vegas。展会 1月6-9日；媒体日 1月4-5日（品牌发布会集中期，IPC/智能家居新品重点窗口）。日期经 CTA 公布信息核验（2026-12-28 查）。 来源：https://www.theshortcut.com/p/ces
- **ISC 2027（原 ISC West）**：2027-04-05 ~ 2027-04-09，The Venetian Expo, Las Vegas。安防行业展，展厅 4月7-9日；摄像机/门禁/报警厂商集中发布。SIA 官方公布日期。 来源：https://www.securityindustry.org/2026/04/20/sia-and-isc-open-call-for-proposals-for-isc-east-2026-and-isc-west-2027/
- **IFA Berlin 2027**：2027-09-03 ~ 2027-09-07，Messe Berlin。消费电子展，智能家居/安防新品窗口。IFA 官网公布日期。 来源：https://www.ifa-berlin.com/faq
- 持续监控源：CES 官网 ces.tech（CTA）；IFA Berlin 官网 ifa-berlin.com；MWC 官网 mwcbarcelona.com；ISC 官网 iscevents.com（原 ISC West）；CPSE 安博会官网；各品牌 newsroom/press/blog RSS 与 sitemap

---
本摘要只含计入数据（<=180天或已核验未来展会）；过期/无日期条目在 data/archive.json，不计入总数、不进今日必读。优先级为规则评分（见 docs/DATA_CONTRACT.md）；英文摘录为原文引用，其下中文摘要/可能原因/设计建议为 Muse 数据层分析（analysis_source 标明 curated/glossary_rule/template，规则生成不是人工翻译，可能原因为推断）；兜底图 image_type 含 fallback，必须标注“示意图·非本条截图”；不得编造条目/日期/计数。
