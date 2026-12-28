# 第三轮专题洞察（跨镜追踪 / AI增强 / 安全日报 / 本地存储 / 绑定基站 / 从基站添加摄像机）

> 每条结论后标注支撑条目 id（可在 themes.json / dataset.json 按 id 查原文 URL）。
> 计数见 themes-merge-report.json；规则打标 + 人工精选种子，非人工逐条标注。

## 1. 跨镜追踪 cross_camera_tracking（80 条：官方 11 / 社区 69，eufy 占绝大多数）

- **“跨镜”一词三义**：身份拼接（eufy BionicMind 合并同一人多机片段 `off-3bbf8af78b1a`、Reolink 按衣色/发型等视觉属性归组 `off-d4b5852cc8f1`）、跨触发录像（Arlo 一机运动触发另一机，无身份拼接 `off-304379db16ff`）、单机 PTZ 跟随。站内命名/筛选必须区分，否则设计师会误读竞品能力。
- **延迟分档且不可预期**：eufy 全 BionicMind 机型实时拼接，混合/非 BionicMind 机型等 5–6 分钟 Look-Back、基站空闲才处理（`off-3bbf8af78b1a`）。结果出现在安全报告页而非事件流，用户易以为失败——需要“处理中”占位与预计时间。
- **兼容矩阵决定体验**：基站代际×机型×固件/App 版本决定实时还是回溯档（eufy 兼容表、Reolink 须 Home Hub）。社区大量晒单帖证明功能受欢迎，但也有“一台摄像机不参与追踪求助”（`voi-d5e7c0aa2c39`）——参与状态应在设备列表逐台可见。
- **缺口**：萤石/米家/乐橙/Tapo/Blink/Aqara 未核验到官方跨镜身份拼接承诺（多机同屏/联动≠跨镜追踪）；Ring 无基站。不要把同屏写成追踪。

## 2. AI增强 ai_enhancement（417 条：官方 272+ / 社区 134+）

- **三层分层定价**：免费端侧分类（人/车/宠：Tapo/Reolink/eufy/EZVIZ）→付费云端理解（描述/搜索：Ring/Arlo/Nest）→付费日报/故事。Arlo/Wyze/Blink 连基础分类都在订阅墙后。
- **中枢成为 AI 载体**：eufy HomeBase S380、SwitchBot AI Hub、EZVIZ AI CoreX、Reolink Home Hub 把人脸库/跨镜/日报放基站，单机只做分类；无基站则功能降级，产品页须明示所需基站。
- **纠错闭环缺失是最大吐槽**：eufy 陌生人全被认成熟人（`voi-5d666badaf60`）、人脸无法合并纠正、生成式描述会编造。机会点：每条 AI 结论可点回原片段 + “这不是我/不重要”反馈。
- **合规门控**：人脸识别在部分地区禁用、Ring 视频搜索须关端到端加密——开通流程里就要说明，不要藏 FAQ。

## 3. 安全日报 security_daily_report（40 条：官方 22+ / 社区 15+）

- **已成标配但形态分化**：叙事型（Nest Home Brief、Arlo Summary、SwitchBot AI+ 日报 `off-26f845948e1e`）、剪辑型（Tapo Video Summary/Wyze Stories/EZVIZ Week's Vlog）、报表型（Reolink 日报计数/趋势、跨镜事件进 Daily Report `off-d4b5852cc8f1`）。
- **触发与配额不透明**：Arlo 每天只能生成 1 次、午夜重置（`off-58b0dd8b9ea6`）；Tapo 需 ≥3 片段才生成；SwitchBot 有“为什么某天没生成日报”官方答疑。生成失败/未生成必须有空状态解释。
- **日报与告警是同一系统两端**：低风险事件沉入日报、实时只推重要事件（Wyze Stories 宣称通知 -76%、Ring 合并告警）。设计时先定分级规则再定日报版式。
- **未核验到原生日报**：Ring（靠 Alexa+ 问答）、Aqara（只有事件级 AI Summary/Search）、Blink、aosu——标“未核验”，勿写“没有”。

## 4. 本地存储 local_storage（444 条：官方 286+ / 社区 150+）

- **“免订阅”≠无条件回放**：Arlo 本地回放限 30 天/同网/远程要 VPN、无缩略图不能删单条（`off-538cfbbc5925`）；Blink 订阅期 USB 备份 App 内不可见、满 375MB 停写（`off-c4d040c1397a`）；Aqara Hub M3“本地存储”不存录像。落差区最易产生被骗感。
- **满了怎么办分两派**：停写派（Blink）无强预警=静默丢录像；循环覆盖派（Wyze/米家/Swann）需要重要片段锁定。Wyze 官方专门澄清 24/7 本地录制免费（`off-bfe150932c86`）。
- **介质是耗材**：SD 卡寿命/假卡/烧卡（Tapo 格式化卡 47%、小米烧卡帖）是完整故障链；eufy SSD 不识别且无兼容盘清单、重置丢全部配置。机会点：卡/盘健康度、剩余寿命、录像可回放自检。
- **容量话术背后条件多**：16TB 背后是 5V 功耗/FAT32 2TB 上限/双介质同插只录一种。扩容页应直接算“几路×模式≈保留几天”。

