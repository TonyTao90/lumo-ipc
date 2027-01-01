// With Playwright and Chrome: node tests/verify-boards.cjs <site-url> [git-ref] [report.json]
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const {execFileSync}=require("node:child_process");
const {createHash}=require("node:crypto");
const {writeFileSync}=require("node:fs");
const [, ,site,ref="HEAD",output]=process.argv;
const git=(...args)=>execFileSync("git",args,{cwd:__dirname});
const commit=git("rev-parse","--verify",`${ref}^{commit}`).toString().trim();
const sha=bytes=>createHash("sha256").update(bytes).digest("hex");
const report={site,commit,started:new Date().toISOString(),requests:[],picks:[],pains:[]};
const byline=r=>[r.brand,r.version,r.date?.replaceAll("-",".")].filter(Boolean).join(" · ");
const label=b=>({Aqara:"绿米 Aqara",EZVIZ:"萤石（EZVIZ）",Lorex:"Lorex"}[b]||b);

async function check(browser){
  const page=await browser.newPage({viewport:{width:1366,height:900},reducedMotion:"reduce"});
  page.setDefaultTimeout(15000);
  const errors=[],requests=[],responses=[];
  page.on("pageerror",e=>errors.push(e.message));
  const isData=r=>["fetch","xhr"].includes(r.resourceType())||new URL(r.url()).pathname.endsWith(".json");
  page.on("request",r=>{if(isData(r))requests.push(r.url())});
  page.on("response",r=>{if(isData(r.request()))responses.push(r)});
  const dialog=page.locator("dialog[open]");
  async function board(name,selector){
    const path=`data/${name}.json`;
    const file=git("show",`${commit}:${path}`);
    const data=JSON.parse(file);
    await page.locator(selector).first().waitFor();
    await page.waitForFunction(key=>boards.has(key)&&!inflight.size,name);
    assert.equal(requests.length,report.requests.length+1);
    assert.equal(responses.length,requests.length);
    const res=responses.at(-1),url=new URL(res.url());
    assert.equal(res.status(),200);
    assert.equal(res.request().method(),"GET");
    assert.equal(res.request().resourceType(),"fetch");
    assert.equal(res.fromServiceWorker(),false);
    assert.equal(url.origin+url.pathname,new URL(path,site).href);
    assert.match(url.search,/^\?v=\d+$/);
    const bytes=await res.body();
    assert.equal(sha(bytes),sha(file),path);
    const heading=page.locator(".deskHeading");
    report.requests.push({method:res.request().method(),url:res.url(),status:res.status(),type:res.request().resourceType(),
      etag:res.headers().etag,bytes:bytes.length,responseSHA256:sha(bytes),gitSHA256:sha(file),
      generated_at:data.generated_at,last_checked_at:data.last_checked_at,reference_date:data.reference_date,heading:await heading.innerText(),
      brands:await page.locator('.brandBar a[href*="?brand="]').count()});
    if(name==="topics"){
      for(const topic of data.items||data.topics){
        const id=topic.id==="add_camera"?"add-camera":topic.id;
        assert.equal(await page.locator(`.directory [href="#compare/${id}"]`).innerText(),topic.title_zh||topic.topic_zh);
      }
      return;
    }
    assert.deepEqual(await heading.locator("time").evaluateAll(times=>times.map(t=>t.dateTime)),
      [data.last_checked_at,data.content_updated_at].filter(Boolean));
    const note=await heading.locator("p").innerText();
    assert.ok(note.startsWith(`${data.count} ${name==="picks"?"条变化":"组问题"}`));
    if(name==="picks"){
      const more=page.locator(".showMore");
      for(let n=12;n<data.count;n+=12){
        assert.equal(await page.locator(selector).count(),n);
        await more.click();
      }
      assert.equal(await more.count(),0);
      assert.equal(await page.locator(".preview:not(.actual)").count(),0);
    }
    assert.equal(await page.locator(selector).count(),data.items.length);
    assert.equal(await page.locator(".stale").count(),0);
    return data.items;
  }
  async function original(scope,r){
    assert.equal(await scope.locator(".byline").innerText(),byline(r));
    assert.equal(await scope.locator("a").getAttribute("href"),r.source_url);
    if(r.original_text){
      assert.equal(await scope.locator("h3").innerText(),"原文");
      assert.equal(await scope.locator("h3 + .summary").textContent(),r.original_text);
    }else assert.equal(await scope.locator("h3, .summary").count(),0);
  }
  async function open(card,action,title,check){
    const button=card.locator("h2 button");
    assert.equal(await button.getAttribute("data-act"),action);
    assert.equal(await button.innerText(),title);
    await button.click();
    assert.equal(await dialog.locator("h2").innerText(),title);
    for(const scope of [card,dialog])
      assert.equal(await scope.locator(".check").textContent(),"可以检查"+check);
  }
  async function close(){
    await dialog.locator('[data-act="close"]').click();
    await dialog.waitFor({state:"hidden"});
  }
  const html=await page.goto(new URL("#home",site).href,{waitUntil:"domcontentloaded"});
  assert.equal(html.status(),200);
  report.document={status:html.status(),url:html.url(),scripts:await page.locator("script[src]").evaluateAll(a=>a.map(s=>s.src))};
  const picks=await board("picks",".change");
  for(const [i,r] of picks.entries()){
    const card=page.locator(".change").nth(i);
    assert.equal(await card.locator(".byline").innerText(),byline(r));
    await open(card,"open:"+r.id,r.change_zh,r.check_zh);
    assert.equal(await dialog.locator(".feature").innerText(),r.feature);
    await original(dialog,r);
    report.picks.push({order:i+1,id:r.id,byline:byline(r),change:r.change_zh,feature:r.feature,
      originalSHA256:sha(r.original_text),source:r.source_url,match:true});
    await close();
  }
  await page.locator('nav [href="#voice"]').click();
  const pains=await board("pains",".issue");
  for(const [i,g] of pains.entries()){
    const card=page.locator(".issue").nth(i);
    await open(card,"issue:"+g.issue,g.issue_zh,g.check_zh);
    assert.equal(await card.locator(".issueStats,.issueBrands,h2 svg").count(),0);
    const brands=Object.keys(g.brands).filter(b=>g.brands[b]&&b!=="综合论坛");
    const names=brands.slice(0,3).map(b=>({Aqara:"绿米",EZVIZ:"萤石","乐橙 Imou":"乐橙"}[b]||b));
    const suffix=brands.length>3?` 等 ${brands.length} 个品牌`:"";
    const posts=Number.isInteger(g.count_30d)?`${g.count_30d} 帖`:"";
    assert.equal(await card.locator(".issueSource").textContent(),[posts,names.join("、")].filter(Boolean).join(" · ")+suffix);
    const stats=[];
    if(Number.isInteger(g.count_30d))stats.push(`近 30 天 ${g.count_30d} 帖`);
    if(Number.isInteger(g.count_prev_30d))stats.push(`前 30 天 ${g.count_prev_30d} 帖`);
    assert.deepEqual(await dialog.locator(".issueStats span").allInnerTexts(),stats);
    assert.deepEqual(await dialog.locator(".issueBrands span").allInnerTexts(),
      Object.entries(g.brands).map(([b,n])=>`${label(b)} ${n}`));
    const examples=dialog.locator(".examples li");
    assert.equal(await examples.count(),g.items.length);
    for(const [j,p] of g.items.entries()){
      const example=examples.nth(j);
      assert.equal(await example.locator(":scope > p:first-child").innerText(),p.title_zh);
      await original(example,p);
    }
    report.pains.push({order:i+1,issue:g.issue,title:g.issue_zh,count_30d:g.count_30d,count_prev_30d:g.count_prev_30d,
      brands:g.brands,examples:g.items.map(p=>({title:p.title_zh,source:p.source_url,originalSHA256:sha(p.original_text)})),match:true});
    await close();
  }
  await page.locator('nav [href="#compare"]').click();
  await board("topics",".directory");
  assert.deepEqual(requests,report.requests.map(r=>r.url));
  assert.deepEqual(errors,[]);
  report.finished=new Date().toISOString();
  if(output)writeFileSync(output,JSON.stringify(report,null,2)+"\n");
  console.log({site,commit,requests:report.requests,picks:report.picks.length,pains:report.pains.length,errors});
}

(async()=>{
  const browser=await chromium.launch({channel:"chrome"});
  try{await check(browser)}finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
