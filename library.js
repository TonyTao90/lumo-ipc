const appIcons={eufy:"eufy",Tapo:"tapo",aosu:"aosu",Reolink:"reolink",Wyze:"wyze","萤石":"ezviz","米家":"mi",Aqara:"aqara",Arlo:"arlo",Ring:"ring","Google Home":"google",SwitchBot:"bot",Swann:"swann",Blink:"blink"};
const brandIds={...appIcons,"乐橙 Imou":"imou",Lorex:"lorex",Amcrest:"amcrest",ANNKE:"annke",Foscam:"foscam"};
const brandName=b=>({"米家":L("米家","Xiaomi Home"),Aqara:L("绿米 Aqara","Aqara"),"萤石":L("萤石（EZVIZ）","EZVIZ"),"综合论坛":L("综合论坛","Forums"),"乐橙 Imou":L("乐橙 Imou","Imou")}[canonical(b)]||canonical(b));
const themes={
  cross_camera_tracking:L("跨镜追踪","Cross-camera tracking"),ai_enhancement:L("AI增强","AI features"),
  security_daily_report:L("安全日报","Daily reports"),local_storage:L("本地存储","Local storage"),
  hub_binding:L("绑定基站","Hub setup"),add_camera_via_hub:L("从基站添加摄像机","Add via hub")
};
const studyTags={live:"实时画面",playback:"录像回放",settings:"设备设置",notifications:"消息与事件",privacy:"隐私",setup:"设备配网"};
const studyMatches=(r,id)=>r.tags.includes(studyTags[id])||id==="settings"&&r.issue==="detection"||id==="privacy"&&r.category_key==="privacy_security";
const freshness={fresh:L("近 30 天","Last 30 days"),recent:L("31 至 90 天","31–90 days"),aging:L("91 至 180 天","91–180 days")};
const libraryLabel=voice=>voice?L("用户吐槽","User feedback"):L("官方资料","Official resources");
const dateLabel=r=>({updated:L("文档更新","Edited"),lastmod:L("页面修改","Modified"),seen:L("首次发现","First seen"),published:L("发布","Published")}[r.date_type]||L("来源日期","Source date"))+" "+r.date;
const sourceMeta=r=>[brandName(itemBrand(r)),r.source,dateLabel(r)].join(" · ");
const formatCount=n=>n.toLocaleString("en-US");
const themeLabels=r=>(r.themes||[]).map(t=>themes[t]).filter(Boolean);
// Absence of a hub tag isn't evidence of direct setup. Require an explicit Home step.
const directAdd=r=>!r.themes.includes("add_camera_via_hub")&&
  /(?:tap home|home screen|home page).{0,95}(?:tap|select|click).{0,16}(?:\+|add).{0,75}(?:device|camera)|首页.{0,18}添加(?:设备|摄像机)/i.test(r.excerpt);
