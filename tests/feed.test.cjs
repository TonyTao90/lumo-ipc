// node --test tests/feed.test.cjs
const {test}=require("node:test");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const vm=require("node:vm");
const read=file=>fs.readFileSync(path.resolve(__dirname,"..",file),"utf8");
const data=file=>JSON.parse(read(file));

function browser(mutate=()=>{},storage=new Map()){
  const requests=[];
  const context=vm.createContext({
    URL,AbortSignal,L:zh=>zh,ICONS:{},studies:[],location:{pathname:"/lumo-ipc/"},
    localStorage:{getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v)},
    async fetch(url,options){
      const u=new URL(url,"https://example.org/");
      const file=u.pathname.slice(1);
      requests.push(file);
      assert.equal(options.cache,"no-store");
      assert.ok(u.searchParams.get("v"));
      assert.match(file,/^data\/(picks|pains|topics|news)\.json$/);
      const result=data(file);
      mutate(file,result);
      return {ok:true,json:()=>result};
    }
  });
  const run=code=>vm.runInContext(code,context);
  for(const file of ["feed.js","library.js"])run(read(file));
  return {run,requests,storage};
}

test("only requests a selected board; concurrent requests share a single fetch",async()=>{
  const {run,requests}=browser();
  for(const name of ["picks","pains","topics","news"]){
    const [a,b]=await Promise.all([run(`loadBoard("${name}")`),run(`loadBoard("${name}")`)]);
    assert.equal(a,b);
    assert.equal(a.stale,false);
    assert.deepEqual(a.data,data(`data/${name}.json`));
  }
  for(const name of ["archive","manifest","official","voice","themes","../other"]){
    await assert.rejects(run(`loadBoard("${name}")`),/Incomplete/);
  }
  assert.deepEqual(requests,["data/picks.json","data/pains.json","data/topics.json","data/news.json"]);
});

test("news keeps the last valid board and indexes the news source, not design advice",async()=>{
  const {run,storage}=browser();
  const {data:good}=await run(`loadBoard("news")`);
  for(const corrupt of [
    ()=>{throw Error("offline")},d=>d.count++,d=>d.content_updated_at="bad date",
    d=>d.items[1].source_url=d.items[0].source_url,d=>d.items[0].source_url="javascript:void(0)",
    d=>d.items[0].category="other",d=>d.items[0].date="2026-02-31",
    d=>Object.assign(d.items[0],{image_url:"",image_note:"原文配图"}),
    d=>Object.assign(d.items[0],{image_url:"https://example.org/a",image_note:"无"})
  ]){
    const page=browser((_,d)=>corrupt(d),storage);
    const result=await page.run(`loadBoard("news")`);
    assert.equal(result.stale,true);
    assert.deepEqual(structuredClone(result.data),good);
  }
  run('boards.get("news").items[0].why_it_matters_zh="adviceonly"');
  assert.equal(run('searchResults("adviceonly").length'),0);
  assert.ok(run('searchResults("行业展会").length')>0);
  assert.ok(run('searchResults("Tapo").some(r=>r.brands.includes("Tapo"))'));
});

test("news additions require a matching successful check on the Shanghai calendar day",()=>{
  const {run}=browser();
  const checked="2027-01-01T16:01:00Z",previous="2027-01-01T15:59:00Z";
  const items=[1,2,3].map(i=>({source_url:`https://example.org/${i}`}));
  const news={count:3,items,last_checked_at:"2027-01-02T00:01:36+08:00",content_updated_at:previous};
  const column={status:"ok",last_success_at:checked,total:3,source_success_rate:1,added:0,new_items:[]};
  const report={date:"2027-01-02",last_checked_at:checked,total_new:12,columns:{news:column}};
  const additions=(r=report)=>run(`newsAdditions(${JSON.stringify(news)},${JSON.stringify(r)})`);
  assert.equal(additions(),0);
  for(const r of [null,{}, {...report,date:"2027-01-01"},{...report,last_checked_at:previous}])
    assert.equal(additions(r),null);
  for(const change of [{status:"failed"},{source_success_rate:0},{last_success_at:"bad date"},
    {total:4},{added:-1},{added:"0"},{added:1},{added:3,new_items:items}])
    assert.equal(additions({...report,columns:{news:{...column,...change}}}),null);
  news.content_updated_at=news.last_checked_at;
  column.updated=2;
  assert.equal(additions(),0,"expired pins do not count as new articles");
  Object.assign(column,{added:3,new_items:items});
  assert.equal(additions(),3);
  column.new_items=[items[0],items[0],items[1]];
  assert.equal(additions(),null);
  column.new_items=[items[0],items[1],{source_url:"https://example.org/unknown"}];
  assert.equal(additions(),null);
});

