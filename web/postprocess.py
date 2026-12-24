"""Finalize Godot single-thread web export; version-specific immutable asset URLs and PWA."""
from pathlib import Path
import sys,json,re
root=Path(sys.argv[1]); stem=sys.argv[2]; version=sys.argv[3]
src=root/(stem+'.html'); html=src.read_text()
html=html.replace('lang="en"','lang="zh-CN"').replace('width=device-width, user-scalable=no, initial-scale=1.0','width=device-width, initial-scale=1.0, viewport-fit=cover, user-scalable=no')
head='''<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="theme-color" content="#182535">
<link rel="manifest" href="manifest.webmanifest">
<style>html,body{background:#182535!important;overscroll-behavior:none}#canvas{display:block;touch-action:none}</style>'''
html=html.replace('</head>',head+'\n</head>')
html=html.replace('</body>','<script>if("serviceWorker" in navigator)navigator.serviceWorker.register("./sw.js",{updateViaCache:"none"}).catch(()=>{});</script></body>')
(root/'index.html').write_text(html)
if src.name!='index.html':src.unlink()
icons=[{"src":stem+".apple-touch-icon.png","sizes":"180x180","type":"image/png"},{"src":stem+".icon.png","sizes":"256x256","type":"image/png"}]
(root/'manifest.webmanifest').write_text(json.dumps(dict(name='绘境解谜',short_name='绘境解谜',start_url='./',scope='./',display='standalone',orientation='landscape',background_color='#182535',theme_color='#182535',icons=icons),ensure_ascii=False))
assets=[p.name for p in root.iterdir() if p.name.startswith(stem+'.')]
sw=f'''const CACHE="painted-worlds-{version}";
const CORE={json.dumps(assets)};
self.addEventListener("install",e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(["./index.html","./manifest.webmanifest"])).then(()=>self.skipWaiting())));
self.addEventListener("activate",e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith("painted-worlds-")&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener("fetch",e=>{{
 const u=new URL(e.request.url);if(e.request.method!=="GET"||u.origin!==location.origin)return;
 const name=u.pathname.split("/").pop();
 if(e.request.mode==="navigate"){{e.respondWith(fetch(e.request).then(r=>{{if(r.ok){{const copy=r.clone();caches.open(CACHE).then(c=>c.put("./index.html",copy));}}return r;}}).catch(()=>caches.match("./index.html")));return;}}
 if(!CORE.includes(name))return;
 e.respondWith(caches.open(CACHE).then(async c=>{{const hit=await c.match(e.request);if(hit)return hit;const r=await fetch(e.request);if(r.ok)await c.put(e.request,r.clone());return r;}}));
}});
'''
(root/'sw.js').write_text(sw)
(root/'version.json').write_text(json.dumps({'version':version},ensure_ascii=False))
