const $=s=>document.querySelector(s);
const main=$("main"),dialog=$("#detail"),notice=$("#notice");
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const icon=(name,size=17)=>`<svg aria-hidden="true" viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">${ICONS[name]}</svg>`;
const tool=(name,label,act,cls="")=>`<button class="icon ${cls}" title="${esc(label)}" aria-label="${esc(label)}" data-act="${esc(act)}">${icon(name)}</button>`;
const external=(url,label)=>/^https:\/\//.test(url)?`<a class="link" target="_blank" rel="noopener noreferrer" href="${esc(url)}">${esc(label)}${icon("ArrowUpRight",14)}</a>`:"";
const asset=key=>`assets/${encodeURIComponent(key)}.webp`;
const unique=list=>[...new Set(list)];
function appIcon(b,defer=false){
  const id=appIcons[canonical(b)];
  if(!id)return "";
  const key="icon-"+id;
  const src=defer?`data-icon="${key}"`:`srcset="${asset("56-"+key)} 2x" src="${asset("28-"+key)}" loading="lazy"`;
  return `<img class="appIcon" ${src} decoding="async" alt="">`;
}
// Most originals are already close to the 2x step size. Cap the larger ones.
const largeFrames=new Set(["ipc-tp-zone","reo-hub0","tp-home","tp-ethernet-find","tp-lan0","tp-lan1",
  "eu-s1-guard","eu-s1-cross","eu-s1-rules","eu-s1-home","eu-s1-report"]);
function flowImage(key,label,cover=false){
  if(imageURL(key))return `<img loading="lazy" decoding="async" src="${esc(imageURL(key))}" alt="${esc(label)}">`;
  const small=asset((cover?"204-":"408-")+key);
  const large=asset((cover?"408-":largeFrames.has(key)?"816-":"")+key);
  return `<img loading="lazy" decoding="async" srcset="${large} 2x" src="${small}" data-original="${asset(key)}" alt="${esc(label)}">`;
}
const pages={news:L("行业雷达","News"),home:L("产品更新","Updates"),compare:L("竞品做法","Compare"),voice:L("用户吐槽","Feedback")};
const compareHeading=L("同一功能，各家怎么做","How each brand does it");
const meta=r=>[r.brand,r.version,r.date?.replaceAll("-",".")].filter(nonempty).join(" · ");
let section,brand,study,watch=[],timer;
try{
  const saved=JSON.parse(localStorage.getItem("parallax.saved"));
  if(Array.isArray(saved))watch=unique(saved.filter(id=>typeof id==="string"&&/^[\w-]+$/.test(id)).map(studyId));
}catch{}
// Bookmarks identify a record, never a second copy of its content.
const findItem=id=>allStudies().find(s=>s.id===id)||boards.get("picks")?.items.find(r=>r.id===id);
function toast(message){
  clearTimeout(timer);
  (dialog.open?dialog:document.body).append(notice);
  notice.textContent=message;
  notice.style.display="block";
  timer=setTimeout(()=>notice.style.display="none",2400);
}
function saveControl(id){
  const saved=watch.includes(id);
  return tool(saved?"BookmarkCheck":"Bookmark",saved?L("取消收藏","Unsave"):L("收藏","Save"),"save:"+id,saved?"saved":"");
}
function toggleSave(id){
  watch=watch.includes(id)?watch.filter(x=>x!==id):[id,...watch];
  try{
    localStorage.setItem("parallax.saved",JSON.stringify(watch));
  }catch{toast(L("仅在本次浏览中保留","Saved for this session"))}
  document.querySelectorAll('[data-act^="save:"]').forEach(b=>{
    if(b.dataset.act.slice(5)!==id)return;
    const next=document.createElement("template");
    next.innerHTML=saveControl(id);
    const focused=b===document.activeElement;
    const replacement=next.content.firstElementChild;
    b.replaceWith(replacement);
    if(focused)replacement.focus({preventScroll:true});
  });
  $('[data-act="saved"]').innerHTML=icon(hasSaved()?"BookmarkCheck":"Bookmark");
  if(dialog.open&&$(".savedList"))picker(true);
}
const hasSaved=()=>watch.length>0;
const copyImage=key=>tool("Copy",L("复制图片","Copy image"),"image:"+key,"picCopy");
const copyText=(id,part="")=>tool("Copy",L("复制结论","Copy finding"),"text:"+id+":"+part,"textCopy");
const matches=b=>!brand||brand===canonical(b);
const sourceText=refs=>unique(refs.map(r=>`${[meta(r),r.scene].filter(nonempty).join(" · ")}\n${(r.urls||[r.url]).join("\n")}`)).join("\n");
const lesson=(s,part)=>s.cover?s[part]:say(s[part]);
function citation(id,part){
  const item=findItem(id);
  if("change_zh" in item)return [item.change_zh,item.check_zh,meta(item),item.source_url].filter(nonempty).join("\n");
  const r=scopedStudy(item,brand);
  if(r.topic_zh)return [r.title,r.summary,...r.rows.map(row=>
    [row.brand,row.path_zh,...row.source_urls].filter(nonempty).join("\n"))].join("\n");
  const refs=part==="take"?r.rows.filter(x=>x.brand===r.example):r.rows;
  return [r.title,part==="take"?lesson(r,"take"):part==="avoid"?lesson(r,"caution"):r.summary,sourceText(refs)].join("\n");
}
async function png(key){
  const photo=new Image();
  photo.src=asset(key);
  await photo.decode();
  const canvas=document.createElement("canvas");
  canvas.width=photo.naturalWidth;
  canvas.height=photo.naturalHeight;
  canvas.getContext("2d").drawImage(photo,0,0);
  return new Promise((resolve,reject)=>canvas.toBlob(b=>b?resolve(b):reject(new Error("PNG")),"image/png"));
}
async function copy(button,type,id,part){
  const image=type==="image";
  try{
    if(image){
      // Call write synchronously in the click handler, including on Safari.
      await navigator.clipboard.write([new ClipboardItem({"image/png":png(id)})]);
    }else{
      const text=citation(id,part);
      try{await navigator.clipboard.writeText(text)}catch{
        const input=document.createElement("textarea");
        input.value=text;
        (dialog.open?dialog:document.body).append(input);
        input.select();
        try{if(!document.execCommand("copy"))throw new Error("Clipboard")}finally{input.remove();button.focus({preventScroll:true})}
      }
    }
    button.innerHTML=icon("Check");
    setTimeout(()=>button.innerHTML=icon("Copy"),1400);
    toast(image?L("图片已复制","Image copied"):L("已复制结论和出处","Finding and sources copied"));
  }catch{
    if(!image)return toast(L("无法复制，请允许剪贴板访问","Allow clipboard access to copy"));
    const a=document.createElement("a");
    a.href=asset(id);
    a.download=`Lumo-${id}.webp`;
    a.click();
    toast(L("无法写入剪贴板，已改为下载原图","Clipboard unavailable. Downloading the original instead."));
  }
}

