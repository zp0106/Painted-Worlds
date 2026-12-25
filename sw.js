const RUNTIME="painted-worlds-engine-4.8-"+"ff9a6dd12862";
const GAME="painted-worlds-game-"+"0.9.0";
const ENGINE=["painted-v020.wasm", "painted-v020.js", "painted-v020.audio.worklet.js", "painted-v020.audio.position.worklet.js"];
const ASSETS=["painted-v090.pck", "painted-v090.png", "painted-v090.apple-touch-icon.png", "painted-v090.icon.png", "audio/prologue.ogg", "apple-touch-icon.png"];
const root=new URL("./",self.location.href);
const absolute=name=>new URL(name,root).href;
const inflight=new Map();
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
  await Promise.allSettled([
    ...["index.html","manifest.webmanifest"].map(async f=>{let r=await fetch(absolute(f),{cache:"reload"});if(r.ok)await cache.put(absolute(f),r);}),
    (async()=>{if(!script)return;const key=absolute(script);if(await runtime.match(key))return;const hit=await caches.match(key);if(hit){await runtime.put(key,hit);return;}const r=await fetch(key,{cache:"force-cache"});if(r.ok)await runtime.put(key,r);})()
  ]);
 })());
});
async function immutable(request,bucket,event){
 const c=await caches.open(bucket);const key=new URL(request.url);key.search="";
 const hit=await c.match(key.href);if(hit)return hit;
 const old=await caches.match(key.href);if(old&&bucket===RUNTIME){event.waitUntil(c.put(key.href,old.clone()).catch(()=>{}));return old;}
 // Deduplicate simultaneous cold requests; asset cache committed before returning.
 if(!inflight.has(key.href))inflight.set(key.href,(async()=>{let r=await fetch(request);if(r.ok)event.waitUntil(c.put(key.href,r.clone()).catch(()=>{}));return r;})().finally(()=>inflight.delete(key.href)));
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