## 5. 绑定基站 hub_binding（136 条：官方 61+ / 社区 68+）

- **多前置条件串联、失败归因不清**：先绑基站→同路由器/LAN→选对机型→距离 0.3–1m→SYNC 时长/蜂鸣/灯色→声波环境。Tapo 两类报错（固件不支持/不在同一网络，含 VLAN/AP 隔离）是较好的归因样本（`off-239de206c82a`）。
- **隐藏条件**：SSID 特殊字符、MAC 过滤、2.4GHz、旧账号未删设备、地区锁。绑定失败页应按条件清单逐项自检，而非只给“重试”。
- **迁移能力是差异点**：Aqara Hub Migration 免逐个重连（但排除 G2H）；多数品牌换基站=全部重配对。

## 6. 从基站添加摄像机 add_camera_via_hub（61 条：官方 38+ / 社区 20+）

- **入口不统一**：App「+」选 Hub（Reolink/eufy）、Hub 页内加机（Imou/Aqara）、双入口（SwitchBot）；Tapo 还要分开开 Wi-Fi Backup 与 Hub Storage 两处设置（`off-0ac5bbb78d6d`）——“加进基站了为什么没本地录像”由此而来。
- **台数上限多层口径**：连接数≠连续录像数≠AI 处理数。Tapo H500 连 16 台但同时连续录像 4 台、双摄占 2 槽（`off-d10b7222b941`）；Blink 10 台/system；eufy HomeBase 3 16 机+34 传感器；Reolink Pro 12/24 台依硬件版（官方口径冲突，入库带硬件版）。
- **一机一 Hub、无迁移**：Reolink/Tapo 明示只能绑一个 Hub；兼容取决于硬件版/UID/固件（Tapo C400 V1 不兼容 V2 兼容）。加机前应显示剩余槽位与不兼容原因，而非加到一半报错。

## 建议新增 issueGroups（用户吐槽分组）

| id | 标题 | 对应 themes/issue | 说明 |
|---|---|---|---|
| cross-track | 跨镜追踪断裂或延迟 | cross_camera_tracking | 拼接缺片段、某台机不参与、等几分钟才出现 |
| ai-misid | AI 误认且无法纠正 | ai_enhancement + detection | 人脸误认、误报漏报、无反馈入口 |
| daily-report | 日报没生成或太吵 | security_daily_report | 配额、条件生成、摘要编造/噪声 |
| local-storage | 本地录像看不到/存不下 | local_storage + storage | 满盘停写、卡坏、回放受限、试用结束断崖 |
| hub-bind | 基站绑定/配对失败 | hub_binding + pair | 同网/距离/固件/账号前置条件 |
| add-via-hub | 从基站加机受限 | add_camera_via_hub + pair | 兼容矩阵、台数槽位、一机一 Hub |

## 建议新增对比研究 studies（怎么做）

### study: hub-binding 绑定基站
- 任务：首次把基站绑进 App 并确认在线。
- 品牌行：eufy HomeBase 3（选 Home profile→LAN 接路由器）、Blink Sync Module 2（扫 DSN 二维码）、Tapo Hub H200/H500（同网发现，隔离网络报错）、Aqara Hub M3（MagicPair 自动发现）、米家网关（绑定超时排查）。
- 每行需补：入口截图、失败状态截图、成功确认页截图（当前数据包只有原文链接，截图待补，勿用兜底图冒充流程截图）。
- 观察点：前置条件是否前置说明、失败归因是否可自检、灯色/蜂鸣反馈是否与 App 同步。

### study: add-camera-via-hub 从基站添加摄像机
- 任务：已有一台基站，再添加一台摄像机并确认本地录像生效。
- 品牌行：eufy（App 加机选 HomeBase，16 台上限）、Tapo（加机后另开 Hub Storage）、Reolink（LAN 列表/扫码，一机一 Hub）、SwitchBot AI Hub（双入口，最多 8 台）、Arlo（选 Location/SmartHub，兼容表）。
- 每行需补：加机入口、兼容/槽位提示、本地存储生效确认截图（待补）。
- 观察点：剩余槽位是否可见、不兼容原因是否在加机前给出、加完是否明确“录像存在哪”。
