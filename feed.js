const fold=s=>String(s).toLowerCase().replace(/[\s.·-]/g,"");
const brandIndex=new Map();
const canonical=b=>brandIndex.get(fold(b||""))||b;
const imageURL=value=>/^https?:\/\/[^\s/]+/i.test(value)?value.replace(/^http:/i,"https:"):"";
const boardPaths={picks:"data/picks.json",pains:"data/pains.json",topics:"data/topics.json",news:"data/news.json"};
const newsCategories={"产品发布":"Launches","公司动态":"Companies","行业展会":"Events","政策法规":"Regulation",
  "市场数据":"Market data","技术趋势":"Technology","合作并购":"Deals"};
function verify(condition,part){
  if(!condition)throw Error(`Incomplete Lumo snapshot: ${part}`);
}
const nonempty=s=>typeof s==="string"&&!!s.trim();
const optionalText=(r,keys)=>keys.every(k=>r[k]==null||typeof r[k]==="string");
const count=n=>Number.isSafeInteger(n)&&n>=0;
const optionalCount=n=>n==null||n===""||count(n);
const validSource=s=>!s||/^https:\/\/[^\s/]+/i.test(s);
const strings=a=>Array.isArray(a)&&a.every(nonempty);
function validateNews(data){
  const ids=new Set(),urls=new Set();
  const https=s=>nonempty(s)&&/^https:\/\/[^\s/]+\S*$/i.test(s)&&new URL(s).protocol==="https:";
  verify(nonempty(data?.schema_version)&&Array.isArray(data.items)&&data.count===data.items.length&&
    ["generated_at","last_checked_at","content_updated_at"].every(k=>nonempty(data[k])&&Number.isFinite(Date.parse(data[k]))),"news");
  for(const r of data.items){
    const date=Date.parse(r.date);
    verify(nonempty(r.id)&&!ids.has(r.id)&&https(r.source_url)&&!urls.has(r.source_url)&&
      Object.hasOwn(newsCategories,r.category)&&/^P[0-3]$/.test(r.priority)&&
      Number.isFinite(date)&&new Date(date).toISOString().slice(0,10)===r.date&&
      [r.title_zh,r.source,r.summary_zh,r.why_it_matters_zh].every(nonempty)&&strings(r.brands)&&strings(r.tags)&&
      typeof r.manual==="boolean"&&["无","真实截图","原文配图"].includes(r.image_note)&&
      (r.image_note==="无"?r.image_url==="":https(r.image_url)),r.id);
    ids.add(r.id);
    urls.add(r.source_url);
  }
  return data;
}
// The report starts before the news fetch finishes. Match the Shanghai day, not the exact second.
function newsAdditions(data,report){
  const column=report?.columns?.news;
  if(column?.status!=="ok"||column.total!==data.count||!count(column.added)||
    !Number.isFinite(column.source_success_rate)||column.source_success_rate<=0||column.source_success_rate>1||
    !Array.isArray(column.new_items)||column.new_items.length!==column.added)return null;
  const day=value=>nonempty(value)&&Number.isFinite(Date.parse(value))?
    new Date(value).toLocaleDateString("sv-SE",{timeZone:"Asia/Shanghai"}):"";
  const checked=day(data.last_checked_at),updated=day(data.content_updated_at);
  if(!checked||report.date!==checked||day(report.last_checked_at)!==checked||day(column.last_success_at)!==checked||
    !updated||updated>checked||(column.added&&updated!==checked))return null;
  const urls=new Set(data.items.map(item=>item.source_url));
  if(!column.new_items.every(item=>urls.delete(item?.source_url)))return null;
  return column.added;
}
function validateStudyItems(data){
  const ids=new Set();
  const https=s=>nonempty(s)&&/^https:\/\/[^\s/]+\S*$/.test(s);
  verify(data.schema_version===1&&Array.isArray(data.items)&&data.count===data.items.length,"topics");
  for(const t of data.items){
    verify(nonempty(t.id)&&/^[a-z][a-z0-9-]*$/.test(t.id)&&!ids.has(t.id)&&nonempty(t.icon)&&
      /^\d{4}-\d{2}-\d{2}$/.test(t.checked_at)&&
      ["title","summary","take","caution"].every(k=>nonempty(t[k+"_zh"])&&nonempty(t[k+"_en"]))&&
      (!("keywords" in t)||strings(t.keywords))&&Array.isArray(t.rows)&&t.rows.length,"topic");
    ids.add(t.id);
    const scenes=new Set(),images=new Set(),brands=new Set(),pictured=new Set();
    for(const r of t.rows){
      const scene=JSON.stringify([r.brand,r.scene_zh]);
      verify(nonempty(r.brand)&&nonempty(r.scene_zh)&&nonempty(r.scene_en)&&!scenes.has(scene)&&
        Array.isArray(r.urls)&&r.urls.length&&r.urls.every(https)&&Array.isArray(r.steps)&&r.steps.length,t.id);
      scenes.add(scene);
      brands.add(r.brand);
      for(const f of r.steps){
        verify(nonempty(f.zh)&&nonempty(f.en)&&typeof f.wide==="boolean"&&(f.image===""||https(f.image))&&
          optionalText(f,["image_note_zh","image_note_en"]),`${t.id}/${r.brand}`);
        if(f.image){
          images.add(f.image);
          pictured.add(r.brand);
        }
      }
    }
    verify(images.has(t.cover)&&brands.has(t.example)&&brands.size>=3&&pictured.size>=2,t.id);
  }
  return data;
}
// PR #13 groups screenshots by path; the bilingual feed attaches them to individual steps.
function validateTopics(data){
  if(data?.schema_version===1)return validateStudyItems(data);
  const brands=data?.brands;
  const url=s=>nonempty(s)&&!!imageURL(s);
  const ids=new Set(data?.topics?.map(t=>t.id));
  verify(strings(brands)&&brands.length===5&&["eufy","aosu","Reolink","Tapo","Arlo"].every(b=>brands.includes(b))&&
    Array.isArray(data.topics)&&ids.size===data.topics.length&&
    ["add_camera","events","offline","storage","sharing"].every(id=>ids.has(id)),"topics");
  for(const t of data.topics){
    const id=t.id;
    const paths=id==="add_camera"?["direct","via_hub"]:[null];
    verify(nonempty(id)&&/^[\w-]+$/.test(id)&&nonempty(t.topic_zh)&&optionalText(t,["comparison_notes_zh"])&&
      (!("keywords" in t)||strings(t.keywords))&&Array.isArray(t.brands)&&
      t.brands.length===brands.length*paths.length,id);
    for(const brand of brands)for(const path of paths){
      const r=t.brands.find(r=>r.brand===brand&&(r.path??null)===path);
      verify(r&&(!path||nonempty(r.path_zh))&&typeof r.found==="boolean"&&strings(r.steps_zh)&&
        strings(r.source_urls)&&r.source_urls.every(url)&&
        (r.found?r.steps_zh.length&&!r.steps_zh.includes("未找到")&&r.source_urls.length:
          r.steps_zh.length===1&&r.steps_zh[0]==="未找到")&&
        (r.applicable_models==null||typeof r.applicable_models==="string"||strings(r.applicable_models))&&
        Array.isArray(r.screenshots)&&(r.screenshots.length||r.screenshot_note==="未找到")&&
        r.screenshots.every(s=>url(s.url)&&r.source_urls.includes(s.source_url)&&optionalText(s,["alt"])),`${id}/${brand}`);
    }
  }
  return data;
}
function validateBoard(name,data){
  if(name==="news")return validateNews(data);
  if(name==="topics")return validateTopics(data);
  const keys=new Set(),picks=name==="picks";
  verify((picks||name==="pains")&&Array.isArray(data?.items)&&data.count===data.items.length&&
    optionalText(data,["generated_at","last_checked_at","content_updated_at","reference_date"])&&
    (!data.content_updated_at||Number.isFinite(Date.parse(data.content_updated_at)))&&
    (!data.last_checked_at||Number.isFinite(Date.parse(data.last_checked_at)))&&
    (!data.generated_at||Number.isFinite(Date.parse(data.generated_at)))&&
    (!data.reference_date||Number.isFinite(Date.parse(data.reference_date))),name);
  for(const r of data.items){
    const key=picks?r.id:r.issue;
    verify(nonempty(key)&&/^[\w-]+$/.test(key)&&!keys.has(key),name);
    keys.add(key);
    if(picks){
      verify(optionalText(r,["brand","version","date","feature","change_zh","check_zh","image_url","image_note","source_url","original_text"])&&
        validSource(r.source_url)&&(!r.image_url||imageURL(r.image_url))&&
        (!r.image_note||["无","应用商店示意图","真实界面"].includes(r.image_note))&&"change_zh" in r,key);
    }else{
      verify(optionalText(r,["issue_zh","check_zh"])&&"issue_zh" in r&&optionalCount(r.count_30d)&&optionalCount(r.count_prev_30d)&&
        (r.brands==null||typeof r.brands==="object"&&!Array.isArray(r.brands)&&Object.values(r.brands).every(count))&&
        (r.items==null||Array.isArray(r.items)&&r.items.every(s=>s&&typeof s==="object"&&!Array.isArray(s)&&
          optionalText(s,["title_zh","brand","date","original_text","source_url"])&&validSource(s.source_url))),key);
    }
  }
  return data;
}

