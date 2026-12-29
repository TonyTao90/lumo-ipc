#!/usr/bin/env python3
"""Chinese translation-summary + cause/suggestion analysis layer (schema 1.4.0).

Muse owns content/analysis in the data layer; Codex only renders it.
English title/excerpt stay untouched as source of truth. Every counted item
gets, below the English summary on the site:
  summary_zh       faithful Chinese translation-summary of title/excerpt
  cause_zh         complaints/pain points only: likely cause, labelled
                   inference （可能原因：…); "" for pure official announcements
  suggestion_zh    short designer-oriented suggestion/启示 (1-2 sentences)
  analysis_source  curated (hand-written, collector/analysis_curated.json) /
                   glossary_rule (domain glossary + rules below) /
                   template (thin record, topic-level summary only)
  analysis_confidence  high / medium / low

GitHub Actions runs this glossary/rule pass daily for new items; Muse
reviews and upgrades P0/P1 Chinese analysis into analysis_curated.json.
Rule output is never presented as human translation.
"""
import json, re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Domain glossary: longest phrases first when applied. Product/model names
# stay English. Covers the six hub themes + common IPC vocabulary.
GLOSSARY = {
    # six hub themes / core concepts
    "cross-camera events": "跨镜事件（多摄像机事件合并）", "cross camera events": "跨镜事件",
    "cross-camera tracking": "跨镜追踪", "cross camera tracking": "跨镜追踪",
    "multi-camera tracking": "多摄像机追踪", "smart security summary": "智能安全日报",
    "security daily report": "安全日报", "daily report": "安全日报", "daily summary": "每日摘要",
    "home brief": "Home Brief 安全简报", "video summary": "视频摘要",
    "local storage": "本地存储", "cloud storage": "云存储", "local recording": "本地录像",
    "continuous recording": "全天连续录像", "24/7 recording": "全天候录像",
    "bind the hub": "绑定基站", "binding the hub": "绑定基站", "pair with the hub": "与基站配对",
    "add a camera": "添加摄像机", "adding a camera": "添加摄像机", "add camera": "添加摄像机",
    "add device": "添加设备", "home hub": "Home Hub 基站", "base station": "基站",
    "homebase": "HomeBase 基站", "ai hub": "AI 基站", "hub": "基站",
    "false alert": "误报", "false alerts": "误报", "false alarm": "误报",
    "false detection": "误检", "missed detection": "漏报", "missed event": "漏检事件",
    "motion detection": "移动侦测", "person detection": "人形检测",
    "vehicle detection": "车辆检测", "pet detection": "宠物检测",
    "package detection": "包裹检测", "face recognition": "人脸识别",
    "ai detection": "AI 检测", "smart detection": "智能检测",
    "activity zone": "活动区域", "no-go zone": "禁区", "privacy zone": "隐私遮挡区域",
    "detection zone": "检测区域", "motion zone": "移动检测区域",
    "night vision": "夜视", "color night vision": "全彩夜视",
    "two-way audio": "双向语音", "two way talk": "双向对讲",
    "live view": "实时画面", "live stream": "实时画面", "playback": "回放",
    "event history": "事件历史", "event recording": "事件录像",
    "sd card": "SD 卡", "microsd card": "内存卡", "memory card": "存储卡",
    "subscription plan": "订阅套餐", "subscription": "订阅", "cloud plan": "云存储套餐",
    "protect plan": "Protect 订阅套餐", "premium plan": "高级订阅套餐",
    "firmware update": "固件更新", "firmware": "固件", "app update": "App 更新",
    "release notes": "更新日志", "what's new": "更新内容",
    "welcome light": "迎宾灯", "ring light": "光圈灯", "welcome page": "欢迎页", "ai assistant": "AI 助手",
    "data usage": "流量用量", "mobile networks": "移动网络", "mobile data": "移动数据",
    "doorbell": "门铃", "video doorbell": "可视门铃", "security camera": "安防摄像机",
    "security system": "安防系统", "surveillance": "监控", "camera": "摄像机",
    "pan/tilt": "云台", "pan and tilt": "云台", "ptz": "云台",
    "spotlight": "聚光灯", "siren": "警报器", "floodlight": "泛光灯",
    "battery life": "续航", "battery": "电池", "solar panel": "太阳能板",
    "wifi": "Wi-Fi", "wi-fi": "Wi-Fi", "offline": "离线", "online": "在线",
    "connection": "连接", "connectivity": "连接", "pairing": "配网", "setup": "设置/安装",
    "installation": "安装", "troubleshoot": "故障排查", "troubleshooting": "故障排查",
    "how to": "如何", "what to do": "怎么办", "step by step": "分步",
    "notification": "通知", "notifications": "通知", "alerts": "提醒", "alert": "提醒",
    "privacy policy": "隐私政策", "privacy": "隐私", "encryption": "加密",
    "data breach": "数据泄露", "security breach": "安全事件",
    "introducing": "发布", "now available": "现已上市", "launch": "发布",
    "new feature": "新功能", "feature update": "功能更新", "update": "更新",
    "improved": "优化", "improvement": "优化", "better": "优化", "enhanced": "增强",
    "fixed": "修复", "bug fix": "缺陷修复", "bug fixes": "缺陷修复",
    "issue": "问题", "problem": "问题", "error": "错误", "failed": "失败",
    "not working": "无法工作", "stopped working": "停止工作",
    "crash": "闪退", "crashing": "闪退", "freeze": "卡死", "lag": "卡顿",
    "advertisement": "广告", "ads": "广告", "ad": "广告",
    "export": "导出", "download": "下载", "upload": "上传",
    "insert": "插入", "remove": "移除", "removed": "被移除", "added": "已添加",
    "enable": "启用", "disable": "禁用", "turn on": "打开", "turn off": "关闭",
    "settings": "设置", "setting": "设置", "account": "账号",
    "shared": "共享", "sharing": "共享", "family": "家庭",
    "recording": "录像", "recordings": "录像", "video": "视频", "videos": "视频",
    "image": "画面", "quality": "画质", "resolution": "分辨率",
    "field of view": "视野", "wide angle": "广角", "zoom": "变焦",
    "waterproof": "防水", "outdoor": "户外", "indoor": "室内",
    "wired": "有线", "wireless": "无线", "poe": "PoE 供电",
    "nvr": "NVR 录像机", "dvr": "DVR 录像机", "nas": "NAS 存储",
    "support": "支持", "supports": "支持", "compatible": "兼容",
    "guide": "指南", "tutorial": "教程", "manual": "说明书",
    "price": "价格", "pricing": "定价", "discount": "折扣", "sale": "促销",
    "free": "免费", "paid": "付费", "trial": "试用",
    "customer": "用户", "users": "用户", "user": "用户",
    "experience": "体验", "design": "设计", "interface": "界面",
    "home screen": "首页", "homepage": "首页", "dashboard": "控制台",
    "timeline": "时间线", "history": "历史记录", "search": "搜索",
    "filter": "筛选", "sort": "排序", "favorite": "收藏",
    "schedule": "定时计划", "mode": "模式", "scene": "场景", "scenes": "场景",
    "automation": "自动化", "smart home": "智能家居",
    "voice control": "语音控制", "google home": "Google Home",
    "alexa": "Alexa", "homekit": "HomeKit", "matter": "Matter", "onvif": "ONVIF",
    "trade show": "展会", "expo": "展会", "keynote": "主题演讲",
    "partnership": "合作", "acquisition": "收购",
    "related products": "适用产品", "applicable to": "适用于",
    "app version": "App 版本", "version": "版本",
    "please note": "请注意", "note": "注意", "important": "重要",
    "for example": "例如", "including": "包括", "includes": "包括",
    "available": "可用", "unavailable": "不可用",
    "custom": "自定义", "customize": "自定义", "duration": "时长",
    "reminder": "提醒", "remind": "提醒", "before": "之前", "after": "之后",
    "select devices": "部分设备", "some devices": "部分设备",
    "refreshed": "刷新优化", "redesigned": "重新设计",
    "carpet": "地毯区域", "zone": "区域", "area": "区域",
    "detected": "检测到", "detection": "检测", "tracking": "追踪",
    "recognize": "识别", "recognition": "识别",
    "summary": "摘要", "report": "报告", "brief": "简报",
    "daily": "每日", "weekly": "每周", "monthly": "每月",
    "storage": "存储", "capacity": "容量", "full": "已满",
    "format": "格式化", "overwrite": "循环覆盖", "loop": "循环",
    "backup": "备份", "restore": "恢复", "reset": "重置", "restart": "重启",
    "reboot": "重启", "power": "供电", "charging": "充电", "charge": "充电",
    "signal": "信号", "router": "路由器", "network": "网络", "internet": "互联网",
    "bandwidth": "带宽", "latency": "延迟", "delay": "延迟",
    "audio": "音频", "sound": "声音", "microphone": "麦克风", "speaker": "扬声器",
    "light": "灯光", "lights": "灯光", "led": "LED 指示灯",
    "sensor": "传感器", "temperature": "温度", "humidity": "湿度",
    "door": "门", "window": "窗", "garage": "车库", "driveway": "车道",
    "backyard": "后院", "front door": "前门", "porch": "门廊",
    "person": "人", "people": "人", "vehicle": "车辆", "car": "汽车",
    "pet": "宠物", "animal": "动物", "package": "包裹", "delivery": "快递",
    "intruder": "入侵者", "theft": "盗窃", "security": "安防",
    "safety": "安全", "protection": "防护", "guard": "守护",
    "plan": "套餐", "service": "服务", "services": "服务",
    "warranty": "保修", "replacement": "换新", "refund": "退款",
    "support article": "支持文章", "help center": "帮助中心",
    "community": "社区", "forum": "论坛", "blog": "博客", "news": "新闻",
    "announcement": "公告", "announces": "宣布", "announced": "宣布",
    "series": "系列", "model": "型号", "models": "型号",
    "pro": "Pro", "plus": "Plus", "ultra": "Ultra", "max": "Max",
    "mini": "Mini", "lite": "Lite",
}