test("compare keeps the last complete snapshot if a path, brand or source is invalid",async()=>{
  const {run,storage}=browser();
  const good=await run(`loadBoard("topics")`);
  const current=Array.isArray(good.data.items);
  const mutations=current?[
    t=>t.rows=[],
    t=>t.rows[1]=t.rows[0],
    t=>t.rows[0].steps=[],
    t=>t.rows[0].urls=["bad URL"],
    t=>t.rows[0].steps[0].image="javascript:void(0)"
  ]:[
    t=>t.brands.pop(),
    t=>t.brands[1]=t.brands[0],
    t=>t.brands[0].steps_zh=[],
    t=>t.brands[0].screenshots[0].source_url="https://other.example/",
    t=>t.brands[0].screenshots[0].url="javascript:void(0)"
  ];
  for(const mutate of mutations){
    const page=browser((_,d)=>mutate(current?d.items.find(t=>t.id==="add-camera"):d.topics.find(t=>t.id==="add_camera")),storage);
    const result=await page.run(`loadBoard("topics")`);
    assert.equal(result.stale,true);
    assert.deepEqual(structuredClone(result.data),good.data);
  }
});

test("search matches current topic titles, models and both camera paths by brand",async()=>{
  const {run}=browser();
  await run(`loadBoard("topics")`);
  const ids=q=>Array.from(run(`searchResults(${JSON.stringify(q)})`),r=>r.id);
  const topics=data("data/topics.json");
  const queries=topics.items?["Reolink 从首页添加","Tapo 从基站添加","Wyze 直连"]:["Tapo 首页直连","Arlo 从基站添加摄像机","eufy SoloCam E20"];
  for(const q of ["IPC配网",...queries])
    assert.ok(ids(q).includes("add-camera"),q);
  assert.deepEqual(ids(topics.items?"Arlo 添加摄像机":"Wyze 添加摄像机"),[]);
  for(const t of topics.items||topics.topics)assert.ok(ids(t.title_zh||t.topic_zh).includes(t.id.replace("_","-")));
});

test("unbounded picks restore synchronously and reuse an unchanged snapshot",async()=>{
  const expand=(_,d)=>{
    d.items=Array.from({length:37},(_,i)=>({...d.items[0],id:`p${i}`,change_zh:`Change ${i}`}));
    d.count=d.items.length;
  };
  const first=browser(expand);
  await first.run(`loadBoard("picks")`);
  const next=browser(expand,first.storage);
  const before=next.run(`cachedBoard("picks")`);
  assert.equal(before.items.length,37);
  assert.deepEqual(next.requests,[]);
  assert.equal((await next.run(`loadBoard("picks")`)).data,before);
  const bad=browser((_,d)=>{expand(_,d);d.count--},first.storage);
  const result=await bad.run(`loadBoard("picks")`);
  assert.equal(result.stale,true);
  assert.equal(result.data.count,37);
});

test("corrupt local content is skipped before a fresh request",async()=>{
  for(const value of ["not json",JSON.stringify({count:1,items:[{}]})]){
    const page=browser(undefined,new Map([["lumo:/lumo-ipc/:picks",value]]));
    assert.equal(page.run(`cachedBoard("picks")`),undefined);
    assert.equal((await page.run(`loadBoard("picks")`)).stale,false);
  }
});

test("a bad deployment preserves both last good snapshots independently across reloads",async()=>{
  const {storage,run}=browser();
  await run(`Promise.all([loadBoard("picks"),loadBoard("pains")])`);
  for(const corrupt of [
    ()=>{throw Error("offline")},(_,d)=>d.items.pop(),(_,d)=>d.items[1]=d.items[0],
    (_,d)=>d.generated_at="not a date",(_,d)=>d.last_checked_at="not a date",
    (f,d)=>f.endsWith("picks.json")?d.items[0].check_zh={}:d.items[0].count_30d=-1,
    (f,d)=>f.endsWith("picks.json")?d.items[0].image_note="unknown":d.items[0].items="invalid",
  ]){
    const page=browser(corrupt,storage);
    for(const name of ["picks","pains"]){
      const result=await page.run(`loadBoard("${name}")`);
      assert.equal(result.stale,true);
      assert.deepEqual(structuredClone(result.data),data(`data/${name}.json`));
    }
  }
});

