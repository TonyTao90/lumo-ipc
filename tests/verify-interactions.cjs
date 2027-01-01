// node tests/verify-interactions.cjs http://127.0.0.1:4386/lumo-ipc/
// Only the test browser sees these responses; no writes to the boards.
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const path=require("node:path");
const site=process.argv[2];
const topics=structuredClone(require("../data/topics.json"));
const camera=topics.topics?.find(t=>t.id==="add_camera");
if(camera)Object.assign(camera.brands[0],{found:false,steps_zh:["未找到"],screenshots:[],screenshot_note:"未找到",source_urls:[]});
const labels=["全部","直播","回放","检测","通知","隐私","配网","基站","跨镜追踪","安全报告"];
const photo="https://is1-ssl.mzstatic.com/image/thumb/example/392x696bb.jpg";
const picks={count:25,items:Array.from({length:25},(_,i)=>({
  id:`item-${i}`,change_zh:`Change ${i}`,brand:i%2?"Tapo":"eufy",
  feature:i<14?"回放":labels[1+i%6],image_url:photo,
  image_note:i<2?"真实界面":"应用商店示意图",hero_eligible:i===0
}))};
const pains={count:4,items:[undefined,null,"",0].map((prior,i)=>({
  issue:`issue-${i}`,issue_zh:i?`Issue ${i}`:"有移动提醒却没有录像".repeat(6),
  check_zh:i?"检查通知":"检查提醒、检测区域、录像时段及存储状态。".repeat(3),
  count_30d:3,count_prev_30d:prior,brands:{Tapo:2,eufy:1},
  items:["Tapo","eufy","Tapo"].map((brand,j)=>({
    brand,title_zh:`Post ${j}`,original_text:`Text ${j}`,source_url:`https://example.test/${j}`
  }))
}))};

