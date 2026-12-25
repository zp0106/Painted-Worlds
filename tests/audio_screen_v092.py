"""Integrated build mobile smoke: preserve before and after audio-node evidence."""
from pathlib import Path
import os,http.server,threading,sys
from functools import partial
from playwright.sync_api import sync_playwright
WEB=Path(os.environ["PW_WEB_DIR"]).resolve()
OUT=Path(os.environ.get("PW_AUDIO_QA_OUT","/tmp")).resolve();OUT.mkdir(parents=True,exist_ok=True)
independent_requests=[]
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  if 'prologue.ogg' in self.path:
   independent_requests.append(self.path);self.send_error(503);return
  super().do_GET()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=WEB))
threading.Thread(target=srv.serve_forever,daemon=True).start()
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.environ.get('QA_CHROMIUM',p.chromium.executable_path),headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
  w,h=map(int,sys.argv[1:3]);mobile=(w!=1280);c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=1,is_mobile=mobile,has_touch=mobile)
  c.add_init_script("""(()=>{window.__beforeAfter=[];const fn=AudioBufferSourceNode.prototype.start; AudioBufferSourceNode.prototype.start=function(...args){const before={d:this.buffer?.duration,loop:this.loop,state:this.context.state};const ret=fn.apply(this,args);const after={d:this.buffer?.duration,loop:this.loop,state:this.context.state};window.__beforeAfter.push({before,after,ctx:this.context});return ret;}})();""")
  page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(f'http://127.0.0.1:{srv.server_port}/',wait_until='domcontentloaded',timeout=90000)
  page.wait_for_function("!document.getElementById('status')",timeout=90000)
  page.screenshot(path=str(OUT/f'{w}x{h}-title.png'))
  scale=min(w/1000,h/560);W=w/scale;H=h/scale;tx=min(max(W*.67,16),W-360);ty=max(12,(H-328)/2);(page.touchscreen.tap if mobile else page.mouse.click)((tx+170)*scale,(ty+163)*scale)
  page.wait_for_function("window.__beforeAfter.some(x => x.before.d>120 && x.before.loop && x.ctx.state==='running')",timeout=15000)
  page.screenshot(path=str(OUT/f'{w}x{h}-start.png'))
  print('START NODES',page.evaluate('window.__beforeAfter.map(x=>({before:x.before,after:x.after,currentState:x.ctx.state}))'),flush=True)
  assert not independent_requests,independent_requests
  assert not errors,errors
  print("PASS integrated phone actual background playback",flush=True)
  b.close()
finally:srv.shutdown()
