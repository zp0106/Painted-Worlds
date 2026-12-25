"""Actual title taps, scene picker, GM replay and normal IndexedDB isolation.
Run against the final static web export; QA_CHROMIUM must point to Chromium."""
from pathlib import Path
from functools import partial
import http.server, threading, os, io, sys
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageStat
WEB=Path(os.environ['PW_WEB_DIR']).resolve()
OUT=Path(os.environ.get('QA_OUT','/tmp/pw103-gm'));OUT.mkdir(parents=True,exist_ok=True)
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def copyfile(self,source,out):
  try:super().copyfile(source,out)
  except (BrokenPipeError,ConnectionResetError):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(WEB)))
threading.Thread(target=server.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{server.server_port}/'
READ="""async()=>{for(const info of await indexedDB.databases()){const db=await new Promise((ok,no)=>{let r=indexedDB.open(info.name);r.onsuccess=()=>ok(r.result);r.onerror=no});for(const st of db.objectStoreNames){let store=db.transaction(st).objectStore(st);let keys=await new Promise((ok,no)=>{let r=store.getAllKeys();r.onsuccess=()=>ok(r.result);r.onerror=no});let key=keys.find(k=>String(k).endsWith('painted_worlds_v01.json'));if(key){let val=await new Promise((ok,no)=>{let r=store.get(key);r.onsuccess=()=>ok(r.result);r.onerror=no});db.close();return new TextDecoder().decode(val.contents)}}db.close()}return null}"""
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 15_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.7 Mobile/15E148 Safari/604.1'
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ['QA_CHROMIUM'],headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
 for label,w,h,mobile in [('pc',1000,560,False),('iphone',844,390,True)]:
  if len(sys.argv)>1 and label!=sys.argv[1]:continue
  c=browser.new_context(viewport={'width':w,'height':h},has_touch=mobile,is_mobile=mobile,user_agent=UA if mobile else None)
  c.add_init_script("localStorage.setItem('painted-worlds-install-guide-seen','1')")
  page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(URL);page.wait_for_function("!document.getElementById('status')",timeout=90000);page.wait_for_timeout(1000)
  scale=min(w/1000,h/560);W=w/scale;H=h/scale;panelx=(W-870)/2;panely=(H-500)/2
  tx=min(max(W*.67,16),W-360);ty=(H-328)/2
  def tap(x,y,wait=350):
   (page.touchscreen.tap if mobile else page.mouse.click)(x*scale,y*scale);page.wait_for_timeout(wait)
  def snap(name):return Image.open(io.BytesIO(page.screenshot(path=str(OUT/f'{label}-{name}.png')))).convert('RGB')
  def panel_pixel():return snap('panel-probe').getpixel((round((panelx+24)*scale),round((panely+15)*scale)))
  def panel_visible():
   im=snap('panel-probe');samples=[im.getpixel((round((panelx+x)*scale),round((panely+y)*scale))) for x,y in [(24,15),(40,32),(800,30),(15,75),(860,250),(12,470)]];return sum(max(abs(a[i]-v) for i,v in enumerate((27,41,52)))<=5 for a in samples)>=5
  # Create normal save using actual player start; avoid writing any raw fixture.
  tap(tx+170,ty+163,8000)
  saved=page.evaluate(READ);assert saved,'normal start did not save'
  tap(W-43,36,600)
  tap((W-540)/2+142.5,(H-370)/2+270,1100)
  for i in range(6):tap(60,H-23,90)
  assert not panel_visible(),(label,'six taps triggered')
  tap(60,H-23,800);assert panel_visible(),(label,'seventh tap did not open',panel_pixel())
  snap('picker')
  # Second row second column is studio; default solved mode.
  tap(panelx+430,panely+216,900);assert not panel_visible(),(label,'jump did not close picker')
  solved=snap('studio-solved')
  assert page.evaluate(READ)==saved,(label,'normal save modified by GM jump')
  tap(W-43,36,600);assert panel_visible(),(label,'GM menu not reachable')
  # Replay current starts with same scenery but original unsolved state.
  tap(panelx+34+2.5*202.5,panely+460,900)
  replay=snap('studio-replay')
  assert ImageStat.Stat(ImageChops.difference(solved,replay)).mean[0]>.01,(label,'replay screenshot unchanged')
  tap(W-43,36,500);assert panel_visible()
  tap(panelx+42+3.5*202.5,panely+460,1000)
  assert not panel_visible() and page.evaluate(READ)==saved,(label,'normal save or title not restored')
  snap('returned-title')
  if not mobile:
   tap(tx+170,ty+273,500)
   snap('pc-title-settings')
   tap(W/2,(H-305)/2+310,700)
   stopped=snap('pc-title-settings-exit')
   assert stopped.getpixel((10,10))==(16,27,41), 'PC settings exit did not reach stopped screen'
   tap(W/2,(H-220)/2+174,600)
   assert page.evaluate(READ)==saved,'PC exit modified save'
  # Continue must resume original station save, not the last GM scene.
  tap(tx+170,ty+219,1500);snap('normal-continued')
  assert page.evaluate(READ)==saved or __import__('json').loads(page.evaluate(READ))['scene']==__import__('json').loads(saved)['scene']
  assert not errors,errors
  print(label,'PASS six taps inert / seven taps GM / solved scene / replay / exit / normal IndexedDB unchanged',flush=True)
  c.close()
 browser.close()
server.shutdown()