test("the network wins over a valid but obsolete board, including search and bookmarks",async()=>{
  for(const name of ["picks","pains"]){
    const title=name==="picks"?"change_zh":"issue_zh";
    const old=browser((_,d)=>{d.items[0][title]="obsolete title"});
    await old.run(`loadBoard("${name}")`);
    let offline=true;
    const page=browser((_,d)=>{
      if(offline)throw Error("offline");
      d.items[0][title]="replacement title";
    },old.storage);
    const current=()=>page.run(`boardForPicker("${name}")`);
    assert.equal((await current()).stale,true);
    assert.equal((await current()).data.items[0][title],"obsolete title");
    offline=false;
    await page.run(`loadBoard("${name}")`);
    assert.equal((await current()).stale,false);
    assert.equal((await current()).data.items[0][title],"replacement title");
    assert.equal(page.run(`searchResults("obsolete").length`),0);
    assert.equal(page.run(`searchResults("replacement").length`),1);
    assert.deepEqual(page.requests,[`data/${name}.json`,`data/${name}.json`]);
  }
});

test("invalid first load can be retried and empty optional fields are not invented",async()=>{
  let offline=true;
  const {run}=browser((_,d)=>{
    if(offline)throw Error("offline");
    Object.assign(d.items[0],{check_zh:null,image_url:"",original_text:"",image_note:"无"});
  });
  await assert.rejects(run(`loadBoard("picks")`),/offline/);
  offline=false;
  const {data:board,stale}=await run(`loadBoard("picks")`);
  assert.equal(stale,false);
  assert.equal(board.items[0].check_zh,null);
  assert.equal(board.items[0].image_url,"");
  assert.equal(run(`imageURL("file:///tmp/image")`),"");
});

test("search uses evidence, canonical brands and whole terms; release notes are not repeated",()=>{
  const {run}=browser();
  run(`boards.set("picks",{items:[
    {id:"one",brand:"Tapo",change_zh:"存储卡 2 倍速回放",original_text:"AI 2x",source_url:"https://test/1"},
    {id:"two",brand:"Tapo",change_zh:"静音",original_text:"AI 2x",source_url:"https://test/1"},
    {id:"three",brand:"Wyze",change_zh:"available fails 100nas",check_zh:"AI NAS",original_text:"Tapo"},
    {id:"four",brand:"EZVIZ",change_zh:"暗黑模式"}
  ]})`);
  const ids=q=>Array.from(run(`searchResults(${JSON.stringify(q)})`),r=>r.id);
  for(const q of ["倍速","回放倍速","2x","本地存储","microSD","NAS","AI","Tapo 回放"]){
    assert.deepEqual(ids(q),["one"],q);
  }
  assert.deepEqual(ids("Tapo"),["one","two"]);
  assert.deepEqual(ids("mute"),["two"]);
  assert.deepEqual(ids("萤石 深色模式"),["four"]);
  assert.deepEqual(ids("EZVIZ海外"),["four"]);
  assert.equal(run(`canonical("Eufy海外")`),"eufy");
  for(const brand of ["Tapo","Arlo","Ring","米家","乐橙"])assert.ok(run(`brandList.includes(canonical("${brand}"))`));
});