GLOSSARY.update({
    "smart": "智能", "proactive": "主动", "prevention": "预防", "crime": "犯罪",
    "designed": "设计", "feature": "功能", "features": "功能", "combining": "结合",
    "deter": "震慑", "intruders": "入侵者", "property": "房产", "wired": "有线",
    "customers": "用户", "refer": "参考", "export": "导出", "favorite": "收藏",
    "moments": "片段", "screen-recording": "录屏", "video capture": "视频截取",
    "entry": "入口", "under": "在", "using": "使用", "either": "或",
    "paid subscription": "付费订阅", "cloud-based": "云端", "enhances": "增强",
    "real-time": "实时", "descriptions": "文字描述", "important events": "重要事件",
    "multiple cameras": "多台摄像机", "continuous": "连续", "purpose": "目的",
    "introduce": "介绍", "instruction": "说明", "works": "适用", "confirm": "确认",
    "robustness": "耐用性", "reliability": "可靠性", "performance": "性能",
    "always-on": "常开", "workload": "负载", "peace of mind": "安心",
    "active deterrence": "主动威慑", "voice control": "语音控制",
    "speak to": "联系", "sales agent": "销售顾问", "regarding": "关于",
    "wish": "希望", "rather than": "而不是", "unlimited": "无限量",
    "annual": "年付", "installed": "安装", "apartment building": "公寓楼",
    "phone": "手机", "pain": "麻烦", "look at": "查看",
    "upgraded": "升级", "poor": "很差", "frustrated": "沮丧",
    "changed": "更改", "settings": "设置", "capture": "拍摄",
    "sidewalk": "人行道", "house": "住宅", "need": "需要", "needs": "需要",
    "want": "想要", "please": "请", "help": "帮助", "thanks": "感谢",
    "anyone": "有人", "someone": "有人", "every": "每", "always": "总是",
    "never": "从不", "sometimes": "有时", "often": "经常",
    "day": "天", "days": "天", "hour": "小时", "hours": "小时",
    "minute": "分钟", "minutes": "分钟", "second": "秒", "seconds": "秒",
    "week": "周", "month": "月", "year": "年",
    "new": "新", "old": "旧", "good": "好", "bad": "差", "great": "很好",
    "best": "最佳", "easy": "简单", "hard": "困难", "difficult": "困难",
    "fast": "快", "slow": "慢", "high": "高", "low": "低",
    "large": "大", "small": "小", "long": "长", "short": "短",
    "first": "第一", "second step": "第二步", "next": "下一步",
    "open": "打开", "close": "关闭", "click": "点击", "tap": "点击",
    "select": "选择", "choose": "选择", "enter": "输入", "input": "输入",
    "check": "检查", "make sure": "确保", "ensure": "确保",
    "follow": "按照", "following": "以下", "below": "下方", "above": "上方",
    "left": "左", "right": "右", "top": "顶部", "bottom": "底部",
    "list": "列表", "page": "页面", "screen": "屏幕", "button": "按钮",
    "icon": "图标", "menu": "菜单", "option": "选项", "options": "选项",
    "device": "设备", "devices": "设备", "product": "产品", "products": "产品",
    "system": "系统", "systems": "系统", "kit": "套装", "pack": "套装",
    "channel": "通道", "channels": "通道", "lens": "镜头", "dual": "双",
    "solar": "太阳能", "rechargeable": "可充电", "powered": "供电",
    "plug-in": "插电", "hardwired": "硬接线", "existing": "现有",
    "chime": "响铃器", "ring": "响铃", "call": "呼叫",  # capital Ring is brand-protected before glossary
    "visitor": "访客", "guest": "访客", "stranger": "陌生人",
    "motion": "移动", "movement": "移动", "activity": "活动",
    "zone": "区域", "zones": "区域", "boundary": "边界",
    "sensitivity": "灵敏度", "sensitive": "灵敏",
    "range": "范围", "distance": "距离", "angle": "角度",
    "mount": "安装支架", "mounting": "安装", "wall": "墙面", "ceiling": "天花板",
    "weather": "天气", "rain": "雨", "snow": "雪", "wind": "风",
    "temperature": "温度", "cold": "寒冷", "hot": "炎热",
    "color": "彩色", "black": "黑色", "white": "白色",
    "clear": "清晰", "blurry": "模糊", "sharp": "锐利",
    "zoom": "变焦", "focus": "对焦", "exposure": "曝光",
    "brightness": "亮度", "contrast": "对比度",
    "record": "录制", "records": "录像", "clip": "片段", "clips": "片段",
    "snapshot": "抓拍", "photo": "照片", "picture": "图片",
    "share": "共享", "shared": "已共享", "invite": "邀请",
    "permission": "权限", "permissions": "权限", "access": "访问",
    "login": "登录", "log in": "登录", "password": "密码",
    "account": "账号", "email": "邮箱", "code": "验证码",
    "verify": "验证", "verification": "验证",
    "update": "更新", "updates": "更新", "updated": "已更新",
    "upgrade": "升级", "downgrade": "降级", "rollback": "回滚",
    "restart": "重启", "reboot": "重启", "shutdown": "关机",
    "factory reset": "恢复出厂", "reset": "重置",
    "error message": "错误提示", "warning": "警告", "notice": "通知",
    "announcement": "公告", "policy": "政策", "terms": "条款",
    "change": "变化", "changes": "变化", "changed": "已变化",
    "effective": "生效", "starting": "自", "beginning": "开始",
    "offer": "优惠", "offers": "优惠", "deal": "优惠", "bundle": "捆绑套装",
    "buy": "购买", "purchase": "购买", "order": "订单", "shipping": "发货",
    "return": "退货", "returns": "退货", "exchange": "换货",
    "review": "评价", "reviews": "评价", "rating": "评分", "stars": "星",
    "recommend": "推荐", "recommended": "推荐",
    "question": "问题", "questions": "问题", "answer": "回答",
    "solution": "解决方案", "fix": "修复", "fixed": "已修复",
    "workaround": "临时办法", "known issue": "已知问题",
})

