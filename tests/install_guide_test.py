from pathlib import Path
import os,http.server,threading
from functools import partial
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2];WEB=ROOT/'painted-worlds-v09-web'
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(WEB)))
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.environ['QA_CHROMIUM'],headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl'])
  url=f'http://127.0.0.1:{server.server_port}/'
  ua='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'
  ctx=b.new_context(user_agent=ua,viewport={'width':844,'height':390},has_touch=True,is_mobile=True)
  page=ctx.new_page();page.goto(url,wait_until='domcontentloaded')
  assert page.locator('#pw-install-guide').is_visible()
  out=Path(os.environ.get('QA_OUT','/tmp'));out.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(out/'pw09-ios-guide.png'))
  page.locator('#pw-guide-skip').click()
  assert not page.locator('#pw-install-guide').is_visible()
  page.reload(wait_until='domcontentloaded')
  assert not page.locator('#pw-install-guide').is_visible()
  ctx.close()
  ctx=b.new_context(user_agent=ua,viewport={'width':844,'height':390},has_touch=True,is_mobile=True)
  page=ctx.new_page();page.add_init_script("Object.defineProperty(navigator,'standalone',{get:()=>true})")
  page.goto(url,wait_until='domcontentloaded')
  assert not page.locator('#pw-install-guide').is_visible()
  print('PASS optional iPhone guide, dismiss persisted, standalone not prompted',flush=True);b.close()
finally:server.shutdown()
