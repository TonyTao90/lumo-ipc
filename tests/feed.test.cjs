// node --test tests/feed.test.cjs — exercise the browser loader against the checked-in snapshot.
const {test}=require("node:test");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const vm=require("node:vm");
const read=file=>fs.readFileSync(path.resolve(__dirname,"..",file),"utf8");
const data=file=>JSON.parse(read(file));

function browser(mutate=()=>{}){
  const requests=[];
  const context=vm.createContext({
    URL,AbortSignal,L:zh=>zh,studies:[],esc:String,icon:()=>"",illustration:"示意图·非本条截图",
    async fetch(url,options){
      const u=new URL(url,"https://example.org/");
      const file=u.pathname.slice(1);
      assert.equal(options.cache,"no-store");
      assert.ok(u.searchParams.get("v"));
      assert.doesNotMatch(file,/archive/);
      requests.push(file);
      const result=data(file);
      mutate(file,result);
      return {ok:true,json:()=>result};
    }
  });
  const run=code=>vm.runInContext(code,context);
  for(const file of ["feed.js","library.js"])run(read(file));
  return {run,requests};
}

test("loads every counted shard once, with matching totals and priority groups",async()=>{
  const {run,requests}=browser();
  await run("loadFeed()");
  const m=data("data/manifest.json");
  for(const stem of ["official","voice","themes"]){
    const index=`data/${stem}.json`;
    for(const file of [index,...data(index).parts||[]]){
      assert.equal(requests.filter(r=>r===file).length,1,file);
    }
  }
  const rows=run("library");
  assert.equal(rows.length,m.total);
  assert.equal(run("changes.some(r=>weakDate(r)||r.change_status==='unchanged'||r.source.includes('帮助中心'))"),false);
  for(const [field,counts] of Object.entries({priority:m.by_priority,category:m.by_category,freshness_status:m.by_freshness_counted})){
    for(const [name,n] of Object.entries(counts))assert.equal(rows.filter(r=>r[field]===name).length,n,name);
  }
  for(const [topic,n] of Object.entries(m.by_theme))assert.equal(rows.filter(r=>r.themes.includes(topic)).length,n,topic);
  assert.ok(rows.every(r=>r.url&&r.date&&r.source&&!/tapokasa|camerasdevices|video_url/i.test(r.title)));
  assert.equal(run("library.every((r,i)=>!i||r.priority>=library[i-1].priority)"),true);
  for(const brand of ["Tapo","Arlo","Ring","米家","乐橙"])assert.ok(run(`brandList.includes(canonical("${brand}"))`));
  assert.equal(run("canonical('EZVIZ海外')"),run("canonical('萤石')"));
  assert.equal(run("canonical('Eufy海外')"),run("canonical('eufy')"));
  assert.ok(run("searchResults(words('Tapo')).every(r=>itemBrand(r)==='Tapo')"));
  assert.equal(run("searchMatch({title:'available fails',themes:[]},words('AI'))"),false);
  for(const group of [["误报","false alert"],["安全日报","日报","daily report","Home Brief"],
    ["本地存储","microSD","local storage","NAS"],["绑定基站","hub setup","pair HomeBase"],["跨镜追踪"],["AI增强"]]){
    const ids=term=>Array.from(run(`searchResults(words("${term}"))`),r=>r.id);
    const first=ids(group[0]);
    assert.ok(first.length,group[0]);
    for(const alias of group.slice(1))assert.deepEqual(ids(alias),first);
  }
});

test("ambiguous device names do not count as pairing or storage evidence",()=>{
  const {run}=browser();
  run(`initSynonyms(${JSON.stringify(data("data/synonyms.json").synonyms)})`);
  const matches=(title,concept,theme=[])=>run(`searchMatch(${JSON.stringify({
    title,concept_tags:[concept],themes:theme
  })},words("${concept}"))`);
  assert.equal(matches("EE smart hub 7 router connectivity","绑定基站",["hub_binding"]),false);
  assert.equal(matches("How to pair the cameras with the Base Station","绑定基站"),true);
  assert.equal(matches("Camera antennas for 100nas","本地存储"),false);
  assert.equal(matches("Recording on NAS with 100nas","本地存储"),true);
});

