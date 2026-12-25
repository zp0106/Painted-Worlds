"""Browser-supported fullscreen -> PC title Exit, retaining the menu."""
from pathlib import Path
import os,io,http.server,threading
from functools import partial
from PIL import Image
from playwright.sync_api import sync_playwright
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def copyfile(self,source,out):
  try:super().copyfile(source,out)
  except (BrokenPipeError,ConnectionResetError):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=os.environ['PW_WEB_DIR']))
threading.Thread(target=srv.serve_forever,daemon=True).start()
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ['QA_CHROMIUM'],headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl'])
  context=browser.new_context(viewport={'width':1000,'height':560},screen={'width':1000,'height':560});page=context.new_page()
  page.goto(f'http://127.0.0.1:{srv.server_port}/');page.wait_for_function("!document.getElementById('status')",timeout=90000);page.wait_for_timeout(1200)
  page.mouse.click(810,390);page.wait_for_timeout(500)
  page.mouse.click(500,291)
  page.wait_for_function("!!document.fullscreenElement",timeout=12000)
  page.wait_for_timeout(900)
  page.mouse.click(500,380);page.wait_for_timeout(600)
  page.mouse.click(810,445)
  page.wait_for_function("!document.fullscreenElement",timeout=12000);page.wait_for_timeout(800)
  pixel=Image.open(io.BytesIO(page.screenshot())).convert('RGB').getpixel((10,10));assert pixel==(16,27,41),pixel
  print('PASS actual browser fullscreen entry and PC Exit returned to windowed stopped screen')
  browser.close()
finally:srv.shutdown()