document.addEventListener("error",e=>{
  const img=e.target;
  if(!(img instanceof HTMLImageElement))return;
  if(img.dataset.original&&img.currentSrc!==new URL(img.dataset.original,location.href).href){
    img.removeAttribute("srcset");
    img.src=img.dataset.original;
    delete img.dataset.original;
    return;
  }
  if(img.classList.contains("appIcon")){img.remove();return}
  const strip=img.closest(".officialShots");
  if(strip){
    img.closest("button").remove();
    if(!strip.children.length)strip.outerHTML=`<p class="missing">${L("截图加载失败，请查看官方来源","Screenshots unavailable. See source.")}</p>`;
    return;
  }
  if(img.closest(".enlarged .photo")){
    img.hidden=true;
    $(".credit span").textContent=L("截图加载失败","Image unavailable");
    return;
  }
  const picture=img.closest(".preview,.guideArt,.pickPhoto,.newsPhoto");
  if(picture){picture.remove();return}
  if(img.closest(".stepFrame")){
    const item=img.closest("li"),row=item.closest(".pathRow");
    item.querySelector(".picCopy")?.remove();
    item.querySelector(".stepFrame").remove();
    item.classList.remove("wide");
    if(!row.querySelector(".stepFrame")){
      row.classList.add("textPath");
      row.querySelector(".pageDots")?.remove();
    }
    measureRails.forEach(measure=>measure());
  }
},true);

const checkText=text=>nonempty(text)?`<p class="check"><strong>${L("可以检查","Check")}</strong>${esc(text)}</p>`:"";
const originalText=text=>nonempty(text)?`<h3>${L("原文","Original text")}</h3><p class="summary" dir="auto">${esc(text)}</p>`:"";
const byline=r=>meta(r)?`<div class="byline">${appIcon(r.brand)}<span>${esc(meta(r))}</span></div>`:"";
const emptyBrand=()=>`<p class="emptyList">${brand?L("这个品牌暂无内容","Nothing for this brand yet"):L("暂无内容","Nothing here yet")}
  ${brand?`<br><a class="link" href="#${section}">${L("查看全部品牌","All brands")}${icon("ChevronRight")}</a>`:""}</p>`;