// Keep independent last-known-good boards, including across a reload during deployment.
const boards=new Map(),inflight=new Map(),staleBoards=new Set(),recheck=new Set();
const boardKey=name=>`lumo:${location.pathname}:${name}`;
function cachedBoard(name){
  if(!boards.has(name)){
    try{
      const saved=localStorage.getItem(boardKey(name));
      if(saved){
        boards.set(name,validateBoard(name,JSON.parse(saved)));
        recheck.add(name);
      }
    }catch{}
  }
  return boards.get(name);
}
async function fetchSnapshot(path){
  const res=await fetch(`${path}?v=${Date.now()}`,{cache:"no-store",signal:AbortSignal.timeout(8000)});
  if(!res.ok)throw Error(`${path}: ${res.status}`);
  return res.json();
}
async function loadBoard(name){
  verify(Object.hasOwn(boardPaths,name),name);
  if(inflight.has(name))return inflight.get(name);
  const previous=cachedBoard(name);
  const request=async()=>{
    try{
      const data=validateBoard(name,await fetchSnapshot(boardPaths[name]));
      recheck.delete(name);
      staleBoards.delete(name);
      // Reuse the same object so an unchanged refresh never resets the reader's view.
      const snapshot=JSON.stringify(data);
      if(previous&&JSON.stringify(previous)===snapshot)return {data:previous,stale:false};
      boards.set(name,data);
      try{localStorage.setItem(boardKey(name),snapshot)}catch{}
      return {data,stale:false};
    }catch(error){
      if(!previous)throw error;
      recheck.delete(name);
      staleBoards.add(name);
      return {data:previous,stale:true};
    }
  };
  const promise=request().finally(()=>inflight.delete(name));
  inflight.set(name,promise);
  return promise;
}
function boardForPicker(name){
  if(inflight.has(name)||!boards.has(name)||recheck.has(name))return loadBoard(name);
  return {data:boards.get(name),stale:staleBoards.has(name)};
}
