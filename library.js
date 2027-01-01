const appIcons={eufy:"eufy",Tapo:"tapo",aosu:"aosu",Reolink:"reolink",Wyze:"wyze","萤石":"ezviz","米家":"mi",Aqara:"aqara",Arlo:"arlo",Ring:"ring","Google Home":"google",SwitchBot:"bot",Swann:"swann",Blink:"blink"};
const brandIds={...appIcons,"乐橙 Imou":"imou",Lorex:"lorex",Amcrest:"amcrest",ANNKE:"annke",Foscam:"foscam"};
const firstBrands=["eufy","Tapo","Reolink","aosu","Wyze","Ring","Arlo"];
const brandList=[...firstBrands,...Object.keys(brandIds).filter(b=>!firstBrands.includes(b))];
for(const b of brandList)brandIndex.set(fold(b),b);
for(const [a,b] of Object.entries({"萤石（EZVIZ）":"萤石","萤石 EZVIZ":"萤石",EZVIZ:"萤石","EZVIZ海外":"萤石","Eufy海外":"eufy",
  "绿米":"Aqara","绿米 Aqara":"Aqara","Xiaomi Home":"米家","乐橙":"乐橙 Imou",Imou:"乐橙 Imou",
  "Lorex Connect":"Lorex","TP-Link":"Tapo","TP-Link Tapo":"Tapo","eufy Security":"eufy","Anker eufy":"eufy"}))brandIndex.set(fold(a),b);
const brandName=b=>({"米家":L("米家","Xiaomi Home"),Aqara:L("绿米 Aqara","Aqara"),"萤石":L("萤石（EZVIZ）","EZVIZ"),"综合论坛":L("综合论坛","Forums"),"乐橙 Imou":L("乐橙 Imou","Imou")}[canonical(b)]||canonical(b));
const termIndex=new Map();
function initSynonyms(){
  const aliases={
    "安全报告":["安防报告","安全日报","安全简报","日报","简报","每日摘要","每日总结","Security Report","Daily Security Report","Daily Summary","Home Brief","Weekly Summary","Arlo Summary","daily report"],
    "跨镜追踪":["跨镜","跨镜头","跨镜头追踪","跨镜事件","跨境追踪","cross-camera tracking","cross camera events","Wyze Stories"],
    "基站":["HomeBase","Home Hub","CentralHub","AI Hub","aosuBase","base station"],
    "绑定基站":["hub setup","基站绑定","基站配网","pair HomeBase"],
    "误报":["false alert","false positive","false alarm"],
    "AI增强":["AI 增强","AI enhancement"],"回放":["playback","replay"],
    "暗黑模式":["深色模式","暗色模式","黑暗模式","dark mode","dark theme"],
    "静音":["静音设置","mute","muted","muting","silence","silent mode"],
    "倍速":["播放速度","playback speed","play speed","double speed","2x","2×","2 倍速","2倍速"],
    "从基站添加摄像机":["从基站入口添加摄像机","从基站入口添加","添加到基站","从基站添加"],"本地存储":["micro SD","NAS","local storage","存储卡","SD 卡","SD card","microSDXC"],
    "换 Wi-Fi":["切换 Wi-Fi","更改 Wi-Fi","更换 Wi-Fi","change wifi"],"访客":["Guest"],
    "首页直连添加":["首页直连","首页直连添加摄像机","直接添加"],"添加摄像机":["添加摄像头","add camera","IPC 配网","摄像机配网"]};
  for(const [key,variants] of Object.entries(aliases)){
    const terms=[key,...variants];
    const pattern=new RegExp(terms.map(term=>{
      const literal=term.replace(/[.*+?^${}()|[\]\\]/g,"\\$&").replace(/[ -]+/g,"[ -]*");
      return /^[a-z0-9]/i.test(term)?`\\b${literal}${/[a-z]$/i.test(term)?"s?\\b":""}`:literal;
    }).join("|"),"i");
    for(const term of terms)termIndex.set(fold(term),pattern);
  }
}
initSynonyms();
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
    let key=fold(tokens.splice(0,size).join(" "));
    // Split only at known Chinese terms; preserve exact compound phrases.
    if(/^\p{Script=Han}+$/u.test(key)&&!termIndex.has(key)&&!brandIndex.has(key)){
      for(let i=key.length-1;i>=2;i--){
        const prefix=key.slice(0,i);
        if(!termIndex.has(prefix)&&!brandIndex.has(prefix))continue;
        tokens.unshift(key.slice(i));
        key=prefix;
        break;
      }
    }
    if(key)terms.push({key,brand:brandIndex.get(key),pattern:termIndex.get(key)||
      (/^[a-z]{1,3}$/.test(key)?new RegExp(`\\b${key}\\b`,"i"):null)});
  }
  return terms;
}