# Complaint cause rules: (regex, cause_zh, suggestion_zh). First matches win,
# up to two causes combined. All causes are inference, labelled 可能原因.
CAUSE_RULES = [
    (r"battery.*(drain|poor|dead|24|hours|day)|recharge.*(every|daily)|续航|没电",
     "续航远低于预期，可能与检测灵敏度过高、频繁唤醒或信号弱导致反复重连有关",
     "设计建议：电量页给出“耗电归因”（唤醒次数/信号强度），并在配网时预估续航、引导调低灵敏度或改善安装位置。"),
    (r"false (alert|alarm|detection)|too many (alerts|notifications)|误报|通知太多",
     "检测误报过多，可能与活动区域未收窄、灵敏度默认过高或 AI 分类不准有关",
     "设计建议：误报反馈一键标注并回流调参；通知做聚合与静默时段，默认灵敏度按场景分档而非一档到底。"),
    (r"missed|didn'?t (detect|record|capture)|not recording|漏报|没录到",
     "关键事件漏检/漏录，可能与检测区域、唤醒延迟、存储写入失败或订阅到期有关",
     "设计建议：事件时间线标注“未录制原因”，并提供检测测试模式让用户现场验证覆盖范围。"),
    (r"offline|disconnect|won'?t connect|keeps dropping|离线|断连|掉线",
     "设备频繁离线，可能与 Wi-Fi 信号弱、基站距离/遮挡、固件或云端服务波动有关",
     "设计建议：离线状态给出可行动的归因（信号弱/基站离线/云端异常）和自愈进度，而不是只显示“离线”。"),
    (r"pair|setup|add(ing)? (a )?(camera|device)|配网|添加.*失败|绑定.*失败",
     "配网/添加流程受阻，可能与入口层级深、基站与直连路径混淆、二维码/声波配网失败后无兜底有关",
     "设计建议：添加入口明确区分“经基站添加/直连添加”，失败页按步骤定位卡点并给替代配网方式。"),
    (r"subscription|paywall|security plan|protect plan|cam plus|paid (plan|subscription|for)|price (increase|hike)|plan.*(expensive|cancel|unlimited|renew)|订阅|收费|涨价|付费墙",
     "订阅价值感与预期落差：核心功能被付费墙拦截，或套餐档位与摄像机数量不匹配",
     "设计建议：付费墙前先让用户体验价值再谈价格；提供按台数细分的中间档位，取消路径透明不绕弯。"),
    (r"sd card|storage full|format|overwrite|存储|内存卡|格式化",
     "本地存储体验落差，可能与卡速/容量不足、满盘停止写入、回放受同网络限制或格式化提示反复出现有关",
     "设计建议：存储页明示剩余天数与满盘策略，格式化等破坏性操作给出原因与备份引导。"),
    (r"playback|replay|buffer|loading|回放|卡顿|加载慢",
     "回放/加载卡顿，可能与本地存储读取、网络带宽、基站性能或云端转码延迟有关",
     "设计建议：回放先出低清预览再渐进加载，卡顿时提示是本地还是网络瓶颈并给降码率选项。"),
    (r"live view|black screen|can'?t see|no video|看不到|黑屏",
     "实时画面不可用，可能与设备在线状态误报、码流协商失败或 App 播放器兼容性有关",
     "设计建议：看不到画面时分层自检（设备/基站/网络/App）并展示正在恢复的进度，避免用户反复重启。"),
    (r"crash|freeze|app.*(slow|bug)|闪退|卡死",
     "App 稳定性问题，可能与版本更新后兼容性、缓存损坏或特定机型适配有关",
     "设计建议：崩溃后自动恢复到上次页面并一键上报日志；大版本灰度发布并保留回滚。"),
    (r"firmware|after.*update|updated.*(broke|stop)|固件|更新后",
     "更新后出现回归问题，可能与固件/App 版本不匹配或灰度范围过大有关",
     "设计建议：更新前明示变更与影响范围，更新后异常提供一键回退与问题收集入口。"),
    (r"night|dark|infrared|夜视|太暗",
     "夜视效果不达预期，可能与红外补光距离、玻璃反光、安装角度或全彩夜视光源不足有关",
     "设计建议：安装引导里加入夜视预览与反光检测，夜视模式切换原因对用户可见。"),
    (r"audio|microphone|speaker|sound|语音|声音|对讲",
     "双向语音体验差，可能与降噪/回声消除、扬声器音量或网络延迟有关",
     "设计建议：对讲界面显示延迟与音量状态，提供按住说话与免提两种模式并记住偏好。"),
    (r"advertisement|\bads\b|广告|推广",
     "广告/推广打扰核心流程，用户对安防类 App 出现营销内容容忍度低",
     "设计建议：安防 App 营销入口与告警流严格隔离，提供一键关闭推广的开关并尊重选择。"),
    (r"privacy|hacked|unauthorized|隐私|被黑|泄露",
     "隐私/安全信任受损，可能与账号保护、共享权限不透明或事件通报不及时有关",
     "设计建议：登录与共享权限做成可审计清单，异常登录主动提醒，隐私状态一页看懂。"),
    (r"notification|alert.*(late|delay|no)|通知|提醒.*(延迟|没收到)",
     "通知延迟或丢失，可能与系统省电策略、推送通道、基站到云端链路延迟有关",
     "设计建议：通知设置页做送达自检并引导关闭系统省电限制，重要告警多通道兜底。"),
    (r"pc|laptop|desktop|web (app|view)|电脑|网页版",
     "多摄像机用户缺少大屏管理端，手机逐台查看效率低",
     "设计建议：提供 Web/桌面端多画面墙与批量操作，至少保证回放与导出在大屏可用。"),
    (r"homebase|base station|sync module|smart ?hub|ai hub|hub (pair|bind|connect|offline|limit|maximum|full)|how many cameras.{0,30}hub|基站|网关",
     "基站相关体验问题，可能与绑定关系不透明、台数口径不清或基站离线时整套设备不可用有关",
     "设计建议：基站页明示已绑台数/上限与每台状态，基站离线时摄像机降级策略对用户可见。"),
]

