const $=s=>document.querySelector(s);
const main=$("main"),dialog=$("#detail"),notice=$("#notice");
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const icon=(name,size=17)=>`<svg aria-hidden="true" viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">${ICONS[name]}</svg>`;
const tool=(name,label,act,cls="")=>`<button class="icon ${cls}" title="${esc(label)}" aria-label="${esc(label)}" data-act="${esc(act)}">${icon(name)}</button>`;
const external=(url,label)=>/^https:\/\//.test(url)?`<a class="link" target="_blank" rel="noopener noreferrer" href="${esc(url)}">${esc(label)}${icon("ArrowUpRight",14)}</a>`:"";
const asset=key=>`assets/${encodeURIComponent(key)}.webp`;
const unique=list=>[...new Set(list)];
const appIcon=b=>appIcons[canonical(b)]?`<img class="appIcon" src="${asset("icon-"+appIcons[canonical(b)])}" alt="">`:"";
const cardIcon=r=>appIcon(itemBrand(r))||(r.image_type==="brand-fallback"?`<img class="appIcon" loading="lazy" src="${esc(r.image_url)}" alt="">`:"");
const pages={home:L("新变化","Changes"),compare:L("怎么做","Compare"),voice:L("用户吐槽","Feedback")};
const meta=r=>r.type?sourceMeta(r):[brandName(r.brand),r.version,r.date?.replaceAll("-",".")].filter(Boolean).join(" · ");
let section,brand,study,watch=[],timer;
try{
  const saved=JSON.parse(localStorage.getItem("parallax.saved"));
  if(Array.isArray(saved))watch=saved;
}catch{}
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
  try{localStorage.setItem("parallax.saved",JSON.stringify(watch))}catch{toast(L("仅在本次浏览中保留","Saved for this session"))}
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
const hasSaved=()=>all.some(r=>watch.includes(r.id));
const copyImage=key=>tool("Copy",L("复制图片","Copy image"),"image:"+key,"picCopy");
const copyText=(id,part="")=>tool("Copy",L("复制结论","Copy finding"),"text:"+id+":"+part,"textCopy");
const matches=b=>!brand||brand===canonical(b);
const sourceText=refs=>unique(refs.map(r=>`${meta(r)}\n${(r.urls||[r.url]).join("\n")}`)).join("\n");
function citation(id,part){
  const item=all.find(item=>item.id===id);
  const r=item.rows?scopedStudy(item,brand):item;
  if(r.type)return [r.title,summaryText(r),r.is_thin&&pendingLabel,
    r.summary_zh&&`${L("中文摘要","Chinese summary")} (${analysisLabels[r.analysis_source]||"Muse"})：${cleanExcerpt(r.summary_zh)}`,
    sourceText([r])].filter(Boolean).join("\n");
  const refs=part==="take"?r.rows.filter(x=>x.brand===r.example):r.rows;
  return [r.title,part==="take"?say(r.take):part==="avoid"?say(r.caution):r.summary,sourceText(refs)].join("\n");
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

const illustration=L("示意图·非本条截图","Illustration · not a screenshot of this item");
function imageLabel(type){
  if(!type?.includes("illustration"))return "";
  return type.includes("app")?L("App 界面示意，非本条截图","App illustration · not a screenshot of this item"):
    L("产品示意图，非本条截图","Product illustration · not a screenshot of this item");
}
function itemPicture(r,image){
  if(!image&&isTextCard(r))return "";
  const label=imageLabel(image?.type||r.image_type);
  return `<img loading="lazy" decoding="async" src="${esc(image?.url||r.image_url)}" data-feed
    class="${label?"example":"original"}" alt="${esc(image?.alt||r.image_alt||r.title)}">${label?`<small class="illustration">${label}</small>`:""}`;
}
function picture(key,title,b="",eager=false){
  const file=appIcons[canonical(b)];
  const fallback=file?asset("icon-"+file):"assets/lumo.svg";
  const src=key?asset(key):fallback;
  return `<img ${eager?"":'loading="lazy"'} src="${src}" data-fallback="${fallback}" alt="${esc(title)}"${key?"":' class="substitute"'}><small class="illustration">${illustration}</small>`;
}
document.addEventListener("error",e=>{
  const img=e.target;
  if(!(img instanceof HTMLImageElement))return;
  if(img.classList.contains("appIcon")){img.hidden=true;return}
  const thumb=img.closest(".galleryStrip button");
  if(thumb){
    const strip=thumb.parentElement,active=thumb.getAttribute("aria-pressed")==="true";
    thumb.remove();
    if(active)strip.firstElementChild?.click();
    if(strip.childElementCount<2)strip.remove();
    return;
  }
  if(img.hasAttribute("data-feed")){
    const gallery=img.closest(".sourceGallery");
    if(gallery){
      const active=gallery.querySelector('[aria-pressed="true"] img');
      if(active)active.dispatchEvent(new Event("error"));
      else gallery.remove();
    }else{
      img.closest(".paper")?.classList.add("textCard");
      img.closest(".preview,.guideArt,.hitImage")?.remove();
    }
    return;
  }
  if(!img.dataset.fallback)return;
  const src=img.classList.contains("substitute")?"assets/lumo.svg":img.dataset.fallback;
  if(img.getAttribute("src")===src)return;
  img.classList.add("substitute");
  img.src=src;
},true);
function thumbnail(r){
  return `<div class="guideArt ${esc(r.image)}">${picture(r.image,r.title,r.brand)}</div>`;
}
function changeCard(r){
  const b=itemBrand(r),image=itemPicture(r);
  return `<article class="paper change ${image?"illustrated":"textCard"}">
    ${image?`<div class="preview">${image}</div>`:""}
    <div class="copyBlock">
      <div class="byline">${cardIcon(r)}<span>${esc([brandName(b),r.category,r.date].join(" · "))}</span></div>
      <h2><button class="stretch" data-act="open:${r.id}" dir="auto">${esc(displayTitle(r))}</button></h2>
      ${summaries(r)}
      <span class="readMore">${L("查看详情","View details")}${icon("ChevronRight",16)}</span>
    </div>
  </article>`;
}
function digestPanels(){
  const pain=digest.pain_clusters.map(c=>`<a class="line" href="#voice?resources=1&amp;issue=${encodeURIComponent(c.issue)}">
    ${esc(c.issue_zh)}<span>${esc(c.prior_30d)} → ${esc(c.last_30d)} ${icon("ChevronRight",15)}</span></a>`).join("");
  const calendar=events.map(e=>`<div class="line wrap">${external(e.source_url,e.name)}
    <span>${esc(e.start_date)} ~ ${esc(e.end_date)}</span></div>`).join("");
  return `<div class="digest">
    ${pain?`<details><summary>${L("痛点升温","Rising issues")}</summary>
      <small>${L("前 30 天 → 近 30 天（条）","Previous 30 days → last 30 days")}</small>${pain}</details>`:""}
    ${calendar?`<details><summary>${L("展会预告","Upcoming events")}</summary>${calendar}</details>`:""}
  </div>`;
}
function home(){
  const list=changes.filter(r=>matches(itemBrand(r)));
  const top=list.slice(0,3);
  const date=new Intl.DateTimeFormat(L("zh-CN","en-US"),{month:"short",day:"numeric",timeZone:"UTC"}).format(new Date(updatedDay));
  const updates=top.length?`<div class="line deskHeading">
    <div class="picksTitle"><h2>${L("今日必读","Daily picks")}</h2>
      <time datetime="${updatedDay}" title="${L("更新于","Updated")} ${updatedDay}">${date}</time></div>
    <a class="link" href="#home?resources=1${brand?"&amp;brand="+brandIds[brand]:""}" data-act="browse">${L("全部动态","All updates")}${icon("ChevronRight",15)}</a></div>
    <section class="spotlight ${top.length===3?"featured":"papers"}">${top.map(changeCard).join("")}</section>`:"";
  const more=list.length>3?`<section class="papers rail morePicks">${list.slice(3).map(resourceCard).join("")}</section>`:"";
  return updates+more+(brand?"":digestPanels());
}
const studyUrl=(s,b="")=>`#compare/${s.id}${b?"?brand="+brandIds[canonical(b)]:""}`;
function scopedStudy(s,b){
  if(!b)return s;
  const rows=s.rows.filter(r=>canonical(r.brand)===b);
  const summary=rows.map(r=>r.frames.map(f=>f.label).join(" → ")).join(" · ");
  return {...s,rows,summary,take:"",caution:""};
}
function directory(){
  const tasks=studies.map(s=>scopedStudy(s,brand)).filter(s=>s.rows.length);
  if(!tasks.length)return "";
  return `<div class="line wrap deskHeading"><h2>${L("操作流程","Task flows")}</h2>${libraryAnchor()}</div><section class="papers directory rail">${tasks.map(s=>`
    <article class="paper topicCard ${s.id}">
      ${thumbnail({title:s.title,image:s.rows[0].frames[0].image,brand:s.rows[0].brand})}
      ${saveControl(s.id)}
      <h2><a class="stretch" href="${studyUrl(s,brand)}">${s.title}${icon("ArrowRight",20)}</a></h2>
      <div class="checkLine"><p>${s.summary}</p>${copyText(s.id)}</div>
    </article>`).join("")}</section>`;
}
function flowRow(r){
  const steps=r.partial?L("步骤待核实","Partial steps"):r.frames.length+L(" 步"," steps");
  return `<article class="pathRow">
    <div class="pathBrand"><div class="flex">${appIcon(r.brand)}<strong>${brandName(r.brand)}</strong></div>
      <span>${steps}</span>
      <div class="refLinks">${r.urls.map((url,i)=>external(url,i?L("补充说明","More"):L("原始来源","Source"))).join("")}</div>
    </div>
    <ol class="steps" tabindex="0" aria-label="${brandName(r.brand)}">${r.frames.map(({label,image},i)=>`<li>
      <div class="stepFrame"><button data-act="zoom:${image}" aria-label="${esc(L("放大","Enlarge")+" "+label)}">${picture(image,label,r.brand)}</button>${copyImage(image)}</div>
      <span class="caption"><b>${i+1}</b>${esc(label)}</span>
    </li>`).join("")}</ol>
  </article>`;
}
function comparison(){
  const tips=(part,title,text)=>`<section class="advice ${part}"><h2>${icon(part==="take"?"CircleCheck":"CircleAlert",19)}${title}</h2>
    <div class="checkLine"><p>${esc(text)}</p>${copyText(study.id,part)}</div></section>`;
  return `<a class="link backLink" href="#compare${brand?"?brand="+brandIds[brand]:""}">${icon("ChevronLeft",17)}${pages.compare}</a>
    <div class="flex"><h1>${study.title}</h1>${saveControl(study.id)}</div>
    <div class="flex conclusion"><p>${scopedStudy(study,brand).summary}</p>${copyText(study.id)}</div>
    <section class="routes">${study.rows.filter(r=>matches(r.brand)).map(flowRow).join("")}</section>
    <p class="flowNote">${L("来源未标注 App 版本和截图日期。","App versions and capture dates are not specified.")}</p>
    ${brand?"":`<div class="lessons">${tips("take",L("值得借鉴","Worth borrowing"),say(study.take))}
      ${tips("avoid",L("需要避免","What to avoid"),say(study.caution))}</div>`}`;
}

function modal(title,html,id="",mode=""){
  if(dialog.contains(notice))document.body.append(notice);
  dialog.className=mode;
  dialog.setAttribute("aria-label",title);
  dialog.innerHTML=`<div class="modalhead line"><h2>${esc(title)}</h2><div class="flex">${id?saveControl(id):""}${tool("X",L("关闭","Close"),"close")}</div></div><div class="modalbody">${html}</div>`;
  if(!dialog.open)dialog.showModal();
  dialog.scrollTop=0;
}
function largeImage(key,title,b){
  return `<div class="photo">${picture(key,title,b,true)}${key?copyImage(key):""}</div>
    <div class="line wrap credit">${external(media[key],L("图片来源","Image source"))}</div>`;
}
function openDetail(id){
  const r=library.find(item=>item.id===id);
  if(!r)return;
  modal(displayTitle(r),detailBody(r),r.id,"resourceDetail");
  const strip=dialog.querySelector(".galleryStrip");
  if(!strip)return;
  const photo=dialog.querySelector(".photo img"),credit=dialog.querySelector(".credit span");
  strip.onclick=e=>{
    const button=e.target.closest("button");
    if(!button)return;
    const next=button.querySelector("img");
    for(const thumb of strip.children)thumb.setAttribute("aria-pressed",thumb===button);
    const label=button.dataset.label;
    photo.className=label?"example":"original";
    photo.nextElementSibling?.remove();
    if(label)photo.insertAdjacentHTML("afterend",`<small class="illustration">${esc(label)}</small>`);
    photo.alt=next.alt;
    photo.src=next.src;
    credit.textContent=button.dataset.source;
  };
}
const searchLabel=L("全站搜索","Search all");
function picker(saved=false){
  const label=saved?L("我的收藏","Saved"):searchLabel;
  modal(label,`${saved?"":`<label class="qwrap flex">${icon("Search",20)}<input class="qinput" type="search" placeholder="${L("搜索全站内容","Search all content")}" aria-label="${label}"></label>`}
    <output class="resultCount"></output><div class="results ${saved?"savedList":""}"></div>`, "","picker");
  function populate(){
    const terms=words($(".qinput")?.value||"");
    const scope=terms.find(t=>t.brand)?.brand;
    const list=saved?watch.map(id=>all.find(r=>r.id===id)).filter(Boolean):searchResults(terms);
    const results=$(".results");
    const flows=list.filter(r=>r.rows).length;
    $(".resultCount").textContent=`${formatCount(list.length-flows)}${L(" 条内容"," items")}`+
      (flows?L(` · ${flows} 个操作流程`,` · ${flows} task flows`):"");
    results.innerHTML=list.length?"":`<p class="emptyList">${saved?L("还没有收藏","Nothing saved yet"):L("没有找到相关内容","No matches")}</p>`;
    let cursor=0;
    function more(){
      results.querySelector(".moreHits")?.remove();
      results.insertAdjacentHTML("beforeend",list.slice(cursor,cursor+25).map(r=>{
        const tag=r.rows?"a":"button",attr=r.rows?`href="${studyUrl(r,scope)}"`:`data-act="open:${r.id}"`;
        const info=[r.is_thin&&pendingLabel,r.rows?[pages.compare,brandName(scope)].filter(Boolean).join(" · "):meta(r),...themeLabels(r)].filter(Boolean).join(" · ");
        const image=r.rows?picture(r.rows[0].frames[0].image,"",r.rows[0].brand):itemPicture(r);
        return `<div class="line"><${tag} class="hit" ${attr}>${image?`<span class="hitImage">${image}</span>`:""}<span>${esc(displayTitle(r))}<small>${esc(info)}</small></span></${tag}>${saveControl(r.id)}</div>`;
      }).join(""));
      cursor+=25;
      if(cursor<list.length){
        results.insertAdjacentHTML("beforeend",`<button class="moreHits link">${L("查看更多","Show more")} ${icon("ChevronDown")}</button>`);
        results.querySelector(".moreHits").onclick=more;
      }
    }
    more();
    results.scrollTop=0;
  }
  populate();
  if(!saved){
    $(".qinput").focus();
    $(".qinput").oninput=populate;
    $(".qinput").onkeydown=e=>{if(e.key==="Enter"&&!e.isComposing)$(".hit")?.click()};
  }
}

function updateBrandBar(){
  const strip=$(".brandStrip");
  const {scrollLeft,scrollWidth,clientWidth}=strip;
  const more=scrollLeft+clientWidth<scrollWidth-2;
  strip.classList.toggle("more",more);
  strip.previousElementSibling.disabled=scrollLeft<2;
  strip.nextElementSibling.disabled=!more;
  strip.parentElement.classList.toggle("scrollable",scrollWidth>strip.parentElement.clientWidth+6);
}
const brandSize=new ResizeObserver(updateBrandBar);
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
    const per=Math.max(1,rects.filter(rect=>rect.right-first<=rail.clientWidth+1).length);
    for(let i=0;i<items.length;i+=per){
      items[i].setAttribute("data-stop","");
      stops.push(Math.min(end,rects[i].left-first));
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
let measureRails=[],atLibrary=false;
function trackLibrary(){
  const root=$("#library");
  atLibrary=!!root&&Math.abs(root.getBoundingClientRect().top-parseFloat(getComputedStyle(root).scrollMarginTop))<3;
}
window.addEventListener("scroll",trackLibrary,{passive:true});
window.addEventListener("resize",()=>{
  measureRails.forEach(measure=>measure());
  revealTheme($(".themeLinks"));
  if(atLibrary)$("#library")?.scrollIntoView();
});
function updateStamp(){
  const stamp=$(".archiveInfo time");
  if(!stamp)return;
  const text=updatedDay===beijingDay(new Date())?L("今日更新","Updated today"):L(`${updatedDay} 更新`,updatedDay);
  if(stamp.textContent!==text)stamp.textContent=text;
}
function navigate(){
  if(dialog.open)dialog.close();
  const [path,query]=location.hash.slice(1).split("?");
  const [view,id]=path.split("/");
  section=Object.hasOwn(pages,view)?view:"home";
  study=section==="compare"?studies.find(s=>s.id===id):null;
  const available=study?unique(study.rows.map(r=>canonical(r.brand))):brandList;
  const params=new URLSearchParams(query);
  const selected=params.get("brand");
  brand=available.find(b=>brandIds[b]===({"ezviz-us":"ezviz",nest:"google"}[selected]||selected))||"";
  const title=study?.title||pages[section];
  document.title=title+" · Lumo";
  $("nav").innerHTML=Object.entries(pages).map(([key,text])=>`<a class="tab ${section===key?"on":""}" ${section===key?'aria-current="page"':""} href="#${key}${brand?"?brand="+brandIds[brand]:""}">${text}</a>`).join("");
  $("#actions").innerHTML=tool("Search",searchLabel,"search")+tool(hasSaved()?"BookmarkCheck":"Bookmark",L("我的收藏","Saved"),"saved")+
    `<button class="language" data-act="language">${icon("Globe2",16)}${L("EN","中文")}</button>`;
  const brands=["",...available];
  const route=study?studyUrl(study):"#"+section;
  const filters=`<div class="brandStrip" role="group" aria-label="${L("品牌","Brand")}">${brands.map(b=>`<a href="${route}${b?"?brand="+brandIds[b]:""}" ${brand===b?'aria-current="true"':""}>${b?appIcon(b)+esc(brandName(b)):L("全部","All")}</a>`).join("")}</div>`;
  const themeOffset=params.has("resources")?$(".themeLinks")?.scrollLeft||0:0;
  brandSize.disconnect();
  const bar=`<div class="brandBar">${tool("ChevronLeft",L("前面的品牌","Previous brands"),"brands:prev")}${filters}${tool("ChevronRight",L("更多品牌","More brands"),"brands:next")}</div>`;
  main.innerHTML=`${study?"":`<h1 class="srOnly">${title}</h1>`}${bar}`+
    (study?comparison():section==="compare"?directory():section==="voice"?"":home())+
    `<section id="library" tabindex="-1"></section>`+libraryFooter();
  updateStamp();
  bindLibrary(params,route,brands,themeOffset);
  const notes=$(".archiveInfo details");
  notes.ontoggle=()=>{if(notes.open)notes.scrollIntoView({block:"nearest"})};
  measureRails=[...main.querySelectorAll(".rail,.featured,.steps")].map(bindRail);
  const active=$(".brandStrip [aria-current]");
  if(active){
    const strip=active.parentElement;
    updateBrandBar();
    strip.scrollLeft=active.offsetLeft-strip.clientWidth/2+active.clientWidth/2;
    strip.onscroll=updateBrandBar;
    brandSize.observe(strip);
  }
  if(params.has("resources"))$("#library")?.scrollIntoView();
  trackLibrary();
}
document.addEventListener("click",e=>{
  const a=e.target.closest('a[href^="#"]');
  if(a&&dialog.open)dialog.close();
  const button=e.target.closest("[data-act]");
  if(!button)return;
  const [action,id,part]=button.dataset.act.split(":");
  switch(action){
    case "brands":{
      const strip=$(".brandStrip");
      strip.scrollBy({left:strip.clientWidth*.85*(id==="prev"?-1:1),
        behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"instant":"smooth"});
      break;
    }
    case "browse":if(location.hash===button.hash)$("#library")?.scrollIntoView();break;
    case "open":openDetail(id);break;
    case "zoom":{
      const label=button.querySelector("img").alt;
      modal(label,largeImage(id,label),"","enlarged");
      break;
    }
    case "close":dialog.close();break;
    case "search":picker();break;
    case "saved":picker(true);break;
    case "save":toggleSave(id);break;
    case "text":case "image":copy(button,action,id,part);break;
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
dialog.addEventListener("click",e=>{
  const rect=dialog.getBoundingClientRect();
  if(e.target===dialog&&(e.clientX<rect.left||e.clientX>rect.right||e.clientY<rect.top||e.clientY>rect.bottom))dialog.close();
});
document.addEventListener("keydown",e=>{
  if(all&&e.key.toLowerCase()==="k"&&(e.metaKey||e.ctrlKey)){e.preventDefault();picker()}
});
window.addEventListener("hashchange",()=>{
  if(!all)return;
  navigate();
  if(!location.hash.includes("resources=1"))window.scrollTo(0,0);
  main.focus({preventScroll:true});
});
async function start(){
  main.innerHTML=`<p class="emptyList" role="status">${L("正在载入最新资料…","Loading latest sources…")}</p>`;
  try{
    try{await loadFeed()}catch{await loadFeed()}
    navigate();
  }catch(error){
    console.error(error);
    all=null;
    main.innerHTML=`<div class="emptyList" role="alert">${L("资料未能完整载入。","Incomplete data.")}
      <button class="link">${L("重新加载","Retry")}</button></div>`;
    main.querySelector("button").onclick=start;
  }
}
document.addEventListener("visibilitychange",updateStamp);
setInterval(updateStamp,60000);
start();