async function verify(browser,width,scale){
  const page=await browser.newPage({viewport:{width,height:844},deviceScaleFactor:scale,reducedMotion:"reduce"});
  page.setDefaultTimeout(6000);
  const errors=[],images=[];
  const loc=s=>page.locator(s);
  const click=s=>loc(s).first().click();
  const count=s=>loc(s).count();
  const settled=()=>page.waitForFunction(()=>inflight.size===0);
  const cards=()=>loc(".change .stretch").allTextContents();
  const changed=structuredClone(picks);
  changed.items[0].change_zh="Revised";
  let current=picks,gate;
  const hold=()=>{gate=Promise.withResolvers();return gate.resolve};
  page.on("pageerror",e=>errors.push(e.message));
  page.on("request",r=>{if(r.resourceType()==="image")images.push(new URL(r.url()).pathname)});
  await page.route("https://is1-ssl.mzstatic.com/**",r=>r.fulfill({path:path.join(__dirname,"../assets/ipc-tp-1.webp")}));
  await page.route("**/data/**",async r=>{
    const name=new URL(r.request().url()).pathname.split("/").pop();
    const json={"picks.json":current,"pains.json":pains,"topics.json":topics}[name];
    if(!json)errors.push(name);
    await gate?.promise;
    await r.fulfill({json});
  });

  let release=hold();
  await page.goto(new URL("#home",site).href);
  assert.ok(await count(".skeleton .paper"));
  assert.doesNotMatch(await loc("body").innerText(),/正在加载|Loading/);
  assert.equal(await count(".moreBrands img[src],.moreBrands img[srcset]"),0);
  assert.ok(!images.some(p=>p.endsWith("icon-mi.webp")));
  await click(".moreBrands summary");
  const mi=loc('.moreBrands [href$="brand=mi"] img[src]');
  await mi.evaluate(img=>img.decode());
  assert.ok(images.some(p=>p.endsWith(`/${scale*28}-icon-mi.webp`)));
  await click(".moreBrands summary");
  release();
  await settled();
  assert.deepEqual(await loc(".featureBar button").allTextContents(),labels);
  assert.ok(await loc(".featureBar").evaluate(el=>el.scrollWidth<=el.clientWidth));
  assert.equal(await count(".change"),12);
  assert.equal(await count(".preview.actual"),2);
  assert.equal(await count(".preview.sample"),0);
  await click('[data-act="open:item-2"]');
  await loc("dialog .sample img").evaluate(img=>img.decode());
  assert.match(await loc("dialog .sample img").evaluate(img=>img.currentSrc),new RegExp(`x${scale*260}bb.jpg$`));
  assert.equal(await loc("dialog figcaption").innerText(),"应用商店示意图 · 非本版本截图");
  await click('[data-act="close"]');

  release=hold();
  await page.reload();
  assert.equal(await count(".change"),12);
  const first=await loc(".hero").elementHandle();
  await click(".showMore");
  assert.equal(await count(".change"),24);
  release();
  await settled();
  assert.ok(await first.evaluate(el=>el.isConnected));
  assert.equal(await count(".change"),24);
  await click(".showMore");
  assert.deepEqual(await cards(),picks.items.map(r=>r.change_zh));
  assert.equal(await count(".showMore"),0);
  for(const feature of labels.slice(1)){
    await click(`[data-feature="${feature}"]`);
    const expected=picks.items.filter(r=>r.feature===feature);
    assert.deepEqual(await cards(),expected.slice(0,12).map(r=>r.change_zh));
    assert.equal(await count(".showMore"),Number(expected.length>12));
  }
  await click('[data-feature="回放"]');
  await click('.brandStrip [href$="brand=tapo"]');
  await loc('.brandStrip [aria-current][href$="brand=tapo"]').waitFor();
  const playback=picks.items.filter(r=>r.brand==="Tapo"&&r.feature==="回放");
  assert.deepEqual(await cards(),playback.map(r=>r.change_zh));
  await click('nav [href^="#voice"]');
  await loc(".issue").first().waitFor();
  assert.equal(await loc(".issueSource").first().textContent(),"2 帖 · Tapo");
  for(const g of pains.items){
    await click(`[data-act="issue:${g.issue}"]`);
    assert.deepEqual(await loc(".examples a").evaluateAll(links=>links.map(l=>l.href)),g.items.map(p=>p.source_url));
    assert.deepEqual(await loc(".examples .summary").allTextContents(),g.items.map(p=>p.original_text));
    assert.equal((await loc("dialog").innerText()).includes("前 30 天"),g.count_prev_30d===0);
    await click('[data-act="close"]');
  }
  await click('.brandStrip [href="#voice"]');
  await loc('.brandStrip [aria-current][href="#voice"]').waitFor();
  await settled();
  assert.equal(await count(".issue .issueStats,.issue .issueBrands,.issue h2 svg"),0);
  assert.equal(await loc(".issueSource").first().textContent(),"3 帖 · Tapo、eufy");
  const positions=await loc(".issue").evaluateAll(cards=>cards.map(card=>{
    const box=s=>card.querySelector(s).getBoundingClientRect();
    const title=box("h2"),source=box(".issueSource"),check=box(".check"),label=box(".check strong");
    return {padding:getComputedStyle(card).padding,gaps:[source.top-title.bottom,check.top-source.bottom,label.top-check.top-1],
      start:label.top-card.getBoundingClientRect().top,clamped:box("h2 span").height<=title.height+0.1};
  }));
  for(const p of positions){
    assert.equal(p.padding,"24px");
    assert.deepEqual(p.gaps,[8,20,16]);
    assert.equal(p.start,positions[0].start);
    assert.ok(p.clamped);
  }
  await loc(".issue").first().click({position:{x:10,y:80}});
  assert.equal(await loc("dialog h2").innerText(),pains.items[0].issue_zh);
  await click('[data-act="close"]');
  current=changed;
  release=hold();
  await click('nav [href="#home"]');
  await loc(".change").first().waitFor();
  assert.equal((await cards())[0],"Change 0");
  release();
  await settled();
  assert.equal((await cards())[0],"Revised");
  release=hold();
  await click('nav [href="#voice"]');
  await loc(".issue").first().waitFor();
  assert.equal(await count(".issue"),4);
  release();
  await settled();
  await page.route(/^https:\/\/(?!is1-ssl\.mzstatic\.com)/,r=>r.request().resourceType()==="image"&&
    !r.request().url().startsWith(site)?r.abort():r.fallback());
  await click('nav [href="#compare"]');
  await click('.directory [href="#compare/add-camera"]');
  if(camera){
    const empty=loc(`.brandColumn[data-brand="${camera.brands[0].brand}"] [data-path="${camera.brands[0].path}"]`);
    assert.equal(await empty.locator(".missing").innerText(),"未找到");
    assert.equal(await empty.locator("ol,.officialShots,.models,.refLinks").count(),0);
    await loc(".taskPath").filter({hasText:"截图加载失败"}).first().waitFor();
  }else{
    const rows=topics.items.find(t=>t.id==="add-camera").rows;
    await loc(".pathRow").first().waitFor();
    assert.equal(await count(".pathRow"),rows.length);
    for(const step of await loc(".pathRow li").all())await step.scrollIntoViewIfNeeded();
    await page.waitForFunction(()=>!document.querySelector(".pathRow .stepFrame"));
    assert.equal(await count(".pathRow.textPath .caption"),rows.reduce((n,r)=>n+r.steps.length,0));
  }
  await click(".backLink");
  const cover=loc(".topicCard.setup .guideArt img");
  await cover.scrollIntoViewIfNeeded();
  await cover.evaluate(img=>img.decode());
  assert.ok((await cover.evaluate(img=>img.currentSrc)).endsWith(`/${scale*204}-eu-led.webp`));
  await click('.directory [href="#compare/setup"]');
  const frame=loc('[data-act="zoom:tp-home"] img');
  await frame.scrollIntoViewIfNeeded();
  await frame.evaluate(img=>img.decode());
  assert.ok((await frame.evaluate(img=>img.currentSrc)).endsWith(`/${scale*408}-tp-home.webp`));
  const stepHeight=await frame.evaluate(img=>img.height);
  assert.equal(await loc('[data-act="zoom:tp-hubs"] img').evaluate(img=>img.height),stepHeight);
  await frame.click();
  await loc(".photo img").evaluate(img=>img.decode());
  assert.ok((await loc(".photo img").evaluate(img=>img.currentSrc)).endsWith("/tp-home.webp"));
  assert.deepEqual(errors,[]);
  console.log({width,scale,paging:[12,24,25],filtered:playback.length,postsPerIssue:3,stepHeight,errors});
  await page.close();
}
(async()=>{
  const browser=await chromium.launch({channel:"chrome"});
  try{
    await verify(browser,1366,1);
    await verify(browser,320,2);
  }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
