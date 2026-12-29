// Read one complete Muse snapshot. Never combine cached shards from different runs.
const beijingDay=date=>new Intl.DateTimeFormat("sv-SE",{timeZone:"Asia/Shanghai"}).format(date);
const byDate=(a,b)=>b.date.localeCompare(a.date);
const weakDate=r=>["updated","lastmod"].includes(r.date_type)&&!["changed","new"].includes(r.change_status);
const isHighlight=r=>!weakDate(r)&&r.change_status!=="unchanged"&&!r.source.includes("帮助中心");
const byPriority=(a,b)=>a.priority.localeCompare(b.priority)||Number(isHighlight(b))-Number(isHighlight(a))||
  b.priority_score-a.priority_score||byDate(a,b);
const isTextCard=r=>r.image_status==="none_text_card"||r.image_type.includes("fallback")||!r.image_url;
const fold=s=>String(s).toLowerCase().replace(/[\s.·-]/g,"");
const brandIndex=new Map();
const canonical=b=>brandIndex.get(fold(b||""))||b;
const itemBrand=r=>canonical(r.brand_canonical||r.brand);
let manifest,digest,events,official,discussions,library,changes,all,brandList,updatedDay;

const splitLabels=value=>value.replace(/\btapokasa\b/gi,"Tapo / Kasa").replace(/\bcamerasdevices\b/gi,"Cameras / Devices");
const cleanExcerpt=text=>splitLabels(text||"").replace(/https?:\/\/VIDEO_URL\?\S+/gi,"").trim();
function displayTitle(r){
  const zh=cleanExcerpt(r.title_zh);
  // Some generated labels contain only isolated keywords or a broken video placeholder.
  return L(/\p{Script=Han}/u.test(zh)&&!/_URL|…|\.{3}/i.test(zh)?zh:r.title,r.title);
}
const imageURL=value=>/^https?:\/\/[^\s/]+/i.test(value)?value.replace(/^http:/i,"https:"):"";
// Repeated community sharing images are often forum logos, not post attachments.
function filterForumCovers(posts){
  const uses=new Map();
  for(const r of posts){
    if(/og:image/i.test(r.image_source))uses.set(r.image_url,(uses.get(r.image_url)||0)+1);
  }
  for(const r of posts){
    r.images=r.images.filter(img=>!(uses.get(img.url)>1&&/og:image/i.test(img.source)));
    if(uses.get(r.image_url)>1&&/og:image/i.test(r.image_source)){
      const next=r.images[0];
      r.image_url=next?.url||"";
      r.image_alt=next?.alt||r.title;
      if(next)r.image_type=next.type||r.image_type;
    }
  }
}
function cleanTitle(value){
  const raw=value.trim();
  let title=splitLabels(raw).replace(/^[\da-z_-]+$/,s=>s.replace(/[-_]+/g," "))
    .replace(/\btp[ -]link\b/gi,"TP-Link").replace(/\btapo\b/gi,"Tapo").replace(/\b(ai|nas|nvr|sd|ipc|ptz|usb|hd)\b/gi,s=>s.toUpperCase());
  if(!/[A-Z]/.test(raw))title=title.replace(/^([^a-zA-Z]*)([a-z])/,(_,prefix,c)=>prefix+c.toUpperCase());
  return title;
}
async function readJSON(path,version){
  const res=await fetch(`${path}?v=${encodeURIComponent(version)}`,{cache:"no-store",signal:AbortSignal.timeout(45000)});
  if(!res.ok)throw Error(`${path}: ${res.status}`);
  return res.json();
}
function verify(condition,part){
  if(!condition)throw Error(`Incomplete Lumo snapshot: ${part}`);
}
async function loadFeed(){
  const m=await readJSON("data/manifest.json",Date.now());
  const version=m.schema_version+"-"+m.generated_at;
  const read=async path=>{
    const data=await readJSON(path,version);
    // An unchanged shard directory can predate the records it points to.
    const directory=data.chunked===true&&data.items?.length===0;
    if(data.generated_at&&!directory)verify(data.generated_at===m.generated_at,path);
    return data;
  };
  async function dataset(stem){
    const root=await read(`data/${stem}.json`);
    let rows=root.items;
    if(root.chunked){
      verify(rows.length===0&&root.parts?.length&&root.parts.every((p,i)=>p===`data/${stem}-${i+1}.json`),stem);
      const parts=await Promise.all(root.parts.map(read));
      rows=parts.flatMap((part,i)=>{
        verify(part.generated_at===m.generated_at&&part.count===part.items.length&&part.part===i+1&&part.parts_total===parts.length,root.parts[i]);
        return part.items;
      });
    }
    verify(rows.length===root.count&&rows.length===m.counts[stem],stem);
    return rows;
  }
  // The verified event calendar has its own revision date, independent of the counted shards.
  const [daily,calendar,brands,words,docs,posts,topics]=await Promise.all([
    read("data/daily-digest.json"),readJSON("data/events.json",version),read("data/brands.json"),read("data/synonyms.json"),
    dataset("official"),dataset("voice"),dataset("themes")
  ]);
  verify(daily.date===m.reference_date&&daily.counts.total===m.total,"digest");
  const rows=docs.concat(posts),ids=new Map(),urls=new Set();
  const verified=calendar.events.filter(e=>e.start_date&&e.end_date&&/^https:\/\//.test(e.source_url));
  const ref=Date.parse(m.reference_date);
  for(const r of rows){
    const age=(ref-Date.parse(r.date))/86400000;
    const future=age<0&&r.freshness_exception==="future_verified_event"&&verified.some(e=>
      e.name===r.event_name&&r.date>=e.start_date&&r.date<=e.end_date);
    verify(r.is_counted===true&&["fresh","recent","aging"].includes(r.freshness_status)&&
      (age>=0&&age<=180||future),r.id);
    r.image_url=imageURL(r.image_url);
    verify(/^(off|voi)-[a-f0-9]{12}$/.test(r.id)&&/^https:\/\//.test(r.url)&&r.image_url,r.id);
    r.images=(r.images||[]).map(img=>({...img,url:imageURL(img.url)})).filter(img=>img.url);
    ids.set(r.id,r);
    urls.add(r.url.split("?")[0].replace(/\/+$/,"").toLowerCase());
    // Some community titles end mid-word. Only expand a verbatim prefix.
    r.originalTitle=splitLabels(r.title);
    const excerpt=cleanExcerpt(r.excerpt);
    const cut=r.type==="voice"&&r.title.length<30&&excerpt.startsWith(r.originalTitle)&&excerpt.length<=120;
    r.title=cleanTitle(cut?excerpt:r.title);
  }
  verify(rows.length===m.total&&urls.size===m.total&&ids.size===m.total,"totals");
  filterForumCovers(posts);
  verify(new Set(topics.map(t=>t.id)).size===topics.length&&topics.every(t=>ids.get(t.id)?.themes.length)
    &&rows.filter(r=>r.themes.length).length===topics.length,"theme subset");
  for(const {canonical:name,aliases} of brands.brands){
    const b=["EZVIZ","萤石（EZVIZ）"].includes(name)?"萤石":name;
    for(const a of [name,...aliases])brandIndex.set(fold(a),b);
  }
  for(const [a,b] of Object.entries({"萤石（EZVIZ）":"萤石","萤石 EZVIZ":"萤石","绿米":"Aqara","Xiaomi Home":"米家"}))brandIndex.set(fold(a),b);
  brandList=[...new Set(brands.brands.map(b=>canonical(b.canonical)))];
  for(const b of brandList)brandIds[b]??=encodeURIComponent(b);
  initSynonyms(words.synonyms);
  manifest=m;
  updatedDay=beijingDay(new Date(m.generated_at));
  digest=daily;
  events=verified.filter(e=>e.end_date>=m.reference_date);
  official=docs.sort(byPriority);
  discussions=posts.sort(byPriority);
  library=rows.sort(byPriority);
  all=[...library,...studies];
  changes=daily.must_read_top20.map(item=>ids.get(item.id)).filter(r=>r&&isHighlight(r))
    .sort((a,b)=>a.priority.localeCompare(b.priority)||Number(isTextCard(a))-Number(isTextCard(b))||byPriority(a,b));
}
