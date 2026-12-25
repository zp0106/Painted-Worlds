"""Actual browser PC title/settings exit, in-game resume, and mobile controls."""
from pathlib import Path
import os, io, http.server, threading
from functools import partial
from PIL import Image
from playwright.sync_api import sync_playwright
WEB=Path(os.environ['PW_WEB_DIR']).resolve()
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def copyfile(self,source,out):
  try:super().copyfile(source,out)
  except (BrokenPipeError,ConnectionResetError):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(WEB)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_port}/'
INIT="""(()=>{window.__music=[];window.__stops=0;let s=AudioBufferSourceNode.prototype.start,t=AudioBufferSourceNode.prototype.stop;AudioBufferSourceNode.prototype.start=function(...a){let d=this.buffer?.duration||0;if(d>120&&this.loop)window.__music.push(this);return s.apply(this,a)};AudioBufferSourceNode.prototype.stop=function(...a){if(window.__music.includes(this))window.__stops++;return t.apply(this,a)};localStorage.setItem('painted-worlds-install-guide-seen','1')})()"""
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['QA_CHROMIUM'],headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
 def open_page(w,h,ua=None):
  c=b.new_context(viewport={'width':w,'height':h},user_agent=ua,is_mobile=bool(ua),has_touch=bool(ua));c.add_init_script(INIT);page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(URL);page.wait_for_function("!document.getElementById('status')",timeout=90000);page.wait_for_timeout(1000);return c,page,errors
 def pixel(page,x=10,y=10):return Image.open(io.BytesIO(page.screenshot())).convert('RGB').getpixel((x,y))
 c,pg,errors=open_page(1000,560)
 assert not pg.evaluate('!!pwIsMobile()')
 pg.mouse.click(810,445);pg.wait_for_timeout(500);assert pixel(pg)==(16,27,41),pixel(pg)
 pg.mouse.click(500,364);pg.wait_for_timeout(500);assert pixel(pg)!=(16,27,41),'title did not restore'
 pg.mouse.click(810,279);pg.wait_for_function('window.__music.some(n=>n.context.state==="running")',timeout=20000);pg.wait_for_timeout(4500)
 # In-game settings: menu is the upper-right corner in station.
 pg.mouse.click(957,36);pg.wait_for_timeout(350)
 pg.mouse.click(500,421);pg.wait_for_timeout(500)
 assert pixel(pg)==(16,27,41),pixel(pg)
 assert pg.evaluate('window.__stops')>0,'music must stop on exit'
 pg.mouse.click(500,364);pg.wait_for_timeout(450);pg.mouse.click(810,335)
 pg.wait_for_function('window.__music.length>=2',timeout=20000)
 assert not errors,errors
 print('PASS desktop title Exit, return, start, settings Exit, music stop, return/continue, audio restart')
 c.close()
 c,pg,errors=open_page(844,390,'Mozilla/5.0 (iPhone; CPU iPhone OS 15_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.7 Mobile/15E148 Safari/604.1')
 assert pg.evaluate('!!pwIsMobile()')
 scale=390/560;W=844/scale;tx=min(W*.67,W-360)
 pg.touchscreen.tap((tx+170)*scale,445*scale);pg.wait_for_timeout(400)
 assert pixel(pg)!=(16,27,41),'mobile unexpectedly exited'
 pg.touchscreen.tap((tx+170)*scale,279*scale)
 pg.wait_for_function('window.__music.some(n=>n.context.state==="running")',timeout=20000)
 assert not errors,errors
 print('PASS iPhone mobile title does not expose Exit; original Start remains active')
 c.close();b.close()
srv.shutdown()
