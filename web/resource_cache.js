/* Shared by the service worker and page (before the worker takes control).
   No localStorage/IndexedDB mutation. Full pack fallback is always available. */
(function(g){
 const MIN=128*1024,MAX=1024*1024,MASK=(1<<18)-1;
 const GEAR=Array.from({length:256},(_,i)=>(Math.imul(i+1,0x9e3779b1)^(Math.imul(i+1,0x85ebca6b)>>>13))>>>0);
 const CHUNKS="painted-worlds-chunks-v1-",inflight=new Map(),pending=new Map();
 const chunkBucket=cfg=>CHUNKS+cfg.manifest.hash.slice(0,12);
 const abs=(name,root)=>new URL(name,root).href;
 const keyOf=(request,root)=>{const u=new URL(typeof request==="string"?request:request.url,root);u.search="";u.hash="";return u.href};
 function ranges(bytes){
  const result=[];let start=0,h=0;
  for(let i=0;i<bytes.length;i++){
   h=((h<<1)+GEAR[bytes[i]])>>>0;
   const n=i+1-start;
   if(n>=MIN&&((h&MASK)===0||n>=MAX)){result.push([start,i+1]);start=i+1;h=0}
  }
  if(start<bytes.length)result.push([start,bytes.length]);return result;
 }
 async function digest(bytes){return Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),b=>b.toString(16).padStart(2,"0")).join("")}
 async function valid(bytes,chunk){return bytes.length===chunk.size&&await digest(bytes)===chunk.hash}
 async function previousParts(cfg,wanted){
  const map=new Map();
  const names=(await caches.keys()).filter(n=>n.startsWith("painted-worlds-game-")&&n!==cfg.game).sort().reverse();
  // Prefer the most recent complete pack. Derive stable chunks without holding
  // separate duplicate copies in cache. Hashes distinguish exact content.
  for(const name of names){
   const bucket=await caches.open(name);
   const keys=(await bucket.keys()).filter(r=>new URL(r.url).pathname.endsWith(".pck"));
   if(!keys.length)continue;
   const old=await bucket.match(keys[0]);if(!old)continue;
   const bytes=new Uint8Array(await old.arrayBuffer());
   for(const [a,b] of ranges(bytes)){
    const part=bytes.subarray(a,b),hash=await digest(part);
    if(wanted.has(hash)&&!map.has(hash))map.set(hash,part);
   }
   break;
  }
  return map;
 }
 async function assemble(cfg,network,report){
  const m=cfg.manifest;
  if(!m||!Array.isArray(m.chunks)||!m.chunks.length||m.chunks.reduce((sum,c)=>sum+c.size,0)!==m.size)throw Error("bad manifest");
  const wanted=new Set(m.chunks.map(c=>c.hash));
  let old=new Map();
  try{old=await previousParts(cfg,wanted)}catch(_){}
  const bucket=await caches.open(chunkBucket(cfg)),parts=new Array(m.chunks.length);
  let cursor=0,finished=0,networkBytes=0;
  report?.(0,m.size,0);
  async function work(){
   for(;;){
    const i=cursor++;if(i>=m.chunks.length)return;
    const c=m.chunks[i],url=abs("chunks/"+c.hash+".bin",cfg.root);
    let data=old.get(c.hash);
    if(!data){
     const hit=await bucket.match(url);if(hit){
      const cached=new Uint8Array(await hit.arrayBuffer());
      if(await valid(cached,c))data=cached;
      else await bucket.delete(url);
     }
    }
    if(!data){
     const r=await network(url);if(!r.ok)throw Error("chunk "+r.status);
     data=new Uint8Array(await r.arrayBuffer());if(!await valid(data,c))throw Error("chunk integrity");
     networkBytes+=data.length;
     try{await bucket.put(url,new Response(data,{headers:{"Content-Type":"application/octet-stream"}}))}catch(_){}
    }
    parts[i]=data;finished+=data.length;report?.(finished,m.size,networkBytes);
   }
  }
  const results=await Promise.allSettled(Array.from({length:Math.min(4,m.chunks.length)},()=>work()));
  if(results.some(x=>x.status==="rejected"))throw Error("chunk transfer failed");
  const pack=new Uint8Array(m.size);let at=0;
  for(const part of parts){pack.set(part,at);at+=part.length}
  if(!await valid(pack,m))throw Error("pack integrity");
  return new Response(pack,{headers:{"Content-Type":"application/octet-stream","Content-Length":String(pack.length)}});
 }
 function target(request,cfg){
  const u=new URL(typeof request==="string"?request:request.url,cfg.root),root=new URL(cfg.root);
  if(u.origin!==root.origin||!u.pathname.startsWith(root.pathname))return null;
  if(typeof request!=="string"&&(request.method!=="GET"||request.headers?.has("Range")))return null;
  const name=u.pathname.slice(root.pathname.length);
  if(cfg.engine.includes(name))return {name,bucket:cfg.runtime};
  if(cfg.assets.includes(name))return {name,bucket:cfg.game};
  return null;
 }
 async function get(request,cfg,network,options={}){
  const found=target(request,cfg);if(!found||!g.caches)return network(request);
  const key=keyOf(request,cfg.root),token=found.bucket+":"+key;
  try{
   const bucket=await caches.open(found.bucket);
   if(pending.has(token))await pending.get(token).catch(()=>{});
   const hit=await bucket.match(key);if(hit)return hit;
   if(inflight.has(token))return (await inflight.get(token)).clone();
   const operation=(async()=>{
    let r;
    if(found.name===cfg.manifest?.name&&g.crypto?.subtle){
     try{r=await assemble(cfg,network,options.report)}catch(_){r=await network(request)}
    }else r=await network(request);
    if(r.ok&&r.status===200){
     const saved=bucket.put(key,r.clone()).catch(()=>{}).finally(()=>pending.delete(token));
     pending.set(token,saved);options.keepAlive?.(saved);
     // A reconstructed pack is complete and cheap to commit now; guarantee
     // durable reuse before starting the game, unlike the old warm-up race.
     if(found.name===cfg.manifest?.name)await saved;
    }
    return r;
   })();
   inflight.set(token,operation);
   try{return (await operation).clone()}finally{inflight.delete(token)}
  }catch(_){return network(request)}
 }
 async function ready(cfg){
  const runtime=await caches.open(cfg.runtime),game=await caches.open(cfg.game);
  for(const name of cfg.engine.filter(n=>n.endsWith(".wasm")))if(!await runtime.match(abs(name,cfg.root)))return false;
  return !!(await game.match(abs(cfg.manifest.name,cfg.root)));
 }
 async function cleanup(cfg){
  try{
   await Promise.allSettled([...pending.values()]);
   if(!await ready(cfg))return false;
   const names=(await caches.keys()).filter(n=>n.startsWith("painted-worlds-game-")&&n!==cfg.game)
   .sort((a,b)=>b.localeCompare(a,undefined,{numeric:true}));
   // Preserve one previous complete game for rollback and possible open tabs.
   for(const n of names.slice(1))await caches.delete(n);
   // Reconstructed whole pack is now durable. Intermediate chunks for this
   // exact version are redundant; don't delete a newer version's partial work.
   await caches.delete(chunkBucket(cfg));
   return true;
  }catch(_){return false}
 }
 g.PWResourceCache={get,target,ranges,digest,ready,cleanup,assemble};
})(globalThis);