ISSUE_FALLBACK = {
    "detection": ("检测准确性与预期落差，可能与灵敏度/区域设置或 AI 分类能力有关",
                  "设计建议：检测设置给出现场测试与误报/漏报反馈闭环，让用户能自己调准。"),
    "ads": ("广告推广打扰安防核心流程",
            "设计建议：营销内容与告警流隔离，提供关闭推广的开关。"),
    "overlap": ("界面元素遮挡或层级冲突，影响关键信息读取",
                "设计建议：关键状态信息避开视频安全区，横竖屏分别验收遮挡。"),
    "replay": ("回放链路卡顿或不可用，可能与存储读取/网络/云端延迟有关",
               "设计建议：回放渐进加载并标注瓶颈环节。"),
    "alerts": ("通知提醒不及时或过载，可能与推送通道/系统省电/灵敏度有关",
               "设计建议：通知送达自检 + 聚合静默策略。"),
    "connection": ("连接稳定性不足，可能与信号、基站位置或云端波动有关",
                   "设计建议：离线归因可行动化，而非只报状态。"),
    "connected": ("显示在线但看不到画面，状态与实际可用性不一致",
                  "设计建议：在线状态以码流可用为准，分层自检恢复。"),
    "pair": ("配网/添加流程受阻，失败归因不清",
             "设计建议：区分基站添加与直连添加，失败按步骤定位。"),
    "subscription": ("订阅价值感与付费墙位置引发落差",
                     "设计建议：先体验价值再付费，档位按台数细分。"),
    "privacy": ("隐私/安全信任问题，权限与通报不透明",
                "设计建议：权限清单可审计，异常主动提醒。"),
    "battery": ("续航低于预期，可能与频繁唤醒/信号弱有关",
                "设计建议：耗电归因 + 配网时续航预估。"),
    "night": ("夜视效果不达预期，可能与补光/反光/安装角度有关",
              "设计建议：安装引导加夜视预览与反光检测。"),
    "audio": ("双向语音质量或延迟问题",
              "设计建议：对讲状态可见，模式可切换可记忆。"),
    "storage": ("本地存储/回放限制与免订阅预期落差",
                "设计建议：剩余天数与满盘策略明示。"),
    "crash": ("App 稳定性问题，可能与版本兼容性有关",
              "设计建议：崩溃恢复 + 灰度回滚。"),
    "firmware": ("固件更新后回归问题",
                 "设计建议：更新影响明示 + 一键回退。"),
    "other": ("用户体验与预期存在落差，具体场景见英文原文",
              "设计建议：同类反馈聚集时优先复现并公开处理进度。"),
}

