const CACHE="painted-worlds-0.2.0";
const CORE=["painted-v020.pck", "painted-v020.js", "painted-v020.png", "painted-v020.audio.position.worklet.js", "painted-v020.apple-touch-icon.png", "painted-v020.icon.png", "painted-v020.wasm", "painted-v020.audio.worklet.js"];
self.addEventListener("install",e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(["./index.html","./manifest.webmanifest"])).then(()=>self.skipWaiting())));
self.addEventListener("activate",e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith("painted-worlds-")&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener("fetch",e=>{
 const u=new URL(e.request.url);if(e.request.method!=="GET"||u.origin!==location.origin)return;
 const name=u.pathname.split("/").pop();
 if(e.request.mode==="navigate"){e.respondWith(fetch(e.request).then(r=>{if(r.ok){const copy=r.clone();caches.open(CACHE).then(c=>c.put("./index.html",copy));}return r;}).catch(()=>caches.match("./index.html")));return;}
 if(!CORE.includes(name))return;
 e.respondWith(caches.open(CACHE).then(async c=>{const hit=await c.match(e.request);if(hit)return hit;const r=await fetch(e.request);if(r.ok)await c.put(e.request,r.clone());return r;}));
});
