// node tests/verify-study-feed.cjs <site-url> [bilingual-topics-file]
// All mutations live in the browser test's intercepted response, never on disk.
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const [,,site,file]=process.argv;
const original=JSON.parse(fs.readFileSync(file||require.resolve("../data/topics.json"),"utf8"));
const report={};

async function verify(browser){
  const page=await browser.newPage({viewport:{width:1366,height:900},reducedMotion:"reduce"});
  const errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.setDefaultTimeout(12000);
  const loc=s=>page.locator(s);
  const settled=()=>page.waitForFunction(()=>!inflight.size&&!document.querySelector(".skeleton"));
  const open=async(hash,lang="")=>{
    await page.goto(site+lang+"#compare"+hash,{waitUntil:"domcontentloaded"});
    await settled();
  };
  let payload,release,hold;
  await page.route("**/data/topics.json*",async route=>{
    if(hold)await hold;
    if(!payload)return route.abort();
    return route.fulfill({json:payload});
  });
  await open("");
  report.offline=await loc(".topicCard").count();
  assert.equal(report.offline,8);
  assert.equal(await loc(".skeleton").count(),0);
  await open("/setup");
  assert.equal(await loc("h1").innerText(),"基站配网");
  payload={schema_version:1,count:1,items:[{}]};
  await open("");
  assert.equal(await loc(".topicCard").count(),8);
  payload=structuredClone(original);
  hold=new Promise(resolve=>release=resolve);
  await page.reload({waitUntil:"domcontentloaded"});
  assert.equal(await loc(".topicCard").count(),8);
  await page.goto(site+"#compare/storage",{waitUntil:"domcontentloaded"});
  await loc(".skeleton").waitFor();
  assert.equal(await loc(".directory").count(),0);
  release();
  await settled();
  assert.equal(await loc("h1").innerText(),"存储管理");
  await open("");
  assert.equal(await loc(".topicCard").count(),13);
  const entries=payload.items||payload.topics;
  const storage=entries.find(t=>t.id==="storage");
  const extra={...storage,id:"extra-test",keywords:["新关键词"]};
  if(payload.items){
    extra.title_zh="额外专题";
    extra.icon="NotAnIcon";
    entries.push({...storage,id:"setup",title_zh:"已替换"});
    payload.count+=2;
  }else extra.topic_zh="额外专题";
  entries.push(extra);
  await page.reload({waitUntil:"domcontentloaded"});
  await settled();
  report.extended=await loc(".topicCard").count();
  assert.equal(report.extended,14);
  assert.equal(await loc(".topicCard h2").last().innerText(),"额外专题");
  assert.ok(await page.evaluate(()=>searchResults("新关键词").some(t=>t.id==="extra-test")));
  if(payload.items){
    assert.equal(await loc(".topicCard h2").first().innerText(),"已替换");
    assert.equal(await page.evaluate(()=>allStudies().at(-1).symbol),"Layers3");
  }
  payload=null;
  await page.reload({waitUntil:"domcontentloaded"});
  await settled();
  report.cached=await loc(".topicCard").count();
  assert.equal(report.cached,14);
  assert.equal(await loc(".stale").count(),1);
  if(original.items){
    payload=structuredClone(original);
    const item=id=>payload.items.find(t=>t.id===id);
    const tapo=item("storage").rows.find(r=>r.brand==="Tapo");
    const step=tapo.steps.find(s=>s.wide);
    await open("/storage?brand=tapo");
    assert.deepEqual(await loc(".scene").allTextContents(),[tapo.scene_zh]);
    assert.equal(await loc(".picCopy").count(),0);
    const img=loc(".wide .stepFrame img").first();
    await img.evaluate(i=>i.decode());
    const geometry=()=>img.evaluate(i=>[i.naturalWidth,i.naturalHeight,i.width,i.height]);
    report.wide=await geometry();
    assert.ok(report.wide[2]>600);
    assert.equal(await img.getAttribute("src"),step.image);
    for(const width of [1366,320]){
      await page.setViewportSize({width,height:800});
      const [w,h,rw,rh]=await geometry();
      assert.ok(Math.abs(rw*h/w-rh)<2||await img.evaluate(i=>getComputedStyle(i).objectFit==="contain"));
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth===innerWidth));
      await img.click();
      const full=loc(".photo img");
      await full.evaluate(i=>i.decode());
      assert.equal(await full.getAttribute("src"),step.image);
      assert.equal(await loc(".imageCopy button").count(),0);
      assert.ok(await full.evaluate(i=>i.width<=i.parentElement.clientWidth));
      await full.click();
      assert.equal(await full.evaluate(i=>i.width),w);
      await page.keyboard.press("Escape");
    }
    await loc('[data-act="save:storage"]').click();
    await open("/add-camera?brand=reolink");
    assert.deepEqual(await loc(".scene").allTextContents(),
      item("add-camera").rows.filter(r=>r.brand==="Reolink").map(r=>r.scene_zh));
    await loc('[data-act="saved"]').click();
    await loc('.savedList a[href="#compare/storage"]').waitFor();
    await page.keyboard.press("Escape");
    await open("/storage","?lang=en");
    assert.equal(await loc("h1").textContent(),item("storage").title_en);
    assert.equal(await loc(".advice.take p").textContent(),item("storage").take_en);
    assert.ok((await page.evaluate(()=>citation("storage","take"))).includes(tapo.urls[0]));
    await open("/offline");
    const note=item("offline").rows.flatMap(r=>r.steps).find(s=>s.image_note_zh);
    assert.equal(await loc(".stepFrame small").first().textContent(),note.image_note_zh);
    const broken="https://example.invalid/broken.png";
    await page.route(broken,r=>r.abort());
    if(item("storage").cover===step.image)item("storage").cover=broken;
    step.image=broken;
    await open("/storage?brand=tapo");
    await loc(".textPath").waitFor();
    assert.equal(await loc(".stepFrame,.wide,.pageDots").count(),0);
    assert.ok((await loc(".caption").innerText()).includes(step.zh));
    report.brokenHidden=true;
  }
  assert.deepEqual(errors,[]);
  console.log(report);
}
(async()=>{
  const browser=await chromium.launch({channel:"chrome"});
  try{await verify(browser)}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