# Official-item suggestion templates by theme/category/keyword.
SUGGESTION_RULES = [
    (r"cross-camera|跨镜", "设计启示：跨镜事件合并要让用户看懂“为什么合成一条”，轨迹与时间线可展开核对，避免黑盒合并。"),
    (r"daily (report|summary)|home brief|安全日报|video summary",
     "设计启示：日报价值在信息密度与噪音控制，生成失败/无事件时要有体面的空状态，而不是空白或报错。"),
    (r"local storage|microsd|sd card|本地存储",
     "设计启示：本地存储要把回放限制（同网络/天数/满盘策略）写在购买与设置环节，免订阅承诺才不落差。"),
    (r"homebase|base station|sync module|smart ?hub|ai hub|hub (pair|bind|connect|offline|limit|maximum|full)|how many cameras.{0,30}hub|基站|网关",
     "设计启示：基站台数口径（可连接≠可连续录像）与绑定关系要在添加流程中明示，扩容预期提前管理。"),
    (r"subscription|plan|订阅|pricing|price",
     "设计启示：订阅变更要提前告知影响范围与生效时间，付费墙位置决定用户感知到的功能完整度。"),
    (r"ai |ai-|artificial intelligence|人工智能",
     "设计启示：AI 功能要给出判断依据与纠错入口，误报率比功能清单更决定价值感。"),
    (r"privacy|encryption|隐私|加密",
     "设计启示：隐私/安全表达要可验证（状态页、权限清单），口号式承诺反而削弱信任。"),
    (r"firmware|release notes|version|固件|更新日志",
     "设计启示：更新日志按用户任务组织（新增/优化/修复），而不是按工程模块罗列，方便用户判断要不要更新。"),
    (r"introducing|launch|now available|发布|新品",
     "设计启示：新品定位看它主打场景与基站/订阅绑定方式，直接更新竞品矩阵与价格带对比。"),
    (r"how to|guide|如何|教程",
     "设计启示：官方教程的步骤长度本身就是体验信号，步骤越长越说明流程需要产品内引导替代文档。"),
]
CATEGORY_SUGGESTION = {
    "产品发布": "设计启示：记录其定位、价格带与基站/订阅绑定方式，更新竞品矩阵。",
    "产品更新": "设计启示：对照改版前后交互变化，判断竞品在补哪类短板。",
    "功能更新": "设计启示：关注功能入口层级与付费墙位置，这是用户感知差异的主战场。",
    "官方博客": "设计启示：看官方叙事口径，预判其下一步产品方向。",
    "发布会/展会": "设计启示：提前排期采集发布素材，第一时间做同品类对比。",
    "基站专题": "设计启示：基站流程决定整套系统口碑，绑定/加机/存储口径要逐项对标。",
    "隐私安全": "设计启示：隐私状态要可审计、可一页看懂，信任设计前置。",
    "订阅与价格": "设计启示：价格/套餐变化直接改变功能可用性预期，需同步更新对比表。",
    "行业动态": "设计启示：合作/标准信号影响长期兼容与生态定位，纳入路线图观察。",
    "体验痛点": "设计建议：把摩擦点转成可验证的设计机会，同类聚集优先处理。",
    "用户吐槽": "设计建议：看情绪强度与具体场景，区分偶发故障与系统性体验缺陷。",
}