const studyOrder=["setup","add-camera","offline","live","playback","events","tracking","report","settings","notifications","privacy","storage","sharing"];
const studyId=id=>id==="add_camera"?"add-camera":id;
const topicTitles={add_camera:"Add a camera",events:"Events and search",offline:"Offline and recovery",
  storage:"Storage management",sharing:"Sharing and permissions"};
const topicModels=r=>[r.applicable_models].flat().filter(nonempty);
function studyFromItem(t){
  const local=k=>L(t[k+"_zh"],t[k+"_en"]);
  return {
    id:t.id,title:local("title"),symbol:Object.hasOwn(ICONS,t.icon)?t.icon:"Layers3",
    summary:local("summary"),take:local("take"),caution:local("caution"),cover:t.cover,example:t.example,
    keywords:[t.title_zh,t.title_en,...(t.keywords||[])],
    rows:t.rows.map(r=>({
      brand:r.brand,scene:L(r.scene_zh,r.scene_en),urls:r.urls,
      frames:r.steps.map(f=>({label:L(f.zh,f.en),image:f.image,wide:f.wide,note:L(f.image_note_zh,f.image_note_en||f.image_note_zh)}))
    }))
  };
}
function allStudies(){
  const data=boards.get("topics");
  const topics=data?.items?data.items.map(studyFromItem):(data?.topics||[]).map(t=>({
    id:studyId(t.id),topic_zh:t.topic_zh,title:L(t.topic_zh,topicTitles[t.id]||t.topic_zh),summary:t.comparison_notes_zh||"",
    keywords:[t.topic_zh,topicTitles[t.id],...(t.keywords||[])],
    rows:data.brands.flatMap(b=>t.brands.filter(r=>r.brand===b))
  }));
  const byId=new Map([...studies,...topics].map(s=>[s.id,s]));
  return [...new Set([...studyOrder,...byId.keys()])].map(id=>byId.get(id)).filter(Boolean);
}

// Several picks may share one release note. Prefer the specific matching change
// and return at most one full-text-only match per release.
function searchResults(query){
  const terms=words(query);
  if(!terms.length)return [];
  const hits=[],notes=new Map(),matched=new Set();
  function match(brands,...fields){
    const text=fields.filter(nonempty).join(" ");
    return terms.every(t=>t.brand?brands.some(b=>canonical(b)===t.brand):
      t.pattern?t.pattern.test(text):fold(text).includes(t.key));
  }
  for(const r of boards.get("picks")?.items||[]){
    if(!nonempty(r.change_zh))continue;
    const args=[[r.brand],r.change_zh,r.feature,r.version,r.date];
    if(Array.isArray(r.tags))args.push(...r.tags.filter(nonempty));
    const key=r.source_url?`${r.source_url}:${r.version}`:r.id;
    if(match(...args)){
      hits.push(r);
      matched.add(key);
    }else if(!notes.has(key)&&match(...args,r.original_text))notes.set(key,r);
  }
  for(const [key,r] of notes)if(!matched.has(key))hits.push(r);
  for(const group of boards.get("pains")?.items||[]){
    if(!nonempty(group.issue_zh))continue;
    const brands=Object.keys(group.brands||{});
    if(match(brands,group.issue_zh)||group.items?.some(p=>match([p.brand],group.issue_zh,p.title_zh,p.original_text,p.date)))hits.push(group);
  }
  for(const s of allStudies()){
    const common=[s.title,...(s.keywords||[])];
    if(s.rows.some(row=>s.topic_zh?
      match([row.brand],...common,row.path_zh,...row.steps_zh,...topicModels(row)):
      match([row.brand],...common,row.scene,...row.frames.map(f=>f.label))))hits.push(s);
  }
  for(const r of boards.get("news")?.items||[]){
    if(match(r.brands,r.title_zh,r.category,newsCategories[r.category],r.date,r.source,...r.brands,...r.tags))hits.push(r);
  }
  return hits;
}
