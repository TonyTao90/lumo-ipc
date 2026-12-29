// Read one complete Muse snapshot. Never combine cached shards from different runs.
const beijingDay=date=>new Intl.DateTimeFormat("sv-SE",{timeZone:"Asia/Shanghai"}).format(date);
const byDate=(a,b)=>b.date.localeCompare(a.date);
const weakDate=r=>["updated","lastmod"].includes(r.date_type)&&!["changed","new"].includes(r.change_status);
const isHighlight=r=>!weakDate(r)&&r.change_status!=="unchanged"&&!r.source.includes("帮助中心");
const byPriority=(a,b)=>a.priority.localeCompare(b.priority)||Number(isHighlight(b))-Number(isHighlight(a))||
  b.priority_score-a.priority_score||byDate(a,b);
const isFallback=r=>r.image_type.includes("fallback");
const fold=s=>String(s).toLowerCase().replace(/[\s.·-]/g,"");
const brandIndex=new Map();
const canonical=b=>brandIndex.get(fold(b||""))||b;
const itemBrand=r=>canonical(r.brand_canonical||r.brand);
let manifest,digest,events,official,discussions,library,changes,all,brandList,updatedDay;

const splitLabels=value=>value.replace(/\btapokasa\b/gi,"Tapo / Kasa").replace(/\bcamerasdevices\b/gi,"Cameras / Devices");
const cleanExcerpt=text=>splitLabels(text||"").replace(/https?:\/\/VIDEO_URL\?\S+/gi,"").trim();
const imageURL=value=>/^https?:\/\/[^\s/]+/i.test(value)?value.replace(/^http:/i,"https:"):"";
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
    if(data.generated_at)verify(data.generated_at===m.generated_at,path);
    return data;
  };
  async function dataset(stem){
    const root=await read(`data/${stem}.json`);
    let rows=root.items;
    if(root.chunked){
      const pattern=new RegExp(`^data/${stem}-[1-9]\\d*\\.json$`);
      verify(root.parts?.length&&root.parts.every(p=>pattern.test(p)),stem);
      const parts=await Promise.all(root.parts.map(read));
      rows=parts.flatMap((part,i)=>{
        verify(part.count===part.items.length&&part.part===i+1&&part.parts_total===parts.length,root.parts[i]);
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
    const cut=r.type==="voice"&&r.title.length<30&&r.excerpt?.startsWith(r.title)&&
      /^[a-z]/i.test(r.excerpt.slice(r.title.length))&&r.excerpt.length<=100;
    r.title=cleanTitle(cut?cleanExcerpt(r.excerpt)||r.title:r.title);
  }
  verify(rows.length===m.total&&urls.size===m.total&&ids.size===m.total,"totals");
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
    .sort((a,b)=>a.priority.localeCompare(b.priority)||Number(isFallback(a))-Number(isFallback(b))||byPriority(a,b));
}
