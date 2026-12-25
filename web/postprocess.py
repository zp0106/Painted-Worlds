"""Finalize the Godot web export without re-downloading an unchanged engine.
Versioned packs, stable official engine, bundled music, resilient startup."""
from pathlib import Path
import sys,json,shutil,re,hashlib
from pack_chunks import create as create_chunks
root=Path(sys.argv[1]);stem=sys.argv[2];version=sys.argv[3]
src=root/(stem+'.html');html=src.read_text()
# Same unmodified Godot 4.8 official engine bytes as V0.2. Retain existing
# names so previously cached bytes and compiled browser modules can be reused.
engine="painted-v020"
expected=hashlib.sha256((root/(stem+".wasm")).read_bytes()).hexdigest()
for suffix in [".wasm",".js",".audio.worklet.js",".audio.position.worklet.js"]:
 old=root/(stem+suffix);new=root/(engine+suffix)
 if old!=new:shutil.move(old,new)
manifest=create_chunks(root/(stem+".pck"),root/"chunks")
cache_source=Path(__file__).with_name("resource_cache.js")
cache_script="resource-cache-"+hashlib.sha256(cache_source.read_bytes()).hexdigest()[:12]+".js"
shutil.copy(cache_source,root/cache_script)
runtime="painted-worlds-engine-4.8-"+expected[:12]
game="painted-worlds-game-"+version
engine_files=[engine+x for x in [".wasm",".js",".audio.worklet.js",".audio.position.worklet.js"]]
game_files=[p.name for p in root.iterdir() if p.name.startswith(stem+'.')]+["audio/prologue.ogg","apple-touch-icon.png",cache_script,"manifest.webmanifest","pack-manifest.json"]
config=dict(runtime=runtime,game=game,engine=engine_files,assets=game_files,manifest=manifest,cacheScript=cache_script)
(root/"pack-manifest.json").write_text(json.dumps(manifest,separators=(",",":")))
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
#pw-viewport-recovery{position:fixed;top:max(12px,env(safe-area-inset-top));left:50%;transform:translateX(-50%);z-index:1001;max-width:min(84vw,520px);padding:8px 14px;box-sizing:border-box;border:1px solid #b99b6b;border-radius:8px;background:#20313df2;color:#efdab3;font:15px/1.45 system-ui,sans-serif;text-align:center;pointer-events:none;box-shadow:0 3px 16px #0007}
#pw-viewport-recovery[hidden]{display:none}
#status{visibility:visible!important;background:radial-gradient(ellipse at center,#2a465c,#101b29)!important}
#status-splash{display:none!important}
#status-progress{accent-color:#d5b677}
#pw-loading{position:absolute;top:24%;left:0;right:0;text-align:center;color:#edd6a8;font-family:serif;font-size:clamp(20px,4vw,40px);letter-spacing:.14em}
#pw-loading small{display:block;font-size:14px;letter-spacing:.05em;color:#c7bca9;margin-top:12px}
#pw-startup-retry{position:absolute;bottom:19%;padding:9px 22px;border-radius:7px;border:1px solid #b99b6b;background:#2f4450;color:#f0d8a5;font:600 16px serif;touch-action:manipulation}
#pw-startup-retry[hidden]{display:none}
#pw-loading small{max-width:90%;margin-left:auto;margin-right:auto;letter-spacing:.02em}
#status-notice{max-width:80%;max-height:25vh;overflow:auto;font-size:13px;}
#pw-install-guide{position:fixed;top:0;left:0;right:0;bottom:0;inset:0;z-index:1000;display:grid;place-items:center;background:#101b29df;padding:max(10px,env(safe-area-inset-top)) max(12px,env(safe-area-inset-right)) max(10px,env(safe-area-inset-bottom)) max(12px,env(safe-area-inset-left));font-family:serif;color:#e9d6b0}
#pw-install-guide[hidden]{display:none}
#pw-install-guide section{max-width:520px;max-height:90vh;max-height:90dvh;overflow:auto;background:#20313d;border:1px solid #b99b6b;border-radius:12px;padding:clamp(12px,3vw,24px);box-shadow:0 12px 38px #0005}
#pw-install-guide h1{font-size:clamp(20px,4vw,26px);margin:0 0 8px;color:#efce90}
#pw-install-guide p,#pw-install-guide li{font-size:clamp(13px,2.5vw,17px);line-height:1.4;margin:4px 0}
#pw-install-guide ol{margin:6px 0;padding-left:24px}
#pw-install-guide button{width:100%;margin-top:9px;padding:9px 10px;border:1px solid #b99b6b;border-radius:8px;background:#2f4450;color:#f0d8a5;font:700 16px serif;touch-action:manipulation}

