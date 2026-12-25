const RUNTIME="painted-worlds-engine-4.8-"+"ff9a6dd12862";
const GAME="painted-worlds-game-"+"1.1.1";
const ENGINE=["painted-v020.wasm", "painted-v020.js", "painted-v020.audio.worklet.js", "painted-v020.audio.position.worklet.js"];
const ASSETS=["painted-v111.png", "painted-v111.icon.png", "painted-v111.apple-touch-icon.png", "painted-v111.pck", "audio/prologue.ogg", "apple-touch-icon.png"];
const root=new URL("./",self.location.href);
const absolute=name=>new URL(name,root).href;
const inflight=new Map();
const pendingStores=new Map();
self.addEventListener("install",e=>e.waitUntil(self.skipWaiting()));
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
// Cache the small shell after the page obtains a controller; do not hold
// engine startup hostage to additional network requests or copying old WASM.
self.addEventListener("message",e=>{
 if(e.data!=="CACHE_SHELL")return;
 e.waitUntil((async()=>{
  const cache=await caches.open(GAME);
  const runtime=await caches.open(RUNTIME);
  const script=ENGINE.find(f=>f.endsWith(".js")&&!f.includes(".audio."));
  const pack=ASSETS.find(f=>f.endsWith(".pck"));
  const warm=async(name,bucket,allowOld)=>{
    if(!name)return;
    const key=absolute(name);
    if(pendingStores.has(key))await pendingStores.get(key);
    if(await bucket.match(key))return;
    if(allowOld){const hit=await caches.match(key);if(hit){await bucket.put(key,hit);return;}}
    // The asset already downloaded before the controller changed may have
    // populated HTTP cache. Only backfill missing entries, never redownload a hit.
    const r=await fetch(key,{cache:"force-cache"});
    if(r.ok)await bucket.put(key,r);
  };
  await Promise.allSettled([
    ...["index.html","manifest.webmanifest"].map(async f=>{let r=await fetch(absolute(f),{cache:"reload"});if(r.ok)await cache.put(absolute(f),r);}),
    warm(script,runtime,true),warm(pack,cache,false)
  ]);
 })());
});
async function immutable(request,bucket,event){
 const c=await caches.open(bucket);const key=new URL(request.url);key.search="";
 if(pendingStores.has(key.href))await pendingStores.get(key.href);
 const hit=await c.match(key.href);if(hit)return hit;
 function store(response){
  const saved=c.put(key.href,response.clone()).catch(()=>{}).finally(()=>pendingStores.delete(key.href));
  pendingStores.set(key.href,saved);event.waitUntil(saved);
 }
 const old=await caches.match(key.href);if(old&&bucket===RUNTIME){store(old);return old;}
 // Deduplicate simultaneous cold requests; track actual pending cache writes
 // so the post-start backfill does not compete with the same streaming download.
 if(!inflight.has(key.href))inflight.set(key.href,(async()=>{let r=await fetch(request);if(r.ok)store(r);return r;})().finally(()=>inflight.delete(key.href)));
 return (await inflight.get(key.href)).clone();
}
self.addEventListener("fetch",e=>{
 const u=new URL(e.request.url);if(e.request.method!=="GET"||u.origin!==root.origin||!u.href.startsWith(root.href))return;
 const name=u.pathname.slice(root.pathname.length);
 if(e.request.mode==="navigate"){
 e.respondWith((async()=>{const c=await caches.open(GAME);try{const r=await fetch(e.request,{cache:"no-cache"});if(r.ok)await c.put(absolute("index.html"),r.clone());return r;}catch(err){const hit=await c.match(absolute("index.html"));if(hit)return hit;throw err;}})());return;}
 if(ENGINE.includes(name))e.respondWith(immutable(e.request,RUNTIME,e));
 else if(ASSETS.includes(name))e.respondWith(immutable(e.request,GAME,e));
});
