// node tests/verify-topics.cjs <site-url>    (Chrome + Playwright; real official images)
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const data=require("../data/topics.json");
const site=process.argv[2];
const https=url=>url.replace(/^http:/i,"https:");
const report={site,topics:{},steps:0,models:0,sources:0,noImage:0,shots:0,loaded:0,failed:[],search:{}};

async function checkSourceRows(page){
  const rows=await page.locator(".taskPath .refLinks").evaluateAll(footers=>footers.map(el=>{
    const card=el.closest(".taskPath");
    const rect=el.getBoundingClientRect();
    const links=[...el.querySelectorAll("a")];
    return {path:card.dataset.path,y:rect.y,
      inset:card.getBoundingClientRect().bottom-rect.bottom,
      labelCount:el.innerText.split("官方来源").length-1,
      aligned:links.every(a=>a.getBoundingClientRect().top===rect.top&&a.ariaLabel?.includes("官方来源"))};
  }));
  const baselines=new Map();
  for(const row of rows){
    assert.equal(row.labelCount,1);
    assert.ok(row.aligned);
    assert.ok(Math.abs(row.inset-16)<1);
    if(!baselines.has(row.path))baselines.set(row.path,row.y);
    assert.ok(Math.abs(row.y-baselines.get(row.path))<1);
  }
}