</style>
<script>
window.pwSafeArea=function(){
 const probe=document.createElement('div');
 probe.style.cssText='position:fixed;visibility:hidden;pointer-events:none;padding-left:env(safe-area-inset-left,0px);padding-right:env(safe-area-inset-right,0px);padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)';
 (document.body||document.documentElement).appendChild(probe);
 const c=getComputedStyle(probe);
 const vals={l:parseFloat(c.paddingLeft)||0,r:parseFloat(c.paddingRight)||0,t:parseFloat(c.paddingTop)||0,b:parseFloat(c.paddingBottom)||0};
 probe.remove();
 return JSON.stringify({l:vals.l,r:vals.r,t:vals.t,b:vals.b,w:innerWidth,h:innerHeight,standalone:!!navigator.standalone||matchMedia('(display-mode: standalone)').matches,ios:/iPhone|iPad|iPod/.test(navigator.userAgent)});
};
window.pwStandalone=function(){return !!navigator.standalone||matchMedia('(display-mode: standalone)').matches;};
window.pwIsIOS=function(){return /iPhone|iPad|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);};
window.addEventListener('DOMContentLoaded',()=>{
 const guide=document.querySelector('#pw-install-guide');if(!guide||!pwIsIOS()||pwStandalone())return;
 let seen=false;try{seen=localStorage.getItem('painted-worlds-install-guide-seen')==='1'}catch(e){}
 if(seen)return;
 guide.hidden=false;
 document.querySelector('#pw-guide-skip').addEventListener('click',()=>{try{localStorage.setItem('painted-worlds-install-guide-seen','1')}catch(e){}guide.hidden=true;});
});
window.pwIsMobile=function(){return pwIsIOS()||/Android|Mobile|Windows Phone/.test(navigator.userAgent)||(navigator.userAgentData&&navigator.userAgentData.mobile===true);};
window.pwLeaveFullscreen=function(){const fn=document.exitFullscreen||document.webkitExitFullscreen;if(fn&&(document.fullscreenElement||document.webkitFullscreenElement)){try{Promise.resolve(fn.call(document)).catch(()=>{});}catch(e){}}};
window.pwFullscreen=function(){const el=document.documentElement;const fn=el.requestFullscreen||el.webkitRequestFullscreen;if(fn){try{Promise.resolve(fn.call(el)).catch(()=>{});}catch(e){}}};
// iOS standalone may report a landscape viewport shorter than the physical
// screen (WebKit #313800). Only use the real viewport for the Godot canvas:
// pretending the missing OS-owned strip is drawable would clip art and input.
// Remeasure after lifecycle changes; if the platform still withholds space,
// explain the proven portrait -> landscape recovery, without a reload.
(()=>{
 let checkTimer=0,hideTimer=0,retryTimers=[],warned=false;
 const hint=()=>document.getElementById('pw-viewport-recovery');
 function check(){
  const el=hint();if(!el)return;
  const vv=window.visualViewport;
  const w=window.innerWidth,h=window.innerHeight;
  const screenW=Math.max(screen.width,screen.height),screenH=Math.min(screen.width,screen.height);
  const threshold=Math.max(32,screenH*.075);
  const shortfall=pwIsIOS()&&pwStandalone()&&screenH>0&&w>h&&
   Math.abs(w-screenW)<=Math.max(16,screenW*.04)&&
   (!vv||Math.abs(vv.scale-1)<.03)&&
   screenH-h>=threshold&&(!vv||screenH-vv.height>=threshold);
  if(!shortfall){warned=false;clearTimeout(hideTimer);el.hidden=true;return;}
  if(warned)return;
  warned=true;el.hidden=false;
  hideTimer=setTimeout(()=>{el.hidden=true;},10000);
 }
 function scheduleCheck(){clearTimeout(checkTimer);checkTimer=setTimeout(check,350);}
 // Godot's standard resize policy follows window.innerWidth/innerHeight.
 // Refresh its notification after WebKit settles; don't override canvas
 // dimensions or touch coordinates, and never restart the running game.
 function refresh(){
  retryTimers.forEach(clearTimeout);
  retryTimers=[0,150,450,900].map(ms=>setTimeout(()=>{
   if(document.visibilityState==='hidden')return;
   window.dispatchEvent(new Event('resize'));scheduleCheck();
  },ms));
 }
 window.addEventListener('resize',scheduleCheck);
 window.addEventListener('DOMContentLoaded',refresh);
 window.addEventListener('pageshow',refresh);
 window.addEventListener('orientationchange',refresh);
 if(screen.orientation&&screen.orientation.addEventListener)
  screen.orientation.addEventListener('change',refresh);
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')refresh();});
 if(window.visualViewport)window.visualViewport.addEventListener('resize',()=>{
  window.dispatchEvent(new Event('resize'));scheduleCheck();
 });
})();
// A versioned worker URL forces a real upgrade even if the prior worker
// was registered recently on the same origin. Never clear saved games or
// shared engine caches, and don't block the playing title on registration.
const pwWorkerURL=new URL('./sw.js?v='+PW_SW_VERSION,document.baseURI).href;
window.pwCurrentWorker=()=>('serviceWorker' in navigator)&&navigator.serviceWorker.controller?.scriptURL===pwWorkerURL;
window.pwWarmRequested=false;
window.pwCacheConfig=Object.assign(PW_CACHE_CONFIG,{root:new URL('./',document.baseURI).href});
const pwNetwork=window.fetch.bind(window);
// First-load controller races no longer bypass durable CacheStorage.
window.fetch=(input,init)=>{
 const cfg=window.pwCacheConfig;
 if(!window.PWResourceCache||window.pwCurrentWorker())return pwNetwork(input,init);
 const request=input instanceof Request?input:new Request(new URL(input,document.baseURI),init);
 if(!PWResourceCache.target(request,cfg))return pwNetwork(input,init);
 return PWResourceCache.get(request,cfg,arg=>pwNetwork(arg),{report:(loaded,total,wire)=>window.pwStartup?.cacheProgress(loaded,total,wire)});
};
if('serviceWorker' in navigator)navigator.serviceWorker.addEventListener('message',e=>{
 if(e.data?.type==='PW_CACHE_PROGRESS')window.pwStartup?.cacheProgress(e.data.loaded,e.data.total,e.data.wire);
});
window.pwWarmCache=()=>{
 if(!window.pwWarmRequested)return;
 if(window.pwCurrentWorker())navigator.serviceWorker.controller.postMessage('CACHE_SHELL');
 else if(window.PWResourceCache)PWResourceCache.cleanup(window.pwCacheConfig).catch(()=>{});
};
if('serviceWorker' in navigator)navigator.serviceWorker.addEventListener('controllerchange',window.pwWarmCache);
window.pwCacheReady=(async()=>{if(!('serviceWorker' in navigator))return;
 try{
  await navigator.serviceWorker.register(pwWorkerURL,{updateViaCache:'none'});
  await navigator.serviceWorker.ready;
  if(!window.pwCurrentWorker())await new Promise(resolve=>{
   navigator.serviceWorker.addEventListener('controllerchange',resolve,{once:true});setTimeout(resolve,1800);
  });
  window.pwWarmCache();
 }catch(e){}
})();
</script>'''
html=html.replace('</head>',('<script src="'+cache_script+'"></script>'+head.replace('PW_SW_VERSION',json.dumps(version)).replace('PW_CACHE_CONFIG',json.dumps(config,separators=(",",":"))))+'\n</head>')
html=html.replace('<body>','<body><div id="pw-viewport-recovery" role="status" aria-live="polite" hidden>系统横屏尺寸尚未恢复。请转为竖屏，再转回横屏；无需退出或清除存档。</div><div id="pw-install-guide" hidden><section role="dialog" aria-labelledby="pw-guide-title"><h1 id="pw-guide-title">让画面填满屏幕</h1><p>想体验更沉浸的横屏？在 iPhone 上可将游戏作为独立网页 App 打开。</p><ol><li>在 Safari 打开当前网址。</li><li>点分享，选择添加到主屏幕。</li><li>如有「作为网页 App 打开」选项，请打开；随后从桌面图标进入。</li></ol><p>这不是安装要求，也可以直接试玩。</p><button id="pw-guide-skip" type="button">直接试玩</button></section></div>')
html=html.replace('<div id="status">','<div id="status"><div id="pw-loading">绘境解谜<small>正在准备游戏程序…</small></div><button id="pw-startup-retry" type="button" hidden>重新加载（保留存档）</button>')
boot="""<script>
window.pwStartup=(()=>{
 const label=document.querySelector('#pw-loading small');
 const retry=document.getElementById('pw-startup-retry');
 let lastBytes=-1,lastTotal=-1,lastChange=performance.now(),phase='正在准备游戏程序…';
 let done=false;
 const render=()=>{if(!done)label.textContent=phase;};
 const showRetry=()=>{retry.hidden=false;};
 const timer=setInterval(()=>{
   if(done)return;
   if(performance.now()-lastChange>=12000){
     showRetry();
     label.textContent=phase+'（网络或初始化较慢，可以继续等待）';
   }
 },1000);
 retry.addEventListener('click',()=>location.reload());
 return {
  phase(text){phase=text;lastChange=performance.now();retry.hidden=true;render();},
  progress(current,total){
    if(current===lastBytes&&total===lastTotal)return;
    lastBytes=current;lastTotal=total;
    this.phase(total>0&&current>=total?'资源下载完成，正在初始化引擎…':
       total>0&&current>0?'正在下载资源 '+Math.min(99,Math.floor(current*100/total))+'%…':'正在下载资源…');
  },
  cacheProgress(loaded,total,wire){this.phase('正在准备游戏资源 '+Math.floor(loaded*100/total)+'%（本次已下载 '+(wire/1000000).toFixed(1)+' MB）');},
  fail(){clearInterval(timer);phase='启动失败，请重新加载。';render();showRetry();},
  done(){done=true;clearInterval(timer);window.pwWarmRequested=true;window.pwWarmCache();
    Promise.resolve(window.pwCacheReady).then(window.pwWarmCache).catch(()=>{});}
 };
})();
</script>
"""
html=html.replace('<script src="'+engine+'.js"></script>',boot+'<script src="'+engine+'.js" onerror="window.pwStartup.fail()"></script>')
html=html.replace('const engine = new Engine(GODOT_CONFIG);','const engine = typeof Engine === "undefined" ? null : new Engine(GODOT_CONFIG);')
html=html.replace("let statusMode = '';","let statusMode = '';\n\tif (!engine) {window.pwStartup.fail();return;}")
html=html.replace('console.error(err);','console.error(err);\n\t\twindow.pwStartup.fail();')
html=html.replace("setStatusMode('hidden');","window.pwStartup.done();\n\t\t\tsetStatusMode('hidden');")
html=html.replace("'onProgress': function (current, total) {","'onProgress': function (current, total) {\n\t\t\t\twindow.pwStartup.progress(current,total);")
html=html.replace('(function () {','(async function () {',1)
html=html.replace("setStatusMode('progress');\n\t\tengine.startGame({","setStatusMode('progress');\n\t\twindow.pwStartup.phase('正在下载资源…');\n\t\tif(!window.pwCurrentWorker())await Promise.race([window.pwCacheReady,new Promise(resolve=>setTimeout(resolve,2000))]);\n\t\tengine.startGame({")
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
sw=r'''importScripts("./"+SW_SCRIPT);
const cfg=Object.assign(SW_CONFIG,{root:new URL("./",self.location.href).href});
const absolute=name=>new URL(name,cfg.root).href;
const network=request=>fetch(request);
self.addEventListener("install",e=>e.waitUntil(self.skipWaiting()));
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
self.addEventListener("message",e=>{
 if(e.data!=="CACHE_SHELL")return;
 e.waitUntil((async()=>{
  // Successful page-side or worker-side downloads are already in the same
  // buckets. Backfill only the small shell; never re-fetch the large pack.
  const cache=await caches.open(cfg.game);
  await Promise.allSettled(["index.html","manifest.webmanifest",cfg.cacheScript].map(async f=>{
   if(await cache.match(absolute(f)))return;
   const r=await fetch(absolute(f),{cache:"force-cache"});if(r.ok)await cache.put(absolute(f),r);
  }));
  await PWResourceCache.cleanup(cfg);
 })());
});
self.addEventListener("fetch",e=>{
 const u=new URL(e.request.url);if(e.request.method!=="GET"||u.origin!==new URL(cfg.root).origin||!u.pathname.startsWith(new URL(cfg.root).pathname))return;
 if(e.request.mode==="navigate"){
  e.respondWith((async()=>{
   const bucket=await caches.open(cfg.game),key=absolute("index.html"),cached=await bucket.match(key);
   const refresh=fetch(e.request,{cache:"no-cache"}).then(async r=>{
    if(r.ok){const html=await r.clone().text();if(html.includes(cfg.manifest.name))await bucket.put(key,r.clone());}
    return r;
   }).catch(()=>null);
   e.waitUntil(refresh);
   const live=await Promise.race([refresh,new Promise(resolve=>setTimeout(()=>resolve(null),2500))]);
   if(live?.ok)return live;if(cached)return cached;
   const later=await refresh;if(later)return later;
   return new Response("网络暂不可用，且没有已保存的游戏。",{status:503});
  })());return;
 }
 if(PWResourceCache.target(e.request,cfg)){
  e.respondWith(PWResourceCache.get(e.request,cfg,network,{
   keepAlive:p=>e.waitUntil(p),
   report:(loaded,total,wire)=>{if(e.clientId)self.clients.get(e.clientId).then(c=>c?.postMessage({type:"PW_CACHE_PROGRESS",loaded,total,wire})).catch(()=>{})}
  }));
 }
});
'''
sw=sw.replace("SW_SCRIPT",json.dumps(cache_script)).replace("SW_CONFIG",json.dumps(config,separators=(",",":")))
(root/"sw.js").write_text(sw)
(root/"version.json").write_text(json.dumps({'version':version,'engine_sha256':expected,'pack_sha256':manifest['hash'],'pack_chunks':len(manifest['chunks'])},ensure_ascii=False))