test("editorial cards contain short changes, specific checks and attributed full text",()=>{
  const picks=data("data/picks.json");
  assert.equal(picks.count,picks.items.length);
  assert.equal(new Set(picks.items.map(r=>r.change_zh)).size,picks.count);
  for(const r of picks.items){
    for(const key of ["brand","version","date","feature","change_zh","check_zh","image_note","source_url","original_text"])
      assert.ok(r[key]?.trim(),`${r.id} ${key}`);
    assert.ok([...r.change_zh].length<=20,r.change_zh);
    assert.match(r.source_url,/^https:\/\//);
    if(r.image_note==="应用商店示意图")assert.notEqual(r.hero_eligible,true);
  }
});

// The full library is checked offline only. Never load its shards in the browser.
function rows(name){
  const index=data(`data/${name}.json`);
  const items=index.chunked?index.parts.flatMap(p=>data(p).items):index.items;
  assert.equal(items.length,index.count,name);
  return items;
}
test("both 30-day windows and brand counts reconcile with cleaned community posts",()=>{
  const pains=data("data/pains.json");
  const voice=rows("voice").filter(r=>[...(r.excerpt||"")].length>=40&&!/VIDEO_URL|video_id=/i.test(r.excerpt));
  for(const group of pains.items){
    let current=0,previous=0;
    const brands={};
    for(const p of group.items)assert.ok(p.original_text&&p.title_zh&&/^https:\/\//.test(p.source_url));
    if(group.manual){
      assert.equal(group.count_30d,group.items.length,group.issue);
      assert.equal(new Set(group.items.map(p=>p.source_url)).size,group.count_30d,group.issue);
      for(const p of group.items)brands[p.brand]=(brands[p.brand]||0)+1;
      assert.deepEqual(group.brands,brands,group.issue);
      continue;
    }
    for(const r of voice){
      if(group.issue==="multi_device"?
        !/\b(?:[89]|\d{2,}) cameras\b|multiview|pc and laptop|app for pc/i.test(`${r.title} ${r.excerpt}`):
        r.issue!==group.issue)continue;
      const age=(Date.parse(pains.reference_date)-Date.parse(r.date.slice(0,10)))/86400000;
      if(age>=0&&age<30){
        current++;
        brands[r.brand_canonical]=(brands[r.brand_canonical]||0)+1;
      }else if(age>=30&&age<60)previous++;
    }
    assert.deepEqual([group.count_30d,group.brands],[current,brands],group.issue);
    if(group.count_prev_30d!=null&&group.count_prev_30d!=="")assert.equal(group.count_prev_30d,previous,group.issue);
  }
});

test("offline library totals, provenance and topic/search sets match the manifest",()=>{
  const m=data("data/manifest.json"),synonyms=data("data/synonyms.json").synonyms;
  const official=rows("official"),voice=rows("voice"),themes=rows("themes");
  const all=[...official,...voice],ids=new Set(all.map(r=>r.id));
  assert.deepEqual([official.length,voice.length,themes.length],[m.counts.official,m.counts.voice,m.counts.themes]);
  assert.equal(all.length,m.total);
  assert.equal(ids.size,m.total);
  assert.ok(themes.every(r=>ids.has(r.id)));
  assert.equal(all.length+rows("archive").length,m.grand_total_including_archive);
  assert.ok(all.every(r=>r.is_counted&&r.url&&r.source&&r.date&&r.date_type&&r.content_hash&&r.collected_at&&r.brand_canonical));
  for(const [key,n] of Object.entries(m.data_quality.image_provenance.after))
    assert.equal(all.filter(r=>r.image_provenance===key).length,n,key);
  for(const [key,n] of Object.entries(m.by_priority))
    assert.equal(all.filter(r=>r.priority===key).length,n,key);
  assert.equal(all.filter(r=>r.title_zh).length,m.analysis_zh.title_zh);
  assert.equal(all.filter(r=>r.images?.length).length,m.analysis_zh.gallery_coverage);
  assert.equal(all.filter(r=>r.image_status==="none_text_card").length,m.analysis_zh.text_card_count);
  for(const [name,expected] of Object.entries(m.data_quality.search_expected_counts)){
    const patterns=[name,...synonyms[name]||[]].map(s=>{
      const term=s.replace(/[.*+?^${}()|[\]\\]/g,"\\$&");
      return new RegExp(/[\u4e00-\u9fff]/.test(term)?term:`(?<![a-z0-9])${term}(?![a-z0-9])`,"i");
    });
    const topic=all.filter(r=>r.theme_labels.includes(name));
    const hits=new Set(all.filter(r=>r.concept_tags.includes(name)||
      patterns.some(rx=>rx.test([r.title,r.excerpt,r.title_zh].join(" ")))));
    assert.deepEqual({topic:topic.length,search:hits.size,topic_subset_of_search:topic.every(r=>hits.has(r))},expected,name);
  }
});
