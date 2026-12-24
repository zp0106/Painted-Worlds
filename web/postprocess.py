"""Finalize the Godot web export without re-downloading an unchanged engine.
Versioned packs, stable official engine, optional deferred music, early SW bootstrap."""
from pathlib import Path
import sys,json,shutil,re,hashlib
root=Path(sys.argv[1]);stem=sys.argv[2];version=sys.argv[3]
src=root/(stem+'.html');html=src.read_text()
# Same unmodified Godot 4.8 official engine bytes as V0.2. Retain existing
# names so previously cached bytes and compiled browser modules can be reused.
engine="painted-v020"
expected=hashlib.sha256((root/(stem+".wasm")).read_bytes()).hexdigest()
for suffix in [".wasm",".js",".audio.worklet.js",".audio.position.worklet.js"]:
 old=root/(stem+suffix);new=root/(engine+suffix)
 if old!=new:shutil.move(old,new)
html=html.replace('lang="en"','lang="zh-CN"').replace('width=device-width, user-scalable=no, initial-scale=1.0','width=device-width, initial-scale=1.0, viewport-fit=cover, user-scalable=no')
html=html.replace('src="'+stem+'.js"','src="'+engine+'.js"')
html=html.replace('"executable":"'+stem+'"','"executable":"'+engine+'","mainPack":"'+stem+'.pck"').replace('"'+stem+'.wasm"','"'+engine+'.wasm"')
head='''<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="theme-color" content="#182535">
<link rel="manifest" href="manifest.webmanifest">
<style>
html,body{background:#182535!important;overscroll-behavior:none;--pw-l:env(safe-area-inset-left,0px);--pw-r:env(safe-area-inset-right,0px);--pw-t:env(safe-area-inset-top,0px);--pw-b:env(safe-area-inset-bottom,0px)}
#canvas{display:block;touch-action:none}
#status{background:radial-gradient(ellipse at center,#2a465c,#101b29)!important}
#status-splash{display:none!important}
#status-progress{accent-color:#d5b677}
#pw-loading{position:absolute;top:38%;left:0;right:0;text-align:center;color:#edd6a8;font-family:serif;font-size:clamp(20px,4vw,40px);letter-spacing:.14em}
#pw-loading small{display:block;font-size:14px;letter-spacing:.05em;color:#c7bca9;margin-top:12px}
</style>
<script>
window.pwSafeArea=function(){
 const c=getComputedStyle(document.body || document.documentElement);
 const p=n=>parseFloat(c.getPropertyValue(n))||0;
 return JSON.stringify({l:p('--pw-l'),r:p('--pw-r'),t:p('--pw-t'),b:p('--pw-b'),w:innerWidth,h:innerHeight,standalone:!!navigator.standalone||matchMedia('(display-mode: standalone)').matches,ios:/iPhone|iPad|iPod/.test(navigator.userAgent)});
};
window.pwFullscreen=function(){const el=document.documentElement;const fn=el.requestFullscreen||el.webkitRequestFullscreen;if(fn){try{Promise.resolve(fn.call(el)).catch(()=>{});}catch(e){}}};
window.pwCacheReady=(async()=>{if(!('serviceWorker' in navigator))return;
 try{const reg=await navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'});await navigator.serviceWorker.ready;
 if(!navigator.serviceWorker.controller)await new Promise(resolve=>{navigator.serviceWorker.addEventListener('controllerchange',resolve,{once:true});setTimeout(resolve,650);});
 if(navigator.serviceWorker.controller)navigator.serviceWorker.controller.postMessage('CACHE_SHELL');}
 catch(e){}
})();
</script>'''
html=html.replace('</head>',head+'\n</head>')
html=html.replace('<div id="status">','<div id="status"><div id="pw-loading">绘境解谜<small>正在打开画中的世界…</small></div>')
html=html.replace('(function () {','(async function () {',1)
html=html.replace("setStatusMode('progress');\n\t\tengine.startGame({","setStatusMode('progress');\n\t\tawait Promise.race([window.pwCacheReady,new Promise(resolve=>setTimeout(resolve,850))]);\n\t\tengine.startGame({")
(root/'index.html').write_text(html)
if src.name!='index.html':src.unlink()
(root/'audio').mkdir(exist_ok=True)
shutil.copy(Path(__file__).resolve().parents[1]/'assets/audio/prologue.ogg',root/'audio/prologue.ogg')
shutil.copy(Path(__file__).resolve().parents[1]/'assets/audio/SOURCES.md',root/'audio/SOURCES.md')
shutil.copy(root/(stem+'.apple-touch-icon.png'),root/'apple-touch-icon.png')
html=html.replace(stem+'.apple-touch-icon.png','apple-touch-icon.png')
(root/'index.html').write_text(html)
icons=[{"src":"apple-touch-icon.png","sizes":"180x180","type":"image/png"},{"src":stem+".icon.png","sizes":"256x256","type":"image/png"}]
(root/'manifest.webmanifest').write_text(json.dumps(dict(id='./',name='绘境解谜',short_name='绘境解谜',start_url='./',scope='./',display='standalone',orientation='landscape',background_color='#182535',theme_color='#182535',icons=icons),ensure_ascii=False))
engine_files=[engine+x for x in [".wasm",".js",".audio.worklet.js",".audio.position.worklet.js"]]
game_files=[p.name for p in root.iterdir() if p.name.startswith(stem+'.')]+["audio/prologue.ogg","apple-touch-icon.png"]
sw=r'''const RUNTIME="painted-worlds-engine-4.8-"+ENGINE_HASH;
const GAME="painted-worlds-game-"+VERSION;
const ENGINE=ENGINE_FILES;
const ASSETS=GAME_FILES;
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
'''
sw=sw.replace("ENGINE_HASH",json.dumps(expected[:12])).replace("VERSION",json.dumps(version)).replace("ENGINE_FILES",json.dumps(engine_files)).replace("GAME_FILES",json.dumps(game_files))
(root/'sw.js').write_text(sw)
(root/'version.json').write_text(json.dumps({'version':version,'engine_sha256':expected},ensure_ascii=False))
