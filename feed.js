const fold=s=>String(s).toLowerCase().replace(/[\s.·-]/g,"");
const brandIndex=new Map();
const canonical=b=>brandIndex.get(fold(b||""))||b;
const imageURL=value=>/^https?:\/\/[^\s/]+/i.test(value)?value.replace(/^http:/i,"https:"):"";
const boardPaths={picks:"data/picks.json",pains:"data/pains.json"};
function verify(condition,part){
  if(!condition)throw Error(`Incomplete Lumo snapshot: ${part}`);
}
const nonempty=s=>typeof s==="string"&&!!s.trim();
const optionalText=(r,keys)=>keys.every(k=>r[k]==null||typeof r[k]==="string");
const count=n=>Number.isSafeInteger(n)&&n>=0;
const optionalCount=n=>n==null||n===""||count(n);
const validSource=s=>!s||/^https:\/\/[^\s/]+/i.test(s);
function validateBoard(name,data){
  const keys=new Set(),picks=name==="picks";
  verify((picks||name==="pains")&&Array.isArray(data?.items)&&data.count===data.items.length&&
    optionalText(data,["generated_at","reference_date"])&&
    (!data.generated_at||Number.isFinite(Date.parse(data.generated_at)))&&
    (!data.reference_date||Number.isFinite(Date.parse(data.reference_date))),name);
  for(const r of data.items){
    const key=picks?r.id:r.issue;
    verify(nonempty(key)&&/^[\w-]+$/.test(key)&&!keys.has(key),name);
    keys.add(key);
    if(picks){
      verify(optionalText(r,["brand","version","date","feature","change_zh","check_zh","image_url","image_note","source_url","original_text"])&&
        validSource(r.source_url)&&(!r.image_url||imageURL(r.image_url))&&
        (!r.image_note||["无","应用商店示意图","真实界面"].includes(r.image_note))&&"change_zh" in r,key);
    }else{
      verify(optionalText(r,["issue_zh","check_zh"])&&"issue_zh" in r&&optionalCount(r.count_30d)&&optionalCount(r.count_prev_30d)&&
        (r.brands==null||typeof r.brands==="object"&&!Array.isArray(r.brands)&&Object.values(r.brands).every(count))&&
        (r.items==null||Array.isArray(r.items)&&r.items.every(s=>s&&typeof s==="object"&&!Array.isArray(s)&&
          optionalText(s,["title_zh","brand","date","original_text","source_url"])&&validSource(s.source_url))),key);
    }
  }
  return data;
}

// Keep independent last-known-good boards, including across a reload during deployment.
const boards=new Map(),inflight=new Map(),staleBoards=new Set(),recheck=new Set();
const boardKey=name=>`lumo:${location.pathname}:${name}`;
function cachedBoard(name){
  if(!boards.has(name)){
    try{
      const saved=localStorage.getItem(boardKey(name));
      if(saved){
        boards.set(name,validateBoard(name,JSON.parse(saved)));
        recheck.add(name);
      }
    }catch{}
  }
  return boards.get(name);
}
async function loadBoard(name){
  verify(Object.hasOwn(boardPaths,name),name);
  if(inflight.has(name))return inflight.get(name);
  const previous=cachedBoard(name);
  const request=async()=>{
    try{
      const path=boardPaths[name];
      const res=await fetch(`${path}?v=${Date.now()}`,{cache:"no-store",signal:AbortSignal.timeout(8000)});
      if(!res.ok)throw Error(`${path}: ${res.status}`);
      const data=validateBoard(name,await res.json());
      recheck.delete(name);
      staleBoards.delete(name);
      // Reuse the same object so an unchanged refresh never resets the reader's view.
      const snapshot=JSON.stringify(data);
      if(previous&&JSON.stringify(previous)===snapshot)return {data:previous,stale:false};
      boards.set(name,data);
      try{localStorage.setItem(boardKey(name),snapshot)}catch{}
      return {data,stale:false};
    }catch(error){
      if(!previous)throw error;
      recheck.delete(name);
      staleBoards.add(name);
      return {data:previous,stale:true};
    }
  };
  const promise=request().finally(()=>inflight.delete(name));
  inflight.set(name,promise);
  return promise;
}
function boardForPicker(name){
  if(inflight.has(name)||!boards.has(name)||recheck.has(name))return loadBoard(name);
  return {data:boards.get(name),stale:staleBoards.has(name)};
}