function imageSource(url,height){
  // Resize only known App Store thumbnail URLs. Leave other source URLs intact.
  const size=url.match(/^https:\/\/is\d+-ssl\.mzstatic\.com\/image\/thumb\/.+\/(\d+)x(\d+)bb\.(jpg|png)$/i);
  if(!size||height>=Number(size[2]))return `src="${esc(url)}"`;
  const resized=h=>url.slice(0,url.lastIndexOf("/")+1)+`${Math.ceil(h*size[1]/size[2])}x${h}bb.${size[3]}`;
  const largeHeight=Math.min(height*2,Number(size[2]));
  const large=largeHeight<size[2]?resized(largeHeight):url;
  return `srcset="${esc(large)} ${largeHeight/height}x" src="${esc(resized(height))}" data-original="${esc(url)}"`;
}
function pickImage(r,detail=false,hero=false){
  const sample=r.image_note==="应用商店示意图";
  if(!imageURL(r.image_url)||!(r.image_note==="真实界面"||detail&&sample))return "";
  const height=detail?(sample?260:Math.ceil(innerHeight/2)):hero?(innerWidth<=950?180:290):(innerWidth<=730?112:126);
  return `<figure class="${detail?"pickPhoto":"preview"} ${sample?"sample":"actual"}">
    <img loading="lazy" decoding="async" ${imageSource(imageURL(r.image_url),height)} alt="${esc(r.brand)}">
    <figcaption>${esc(r.image_note)}${sample?" · 非本版本截图":""}</figcaption></figure>`;
}
function changeCard(r,hero=false){
  const verified=r.hero_eligible===true&&r.image_note==="真实界面"&&r.image_is_version_specific!==false;
  const image=hero&&!verified?"":pickImage(r,false,hero);
  return `<article class="paper change ${hero?"hero":""} ${image?"illustrated":"textCard"}">
    <div class="copyBlock">
      ${byline(r)}
      <h2><button class="stretch" data-act="open:${esc(r.id)}">${esc(r.change_zh)}</button></h2>
      ${checkText(r.check_zh)}
    </div>${image}</article>`;
}
const updateClock=new Intl.DateTimeFormat("sv-SE",{timeZone:"Asia/Shanghai",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit"});
function boardTimes(data){
  const time=(label,value)=>value?`<time datetime="${esc(value)}">${label} ${updateClock.format(new Date(value))}</time>`:"";
  const checked=time(L("最近检查","Last checked"),data.last_checked_at);
  const updated=time(L("内容更新","Content updated"),data.content_updated_at);
  const generated=!checked&&!updated?time(L("生成时间","Generated"),data.generated_at):"";
  return checked||updated||generated?`<div class="boardTimes">${checked}${updated}${generated}</div>`:"";
}
function boardHeading(data,visible,isPicks){
  const day=value=>value?updateClock.format(new Date(value)).slice(0,10):"";
  const checked=day(data.last_checked_at),updated=day(data.content_updated_at);
  const unchanged=isPicks&&checked===day(new Date())&&updated&&updated<checked;
  const n=visible===data.count?visible:`${visible} / ${data.count}`;
  const until=data.reference_date&&checked!==data.reference_date?
    L(`截至 ${data.reference_date}，`,`As of ${data.reference_date}. `):"";
  const note=isPicks?
    L(`${n} 条变化 · 同一版本的不同改动分开计数`,`${n} changes · Each change in a release counts separately`):
    L(`${n} 组问题 · ${until}按社区发帖数统计`,`${n} issues · ${until}Counts reflect community posts`);
  return `<div class="deskHeading boardHeading line wrap"><div>
    <h1>${isPicks?L("产品更新","Product updates"):L("大家在反馈什么","Community feedback")}</h1>
    <p>${esc(note)}${unchanged?L(" · 今日无新增精选"," · No new picks today"):""}</p></div>${boardTimes(data)}</div>`;
}
const features={"":"All","直播":"Live","回放":"Playback","检测":"Detection","通知":"Alerts","隐私":"Privacy","配网":"Setup",
  "基站":"Hub","跨镜追踪":"Cross-camera tracking","安全报告":"Security reports"};
const batchSize=12;
let feature="",limit=batchSize;
function home(container,data){
  const list=data.items.filter(r=>nonempty(r.change_zh)&&matches(r.brand)&&(!feature||r.feature===feature));
  const top=list.slice(0,3),rest=list.slice(3,limit);
  const filters=`<div class="featureBar" role="group" aria-label="${L("功能","Feature")}">${Object.entries(features).map(([key,en])=>
    `<button data-feature="${key}" aria-pressed="${feature===key}">${L(key||"全部",en)}</button>`).join("")}</div>`;
  const empty=feature?`<p class="emptyList">${L("当前筛选下暂无变化","No changes match these filters")}</p>`:emptyBrand();
  container.innerHTML=boardHeading(data,list.length,true)+filters+
    (top.length?`<section class="spotlight ${top.length===3?"featured":"papers"}">${top.map((r,i)=>changeCard(r,top.length===3&&i===0)).join("")}</section>`:empty)+
    (rest.length?`<section class="papers morePicks">${rest.map(r=>changeCard(r)).join("")}</section>`:"")+
    (list.length>limit?`<button class="showMore link">${L("查看更多","Show more")}${icon("ChevronDown",16)}</button>`:"");
  const bar=container.querySelector(".featureBar");
  bar.onclick=e=>{
    const button=e.target.closest("[data-feature]");
    if(!button||feature===button.dataset.feature)return;
    feature=button.dataset.feature;
    limit=batchSize;
    home(container,data);
    container.querySelector('[aria-pressed="true"]').focus({preventScroll:true});
  };
  const more=container.querySelector(".showMore");
  if(more)more.onclick=e=>{
    const grid=container.querySelector(".morePicks"),start=grid.children.length;
    grid.insertAdjacentHTML("beforeend",list.slice(limit,limit+batchSize).map(r=>changeCard(r)).join(""));
    limit+=batchSize;
    if(limit>=list.length)more.remove();
    if(!e.detail)grid.children[start].querySelector("button").focus();
  };
}
function pickDetail(r){
  const label=/^https:\/\/apps\.apple\.com\//.test(r.source_url)?"App Store":L("查看原文","View source");
  modal(r.change_zh,`<div class="line wrap sourceLinks">${byline(r)}
    ${external(r.source_url,label)}</div>
    ${nonempty(r.feature)?`<p class="feature">${esc(r.feature)}</p>`:""}
    ${checkText(r.check_zh)}
    ${originalText(r.original_text)}
    ${pickImage(r,true)}${copyText(r.id)}`,r.id,"resourceDetail");
}

function issueBrands(group,selected){
  const counts=new Map();
  for(const [raw,n] of Object.entries(group.brands||{})){
    const b=canonical(raw);
    if(b&&(!selected||selected===b)&&n)counts.set(b,(counts.get(b)||0)+n);
  }
  return counts;
}
function issueSource(group,selected){
  const brands=issueBrands(group,selected);
  const n=selected?brands.get(selected):group.count_30d;
  const posts=count(n)?L(`${n} 帖`,`${n} ${n===1?"post":"posts"}`):"";
  const names=[...brands.keys()].filter(b=>b!=="综合论坛");
  const shortNames={Aqara:"绿米","乐橙 Imou":"乐橙"};
  const shown=names.slice(0,3).map(b=>L(shortNames[b]||b,brandName(b)));
  const source=[posts,shown.join(L("、",", "))].filter(Boolean).join(" · ");
  const more=names.length>3?L(` 等 ${names.length} 个品牌`,` (${names.length} brands)`):"";
  return source?`<p class="issueSource"><span>${esc(source)}</span>${more}</p>`:"";
}
function issueStats(group){
  const brands=issueBrands(group);
  const now=group.count_30d,prev=group.count_prev_30d;
  return `${count(now)||count(prev)?`<div class="issueStats">
    ${count(now)?`<span>${L("近 30 天","Last 30 days")} <b>${now}</b> ${L("帖","posts")}</span>`:""}
    ${count(prev)?`<span>${L("前 30 天","Prior 30 days")} ${prev} ${L("帖","posts")}</span>`:""}
    </div>`:""}${brands.size?`<div class="issueBrands">${[...brands].map(([b,n])=>
      `<span>${esc(brandName(b))} ${n}</span>`).join("")}</div>`:""}`;
}
function feedback(data){
  const groups=data.items.filter(g=>nonempty(g.issue_zh)&&(!brand||issueBrands(g,brand).size));
  return `${boardHeading(data,groups.length,false)}
    ${groups.length?`<section class="papers issues">${groups.map(g=>`<article class="paper issue">
      <h2><button class="stretch" data-act="issue:${esc(g.issue)}"><span>${esc(g.issue_zh)}</span></button></h2>
      ${issueSource(g,brand)}${checkText(g.check_zh)}
    </article>`).join("")}</section>`:emptyBrand()}`;
}
function issueDetail(id){
  const g=boards.get("pains")?.items.find(group=>group.issue===id);
  if(!g)return;
  const examples=(g.items||[]).map(p=>{
    const title=nonempty(p.title_zh)?`<p>${esc(p.title_zh)}</p>`:"";
    const original=originalText(p.original_text);
    const link=external(p.source_url,L("查看原帖","View post"));
    if(!title&&!link&&!original)return "";
    return `<li>${title}<div class="line wrap">${byline(p)}${link}</div>${original}</li>`;
  }).join("");
  modal(g.issue_zh,`${issueStats(g)}${checkText(g.check_zh)}${examples?`<ul class="examples">${examples}</ul>`:""}`,"","issueDetail");
}

const newsLink=r=>`href="${esc(r.source_url)}" target="_blank" rel="noopener noreferrer"`;
function newsCard(r){
  const top=r.priority==="P0";
  const photo=r.image_url?`<figure class="newsPhoto"><img loading="lazy" decoding="async" referrerpolicy="strict-origin"
    src="${esc(r.image_url)}" alt="${esc(r.image_note)}"></figure>`:"";
  return `<article class="paper newsCard${top?" priority":""}">
    <div class="newsMeta">${top?'<b>P0</b>':""}<span>${L(r.category,newsCategories[r.category])}</span>
      ${r.brands.length?`<span class="newsBrands">${esc(r.brands.join(L("、",", ")))}</span>`:""}</div>
    <h2><a class="stretch" ${newsLink(r)}>${esc(r.title_zh)}</a></h2>${photo}
    <p class="newsSummary">${esc(r.summary_zh)}</p>
    <p class="check"><strong>${L("对设计意味着什么","Design implications")}</strong>${esc(r.why_it_matters_zh)}</p>
    <footer class="line"><span>${esc(r.source)}</span><time datetime="${r.date}">${r.date.replaceAll("-",".")}</time></footer>
  </article>`;
}
function setNewsTime(container,data,report){
  const added=newsAdditions(data,report);
  const time=container.querySelector(".newsHeading time");
  time.dateTime=added===0?data.last_checked_at:data.content_updated_at;
  const date=new Date(time.dateTime).toLocaleDateString(L("zh-CN","en-US"),
    {timeZone:"Asia/Shanghai",month:L("long","short"),day:"numeric"});
  if(added===null)time.textContent=L(`最近更新于 ${date}`,`Last updated ${date}`);
  else if(added===0)time.textContent=L(`${date}已检查 · 暂无新增`,`Checked ${date} · No new items`);
  else time.textContent=L(`${date}更新 · 新增 ${added} 条`,`Updated ${date} · ${added} new ${added===1?"item":"items"}`);
}
function news(container,data){
  const active=container.querySelector('[data-category][aria-pressed="true"]')?.dataset.category||"";
  const sorted=data.items.slice().sort((a,b)=>Number(b.priority==="P0")-Number(a.priority==="P0")||b.date.localeCompare(a.date));
  const filters=["",...Object.keys(newsCategories)].map(key=>{
    const n=key?sorted.filter(r=>r.category===key).length:sorted.length;
    return `<button data-category="${key}" aria-pressed="${key===active}">${key?L(key,newsCategories[key]):L("全部","All")} <span>${n}</span></button>`;
  }).join("");
  container.innerHTML=`<div class="deskHeading boardHeading newsHeading line wrap">
    <div><h1>${L("行业雷达","Industry radar")}</h1><p>${L("IPC 摄像机行业动态与新闻","IP camera industry news and updates")}</p></div>
    <div class="boardTimes"><time aria-live="polite"></time></div></div>
    <div class="featureBar newsFilters" role="group" aria-label="${L("新闻分类","News category")}">${filters}</div>
    <section class="newsList"></section>`;
  setNewsTime(container,data);
  const bar=container.querySelector(".newsFilters"),list=container.querySelector(".newsList");
  function display(key){
    const items=key?sorted.filter(r=>r.category===key):sorted;
    list.innerHTML=items.length?`<div class="papers">${items.map(newsCard).join("")}</div>`:
      `<p class="emptyList" role="status">${L("这个分类暂无新闻","No news in this category yet")}</p>`;
  }
  bar.onclick=e=>{
    const button=e.target.closest("[data-category]");
    if(!button||button.getAttribute("aria-pressed")==="true")return;
    bar.querySelector('[aria-pressed="true"]').setAttribute("aria-pressed","false");
    button.setAttribute("aria-pressed","true");
    display(button.dataset.category);
  };
  display(active);
}

const studyUrl=(s,b="")=>`#compare/${s.id}${b?"?brand="+brandIds[canonical(b)]:""}`;
function scopedStudy(s,b){
  if(!b)return s;
  const rows=s.rows.filter(r=>canonical(r.brand)===b);
  if(s.topic_zh)return {...s,rows,summary:rows.map(r=>[r.path_zh,...r.steps_zh].filter(nonempty).join(" → ")).join(" · ")};
  const summary=rows.map(r=>[r.scene,...r.frames.map(f=>f.label)].filter(nonempty).join(" → ")).join(" · ");
  return {...s,rows,summary,take:"",caution:""};
}
const covers={live:"ipc-tp-2",playback:"tp-playback",settings:"ipc-tp-zone",notifications:"ipc-tp-9",privacy:"ipc-xm-1",
  tracking:"eu-s1-cross",report:"eu-s1-report",setup:"eu-led"};
const topicShots=r=>r.found&&r.screenshot_note!=="未找到"?r.screenshots:[];
function studyCover(s){
  if(s.topic_zh){
    const shots=s.rows.flatMap(topicShots);
    const shot=shots.find(s=>nonempty(s.alt)&&!/\.(png|jpg)$/i.test(s.alt))||shots[0];
    return shot?`<img loading="lazy" decoding="async" src="${esc(imageURL(shot.url))}" alt="${esc(shot.alt||s.title)}">`:"";
  }
  const frames=s.rows.flatMap(r=>r.frames).filter(f=>f.image);
  const cover=frames.find(f=>f.image===(s.cover||covers[s.id]))||frames[0];
  return cover?flowImage(cover.image,cover.label,true):"";
}
function directory(){
  const tasks=allStudies().map(s=>scopedStudy(s,brand)).filter(s=>s.rows.length);
  const n=tasks.length;
  const note=L(`${n} 个功能 · 对比入口、步骤和值得借鉴的地方`,
    `${n} ${n===1?"feature":"features"} · Compare entry points, steps and ideas worth borrowing`);
  const heading=`<div class="deskHeading"><h1>${compareHeading}</h1><p>${esc(note)}</p></div>`;
  if(!tasks.length)return heading+emptyBrand();
  return heading+`<section class="papers directory">${tasks.map(s=>{
    const cover=studyCover(s);
    return `<article class="paper topicCard ${s.id}">
      ${cover?`<div class="guideArt">${cover}</div>`:""}
      ${saveControl(s.id)}
      <h2><a class="stretch" href="${studyUrl(s,brand)}">${esc(s.title)}</a></h2>
      <div class="checkLine"><p class="${s.topic_zh||s.cover?"brief":""}">${esc(s.summary)}</p>${copyText(s.id)}</div>
    </article>`;
  }).join("")}</section>`;
}
function flowRow(r){
  const shots=r.frames.some(f=>f.image);
  const wide=r.frames.some(f=>f.image&&f.wide);
  return `<article class="pathRow ${shots?wide||r.frames.length>2?"long":"short":"textPath"}">
    <div class="pathBrand flex wrap">${appIcon(r.brand)}<strong>${esc(brandName(r.brand))}</strong>
      ${r.scene?`<small class="scene">${esc(r.scene)}</small>`:""}
      <small>${r.frames.length+L(" 步"," steps")}</small>
      <div class="refLinks">${r.urls.map((url,i)=>external(url,i?L("补充说明","More"):L("原始来源","Source"))).join("")}</div>
    </div>
    <ol class="steps" aria-label="${esc(brandName(r.brand))}">${r.frames.map(({label,image,wide,note},i)=>`<li${image&&wide?' class="wide"':""}>
      ${image?`<div class="stepFrame"><button data-act="zoom:${esc(image)}" aria-label="${esc(L("放大","Enlarge")+" "+label)}">
        ${flowImage(image,label)}</button>${note?`<small>${esc(note)}</small>`:""}</div>`:""}
      <span class="caption"><b>${i+1}</b>${esc(label)}${image&&!imageURL(image)?copyImage(image):""}</span>
    </li>`).join("")}</ol>
  </article>`;
}
function modelList(r){
  const label=L("适用型号","Models");
  const models=topicModels(r).join(" · ");
  if(!models||models==="未找到")return `<p class="models">${label} · ${L("未找到","Not found")}</p>`;
  return `<details class="models"><summary>${label}${icon("ChevronDown",14)}</summary><p>${esc(models)}</p></details>`;
}
function topicSources(r){
  const urls=r.source_urls;
  if(!urls.length)return "";
  const label=L("官方来源","Sources");
  const context=[r.brand,r.path_zh||study.title].join(" · ");
  const links=urls.map((url,i)=>{
    const title=`${context} · ${label}${urls.length>1?" "+(i+1):""}`;
    return `<a class="link" href="${esc(imageURL(url))}" target="_blank" rel="noopener noreferrer"
      aria-label="${esc(title)}" title="${esc(title)}">${urls.length===1?label:i+1}${icon("ArrowUpRight",14)}</a>`;
  });
  return `<div class="refLinks">${urls.length>1?`<span>${label}</span>`:""}${links.join("")}</div>`;
}
function officialGallery(r){
  const shots=topicShots(r);
  if(!shots.length)return `<p class="missing">${L("官方截图 · 未找到","Official screenshots · Not found")}</p>`;
  return `<div class="officialShots" aria-label="${L("官方截图","Official screenshots")}">${shots.map((s,i)=>{
    const label=`${r.brand} ${r.path_zh||study.title} ${i+1}`;
    return `<button data-act="zoom" data-source="${esc(imageURL(s.source_url))}" aria-label="${esc(L("放大","Enlarge")+" "+label)}">
      <img loading="lazy" decoding="async" src="${esc(imageURL(s.url))}" alt="${esc(s.alt||label)}"></button>`;
  }).join("")}</div>`;
}
function topicPath(r){
  const path=r.path?L(r.path_zh,r.path==="direct"?"Direct":"Via hub"):"";
  const sources=topicSources(r);
  return `<section class="taskPath" data-path="${esc(r.path)}">
    <div class="flex pathBrand">${appIcon(r.brand)}<h2>${esc(r.brand)}</h2>${path?`<strong>${esc(path)}</strong>`:""}</div>
    ${r.found?`<ol>${r.steps_zh.map(s=>`<li>${esc(s)}</li>`).join("")}</ol>${officialGallery(r)}`:
      `<p class="missing">${L("未找到","Not found")}</p>`}
    ${r.found||sources?`<div class="taskMeta">${r.found?modelList(r):""}${sources}</div>`:""}
  </section>`;
}
function topicComparison(){
  const rows=study.rows.filter(r=>matches(r.brand));
  const brands=unique(rows.map(r=>r.brand));
  const paired=study.id==="add-camera";
  const summary=!brand&&study.summary?`<div class="flex conclusion"><p>${esc(study.summary)}</p>${copyText(study.id)}</div>`:"";
  return `${summary}<section class="compareRail ${paired?"paired":""} ${brand?"focused":""}" aria-label="${esc(study.title)}">
    ${brands.map(b=>{
      const entries=rows.filter(r=>r.brand===b);
      const paths=paired?["direct","via_hub"].map(p=>entries.find(r=>r.path===p)):entries;
      return `<article class="brandColumn" data-brand="${esc(b)}">${paths.map(topicPath).join("")}</article>`;
    }).join("")}
  </section>`;
}
function comparison(){
  const heading=`<a class="link backLink" href="#compare${brand?"?brand="+brandIds[brand]:""}">${icon("ChevronLeft",17)}${pages.compare}</a>
    <div class="flex"><h1>${esc(study.title)}</h1>${saveControl(study.id)}</div>`;
  if(study.topic_zh)return heading+topicComparison();
  const tips=(part,title,text)=>`<section class="advice ${part}"><h2>${icon(part==="take"?"CircleCheck":"CircleAlert",19)}${title}</h2>
    <div class="checkLine"><p>${esc(text)}</p>${copyText(study.id,part)}</div></section>`;
  return `${heading}
    <div class="flex conclusion"><p>${esc(scopedStudy(study,brand).summary)}</p>${copyText(study.id)}</div>
    <section class="routes">${study.rows.filter(r=>matches(r.brand)).map(flowRow).join("")}</section>
    ${brand?"":`<div class="lessons">${tips("take",L("值得借鉴","Worth borrowing"),lesson(study,"take"))}
      ${tips("avoid",L("需要避免","What to avoid"),lesson(study,"caution"))}</div>`}`;
}

function modal(title,html,id="",mode=""){
  if(dialog.contains(notice))document.body.append(notice);
  dialog.className=mode;
  dialog.setAttribute("aria-label",title);
  dialog.innerHTML=`<div class="modalhead line"><h2>${esc(title)}</h2><div class="flex">${id?saveControl(id):""}${tool("X",L("关闭","Close"),"close")}</div></div><div class="modalbody">${html}</div>`;
  if(!dialog.open)dialog.showModal();
  dialog.scrollTop=0;
}
const searchLabel=L("搜索新闻、产品更新、竞品做法和吐槽","Search news, updates, comparisons and feedback");
function hit(r,saved,selected=""){
  if(r.title_zh&&r.category)return `<a class="hit" ${newsLink(r)}><span>${esc(r.title_zh)}
    <small>${pages.news} · ${esc(r.source)} · ${r.date}</small></span></a>`;
  const title=r.title||r.change_zh||r.issue_zh;
  const subtitle=r.rows||r.issue?[selected&&brandName(selected),r.rows?pages.compare:pages.voice].filter(Boolean).join(" · "):meta(r);
  const target=r.rows?`href="${studyUrl(r,selected)}"`:`data-act="${r.issue?"issue:"+esc(r.issue):"open:"+esc(r.id)}"`;
  const tag=r.rows?"a":"button";
  return `<div class="flex"><${tag} class="hit" ${target}><span>${esc(title)}
    ${subtitle?`<small>${esc(subtitle)}</small>`:""}</span>${icon("ChevronRight")}</${tag}>${saved?saveControl(r.id):""}</div>`;
}
const lastCopy=L("暂时显示上次加载的内容。","Showing the last available copy. ");
const unavailable=L("部分内容暂时不可用","Some data unavailable");
const skeleton=(n=6)=>`<div class="papers skeleton" aria-busy="true">${'<div class="paper" aria-hidden="true"><i></i><i></i><i></i></div>'.repeat(n)}</div>`;
async function picker(saved=false){
  const input=`<label class="flex qwrap">${icon("Search")}<input type="search" class="qinput" autocomplete="off"
    aria-label="${searchLabel}" placeholder="${searchLabel}"></label>`;
  modal(saved?L("我的收藏","Saved"):searchLabel,`${saved?"":input}<div class="results ${saved?"savedList":""}" aria-live="polite"></div>`,"","picker");
  const results=$(".results");
  if(saved){
    const showSaved=(status="")=>{
      const savedRows=watch.map(findItem).filter(Boolean);
      if(!status&&savedRows.length<watch.length)status=L("部分收藏已不在本期精选中","Some bookmarks are no longer in the current selection");
      results.innerHTML=(status?`<p class="resultCount">${status}</p>`:"")+savedRows.map(r=>hit(r,true)).join("")||
        `<p class="emptyList">${L("还没有收藏","No saved items")}</p>`;
    };
    const needed=watch.length?["topics"]:[];
    if(watch.some(id=>!studies.some(s=>s.id===id)))needed.push("picks");
    if(needed.length){
      const previous=needed.map(cachedBoard);
      if(previous.some(Boolean)||watch.some(findItem))showSaved();
      else results.innerHTML=skeleton(1);
      const loaded=await Promise.allSettled(needed.map(boardForPicker));
      if(!results.isConnected)return;
      if(loaded.some(r=>r.status==="rejected"))showSaved(unavailable);
      else if(loaded.some(r=>r.value.stale))showSaved(lastCopy);
      else if(loaded.some((r,i)=>r.value.data!==previous[i]))showSaved();
    }else showSaved();
    return;
  }
  const field=$(".qinput");
  field.focus();
  field.oninput=async()=>{
    const query=field.value.trim();
    if(!query){results.replaceChildren();return}
    const requests=await Promise.allSettled(Object.keys(boardPaths).map(boardForPicker));
    if(!field.isConnected||field.value.trim()!==query)return;
    const partial=requests.some(r=>r.status==="rejected");
    const rows=searchResults(query);
    const selected=words(query).find(t=>t.brand)?.brand;
    results.innerHTML=`<span class="resultCount">${L(`${rows.length} 条结果`,`${rows.length} results`)}
      ${partial?unavailable:requests.some(r=>r.value.stale)?lastCopy:""}</span>`+rows.map(r=>hit(r,false,selected)).join("");
    results.scrollTop=0;
  };
  field.onkeydown=e=>{if(e.key==="Enter"&&!e.isComposing)results.querySelector(".hit")?.click()};
}

function zoom(button){
  const row=button.closest(".pathRow,.taskPath");
  const official=row.classList.contains("taskPath");
  const frames=[...row.querySelectorAll(".stepFrame button,.officialShots button")];
  let i=frames.indexOf(button);
  const title=official?[row.querySelector("h2").textContent,row.querySelector("strong")?.textContent||study.title].join(" · "):
    row.querySelector("strong").textContent;
  modal(title,`<div class="photo"><img alt=""></div>
    <div class="line credit">
      ${frames.length>1?tool("ChevronLeft",L(official?"上一张":"上一步","Previous"),"prev"):""}
      <span aria-live="polite"></span><div class="imageCopy"></div>
      ${frames.length>1?tool("ChevronRight",L(official?"下一张":"下一步","Next"),"next"):""}
    </div>`,"","enlarged");
  function show(step){
    i=(step+frames.length)%frames.length;
    const frame=frames[i],img=frame.querySelector("img");
    const key=frame.dataset.act.slice(5),remote=official||!!imageURL(key);
    const photo=$(".photo"),full=photo.querySelector("img");
    photo.classList.remove("actualSize");
    photo.classList.toggle("wide",!!frame.closest(".wide"));
    full.hidden=false;
    full.src=remote?img.src:asset(key);
    full.alt=img.alt;
    photo.scrollTo(0,0);
    $(".credit span").textContent=`${i+1} / ${frames.length}`+(official?"":`  ${img.alt}`);
    $(".imageCopy").innerHTML=official?external(frame.dataset.source,L("官方来源","Source")):remote?"":copyImage(key);
  }
  const photo=$(".photo");
  photo.onclick=()=>photo.classList.toggle("actualSize");
  show(i);
  if(frames.length<2)return;
  $('[data-act="prev"]').onclick=()=>show(i-1);
  $('[data-act="next"]').onclick=()=>show(i+1);
  let start;
  photo.ontouchstart=e=>{start=e.touches.length===1&&!photo.classList.contains("actualSize")?e.touches[0]:null};
  photo.ontouchend=e=>{
    if(!start)return;
    const end=e.changedTouches[0],dx=start.clientX-end.clientX;
    if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(start.clientY-end.clientY))show(i+Math.sign(dx));
    start=null;
  };
}
function bindRail(rail){
  const items=[...rail.children];
  const dots=document.createElement("div");
  dots.className="pageDots";
  rail.after(dots);
  let stops=[],current=-1;
  function sync(){
    if(!stops.length)return;
    const left=rail.scrollLeft;
    const nearest=stops.reduce((best,x,i)=>Math.abs(x-left)<Math.abs(stops[best]-left)?i:best,0);
    if(nearest===current)return;
    current=nearest;
    [...dots.children].forEach((b,i)=>{
      if(i===current)b.setAttribute("aria-current","true");
      else b.removeAttribute("aria-current");
    });
  }
  function go(i){
    rail.scrollTo({left:stops[i],behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"instant":"smooth"});
  }
  function measure(){
    const end=rail.scrollWidth-rail.clientWidth;
    dots.replaceChildren();
    stops=[];
    current=-1;
    for(const item of items)item.removeAttribute("data-stop");
    if(end<2||items.length<2)return;
    const first=items[0].getBoundingClientRect().left;
    const rects=items.map(item=>item.getBoundingClientRect());
    // A wide walkthrough can share a rail with individual phone screenshots.
    for(let i=0;i<items.length;){
      items[i].setAttribute("data-stop","");
      const left=Math.min(end,rects[i].left-first);
      stops.push(left);
      if(left===end)break;
      i++;
      while(i<rects.length&&rects[i].right-first<=left+rail.clientWidth+1)i++;
    }
    stops.forEach((_,i)=>{
      const b=document.createElement("button");
      const label=L(`第 ${i+1} 页，共 ${stops.length} 页`,`Page ${i+1} of ${stops.length}`);
      b.setAttribute("aria-label",label);
      b.title=label;
      b.onclick=()=>go(i);
      b.onkeydown=e=>{
        const index={ArrowLeft:i-1,ArrowRight:i+1,Home:0,End:stops.length-1}[e.key];
        if(!dots.children[index])return;
        e.preventDefault();
        dots.children[index].focus({preventScroll:true});
        go(index);
      };
      dots.append(b);
    });
    sync();
  }
  rail.onscroll=sync;
  measure();
  return measure;
}

function brandBar(available,route){
  const link=b=>`<a href="${route}${b?"?brand="+brandIds[b]:""}" ${brand===b?'aria-current="true"':""}>${b?appIcon(b,true)+esc(brandName(b)):L("全部","All")}</a>`;
  const shown=available.filter(b=>study||firstBrands.includes(b)||brand===b);
  const more=available.filter(b=>!shown.includes(b));
  return `<div class="brandBar"><div class="brandStrip" role="group" aria-label="${L("品牌","Brand")}">${["",...shown].map(link).join("")}</div>
    ${more.length?`<details class="moreBrands"><summary>${L("更多","More")}${icon("ChevronDown",15)}</summary>
    <div>${more.map(link).join("")}</div></details>`:""}</div>`;
}
function loadBrandIcons(container){
  for(const img of container.querySelectorAll("img[data-icon]")){
    img.srcset=asset("56-"+img.dataset.icon)+" 2x";
    img.src=asset("28-"+img.dataset.icon);
    delete img.dataset.icon;
  }
}
function fitBrands(){
  const strip=$(".brandStrip"),menu=$(".moreBrands>div");
  if(!strip)return;
  if(!menu)return loadBrandIcons(strip);
  for(const link of menu.querySelectorAll("[data-overflow]"))strip.append(link);
  while(strip.scrollWidth>strip.clientWidth&&strip.children.length>2){
    let last=strip.lastElementChild;
    if(last.hasAttribute("aria-current"))last=last.previousElementSibling;
    last.dataset.overflow="";
    menu.prepend(last);
  }
  loadBrandIcons(strip);
  if(menu.parentElement.open)loadBrandIcons(menu);
}
const retry=`<button class="link" data-act="retry">${L("重新加载","Retry")}${icon("RefreshCw",15)}</button>`;
let measureRails=[],navigation=0,rendered;
async function navigate(refresh=false){
  const seq=++navigation;
  if(dialog.open)dialog.close();
  const [path,query]=location.hash.slice(1).split("?");
  const [view,rawId]=path.split("/");
  const id=studyId(rawId);
  section=Object.hasOwn(pages,view)?view:"news";
  if(section!=="home")feature="";
  const needsTopics=section==="compare";
  if(!refresh){
    limit=batchSize;
    rendered=needsTopics?cachedBoard("topics"):null;
    renderPage(seq,id,query,needsTopics);
  }
  if(!needsTopics)return;
  const result=await loadBoard("topics").catch(()=>null);
  if(seq!==navigation)return;
  if(!result||result.data!==rendered||(id&&!study)){
    rendered=result?.data;
    renderPage(seq,id,query);
  }
  $(".content .stale")?.remove();
  if(!result||result.stale)$(".content").insertAdjacentHTML("afterbegin",
    `<p class="stale" role="${result?"status":"alert"}">${result?lastCopy:unavailable} ${retry}</p>`);
}
function renderPage(seq,id,query,waiting=false){
  study=section==="compare"?allStudies().find(s=>s.id===id):null;
  const available=section==="news"?[]:study?unique(study.rows.map(r=>canonical(r.brand))):brandList;
  const selected=new URLSearchParams(query).get("brand");
  brand=available.find(b=>brandIds[b]===({"ezviz-us":"ezviz",nest:"google"}[selected]||selected))||"";
  document.title=(study?.title||(section==="compare"?compareHeading:pages[section]))+" · Lumo";
  $("nav").innerHTML=Object.entries(pages).map(([key,text])=>`<a class="tab ${section===key?"on":""}" ${section===key?'aria-current="page"':""} href="#${key}${brand&&key!=="news"?"?brand="+brandIds[brand]:""}">${text}</a>`).join("");
  $("#actions").innerHTML=tool("Search",searchLabel,"search")+tool(hasSaved()?"BookmarkCheck":"Bookmark",L("我的收藏","Saved"),"saved")+
    `<button class="language" data-act="language">${icon("Globe2",16)}${L("EN","中文")}</button>`;
  measureRails=[];
  main.innerHTML=(available.length?brandBar(available,study?studyUrl(study):"#"+section):"")+`<div class="content"></div>`;
  $(".moreBrands")?.addEventListener("toggle",e=>{
    if(e.target.open)loadBrandIcons(e.target);
  });
  fitBrands();
  const active=$(".brandStrip [aria-current]");
  if(active)active.parentElement.scrollLeft=active.offsetLeft-(active.parentElement.clientWidth-active.clientWidth)/2;
  const content=$(".content");
  if(section==="compare"){
    content.innerHTML=study?comparison():waiting&&id?skeleton():directory();
    measureRails=[...content.querySelectorAll(".compareRail,.pathRow:not(.textPath) .steps")].map(bindRail);
    return;
  }
  content.innerHTML=`<div class="boardBody"></div>`;
  renderBoard(content,seq);
}
async function renderBoard(content,seq){
  const name={home:"picks",voice:"pains",news:"news"}[section];
  const body=content.querySelector(".boardBody");
  function show(data){
    if(data===rendered)return;
    if(name==="picks")home(body,data);
    else if(name==="news")news(body,data);
    else body.innerHTML=feedback(data);
    rendered=data;
  }
  const previous=cachedBoard(name);
  if(previous)show(previous);
  else body.innerHTML=skeleton();
  const report=name==="news"?fetchSnapshot("data/daily-report.json").catch(()=>null):null;
  let result;
  try{result=await loadBoard(name)}catch{
    if(seq===navigation)body.innerHTML=`<div class="emptyList" role="alert">${L("内容暂时无法加载。","Content unavailable. ")}${retry}</div>`;
    return;
  }
  if(seq!==navigation)return;
  show(result.data);
  const warning=content.querySelector(".stale");
  if(!result.stale)warning?.remove();
  else if(!warning)body.insertAdjacentHTML("beforebegin",`<p role="status" class="stale">${lastCopy}${retry}</p>`);
  if(name==="news"){
    const daily=result.stale?null:await report;
    if(seq===navigation)setNewsTime(body,result.data,daily);
  }
}
// A restored tab can contain yesterday's DOM even if HTTP caching is disabled.
let hiddenAt,refreshAfterClose=false;
function refreshBoards(){
  if(dialog.open){refreshAfterClose=true;return}
  for(const name of boards.keys())recheck.add(name);
  if(section==="compare")navigate(true);
  else renderBoard($(".content"),++navigation);
}
window.addEventListener("pageshow",e=>{if(e.persisted)refreshBoards()});
window.addEventListener("online",()=>{
  if(staleBoards.size||$(".content [role=alert]"))refreshBoards();
});
document.addEventListener("visibilitychange",()=>{
  if(document.hidden)hiddenAt=Date.now();
  else if(hiddenAt&&Date.now()-hiddenAt>=60000)refreshBoards();
});
document.addEventListener("click",e=>{
  const menu=$(".moreBrands");
  if(menu&&!menu.contains(e.target))menu.open=false;
  if(e.target.closest('a[href^="#"]')&&dialog.open)dialog.close();
  const button=e.target.closest("[data-act]");
  if(!button)return;
  const [action,id,part]=button.dataset.act.split(":");
  switch(action){
    case "open":pickDetail(findItem(id));break;
    case "issue":issueDetail(id);break;
    case "zoom":zoom(button);break;
    case "close":dialog.close();break;
    case "search":picker();break;
    case "saved":picker(true);break;
    case "save":toggleSave(id);break;
    case "text":case "image":copy(button,action,id,part);break;
    case "retry":refreshBoards();break;
    case "language":{
      const url=new URL(location.href);
      const next=L("en","zh");
      try{localStorage.setItem("parallax.language",next)}catch{}
      url.searchParams.set("lang",next);
      location.href=url;
      break;
    }
  }
});
dialog.addEventListener("close",()=>{
  if(dialog.open)return;
  if(dialog.contains(notice))document.body.append(notice);
  dialog.replaceChildren();
  if(refreshAfterClose){refreshAfterClose=false;refreshBoards()}
});
dialog.addEventListener("click",e=>{
  const rect=dialog.getBoundingClientRect();
  if(e.target===dialog&&(e.clientX<rect.left||e.clientX>rect.right||e.clientY<rect.top||e.clientY>rect.bottom))dialog.close();
});
document.addEventListener("keydown",e=>{
  if(e.key.toLowerCase()==="k"&&(e.metaKey||e.ctrlKey)){e.preventDefault();picker()}
  if(dialog.open&&dialog.classList.contains("enlarged")){
    if(e.key==="ArrowLeft")$('[data-act="prev"]')?.click();
    if(e.key==="ArrowRight")$('[data-act="next"]')?.click();
  }
  if(e.key==="Escape"&&$(".moreBrands[open]")){
    $(".moreBrands").open=false;
    $(".moreBrands summary").focus();
  }
});
window.addEventListener("resize",()=>{
  fitBrands();
  measureRails.forEach(measure=>measure());
});
window.addEventListener("hashchange",()=>{
  navigate();
  window.scrollTo(0,0);
  main.focus({preventScroll:true});
});
navigate();