async function check(browser){
  const page=await browser.newPage({viewport:{width:1366,height:900},reducedMotion:"reduce"});
  const errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  await page.addInitScript(()=>{
    window.failedShots=[];
    document.addEventListener("error",event=>{
      const img=event.target;
      if(img.closest?.(".officialShots"))window.failedShots.push(img.getAttribute("src"));
    },true);
  });
  page.setDefaultTimeout(15000);
  const loc=s=>page.locator(s);
  const click=s=>loc(s).first().click();
  const go=async hash=>{
    await page.goto(site+hash,{waitUntil:"domcontentloaded"});
    await page.waitForFunction(h=>location.hash===h&&document.querySelector(".content")&&
      !inflight.size&&!document.querySelector(".skeleton")&&study?.id===h.split("/")[1]?.split("?")[0],hash);
    assert.equal(await loc(".stale").count(),0);
  };
  await go("#compare");
  report.directory=await loc(".topicCard h2").allTextContents();
  assert.deepEqual(report.directory,["基站配网","添加摄像机","离线与恢复","视频直播","录像回放","事件列表与搜索",
    "跨镜追踪","安全报告","检测区域与灵敏度","通知与时段","隐私模式","存储管理","共享与权限"]);
  let zoomed=false;
  for(const t of data.topics){
    const id=t.id==="add_camera"?"add-camera":t.id;
    await click(`.directory [href="#compare/${id}"]`);
    await loc(".compareRail").waitFor();
    assert.equal(await loc("h1").innerText(),t.topic_zh);
    assert.equal(await loc(".conclusion p").textContent(),t.comparison_notes_zh);
    assert.deepEqual(await loc(".brandColumn").evaluateAll(a=>a.map(c=>c.dataset.brand)),data.brands);
    assert.ok(await loc(".compareRail").evaluate(el=>el.scrollWidth<=el.clientWidth));
    const expected=data.completeness[t.topic_zh];
    const summary=report.topics[t.topic_zh]={paths:0,steps:0,shots:0,loaded:0};
    await loc(".officialShots img").evaluateAll(async images=>{
      for(const img of images){
        img.loading="eager";
        await img.decode().catch(()=>{});
      }
    });
    await page.waitForFunction(()=>[...document.querySelectorAll(".officialShots img")].every(img=>img.naturalWidth>0));
    const failed=await page.evaluate(()=>window.failedShots.splice(0));
    report.failed.push(...failed);
    assert.equal(await loc(".taskPath").count(),t.brands.length);
    await checkSourceRows(page);
    const models=loc(".taskPath .models summary").first();
    await models.click();
    await checkSourceRows(page);
    await models.click();
    for(const r of t.brands){
      const k=r.brand+(r.path?`(${r.path_zh})`:"");
      const card=loc(`[data-brand="${r.brand}"] [data-path="${r.path||""}"]`);
      assert.equal(await card.locator("h2").innerText(),r.brand);
      if(r.path)assert.equal(await card.locator("strong").innerText(),r.path_zh);
      assert.deepEqual(expected[k],{found:r.found,screenshots:r.screenshots.length});
      summary.paths++;
      const links=await card.locator(".refLinks a").evaluateAll(a=>a.map(l=>l.getAttribute("href")));
      assert.deepEqual(links,r.source_urls.map(https));
      report.sources+=links.length;
      if(!r.found){
        assert.equal(await card.locator(".missing").innerText(),"未找到");
        assert.equal(await card.locator("ol,.officialShots").count(),0);
        continue;
      }
      const steps=await card.locator("li").allTextContents();
      assert.deepEqual(steps,r.steps_zh);
      summary.steps+=steps.length;
      const model=[r.applicable_models].flat().filter(Boolean).join(" · ")||"未找到";
      assert.ok((await card.locator(".models").textContent()).endsWith(model));
      if(model!=="未找到")report.models++;
      const shots=await card.locator(".officialShots img").evaluateAll(a=>a.map(img=>[img.getAttribute("src"),img.parentElement.dataset.source]));
      assert.deepEqual(shots,r.screenshots.filter(s=>!failed.includes(https(s.url))).map(s=>[https(s.url),https(s.source_url)]));
      summary.shots+=r.screenshots.length;
      summary.loaded+=shots.length;
      if(!r.screenshots.length){
        assert.equal(await card.locator(".missing").innerText(),"官方截图 · 未找到");
        assert.equal(await card.locator("img:not(.appIcon)").count(),0);
        report.noImage++;
      }
      if(!zoomed&&shots.length>=2){
        await card.locator(".officialShots button").first().click();
        for(const [url,source] of shots){
          await loc(".photo img").evaluate(img=>img.decode());
          assert.equal(await loc(".photo img").getAttribute("src"),url);
          assert.equal(await loc(".imageCopy a").getAttribute("href"),source);
          await page.keyboard.press("ArrowRight");
        }
        await page.keyboard.press("Escape");
        zoomed=true;
      }
    }
    assert.equal(summary.loaded+failed.length,summary.shots);
    for(const k of ["steps","shots","loaded"])report[k]+=summary[k];
    await click(".backLink");
    await loc(".directory").waitFor();
  }
  assert.ok(zoomed);
  await go("#compare/add-camera?brand=tapo");
  assert.equal(await loc(".brandColumn").count(),1);
  const paths=loc(".taskPath");
  assert.deepEqual(await paths.locator("strong").allTextContents(),["直接添加","添加到基站"]);
  const top=()=>paths.evaluateAll(a=>a.map(p=>p.offsetTop));
  assert.equal(new Set(await top()).size,1);
  await click('[data-act="save:add-camera"]');
  await page.setViewportSize({width:320,height:800});
  assert.equal(new Set(await top()).size,2);
  assert.equal((await page.reload({waitUntil:"domcontentloaded"})).status(),200);
  await click('.brandStrip [href="#compare/add-camera"]');
  await loc(".pageDots button").last().click();
  await page.waitForFunction(()=>document.querySelector(".pageDots button:last-child[aria-current]"));
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth===innerWidth));
  await go("#home");
  await page.reload({waitUntil:"domcontentloaded"});
  await click('[data-act="saved"]');
  await loc('.savedList a[href="#compare/add-camera"]').waitFor();
  await click('[data-act="close"]');
  await click('[data-act="search"]');
  const targets={"从基站添加":"add-camera","换 Wi-Fi":"offline","格式化":"storage","访客":"sharing","Tapo 添加摄像机":"add-camera?brand=tapo"};
  for(const word of ["误报","跨镜追踪","安全报告","安全日报","本地存储","绑定基站","AI增强","IPC配网",...Object.keys(targets)]){
    await loc(".qinput").fill(word);
    await page.waitForFunction(()=>!inflight.size&&document.querySelector(".resultCount"));
    report.search[word]=await loc(".results .hit").count();
    if(targets[word])assert.equal(await loc(`.results [href="#compare/${targets[word]}"]`).count(),1,word);
  }
  report.direct=[];
  for(const id of ["add-camera","offline","events","storage","sharing"]){
    const tab=await browser.newPage({viewport:{width:375,height:800}});
    tab.on("pageerror",e=>errors.push(e.message));
    for(const visit of [()=>tab.goto(site+"#compare/"+id,{waitUntil:"domcontentloaded"}),()=>tab.reload({waitUntil:"domcontentloaded"})]){
      assert.equal((await visit()).status(),200);
      await tab.locator(".compareRail").waitFor({timeout:15000});
      await tab.waitForFunction(()=>!inflight.size);
      assert.equal(await tab.locator(".brandColumn").count(),5);
      await checkSourceRows(tab);
      assert.ok(await tab.evaluate(()=>document.documentElement.scrollWidth===innerWidth));
      assert.equal(await tab.evaluate(()=>study.id),id);
    }
    report.direct.push(id);
    await tab.close();
  }
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify(report,null,2));
}
(async()=>{
  const browser=await chromium.launch({channel:"chrome"});
  try{await check(browser)}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