def _load_curated():
    path = HERE / "analysis_curated.json"
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


_GLOSSARY_PATTERNS = [
    (re.compile(r"(?<![A-Za-z])" + re.escape(en) + r"(?![A-Za-z])", re.I), GLOSSARY[en])
    for en in sorted(GLOSSARY, key=len, reverse=True)]


BRAND_NAMES = ["Ring", "eufy", "Eufy", "Tapo", "TP-Link", "Reolink", "Arlo",
               "Wyze", "SwitchBot", "Aqara", "Imou", "Lorex", "Swann", "ANNKE",
               "Amcrest", "aosu", "Aosu", "Blink", "Nest", "EZVIZ", "Xiaomi",
               "Anker", "Google Home", "HomeBase", "SmartHub", "Sync Module"]
# Case-sensitive: lowercase "ring" is a verb/noun (ring light), "Ring" is the brand.
_BRAND_RX = [(re.compile(r"(?<![A-Za-z])" + re.escape(b) + r"(?![A-Za-z])"), b)
             for b in sorted(BRAND_NAMES, key=len, reverse=True)]


def translate_fragment(text, brand=""):
    """Glossary translation of a fragment; returns (zh_text, hits).
    Brand names are placeholder-protected and never translated
    (Ring must stay Ring, not 响铃); URLs/domains are stripped."""
    if not text:
        return "", 0
    raw = re.sub(r"https?://\S+|www\.[\w.-]+\.[a-z]{2,}(/\S*)?|\b[\w-]+\.(com|net|org|io|co|cn)(/\S*)?", " ", str(text))
    raw = re.sub(r"\bring light\b", "光圈灯", raw, flags=re.I)
    raw = re.sub(r"\bAlways Home\b", "\ue100", raw)
    protected = {}
    if brand == "Ring":
        # Within Ring records, "ring" in any case is the brand/product line.
        raw = re.sub(r"(?<![A-Za-z])ring(?![A-Za-z])", "\ue002", raw, flags=re.I)
        protected["\ue002"] = "Ring"
    for i, (rx, brand_name) in enumerate(_BRAND_RX):
        token = f"\ue000{i}\ue001"
        raw, n = rx.subn(token, raw)
        if n:
            protected[token] = brand_name
    out = " " + re.sub(r"\s+", " ", raw).strip() + " "
    hits = 0
    for pat, zh in _GLOSSARY_PATTERNS:
        out, n = pat.subn(" " + zh + " ", out)
        hits += n
    out = re.sub(r"\s+", " ", out).strip()
    out = re.sub(r"\s+([，。；：、？！])", r"\1", out)
    out = out.replace(" .", "。").replace(" ,", "，").replace(" ;", "；")
    # Drop untranslated lowercase English filler; keep product/model names
    # (Capitalized or containing digits) and known tech terms. This yields a
    # readable Chinese keyword summary instead of half-English text, while
    # the untouched English excerpt above remains the source of truth.
    keep = {"AI", "App", "SD", "Wi-Fi", "Pro", "Plus", "Ultra", "Max", "Mini",
            "Lite", "HomeBase", "Home", "Hub", "Guard", "Plan", "Vision",
            "Pan", "Tilt", "Cam", "NVR", "DVR", "NAS", "PoE", "LED", "PTZ",
            "CES", "IFA", "MWC", "Matter", "ONVIF", "Alexa", "HomeKit"}
    def _drop(m):
        w = m.group(0)
        return w if (w not in {"The","Its","For","Last","In","On","At","To","A","An","And","Or","But","If","When","With","From","By","This","That","It","I","So","Missing","Choos"} and (w in keep or w[:1].isupper() or any(c.isdigit() for c in w))) else ""
    out = re.sub(r"[A-Za-z][A-Za-z\-']*", _drop, out)
    out = re.sub(r"\s+", " ", out).strip()
    out = re.sub(r"\s+([，。；：、？！])", r"\1", out)
    out = re.sub(r"([，。；：])\1+", r"\1", out)
    out = re.sub(r"([一-鿿])\s+([一-鿿])", r"\1\2", out)
    for token, brand in protected.items():
        out = out.replace(token, brand)
    out = out.replace("\ue100", "Always Home")
    out = re.sub(r"\s+", " ", out)
    return out.strip(" ·-，。；："), hits


def _zh_ratio(text):
    if not text:
        return 0.0
    zh = len(re.findall(r"[一-鿿]", text))
    letters = len(re.findall(r"[A-Za-z]", text))
    return zh / max(1, zh + letters)


