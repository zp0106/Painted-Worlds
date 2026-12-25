from pathlib import Path
import os,http.server,threading
from functools import partial
from playwright.sync_api import sync_playwright
from PIL import Image,ImageStat,ImageChops
ROOT=Path(__file__).resolve().parents[2];WEB=ROOT/'painted-worlds-v09-web'
OUT=Path(os.environ.get('QA_OUT','/tmp'));OUT.mkdir(parents=True,exist_ok=True)
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(WEB)));threading.Thread(target=srv.serve_forever,daemon=True).start()
def diff(a,b):return sum(ImageStat.Stat(ImageChops.difference(Image.open(a).convert('RGB'),Image.open(b).convert('RGB'))).mean)
try:
 with sync_playwright() as p:
  b=p.webkit.launch(headless=True)
  ua='Mozilla/5.0 (iPhone; CPU iPhone OS 15_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.6 Mobile/15E148 Safari/604.1'
  ctx=b.new_context(viewport={'width':844,'height':390},device_scale_factor=1,user_agent=ua,has_touch=True,is_mobile=True)
  page=ctx.new_page();errors=[];media=[]
  page.on('pageerror',lambda e:errors.append(str(e)));page.on('response',lambda r:media.append(r.status) if 'prologue.ogg' in r.url else None)
  page.goto(f'http://127.0.0.1:{srv.server_port}/',wait_until='load',timeout=90000);page.wait_for_timeout(1000)
  assert page.locator('#pw-install-guide').is_visible()
  page.locator('#pw-guide-skip').click();page.wait_for_timeout(12000)
  assert page.locator('canvas').is_visible()
  page.screenshot(path=str(OUT/'webkit-title.png'))
  page.touchscreen.tap(685,194);page.wait_for_timeout(7500);page.screenshot(path=str(OUT/'webkit-station.png'))
  assert diff(OUT/'webkit-title.png',OUT/'webkit-station.png')>12,'Title did not transition'
  page.touchscreen.tap(29,363);page.wait_for_timeout(500);page.screenshot(path=str(OUT/'webkit-bag.png'))
  assert diff(OUT/'webkit-station.png',OUT/'webkit-bag.png')>5,'Inventory did not open'
  page.touchscreen.tap(169,143);page.wait_for_timeout(700);page.touchscreen.tap(210,186);page.wait_for_timeout(1500)
  page.reload(wait_until='load');page.wait_for_timeout(8000);page.screenshot(path=str(OUT/'webkit-reload-title.png'))
  page.touchscreen.tap(685,234);page.wait_for_timeout(1600);page.screenshot(path=str(OUT/'webkit-reload-game.png'))
  assert diff(OUT/'webkit-reload-title.png',OUT/'webkit-reload-game.png')>12,'Continue did not restore saved session'
  assert not errors,errors
  print('PASS WebKit iPhone-size menu, optional guide, touch bag, save reload; audio network '+str(media),flush=True)
  ctx.close();b.close()
finally:srv.shutdown()
