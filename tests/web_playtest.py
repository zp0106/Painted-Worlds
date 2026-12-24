from pathlib import Path
import http.server,threading,time,os
from PIL import Image,ImageStat
from functools import partial
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
WEB=ROOT/'painted-worlds-web'
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(WEB)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/index.html'
def play(w,h,name,mobile=False):
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get('QA_CHROMIUM',p.chromium.executable_path),headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
  page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1,has_touch=mobile,is_mobile=mobile)
  errs=[];page.on('pageerror',lambda err:errs.append(str(err)));page.on('console',lambda msg:errs.append(msg.text) if msg.type=='error' else None)
  page.goto(url,wait_until='load',timeout=90000)
  page.wait_for_timeout(4000)
  page.screenshot(path=f'/tmp/painted-{name}-start.png')
  # Godot stretch/aspect keeps a 1280x640 canvas drawing inside the viewport.
  def tap(x,y):
   s=min(w/1280,h/640);ox=(w-1280*s)/2;oy=(h-640*s)/2;pos=(ox+x*s,oy+y*s)
   (page.touchscreen.tap if mobile else page.mouse.click)(*pos)
   page.wait_for_timeout(180)
  # select letter, lamp, flower, woman, cabinet, ledger, box
  tap(1028,395);tap(200,316);tap(730,360)
  page.screenshot(path=f'/tmp/painted-{name}-inn.png')
  tap(502,308);tap(800,350);tap(190,249);tap(460,344)
  page.screenshot(path=f'/tmp/painted-{name}-cabinet.png')
  tap(790,550)
  # inventory 4 items: letter, key, glass, card.
  tap(1028,449);tap(190,265)
  tap(1184,395);tap(580,380)
  page.screenshot(path=f'/tmp/painted-{name}-studio.png')
  tap(285,250);tap(184,493);tap(322,493);tap(451,493);tap(710,320)
  page.screenshot(path=f'/tmp/painted-{name}-painting.png')
  tap(570,380)
  page.wait_for_timeout(800)
  page.screenshot(path=f'/tmp/painted-{name}-end.png')
  # End panel should visibly darken the picture center after the final click.
  from PIL import Image, ImageStat
  ratio=min(w/1280,h/640);ox=(w-1280*ratio)/2;oy=(h-640*ratio)/2
  box=(int(ox+320*ratio),int(oy+238*ratio),int(ox+600*ratio),int(oy+405*ratio))
  before=Image.open(f'/tmp/painted-{name}-painting.png').convert('L').crop(box)
  after=Image.open(f'/tmp/painted-{name}-end.png').convert('L').crop(box)
  assert ImageStat.Stat(after).mean[0] < ImageStat.Stat(before).mean[0]*.78,'end overlay not observed'
  print(name,'errors',errs,'final overlay verified')
  assert not [e for e in errs if 'WebGL' not in e and 'favicon' not in e and 'AudioContext' not in e],errs
  if not mobile:
   page.reload(wait_until='load')
   page.wait_for_timeout(3000);page.screenshot(path=f'/tmp/painted-{name}-reload.png')
  browser.close()
try:
 play(1280,800,'desktop')
 play(844,390,'phone',True)
finally:srv.shutdown()
