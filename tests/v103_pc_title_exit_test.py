import http.server,threading,os,io
from functools import partial
from PIL import Image
from playwright.sync_api import sync_playwright
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(http.server.SimpleHTTPRequestHandler,directory=os.environ['PW_WEB_DIR']))
threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['QA_CHROMIUM'],headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
 c=b.new_context(viewport={'width':1000,'height':560});c.add_init_script("localStorage.setItem('painted-worlds-install-guide-seen','1')")
 pg=c.new_page();pg.goto(f'http://127.0.0.1:{srv.server_port}/');pg.wait_for_function("!document.getElementById('status')",timeout=90000)
 pg.wait_for_timeout(700);pg.mouse.click(810,389);pg.wait_for_timeout(500)
 pg.screenshot(path=os.environ['QA_OUT']+'/pc-title-settings.png')
 pg.mouse.click(500,438);pg.wait_for_timeout(600)
 im=Image.open(io.BytesIO(pg.screenshot(path=os.environ['QA_OUT']+'/pc-title-settings-exit.png'))).convert('RGB')
 assert im.getpixel((10,10))==(16,27,41),im.getpixel((10,10))
 pg.mouse.click(500,364);pg.wait_for_timeout(600)
 assert Image.open(io.BytesIO(pg.screenshot())).convert('RGB').getpixel((10,10))!=(16,27,41)
 print('PASS real PC title settings exits and returns to title')
 b.close()
srv.shutdown()