def _clip(text, limit=180):
    text = (text or "").strip()
    if len(text) <= limit:
        return text
    cut = text[:limit]
    for sep in ("。", "；", "，", " "):
        if sep in cut[limit // 2:]:
            return cut[:cut.rfind(sep) + 1].strip()
    return cut.strip() + "…"


def _title_zh(it, brand=""):
    """Chinese display title; never a truncated fragment like 'Yesterday my'.
    Full original title stays in `title`."""
    brand = it.get("brand_canonical") or it.get("brand", "")
    title = (it.get("title") or "").strip()
    # Version-only titles ("Aosu · 5.12.40") must say what changed.
    vm = re.match(r"^(.+?)\s*·\s*(\d[\d.]*)$", title)
    if vm:
        excerpt = (it.get("excerpt") or "").strip()
        clause = re.split(r"[·•\n。；;]", excerpt)[0].strip(" .-") if excerpt else ""
        cz, _ = translate_fragment(clause[:110], brand)
        cz = cz.strip(" 。，；：-")
        app = vm.group(1).strip()
        boilerplate = re.search(r"app store|download|下载|智能硬件管理平台|see screenshots|查看截屏",
                                clause, re.I)
        changeish = re.search(r"新增|优化|修复|支持|上线|改进|added|fixed|improved|support|new feature|bug",
                              clause, re.I)
        if cz and len(cz) >= 4 and changeish and not boilerplate:
            return _clip(f"{app} {vm.group(2)} 更新：{cz}", 60).rstrip("…")
        return f"{app} {vm.group(2)} 更新"
    zh, hits = translate_fragment(title, brand)
    zh = zh.strip(" 。，；：-")
    excerpt0 = (it.get("excerpt") or "").strip()
    truncated = bool(excerpt0) and len(excerpt0) > len(title) + 15 \
        and excerpt0.lower().startswith(title.lower()[:max(8, len(title) - 4)])
    fragment = len(title.split()) <= 3 or title.endswith(("...", "…")) or truncated
    if fragment or len(zh) < 4:
        excerpt = (it.get("excerpt") or "").strip()
        clause = re.split(r"[.!?。！？\n]", excerpt)[0][:90] if excerpt else ""
        cz, _ = translate_fragment(clause, brand)
        topic = "、".join(dict.fromkeys((it.get("theme_labels") or [])
                          + (it.get("concept_tags") or [])[:2]))
        base = cz.strip(" 。，；：-") if len(cz) >= 6 else (zh or title)
        zh = f"{brand}｜{base}" if base else f"{brand}｜{topic or it.get('category') or '竞品动态'}"
    return _clip(zh, 60).rstrip("…")


def label_image(it):
    """Honest image labelling. App Store listing screenshots are marketing
    images, NOT screenshots of the version in the title; they must be
    labelled and must not be used as hero images."""
    t = it.get("image_type") or ""
    src = it.get("image_source") or ""
    is_appstore = "app store" in src.lower() or "mzstatic" in (it.get("image_url") or "")
    if is_appstore and t in ("app-screenshot", "app-screenshot-illustration"):
        it["image_label_zh"] = "应用商店示意图 · 非本版本截图"
        it["image_is_version_specific"] = False
        it["hero_eligible"] = False
    elif "fallback" in t or it.get("image_status") == "none_text_card":
        it["image_label_zh"] = ""
        it["image_is_version_specific"] = False
        it["hero_eligible"] = False
    elif t in ("product", "product-illustration"):
        it["image_label_zh"] = "产品示意图 · 非本条截图"
        it["image_is_version_specific"] = False
        it["hero_eligible"] = False
    elif t in ("app-screenshot", "app-screenshot-illustration"):
        it["image_label_zh"] = "App 界面示意 · 非本版本截图"
        it["image_is_version_specific"] = False
        it["hero_eligible"] = False
    else:
        it["image_label_zh"] = ""
        it["image_is_version_specific"] = True
        it["hero_eligible"] = bool(it.get("image_url"))
    return it


def _image_status(it):
    """real/product/app_screenshot/none_text_card. Icon-only fallback records
    render as text cards (no large placeholder, no 示意图 label)."""
    t = it.get("image_type") or ""
    if "fallback" in t or not it.get("image_url"):
        it["image_status"] = "none_text_card"
    elif t in ("product", "product-illustration"):
        it["image_status"] = "product"
    elif t in ("app-screenshot", "app-screenshot-illustration"):
        it["image_status"] = "app_screenshot"
    else:
        it["image_status"] = "real"
    label_image(it)
    return it["image_status"]


def analyze_one(it, curated=None):
    """Add summary_zh/cause_zh/suggestion_zh/analysis_source/confidence."""
    curated = curated if curated is not None else _load_curated()
    if it.get("id") in curated:
        c = curated[it["id"]]
        it.update({"title_zh": c.get("title_zh") or _title_zh(it, it.get("brand_canonical") or ""),
                   "summary_zh": c["summary_zh"], "cause_zh": c.get("cause_zh", ""),
                   "suggestion_zh": c.get("suggestion_zh", ""),
                   "analysis_source": "curated", "analysis_confidence": "high"})
        _image_status(it)
        return it
    brand = it.get("brand_canonical") or it.get("brand", "")
    title = (it.get("title") or "").strip()
    excerpt = (it.get("excerpt") or "").strip()
    outline = [o for o in (it.get("detail_outline") or []) if o]
    meaningful = excerpt and excerpt.lower() != title.lower() and len(excerpt) >= 20
    title_zh, h1 = translate_fragment(title, brand)
    hits = h1
    if meaningful:
        # App Store release notes are bullet lists: translate clause by clause.
        clauses = [c.strip(" ·-") for c in re.split(r"[·•\n]", excerpt) if len(c.strip()) > 8]
        if len(clauses) >= 3:
            parts = []
            for c in clauses[:6]:
                z, h = translate_fragment(c.rstrip("…"), brand)
                hits += h
                if z:
                    parts.append(z)
            body_zh = "；".join(parts)
        else:
            body_zh, h = translate_fragment(excerpt, brand)
            hits += h
        summary = _clip(f"{brand}：{title_zh}。{body_zh}" if title_zh else f"{brand}：{body_zh}", 220)
        source = "glossary_rule"
    elif outline:
        parts = []
        for o in outline[:4]:
            z, h = translate_fragment(o, brand)
            hits += h
            if z:
                parts.append(z)
        summary = _clip(f"{brand}：{title_zh}。原文结构：{'；'.join(parts)}。", 220)
        source = "glossary_rule" if hits >= 2 else "template"
    else:
        topics = "、".join(dict.fromkeys((it.get("theme_labels") or [])
                           + (it.get("concept_tags") or [])[:3]))
        summary = (f"{brand} 的{it.get('category') or '竞品'}条目"
                   + (f"，主题涉及{topics}" if topics else "")
                   + f"：{title_zh or title}。详情待补全，要点见英文原文。")
        source = "template"
    ratio = _zh_ratio(summary)
    if source == "glossary_rule" and ratio < 0.35:
        # Mostly untranslated English: be honest, topic-level summary only.
        topics = "、".join(dict.fromkeys((it.get("theme_labels") or [])
                           + (it.get("concept_tags") or [])[:3]
                           + (it.get("designer_tags") or [])[:2]))
        summary = (f"{brand} 的{it.get('category') or '竞品'}条目"
                   + (f"，主题涉及{topics}" if topics else "")
                   + "。英文要点见上方摘要，中文术语对照见标签。")
        source = "template"
    confidence = ("high" if source == "glossary_rule" and hits >= 6 and ratio >= 0.5
                  else "medium" if source == "glossary_rule" else "low")

    text = f"{title} {excerpt}".lower()
    cause, suggestion = "", ""
    if it.get("type") == "voice":
        causes, sugg = [], ""
        wired = bool(re.search(r"wired|poe|hardwired|plug[- ]in", text, re.I))
        for pat, c, s in CAUSE_RULES:
            if wired and "续航" in c and not re.search(
                    r"battery.*(drain|dead|poor)|recharge", text, re.I):
                continue
            if "基站相关" in c and re.search(r"smart hub \d|router", text, re.I) \
                    and not re.search(r"homebase|base station|sync module|基站", text, re.I):
                continue  # router "smart hub" != camera base station
            if re.search(pat, text, re.I):
                if c not in causes:
                    causes.append(c)
                if not sugg:
                    sugg = s
                if len(causes) >= 2:
                    break
        generic = False
        if not causes:
            c, sugg = ISSUE_FALLBACK.get(it.get("issue") or "other", ISSUE_FALLBACK["other"])
            causes = [c]
            generic = True
        cause = ("可能原因（通用推断）：" if generic else "可能原因：") + "；".join(causes) + "。"
        suggestion = sugg
    else:
        for pat, s in SUGGESTION_RULES:
            if re.search(pat, text, re.I):
                suggestion = s
                break
        if not suggestion:
            suggestion = CATEGORY_SUGGESTION.get(it.get("category") or "", "")
    it.update({"title_zh": _title_zh(it, brand), "summary_zh": summary, "cause_zh": cause,
               "suggestion_zh": suggestion,
               "analysis_source": source, "analysis_confidence": confidence})
    _image_status(it)
    return it


def analyze_items(items):
    curated = _load_curated()
    for it in items:
        analyze_one(it, curated)
    return items


def analysis_coverage(counted):
    """Coverage by segment; targets: P0/P1, themes, complaints all 100%."""
    def seg(sub):
        n = len(sub)
        with_summary = sum(1 for i in sub if i.get("summary_zh"))
        with_sugg = sum(1 for i in sub if i.get("suggestion_zh"))
        voice = [i for i in sub if i.get("type") == "voice"]
        with_cause = sum(1 for i in voice if i.get("cause_zh"))
        return {"total": n, "summary_zh": with_summary,
                "summary_zh_pct": round(100 * with_summary / n, 1) if n else 0,
                "suggestion_zh": with_sugg,
                "cause_zh_voice": with_cause, "voice_total": len(voice),
                "cause_zh_voice_pct": round(100 * with_cause / len(voice), 1) if voice else 0}
    return {
        "all_counted": seg(counted),
        "p0_p1": seg([i for i in counted if i.get("priority") in ("P0", "P1")]),
        "themes": seg([i for i in counted if i.get("themes")]),
        "voice": seg([i for i in counted if i.get("type") == "voice"]),
        "by_analysis_source": dict(Counter(i.get("analysis_source") or "none" for i in counted)),
        "by_analysis_confidence": dict(Counter(i.get("analysis_confidence") or "none" for i in counted)),
        "title_zh": sum(1 for i in counted if i.get("title_zh")),
        "title_zh_pct": round(100 * sum(1 for i in counted if i.get("title_zh")) / len(counted), 1) if counted else 0,
        "by_image_status": dict(Counter(i.get("image_status") or "none" for i in counted)),
        "text_card_count": sum(1 for i in counted if i.get("image_status") == "none_text_card"),
        "gallery_coverage": sum(1 for i in counted if i.get("images")),
        "note": "summary_zh/cause_zh/suggestion_zh are Muse's data-layer analysis; "
                "curated = hand-written (collector/analysis_curated.json), "
                "glossary_rule = domain glossary + rules, template = thin-record "
                "topic summary. Rule output is not human translation. "
                "cause_zh is inference labelled 可能原因； official items have empty cause_zh.",
    }
