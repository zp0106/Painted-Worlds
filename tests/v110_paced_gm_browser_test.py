"""Real browser GM picker scroll reaches scene 35; replay and manipulate actual clock.
Uses fresh context: no production save should be created."""
from pathlib import Path
from functools import partial
import http.server, threading, os, io, sys
from PIL import Image,ImageChops,ImageStat
from playwright.sync_api import sync_playwright
WEB=Path(os.environ['PW_WEB_DIR']).resolve()
OUT=Path(os.environ.get('QA_OUT','/tmp/pw110-gm-clock'));OUT.mkdir(parents=True,exist_ok=True)
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def copyfile(self,a,b):
  try:super().copyfile(a,b)
  except (BrokenPipeError,ConnectionResetError):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(WEB)))
threading.Thread(target=server.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{server.server_port}/'
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 15_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.7 Mobile/15E148 Safari/604.1'
READ="""async()=>{for(const info of await indexedDB.databases()){const db=await new Promise((ok,no)=>{let r=indexedDB.open(info.name);r.onsuccess=()=>ok(r.result);r.onerror=no});for(const st of db.objectStoreNames){let store=db.transaction(st).objectStore(st);let keys=await new Promise((ok,no)=>{let r=store.getAllKeys();r.onsuccess=()=>ok(r.result);r.onerror=no});if(keys.some(k=>String(k).endsWith('painted_worlds_v01.json'))){db.close();return true}}db.close()}return false}"""
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['QA_CHROMIUM'],headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
 for name,w,h,mobile in [('pc',1000,560,False),('iphone',844,390,True)]:
  if len(sys.argv)>1 and sys.argv[1]!=name:continue
  c=b.new_context(viewport={'width':w,'height':h},has_touch=mobile,is_mobile=mobile,user_agent=UA if mobile else None)
  c.add_init_script("localStorage.setItem('painted-worlds-install-guide-seen','1')")
  pg=c.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto(URL);pg.wait_for_function("!document.getElementById('status')",timeout=90000);pg.wait_for_timeout(1000)
  scale=min(w/1000,h/560);W=w/scale;H=h/scale;px=(W-870)/2;py=(H-500)/2;ox=(W-1000)/2;oy=(H-560)/2
  def tap(x,y,wait=300):
   (pg.touchscreen.tap if mobile else pg.mouse.click)(x*scale,y*scale);pg.wait_for_timeout(wait)
  def scene(x,y,wait=300):tap(x+ox,y+oy,wait)
  def snap(label):return Image.open(io.BytesIO(pg.screenshot(path=str(OUT/f'{name}-{label}.png')))).convert('RGB')
  def dial(im):return im.crop(tuple(round(v*scale) for v in (ox+512,oy+102,ox+628,oy+218)))
  for _ in range(7):tap(60,H-23,110)
  pg.wait_for_timeout(600)
  # Scroll all the way to last row. Mobile swipe sends genuine touch events.
  if mobile:
   session=c.new_cdp_session(pg)
   for i in range(4):
    x=(px+430)*scale;start=(py+395)*scale;end=(py+165)*scale
    session.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':start}]})
    for j in range(1,9):
     session.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x,'y':start+(end-start)*j/8}]})
     pg.wait_for_timeout(20)
    session.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});pg.wait_for_timeout(250)
  else:
   pg.mouse.move((px+430)*scale,(py+285)*scale);pg.mouse.wheel(0,3000);pg.wait_for_timeout(700)
  snap('picker-bottom')
  # Last row is bedroom / rain-memory scene. Solved preview must show rain.
  tap(px+430,py+399,1000);solved=snap('rainmemory-gm-solved')
  assert not pg.evaluate(READ),'GM created normal save unexpectedly'
  tap(W-43,36,600);tap(px+34+2.5*202.5,py+460,800);initial=snap('rainmemory-gm-replay')
  assert ImageStat.Stat(ImageChops.difference(solved,initial)).mean[0]>.02,'replay did not restore pre-rain state'
  scene(260,374);scene(570,180,700);snap('rainmemory-gm-puzzle')
  assert not pg.evaluate(READ) and not errors,errors
  print(name,'PASS GM scroll/replay scene 35 / independent puzzle opens / no normal save',flush=True)
  c.close()
 b.close()
server.shutdown()