const termIndex=new Map();
function initSynonyms(dictionary){
  const extra={"安全日报":["Home Brief","daily security report"],"绑定基站":["hub setup","基站绑定"],
    "从基站添加摄像机":["从基站入口添加摄像机","从基站入口添加"],"本地存储":["micro SD"],
    "首页直连添加":["首页直连","首页直连添加摄像机"],"添加摄像机":["添加摄像头","add camera"]};
  for(const key of new Set([...Object.keys(dictionary),...Object.keys(extra)])){
    const terms=[key,...dictionary[key]||[],...extra[key]||[]];
    const pattern=new RegExp(terms.map(term=>{
      const literal=term.replace(/[.*+?^${}()|[\]\\]/g,"\\$&").replace(/[ -]+/g,"[ -]*");
      return /^[a-z]/i.test(term)?`\\b${literal}${/[a-z]$/i.test(term)?"s?\\b":""}`:literal;
    }).join("|"),"i");
    for(const term of terms)termIndex.set(fold(term),pattern);
  }
}
// Match full phrases first, e.g. "AI 增强" and "Google Home".
function words(query){
  const tokens=query.trim().toLowerCase().split(/\s+|(?<=[a-z])(?=\p{Script=Han})|(?<=\p{Script=Han})(?=[a-z])/u).filter(Boolean),terms=[];
  while(tokens.length){
    let size=Math.min(5,tokens.length);
    while(size>1){
      const key=fold(tokens.slice(0,size).join(" "));
      if(brandIndex.has(key)||termIndex.has(key))break;
      size--;
    }
    const key=fold(tokens.splice(0,size).join(" "));
    if(key)terms.push({key,brand:brandIndex.get(key),pattern:termIndex.get(key)||
      (/^[a-z]{1,3}$/.test(key)?new RegExp(`\\b${key}\\b`,"i"):null)});
  }
  return terms;
}
const searchTerms=new WeakMap();
const pairingAction=/\b(?:pair(?:ed|ing)?|bind(?:ing)?|link(?:ing|ed)?|set ?up|add(?:ed|ing)?|connect(?:ing)?)\b|配对|绑定|连接|添加/i;
function searchMatch(r,terms){
  if(!terms.length)return true;
  if(!searchTerms.has(r)){
    const brands=new Set((r.rows||[r]).map(itemBrand));
    const text=[r.title,r.excerpt,...r.detail_outline||[],r.source,r.hub_model,r.version,r.summary,r.take,r.caution,
      r.rows?.flatMap(x=>x.frames.map(f=>f.label)).join(" ")].join(" ");
    // Compound editorial labels (e.g. 误报/漏报) aren't evidence of either issue.
    const fields=[text,r.date,r.category,r.url&&new URL(r.url).hostname,r.rows?"怎么做 操作流程":
      r.type==="voice"?"用户吐槽 用户反馈 社区讨论":"怎么做 官方资料",...r.tags||[],...r.concept_tags||[],
      ...r.theme_labels||[],...themeLabels(r),...[...brands].map(brandName),
      !r.rows&&directAdd(r)?"首页直连添加摄像机":""].filter(Boolean);
    const index=[...fields,displayTitle(r),r.summary_zh,r.subcategory,...r.designer_tags||[]].filter(Boolean).map(fold).join(" ");
    // A router called "smart hub" or a model ending in "nas" can inherit an unrelated tag.
    const binding=r.rows||termIndex.get("绑定基站").test(text)||
      (termIndex.get("基站").test(text)&&pairingAction.test(text)&&!/\bsmart ?hub\s*\d*\s*router\b/i.test(text));
    const storageNoise=!r.themes?.includes("local_storage")&&/\w(?:nas|nvr)\b/i.test(text)&&
      !termIndex.get("本地存储").test(text);
    searchTerms.set(r,{brands,ai:/\bai\b/i.test(text),binding,storageNoise,text:fields.join(" "),index});
  }
  const entry=searchTerms.get(r);
  return terms.every(t=>{
    if(t.brand)return entry.brands.has(t.brand);
    if(t.key==="ai")return entry.ai;
    if(!t.pattern)return entry.index.includes(t.key);
    if(t.pattern===termIndex.get("绑定基站")&&!entry.binding)return false;
    if(t.pattern===termIndex.get("本地存储")&&entry.storageNoise)return false;
    return t.pattern.test(entry.text);
  });
}
function searchResults(terms){
  const scope=terms.find(t=>t.brand)?.brand;
  const pool=scope?all.map(r=>r.rows?scopedStudy(r,scope):r):all;
  const results=pool.filter(r=>searchMatch(r,terms));
  const concepts=terms.filter(t=>t.pattern&&!t.brand);
  if(concepts.length){
    const relevance=r=>concepts.reduce((s,t)=>{
      if(t.pattern.test(r.title))return s+3;
      if(t.pattern===termIndex.get("绑定基站")&&pairingAction.test(r.title))return s+2;
      return s+Number(t.pattern.test(r.excerpt||""));
    },0);
    results.sort((a,b)=>relevance(b)-relevance(a));
  }
  return results;
}
function libraryAnchor(){
  if(!official.some(r=>matches(itemBrand(r))))return "";
  return `<a class="link" data-act="browse:compare" href="#compare?resources=1${brand?"&amp;brand="+brandIds[brand]:""}">${L("查看官方资料","Browse resources")}${icon("ChevronRight",15)}</a>`;
}
function libraryFooter(){
  const {total,counts,archive_count,reference_date,by_freshness:f}=manifest,n=formatCount;
  const text=n(library.filter(isTextCard).length),photos=n(library.filter(r=>!isTextCard(r)).length);
  const covers=library.filter(r=>!r.image_url).length;
  return `<footer class="archiveInfo"><details>
    <summary>
      <span>${L(`全站 ${n(total)} 条`,`${n(total)} items`)}</span>
      <time datetime="${updatedDay}" aria-label="${L(`更新于 ${updatedDay}`,`Updated ${updatedDay}`)}">${L(`${updatedDay} 更新`,updatedDay)}</time>
      <span class="dataToggle">${L("数据说明","Data notes")}${icon("ChevronDown",14)}</span>
    </summary>
    <dl>
      <dt>${L("收录","Included")}</dt>
      <dd>${L(`官方 ${n(counts.official)} + 吐槽 ${n(counts.voice)} = ${n(total)} 条，含专题 ${n(counts.themes)} 条。`,
        `${n(counts.official)} official + ${n(counts.voice)} feedback = ${n(total)} items, including ${n(counts.themes)} themed items.`)}</dd>
      <dt>${L("时间","Dates")}</dt>
      <dd>${L(`近 180 天及已核验的未来展会${reference_date===updatedDay?"":`（截至 ${esc(reference_date)}）`}。${updatedDay} 导入。`,
        `Last 180 days as of ${esc(reference_date)}, plus verified future events. Imported ${updatedDay} (Beijing).`)}</dd>
      <dt>${L("归档","Archive")}</dt>
      <dd>${L(`${n(archive_count)} 条未计入：过期 ${n(f.stale||0)} 条，无日期 ${n(f.undated||0)} 条。`,
        `${n(archive_count)} excluded: ${n(f.stale||0)} expired, ${n(f.undated||0)} undated.`)}</dd>
      <dt>${L("去重","Duplicates")}</dt>
      <dd>${L("按条目 ID 和原文网址去重，忽略网址参数、末尾斜杠和大小写。","Unique IDs and source URLs (lowercase, no query or trailing slash).")}</dd>
      <dt>${L("展示","Lists")}</dt>
      <dd>${L("首页展示精选，列表按筛选结果分页。操作流程另计。","Home highlights a selection. Lists are filtered and paginated. Task flows are excluded.")}</dd>
      <dt>${L("配图","Images")}</dt>
      <dd>${L(`配图 ${photos} 条，文字卡 ${text} 条${covers?`（含 ${covers} 条重复社区封面）`:""}。原图不标注，示意图注明「${illustration}」。外链失效时只显示文字。`,
        `${photos} with images, ${text} text cards${covers?` (including ${covers} shared forum covers)`:""}. Source images are unmarked. Illustrations are labeled “${illustration}”. Unavailable images are hidden.`)}</dd>
    </dl>
  </details></footer>`;
}
function emptyState(route,filtered){
  const message=filtered?L("近 180 天暂无匹配资料，不代表产品不支持。","No matching sources in 180 days. Feature support is unverified."):
    L(`${brandName(brand)} 暂无近期资料`,`No recent sources for ${brandName(brand)}`);
  const action=filtered?L("清除筛选","Clear filters"):L("查看全部品牌","All brands");
  return `<div class="emptyList"><p>${esc(message)}</p><a href="${route}" class="link">${action}${icon("ChevronRight",15)}</a></div>`;
}
function resourceCard(r){
  const detail=[themeLabels(r)[0]||r.category,dateLabel(r)].join(" · ");
  const b=itemBrand(r),image=itemPicture(r);
  return `<article class="paper resource${image?"":" textCard"}">
    ${image?`<div class="guideArt">${image}</div>`:""}
    <div class="resourceBody">
      <div class="line"><div class="byline">${cardIcon(r)}${esc(brandName(b))}</div>${saveControl(r.id)}</div>
      <h3><button class="stretch" data-act="open:${r.id}" dir="auto">${esc(displayTitle(r))}</button></h3>
      ${summaries(r)}
      <small>${esc(detail)}</small>
    </div></article>`;
}
function revealTheme(strip){
  const a=strip?.querySelector("[aria-current]");
  if(!a)return;
  const edge=strip.firstElementChild.offsetLeft;
  if(a.offsetLeft<strip.scrollLeft+edge||a.offsetLeft+a.offsetWidth>strip.scrollLeft+strip.clientWidth-edge){
    strip.scrollLeft=a.offsetLeft+(a.offsetWidth-strip.clientWidth)/2;
  }
}
function bindLibrary(params,route,brands,themeOffset){
  const root=$("#library"),voice=section==="voice",homePage=section==="home";
  const list=(homePage?library:voice?discussions:official).filter(r=>matches(itemBrand(r))&&(!study||studyMatches(r,study.id)));
  if(!list.length&&study){root.remove();return}
  function dropdown(key,label,choices){
    const size=key==="size";
    return `<label class="librarySelect${size?" pageControl":""}"><span aria-hidden="true"></span>${icon("ChevronDown",16)}
      <select${size?' class="pageSize"':""} aria-label="${label}" name="${key}">${choices.map(([id,name])=>
        `<option value="${esc(id)}">${esc(name)}</option>`).join("")}</select></label>`;
  }
  const label=homePage?L("全部动态","All updates"):libraryLabel(voice);
  const categories=Object.keys(manifest.by_category);
  const topic=params.get("topic")||"";
  const issue=voice?digest.pain_clusters.find(c=>c.issue===params.get("issue")):null;
  const reference=Date.parse(manifest.reference_date);
  root.innerHTML=`<div class="line wrap libraryHead"><h2>${study?L("相关资料","Related resources"):label} <small aria-live="polite"></small></h2>
    <button class="filterToggle" aria-controls="libraryControls" aria-expanded="false" title="${L("搜索与筛选","Search and filter")}">${icon("SlidersHorizontal",16)}${L("筛选","Filters")}<span></span></button>
    <div id="libraryControls">
      ${study?"":dropdown("size",L("每页条数","Per page"),[9,18,36].map(n=>[n,L(`每页 ${n} 条`,`${n} per page`)]))}
      <div class="libraryFilters">
      ${dropdown("category",L("分类","Category"),[["",L("全部分类","All categories")],...categories.map(c=>[c,`${c} (${list.filter(r=>r.category===c).length})`])])}
      ${dropdown("priority",L("优先级","Priority"),[["",L("优先级","Priority")],...["P0","P1","P2","P3"].map(p=>[p,p])])}
      ${dropdown("freshness_status",L("时间","Age"),[["",L("时间","Age")],...Object.entries(freshness)])}
      ${dropdown("sort",L("排序","Sort"),[["",L("重点优先","Priority first")],["date",L("日期最新","Newest first")]])}</div>
      <label class="flex quickFind">${icon("Search",16)}<input type="search" placeholder="${L("搜索"+label,"Search")}" aria-label="${L("搜索","Search ")+label}"></label>
    </div></div>
    ${issue?`<a class="link issueFilter" href="#voice?resources=1">${esc(issue.issue_zh)} ${icon("X",15)}</a>`:""}
    ${study?"":`<div class="themeLinks">${Object.entries(themes).map(([key,name])=>
      `<a data-theme="${key}">${name}</a>`).join("")}</div>
      <div class="entryPaths" ${["add_camera_direct","add_camera_via_hub"].includes(topic)?"":"hidden"}>
        <a data-path="add_camera_via_hub">${L("从基站入口添加","From a hub")}</a>
        <a data-path="add_camera_direct">${L("首页直连添加","Direct from Home")}</a>
      </div>`}
    <div class="papers records"></div><div class="libPager line"></div>`;
  const input=root.querySelector("input"),filters=[...root.querySelectorAll("select")];
  const records=root.querySelector(".records"),pager=root.querySelector(".libPager");
  const toggle=root.querySelector(".filterToggle"),strip=root.querySelector(".themeLinks");
  toggle.onclick=()=>toggle.setAttribute("aria-expanded",toggle.getAttribute("aria-expanded")!=="true");
  if(strip)strip.scrollLeft=themeOffset;
  function showSelection(f){
    f.parentElement.querySelector("span").textContent=f.selectedOptions[0].textContent;
    f.parentElement.classList.toggle("filtered",f.name!=="size"&&!!f.value);
  }
  for(const f of filters){
    if([...f.options].some(o=>o.value===params.get(f.name)))f.value=params.get(f.name);
    showSelection(f);
    f.onchange=()=>{showSelection(f);filter()};
  }
  input.value=params.get("q")||"";
  let results,page=0;
  function render(sync=true){
    const size=study?3:Number(root.querySelector(".pageSize").value);
    const pages=Math.ceil(results.length/size);
    page=Math.min(page,Math.max(0,pages-1));
    const current=new URLSearchParams({resources:"1"});
    for(const f of filters)if(f.value&&!(f.name==="size"&&size===9))current.set(f.name,f.value);
    if(input.value.trim())current.set("q",input.value.trim());
    const extra=current.size-1-Number(current.has("size"));
    if(topic)current.set("topic",topic);
    if(issue)current.set("issue",issue.issue);
    if(sync||params.has("resources")){
      document.querySelectorAll(".brandStrip a").forEach((a,i)=>{
        const next=new URLSearchParams(current);
        if(brands[i])next.set("brand",brandIds[brands[i]]);
        a.href=route+"?"+next;
      });
    }
    if(brand)current.set("brand",brandIds[brand]);
    root.querySelectorAll("[data-theme],[data-path]").forEach(a=>{
      const key=a.dataset.theme||a.dataset.path;
      const selected=topic===key||a.dataset.theme==="add_camera_via_hub"&&topic==="add_camera_direct";
      const next=new URLSearchParams(current);
      if(selected&&a.dataset.theme)next.delete("topic");else next.set("topic",key);
      a.href=route+"?"+next;
      if(selected)a.setAttribute("aria-current","true");
    });
    revealTheme(strip);
    toggle.querySelector("span").textContent=extra?`(${extra})`:"";
    if(page)current.set("page",page+1);
    if(sync)history.replaceState(null,"",route+"?"+current);
    root.querySelector("h2 small").textContent=formatCount(results.length);
    const filtered=!!(extra||topic||issue);
    const reset=filtered?route+"?resources=1"+(brand?"&amp;brand="+brandIds[brand]:""):route;
    records.innerHTML=results.slice(page*size,(page+1)*size).map(resourceCard).join("")||emptyState(reset,filtered);
    pager.innerHTML=pages<2?"":`${tool("ChevronLeft",L("上一页","Previous page"),"prev")}<span>${page+1} / ${pages}</span>${tool("ChevronRight",L("下一页","Next page"),"next")}`;
    if(pages>1){
      pager.firstElementChild.disabled=page===0;
      pager.lastElementChild.disabled=page===pages-1;
    }
  }
  function filter(sync=true){
    page=sync?0:Math.max(0,Math.floor(Number(params.get("page"))||1)-1);
    const terms=words(input.value);
    results=list.filter(r=>(!topic||(topic==="add_camera_direct"?directAdd(r):r.themes.includes(topic)))&&
      (!issue||r.issue===issue.issue&&Date.parse(r.date)<=reference&&Date.parse(r.date)>reference-30*86400000)&&
      filters.every(f=>["size","sort"].includes(f.name)||!f.value||r[f.name]===f.value)&&searchMatch(r,terms));
    if(root.querySelector('[name="sort"]').value==="date")results.sort(byDate);
    render(sync);
  }
  input.oninput=()=>filter();
  pager.onclick=e=>{
    const b=e.target.closest("button");
    if(!b||b.disabled)return;
    page+=b.dataset.act==="next"?1:-1;
    render();
    root.focus({preventScroll:true});
    root.scrollIntoView();
  };
  filter(false);
}
const pendingLabel=L("详情待补全","Details pending");
function summaryText(r){
  const text=cleanExcerpt(r.excerpt);
  return cleanTitle(text)===displayTitle(r)?"":text;
}
const analysisLabels={
  curated:L("人工撰写","Editorial"),
  glossary_rule:L("术语规则生成","Glossary rules"),
  template:L("主题摘要","Topic template")
};
const pendingReasons={
  http_403:L("来源限制访问","Source access restricted"),
  robots_unavailable_403_assume_disallowed:L("来源未开放采集","Crawling not permitted"),
  detail_page_no_body_text:L("未获取到正文","No body text available")
};
function summaries(r,full=false){
  const excerpt=summaryText(r),reason=full&&pendingReasons[r.enrichment_error];
  const provenance=full&&analysisLabels[r.analysis_source];
  return `${r.is_thin?`<span class="pending">${pendingLabel}${reason?" · "+reason:""}</span>`:""}
    ${excerpt?`<p class="${full?"summary":"checkLine"}" dir="auto">${esc(excerpt)}</p>`:""}
    ${r.summary_zh?`<p class="translation" lang="zh-CN"><strong>${L("中文摘要","Chinese summary")}</strong>${esc(cleanExcerpt(r.summary_zh))}</p>`:""}
    ${provenance?`<small class="analysisSource">${provenance}</small>`:""}`;
}
function designNotes(r){
  const voice=r.type==="voice";
  const cause=voice&&r.cause_zh?.replace(/^可能原因[：:]\s*/,"");
  const suggestion=r.suggestion_zh?.replace(/^设计(?:建议|启示)[：:]\s*/,"");
  if(!cause&&!suggestion)return "";
  return `<aside class="designNotes" lang="zh-CN">
    ${cause?`<p><strong>${L("可能原因","Possible cause")}</strong><small>${L("推断","Inference")}</small>${esc(cause)}</p>`:""}
    ${suggestion?`<p><strong>${voice?L("设计建议","Design suggestion"):L("设计启示","Design takeaway")}</strong>${esc(suggestion)}</p>`:""}
  </aside>`;
}
function gallery(r){
  const photos=new Map();
  for(const image of r.images||[]){
    if(!photos.has(image.url)&&!image.type?.includes("fallback"))photos.set(image.url,image);
  }
  if(!photos.size)return "";
  const first=photos.values().next().value;
  const strip=photos.size>1?`<div class="galleryStrip" role="group" aria-label="${L("原文图片","Source images")}">
    ${[...photos].map(([url,img],i)=>`<button type="button" aria-pressed="${i===0}"
      aria-label="${esc(`${i+1} / ${photos.size} · ${img.alt||r.title}`)}" data-label="${imageLabel(img.type)}" data-source="${esc(img.source||r.image_source)}">
      <img src="${esc(url)}" alt="${esc(img.alt||r.title)}" loading="lazy" decoding="async">
    </button>`).join("")}</div>`:"";
  return `<div class="sourceGallery"><div class="photo">${itemPicture(r,first)}</div>
    <div class="credit"><small>${L("图片来源","Image source")} · <span>${esc(first.source||r.image_source)}</span></small></div>${strip}</div>`;
}
function detailBody(r){
  const tags=unique([r.priority,r.category,...themeLabels(r),...r.concept_tags,r.hub_model].filter(Boolean));
  const outline=r.detail_outline?.length?`<section class="outline"><h3>${L("原文大纲","Article outline")}</h3>
    <ul>${r.detail_outline.map(line=>`<li dir="auto">${esc(cleanExcerpt(line))}</li>`).join("")}</ul></section>`:"";
  return `<div class="line wrap sourceLinks"><div class="byline">${appIcon(itemBrand(r))}<span>${esc(sourceMeta(r))}</span></div>
      ${external(r.url,L("查看原文","View source"))}</div>
    ${r.originalTitle!==displayTitle(r)&&r.originalTitle!==summaryText(r)?`<p class="originalTitle" dir="auto">${esc(r.originalTitle)}</p>`:""}
    ${summaries(r,true)}
    ${designNotes(r)}
    ${gallery(r)}
    ${outline}
    ${r.reading_summary_zh?`<details class="readingSummary"><summary>${L("资料摘录","Reading notes")}</summary>
      <p lang="zh-CN">${esc(cleanExcerpt(r.reading_summary_zh))}</p></details>`:""}
    <p class="detailTags">${esc(tags.join(" · "))}</p>
    <div class="line wrap sourceLinks">${tool("Copy",L("复制资料和出处","Copy with source"),"text:"+r.id)}</div>`;
}
