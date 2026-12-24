"""HTTP byte counters and real Godot browser cold/warm navigation benchmark."""
from pathlib import Path
import http.server,threading,os,time,gzip,shutil
from collections import Counter
from functools import partial
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2]
# Realistic compressed WASM HTTP delivery comparable to GitHub Pages.
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def copyfile(self,source,outputfile):
  while True:
   part=source.read(131072)
   if not part:break
   outputfile.write(part);time.sleep(len(part)/2000000)
 def do_GET(self):
  file=Path(self.translate_path(self.path))
  name=file.name
  if name.endswith('.wasm') and file.exists() and 'gzip' in self.headers.get('Accept-Encoding',''):
   counts[name]+=1
   data=compressed
   self.send_response(200);self.send_header('Content-Type','application/wasm');self.send_header('Content-Encoding','gzip');self.send_header('Content-Length',str(len(data)));self.end_headers()
   for i in range(0,len(data),131072):
    part=data[i:i+131072];self.wfile.write(part);time.sleep(len(part)/2000000)
  else:
   counts[name]+=1;super().do_GET()
def measure(version):
 global counts,compressed
 counts=Counter()
 web=root/('painted-worlds-v03-fast-web' if version=='0.3.0' else 'painted-worlds-v04-web')
 compressed=gzip.compress((web/'painted-v020.wasm').read_bytes(),compresslevel=6)
 srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(web)))
 threading.Thread(target=srv.serve_forever,daemon=True).start()
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.environ.get('QA_CHROMIUM',p.chromium.executable_path),headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
  context=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True)
  def start():
   page=context.new_page();t=time.monotonic()
   page.goto(f'http://127.0.0.1:{srv.server_port}/',wait_until='domcontentloaded')
   page.wait_for_function("!document.getElementById('status')",timeout=90000)
   duration=time.monotonic()-t
   page.evaluate("navigator.serviceWorker.ready")
   page.wait_for_timeout(1000)
   page.close()
   return duration
  cold=start();first=counts['painted-v020.wasm']
  warm=start();second=counts['painted-v020.wasm']-first
  print(version,'cold',round(cold,2),'warm',round(warm,2),'cold engine server requests',first,'warm engine server requests',second,'gzip bytes',len(compressed),flush=True)
  if version=='0.4.0':assert first==1 and second==0,(first,second,counts)
  b.close()
 srv.shutdown()
measure('0.3.0');measure('0.4.0')