test("data notes start collapsed and keep the breakdown out of the summary",async()=>{
  const {run}=browser((file,d)=>{
    if(file==="data/events.json")d.generated_at="2026-01-01T00:00:00Z";
  });
  await run("loadFeed()");
  const html=run("libraryFooter()"),m=run("manifest");
  assert.match(html,/<details>\s*<summary>/);
  const [summary,notes]=html.split("</summary>");
  assert.ok(summary.includes(m.total.toLocaleString("en-US")));
  assert.ok(summary.includes(run("updatedDay")));
  assert.match(summary,/数据说明/);
  assert.doesNotMatch(summary,/官方|吐槽|归档|去重|示意图/);
  for(const n of [m.counts.official,m.counts.voice,m.counts.themes,m.archive_count]){
    assert.ok(notes.includes(n.toLocaleString("en-US")));
  }
  for(const label of ["180 天","导入","归档","去重","分页","示意图·非本条截图"])assert.ok(notes.includes(label));
});

test("separates reported text from inference and marks incomplete sources",()=>{
  const {run}=browser();
  run(`const record={type:"voice",title:"Test",excerpt:"Test excerpt",summary_zh:"中文内容",
    cause_zh:"可能原因：原因",suggestion_zh:"设计建议：建议",analysis_source:"curated"}`);
  const summary=run("summaries(record,true)");
  assert.match(summary,/Test excerpt[^]*中文内容/);
  assert.doesNotMatch(summary,/可能原因|设计建议/);
  assert.match(run("designNotes(record)"),/可能原因[^]*推断[^]*<\/p>\s*<p>[^]*设计建议/);
  const official=run(`designNotes({...record,type:"official"})`);
  assert.doesNotMatch(official,/可能原因/);
  assert.match(official,/设计启示/);
  assert.match(run(`summaries({is_thin:true,title:"Test",excerpt:"Test",enrichment_error:"http_403"},true)`),/详情待补全 · 来源限制访问/);
  assert.equal(run(`imageURL("http://example.org/a.png")`),"https://example.org/a.png");
  assert.equal(run(`imageURL("file:///tmp/image")`),"");
});

test("rejects an incomplete or mixed snapshot instead of displaying partial counts",async()=>{
  const index=data("data/official.json");
  const target=index.parts?.at(-1)||"data/official.json";
  for(const change of [d=>d.items.pop(),d=>d.generated_at="wrong-version",d=>d.items[0].is_counted=false]){
    const {run}=browser((file,d)=>{if(file===target)change(d)});
    await assert.rejects(run("loadFeed()"),/Incomplete Lumo snapshot/);
    assert.equal(run("library"),undefined);
  }
});

test("allows an older empty directory but verifies its contents and every shard",async()=>{
  const file="data/official.json";
  if(!data(file).chunked)return;
  for(const change of [d=>d.items.push({}),d=>d.parts.reverse(),d=>d.count++]){
    const {run}=browser((path,d)=>{if(path===file)change(d)});
    await assert.rejects(run("loadFeed()"),/Incomplete Lumo snapshot/);
  }
  const {run}=browser((path,d)=>{if(path===file)d.generated_at="2025-01-01T00:00:00Z"});
  await run("loadFeed()");
});

test("1.4 cards and galleries reconcile with the snapshot without promoting brand icons",async()=>{
  const {run}=browser();
  await run("loadFeed()");
  const counts=run("manifest.analysis_zh");
  assert.equal(run("library.filter(r=>r.image_status==='none_text_card').length"),counts.text_card_count);
  assert.equal(run("library.filter(isTextCard).length"),counts.text_card_count+run("library.filter(r=>!r.image_url).length"));
  assert.ok(run("library.filter(r=>r.images.length).length")<=counts.gallery_coverage);
  assert.equal(run("library.filter(r=>r.title_zh).length"),counts.title_zh);
  assert.equal(run(`gallery({images:[],image_url:"https://example.org/brand.png"})`),"");
  assert.equal(run(`displayTitle({title:"Keeps marking false events",title_zh:"Keeps"})`),"Keeps marking false events");
  assert.equal(run(`displayTitle({title:"Test",title_zh:"跨镜事件"})`),"跨镜事件");
  assert.ok(run(`library.every(r=>!/tapokasa|camerasdevices|_URL/i.test(displayTitle(r)))`));
});

test("reused forum artwork is suppressed without losing the post's own photos",()=>{
  const {run}=browser();
  run(`const cover={url:"https://example.org/icon",source:"og:image"};
    const card={image_url:cover.url,image_source:cover.source,image_type:"article",images:[cover]};
    const posts=[card,{...card,images:[cover,{url:"https://example.org/screen",source:"body"}]}];
    filterForumCovers(posts)`);
  assert.ok(run("isTextCard(posts[0]) && !gallery(posts[0])"));
  assert.equal(run("posts[1].image_url"),"https://example.org/screen");
  assert.equal(run("posts[1].images.length"),1);
});
