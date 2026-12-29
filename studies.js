// A sourced sequence can be text-only. Never substitute another brand's screenshots.
const eu=slug=>"https://service.eufy.com/article-description/"+slug;
const ao=slug=>"https://community.aosulife.com/t/"+slug;
function track(brand,keys,steps,urls=[],partial=false){
  const images=keys?keys.split(" "):[];
  const frames=say(steps).split("|").map((label,i)=>({label,image:images[i]}));
  return {brand,frames,partial,urls:[...new Set([...images.map(k=>media[k]),...urls])]};
}
const studies=[
  {
    id:"live",title:L("视频直播","Live view"),symbol:"Camera",
    summary:L("aosu 和 Arlo 在设备卡上点播放，Tapo 点设备卡进入直播。","aosu and Arlo put Play on the device card. Tapo opens live view from the card itself."),
    rows:[
      track("aosu","ao-start","点预览中央的播放键~Tap Play on the preview"),
      track("Tapo","ipc-tp-1 ipc-tp-2","选择设备|查看直播画面~Select the camera|View the live feed"),
      track("Arlo","arlo-live0","点设备上的播放键~Tap Play on the camera"),
      track("eufy","","在设备页点播放~Tap Play on Devices",[eu("The-Meaning-of-Icons-in-eufy-App")])
    ],
    example:"aosu",
    take:"aosu 把播放键放在预览正中，点一下就能看直播。~aosu puts Play in the middle of the preview for one-tap access.",
    caution:"追踪状态放在画面边缘。有人反映，居中的“追踪中”图标刚好挡住了人脸。~Keep tracking status at the edge. One viewer reported that a centered tracking icon hid a face.",
    avoid:"overlap"
  },
  {
    id:"playback",title:L("录像回放","Playback"),symbol:"Clock3",
    summary:L("Reolink 从设备卡直接进回放，Tapo 先开直播，再点回放与下载。","Reolink links to playback on the device card. Tapo puts Playback & Download in live view."),
    rows:[
      track("Reolink","reohome reoplay","在设备卡点回放|选日期和片段~Tap Playback on the card|Pick a date and clip"),
      track("Tapo","ipc-tp-1 tp-live tp-playback","选择设备|点回放与下载|选日期，拖动时间轴~Select the camera|Open Playback & Download|Pick a date and scrub"),
      track("aosu","","在设备下点 Events|选择录像~Tap Events under the camera|Select a clip",[ao("app-manual/213")]),
      track("eufy","","从首页进入事件|选择日期|点开事件录像~Open Events from Home|Choose a date|Play the event",[eu("Does-the-device-support-viewing-events-and-playback")])
    ],
    example:"Reolink",
    take:"Reolink 在画面右侧放了前后跳 5 秒的按钮，错过一个动作可以直接退回去。~Reolink puts five-second skips on the right of the video to revisit a missed moment.",
    caution:"别只提供大跨度的倍速。有人觉得 4 倍速太快，想用 2 倍速看清动作。~Avoid big gaps between playback speeds. One viewer found 4x too fast to follow and wanted 2x.",
    avoid:"replay"
  },
  {
    id:"settings",title:L("检测区域与灵敏度","Zones & sensitivity"),symbol:"ScanLine",
    summary:L("Reolink 从设备卡进设置，涂掉不检测的地方；Tapo 从直播页进入，框选要检测的范围。","Reolink starts on the device card and paints out exclusions. Tapo starts in live view and outlines the area to include."),
    rows:[
      track("Reolink","ipc-reo-1 ipc-reo-2 ipc-reo-3 ipc-reo-4 ipc-reo-5","打开设备设置|进入智能检测|点不检测区域|涂抹或擦除|保存排除范围~Camera settings|Smart Detection|Non-Detection Zone|Paint or erase|Save exclusions",
        ["https://support.reolink.com/articles/13293597014425-How-to-Set-up-Smart-Detection-Sensitivity-for-Reolink-Cameras/"]),
      track("Tapo","ipc-tp-1 ipc-tp-2 ipc-tp-3 ipc-tp-4 ipc-tp-5 ipc-tp-zone","选择设备|点直播页齿轮|进入检测|选择检测类型|统一或分别划区|拖动选框并保存~Select camera|Tap the settings gear|Detection|Detection type|Shared or separate zones|Resize and save"),
      track("eufy","","打开相机设置|进入运动检测|点活动区域|点加号|拖动调整范围|点对勾保存~Camera settings|Motion Detection|Activity Zone|Tap plus|Adjust the outline|Tap the checkmark",
        [eu("Setting-Up-an-Activity-Zone-for-eufy-Devices"),eu("How-to-Adjust-the-Motion-Sensitivity-on-eufy-Cameras")]),
      track("aosu","","打开设置|进入运动检测|在检测区域增删范围~Open settings|Motion Detection|Edit Detection Zone",[ao("how-to-set-motion-detection-technology/138")])
    ],
    example:"Tapo",
    take:"Tapo 可以让不同检测类型共用一个区域，也可以分别划区。~Tapo lets different detection types share a zone or use separate ones.",
    caution:"别只用一片阴影表示检测范围。有用户说，明明涂了排除区域，里面的人和车仍会触发提醒。~Label shaded areas explicitly. A user reported alerts for people and vehicles in an excluded zone.",
    avoid:"detection"
  },
  {
    id:"notifications",title:L("通知与时段","Alert schedules"),symbol:"BellRing",
    summary:L("aosu 可以临时暂停通知。固定推送时段，Tapo 在通知里设，米家在看家助手里设。","aosu offers a temporary snooze. For recurring hours, Tapo uses Notifications and Xiaomi uses Home Surveillance."),
    rows:[
      track("Tapo","ipc-tp-6 ipc-tp-7 ipc-tp-8 ipc-tp-9","进入设备通知|开启活动通知|选择事件类型|设置推送时段~Device notifications|Enable activity alerts|Pick event types|Set alert hours"),
      track("米家","ipc-xm-6 ipc-xm-7 ipc-xm-8","点更多|进入看家助手|设置时段、间隔与推送~Open More|Home Surveillance|Set hours, interval and alerts"),
      track("eufy","","点设备页铃铛|选择暂停时长|保存，确认铃铛变蓝~Tap the bell on Devices|Choose snooze duration|Save and check for a blue bell",[eu("How-Snooze-in-eufy-App-Works-for-You")]),
      track("aosu","ao-notify ao-mode ao-snooze","进入通知设置|点 Snooze|选择暂停时长~Open notifications|Tap Snooze|Set the duration",[ao("app-manual/213")])
    ],
    example:"aosu",
    take:"暂停推送时，像 aosu 一样说明录像仍在继续。~When snoozing alerts, explain that recording continues, as aosu does.",
    caution:"别只写“有人按门铃”。装了两台门铃的用户看不出响的是哪一台。~Avoid generic doorbell alerts. A user with two doorbells couldn’t tell which one rang.",
    avoid:"alerts"
  },
  {
    id:"privacy",title:L("隐私模式","Privacy mode"),symbol:"ShieldCheck",
    summary:L("Tapo 和米家都能从直播页直接遮蔽画面，开启后在原位显示状态。","Tapo and Xiaomi show privacy controls and their status in live view."),
    rows:[
      track("Tapo","ipc-tp-10 ipc-tp-11","点直播页隐私按钮|确认已开启及退出入口~Tap Privacy in live view|Check status and exit control"),
      track("米家","ipc-xm-1 ipc-xm-2","点直播页遮蔽按钮|查看镜头遮蔽状态~Tap the lens cover control|Check the blocked state"),
      track("eufy","","点直播页更多|打开设置|开启 Privacy Shutter|确认镜头转向背面~Open More in live view|Settings|Enable Privacy Shutter|Check the lens has turned away",[eu("What-is-Privacy-Mode")]),
      track("aosu","","支持机型开启后停止监控，入口待核实~Monitoring stops on supported models. Entry point unverified.",["https://www.aosulife.com/blogs/help-and-troubleshooting/how-do-you-know-if-a-cctv-camera-is-on-6-easy-ways-to-check"],true)
    ],
    example:"Tapo",
    take:"Tapo 在画面关闭后仍保留退出按钮，恢复直播不用再进设置。~Tapo leaves an exit control on the blocked view to resume without opening settings.",
    caution:"别只显示黑屏。说明直播和录像是否都已停止。~Avoid a blank screen. Say whether live view and recording have both stopped."
  },
  {
    id:"tracking",title:L("跨镜追踪","Cross-camera tracking"),symbol:"Split",
    summary:L("eufy 把多台摄像机的片段拼成一段视频，Reolink 归为一个事件，Wyze 合成一个带标题和摘要的故事。","eufy stitches clips into one video, Reolink groups them as one event and Wyze turns them into a titled story."),
    rows:[
      track("eufy","eu-s1-guard eu-s1-cross eu-s1-rules eu-s1-home eu-s1-report","在智能页打开 Vision Guard|进入跨镜追踪|开启追踪并选择摄像机|从首页打开安全报告|查看跨镜事件~Open Vision Guard|Open Cross-Camera Tracking|Turn on and choose cameras|Open Security Report from Home|Review cross-camera events",
        [eu("Introducing-the-Cross-Camera-Tracking-Function-in-the-eufy-Security-App")]),
      track("Reolink","","打开 Home Hub 2 设置|点顶部的 AI|开启跨镜事件|查看哪些摄像机支持|在日报或事件历史中查看~Open Home Hub 2 settings|Tap AI|Enable Cross-Camera Events|Check supported cameras|Review in Daily Report or Event History",
        ["https://support.reolink.com/articles/57217747457305-Introduction-to-Reolink-Cross-Camera-Events/"]),
      track("Wyze","","进入 Account|打开 Wyze Intelligence|开启 Wyze Stories|选择要加入的摄像机|在事件页查看故事~Open Account|Wyze Intelligence|Turn on Wyze Stories|Choose cameras|Review stories in Events",
        ["https://support.wyze.com/hc/en-us/articles/55093573659419-How-do-I-turn-on-Wyze-Stories","https://support.wyze.com/hc/en-us/articles/55093423050139-What-are-Wyze-Stories"])
    ],
    example:"eufy",
    take:"eufy 写明 2 分钟内没有再出现就结束追踪，之后再出现算新事件，时长还可以调整。~eufy explains that tracking ends after two minutes without the person, and lets users change that.",
    caution:"别让合并影响提醒。有 Wyze 用户说，几个事件合成一个故事后，后面的新事件不一定再通知。~Don’t let grouping hide alerts. A Wyze user said later events in the same story may not trigger a notification."
  },
  {
    id:"report",title:L("安全报告","Security reports"),symbol:"FileText",
    summary:L("Google Home 和 Tapo 每天主动发摘要，Arlo 由用户点击生成，Reolink 按周统计，eufy 按日期查看。","Google Home and Tapo send a daily recap, Arlo creates one on request, Reolink summarizes by week and eufy by date."),
    rows:[
      track("eufy","eu-s1-home eu-s1-report","在首页点安全报告|选日期，切换洞察和汇总~Tap Security Report on Home|Pick a date, then switch between Insight and Summary"),
      track("Tapo","","进入“我”|选择 Aireal|打开 Daily Summary|开启每日推送并设时间|点首页铃铛查看~Open Me|Select Aireal|Open Daily Summary|Turn on push and set a time|Tap the bell on Home",
        ["https://www.tapo.com/us/faqs/how-to-enable-and-use-aireal-features-in-the-tapo-app"]),
      track("Google Home","","启用 Gemini 摄像机功能|打开 Activity|查看当天的 Home Brief~Enable Gemini camera features|Open Activity|Read the Home Brief",
        ["https://support.google.com/googlehome/answer/15542305","https://support.google.com/googlehome/answer/9691801"]),
      track("Arlo","","点 Generate Summary|在 Feed 查看过去 24 小时的摘要~Tap Generate Summary|Read the past 24 hours in Feed",
        ["https://blog.arlo.com/arlo-innovations/arlo-secure-7/","https://kb.arlo.com/000063776/Arlo-Summary-Troubleshooting"]),
      track("Reolink","","打开 Home Hub 设置|进入 Event History|点 Weekly Summary|选择周，按类型和摄像机查看~Open Home Hub settings|Event History|Tap Weekly Summary|Pick a week and review by type and camera",
        ["https://support.reolink.com/articles/30167512591257-Introduction-to-Smart-Surveillance-Analytics/"])
    ],
    example:"Arlo",
    take:"没什么事的日子，Arlo 直接告诉用户一切正常，不让报告空着。~On quiet days, Arlo gives an all-clear instead of an empty report.",
    caution:"别让共享成员找不到报告却不知道原因。eufy 帮助文档写明，每日报告只有管理员能看。~Tell shared members why a report is missing. eufy’s help page says only the admin can view the daily report."
  },
  {
    id:"setup",title:L("基站配网","Hub setup"),symbol:"Router",
    summary:L("有线配网时，Tapo H500 可在同一网络查找，Reolink 可扫码识别，eufy 还要按机身键确认。","On Ethernet, Tapo H500 uses local discovery, Reolink offers scanning and eufy requires a physical confirmation."),
    rows:[
      track("Tapo","tp-home tp-hubs tp-h500 tp-lan0 tp-lan1 tp-ethernet-find","点添加|选择基站|选择 H500|选择有线连接|确认绿灯慢闪|在同一网络查找~Tap Add|Select Hubs|Choose H500|Choose Ethernet|Check for blinking green|Find on the same network"),
      track("Reolink","reo-hub0 reo-hub1 reo-hub2 reo-hub4","接电源与网线（Pro）|手机同网，点添加|扫码识别基站|确认已联网~Wire up the Pro|Tap Add on the same network|Scan the hub code|Check connection"),
      track("eufy","eu-add eu-model eu-home eu-power eu-net eu-led eu-scan","在设备页点加号|选 HomeBase 3|选择家庭|连接网线和电源|确认手机同网|等红灯转蓝|扫码或输入序列号，再按住 SYNC 约 2 秒~Tap plus in Devices|Choose HomeBase 3|Select a home|Connect Ethernet and power|Check the phone network|Wait for blue|Scan or enter serial, then hold SYNC for 2s"),
      track("aosu","","H1L 用网线接路由器|检查网口指示灯，后续待核实~Wire H1L to the router|Check port lights. Further steps unverified.",[ao("aosucortex-wifi-setup/922/7")],true)
    ],
    example:"eufy",
    take:"eufy 把灯色和扫码分开，先确认设备就绪，再翻过基站找码。~eufy checks the light before asking for a scan under the hub.",
    caution:"别等到配网失败才提基站。有用户说，直接连设备很费劲，添加基站后就快多了。~Explain the hub option before pairing. One user reported a much quicker setup after adding a hub.",
    avoid:"pair"
  }
].map(s=>({...s,rows:s.rows.filter(r=>!r.partial&&r.frames.length&&r.urls.length&&r.urls.every(Boolean))}))
  .filter(s=>s.rows.length);
