// node tests/verify-news.cjs <site-url> [output-prefix]
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const {writeFileSync,readFileSync}=require("node:fs");
const path=require("node:path");
const [, ,site,prefix]=process.argv;
const file=readFileSync(path.join(__dirname,"../data/news.json"));
const dailyFile=readFileSync(path.join(__dirname,"../data/daily-report.json"));
const data=JSON.parse(file);
const categories=["","产品发布","公司动态","行业展会","政策法规","市场数据","技术趋势","合作并购"];
const byDate=(a,b)=>b.date.localeCompare(a.date);
const rows=[...data.items.filter(r=>r.priority==="P0").sort(byDate),...data.items.filter(r=>r.priority!=="P0").sort(byDate)];
const counts=Object.fromEntries(categories.map(key=>[key||"全部",rows.filter(r=>!key||r.category===key).length]));
const report={site,counts,pinned:rows.filter(r=>r.priority==="P0").length,errors:[],images:[],sizes:[]};

async function check(browser){
  const page=await browser.newPage({viewport:{width:1440,height:960},deviceScaleFactor:2,reducedMotion:"reduce"});
  const requests=[],failures=[];
  page.on("pageerror",e=>report.errors.push(e.message));
  page.on("request",r=>{if(r.resourceType()==="fetch")requests.push(r.url())});
  page.on("requestfailed",r=>failures.push([r.url(),r.failure().errorText]));
  page.on("response",r=>{if(!r.ok())failures.push([r.url(),r.status()])});
  const response=page.waitForResponse(r=>r.url().includes("/data/news.json?"));
  const dailyResponse=page.waitForResponse(r=>r.url().includes("/data/daily-report.json?"));
  await page.goto(site,{waitUntil:"domcontentloaded"});
  const [res,daily]=await Promise.all([response,dailyResponse]);
  assert.equal(res.status(),200);
  assert.equal(daily.status(),200);
  assert.ok((await res.body()).equals(file),"deployed news differs from the working tree");
  assert.ok((await daily.body()).equals(dailyFile),"deployed report differs from the working tree");
  report.request=res.url();
  report.dailyRequest=daily.url();
  assert.match(report.request,/news\.json\?v=\d+$/);
  assert.match(report.dailyRequest,/daily-report\.json\?v=\d+$/);
  const loc=s=>page.locator(s);
  await loc(".newsHeading").waitFor();
  assert.deepEqual(requests.sort(),[res.url(),daily.url()].sort());
  assert.deepEqual(await loc("nav a").allInnerTexts(),["行业雷达","产品更新","竞品做法","用户吐槽"]);
  assert.equal(await loc("nav a:first-child[aria-current=page]").getAttribute("href"),"#news");
  assert.equal(await loc(".wordmark").getAttribute("href"),"#news");
  assert.equal(await loc(".newsHeading h1").innerText(),"行业雷达");
  assert.equal(await loc(".newsHeading p").innerText(),"IPC 摄像机行业动态与新闻");
  const column=JSON.parse(dailyFile).columns.news;
  const success=column?.status==="ok"&&column.source_success_rate>0;
  const stamp=success&&!column.added?data.last_checked_at:data.content_updated_at;
  const date=new Date(stamp).toLocaleDateString("zh-CN",{timeZone:"Asia/Shanghai",month:"long",day:"numeric"});
  const expected=!success?`最近更新于 ${date}`:column.added?`${date}更新 · 新增 ${column.added} 条`:`${date}已检查 · 暂无新增`;
  await loc(".boardTimes time").filter({hasText:expected}).waitFor();
  report.times=await loc(".boardTimes time").allInnerTexts();
  assert.deepEqual(report.times,[expected]);
  assert.equal(await loc(".boardTimes time").getAttribute("datetime"),stamp);
  const cards=loc(".newsCard");
  const read=()=>cards.evaluateAll(nodes=>nodes.map(el=>{
    const text=s=>el.querySelector(s)?.textContent||"";
    const a=el.querySelector("a");
    return [text("h2"),text(".newsMeta span"),text(".newsBrands"),text(".newsSummary"),text(".check"),
      text("footer span"),el.querySelector("time").dateTime,a.getAttribute("href"),a.target,el.classList.contains("priority")];
  }));
  const fields=r=>[r.title_zh,r.category,r.brands.join("、"),r.summary_zh,"对设计意味着什么"+r.why_it_matters_zh,
    r.source,r.date,r.source_url,"_blank",r.priority==="P0"];
  assert.deepEqual(await read(),rows.map(fields));
  report.matched=rows.length;
  for(const card of await cards.all())await card.scrollIntoViewIfNeeded();
  await page.waitForFunction(()=>[...document.querySelectorAll(".newsCard img")].every(img=>img.complete));
  await page.evaluate(()=>window.scrollTo({top:0,behavior:"instant"}));
  await loc(".newsCard img").evaluateAll(images=>Promise.all(images.map(img=>img.decode())));
  const states=await cards.evaluateAll(nodes=>nodes.map(el=>{
    const img=el.querySelector("img");
    if(!img)return el.querySelector("figure,svg")?"placeholder":null;
    return {src:img.getAttribute("src"),w:img.naturalWidth,h:img.naturalHeight,visible:img.width>0&&img.height>0};
  }));
  report.textOnly=0;
  for(const [i,r] of rows.entries()){
    const state=states[i];
    if(!r.image_url){
      assert.equal(state,null);
      report.textOnly++;
    }else{
      const ok=state?.src===r.image_url&&state.w>0&&state.h>0&&state.visible;
      report.images.push({id:r.id,ok,...state,error:failures.find(([url])=>url===r.image_url)?.[1]});
    }
  }
  report.displayed=report.images.filter(img=>img.ok).length;
  for(const [width,height,name] of [[1440,960,"desktop"],[768,1024],[320,700],[390,844,"mobile"]]){
    await page.setViewportSize({width,height});
    const overflow=await page.evaluate(()=>[document.documentElement,...document.querySelectorAll("nav,.newsFilters,.newsFilters button,.newsCard,.boardTimes")]
      .filter(el=>el.scrollWidth>el.clientWidth+1).map(el=>[el.className,el.scrollWidth,el.clientWidth]));
    report.sizes.push({width,overflow});
    if(prefix&&name){
      await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
      await page.screenshot({path:`${prefix}-${name}.png`,scale:name==="mobile"?"device":"css"});
    }
  }
  assert.deepEqual(await loc(".newsFilters button").evaluateAll(a=>a.map(b=>b.dataset.category)),categories);
  for(const key of [...categories.slice(1),""]){
    const button=loc(`.newsFilters [data-category="${key}"]`);
    await button.click();
    assert.equal(await button.getAttribute("aria-pressed"),"true");
    assert.equal(await button.locator("span").innerText(),String(counts[key||"全部"]));
    const filtered=rows.filter(r=>!key||r.category===key);
    assert.deepEqual(await read(),filtered.map(fields));
    assert.equal(await loc(".newsList .emptyList").count(),Number(!filtered.length));
  }
  await loc('nav [href="#home"]').click();
  await loc(".change").first().waitFor();
  assert.equal(await loc(".boardHeading h1").innerText(),"产品更新");
  await loc('nav [href="#news"]').click();
  await loc(".newsHeading").waitFor();
  assert.deepEqual(await read(),rows.map(fields));
  assert.deepEqual(report.errors,[]);
  assert.ok(report.sizes.every(s=>!s.overflow.length),JSON.stringify(report.sizes));
  assert.equal(report.displayed,report.images.length,"not all original images rendered");
}
(async()=>{
  const browser=await chromium.launch({channel:"chrome"});
  try{await check(browser)}finally{
    await browser.close();
    if(prefix)writeFileSync(`${prefix}.json`,JSON.stringify(report,null,2));
    console.log({...report,images:report.images.filter(i=>!i.ok)});
  }
})().catch(e=>{console.error(e);process.exitCode=1});
