"""Same-origin V0.8 -> V0.9 browser upgrade using a synthetic old checkpoint."""
from pathlib import Path
import http.server,threading,os,json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2];WEB=[ROOT/'painted-worlds-v08-web']
OUT=Path(os.environ.get('QA_OUT','/tmp'));OUT.mkdir(parents=True,exist_ok=True)
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(WEB[0]),**kw)
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start()
old={"schema":1,"scene":"lamp_repair","inventory":["letter","glass","old_photo"],"archived":["key","card","moon_seal","photo_left","photo_right","repair_key","lamp_lens"],"flags":["complete","painting_ready","studio_open","pigment_seen","prologue_12_complete","lens_fitted","reflector_mark","repair_box_open"],"sequence":[],"mechanisms":{"lamp_reflector":{"angle":2}}}
JS='''async (state)=>{let db=await new Promise((res,rej)=>{let q=indexedDB.open('/userfs');q.onsuccess=()=>res(q.result);q.onerror=rej;});
let tx=db.transaction('FILE_DATA',state?'readwrite':'readonly'),store=tx.objectStore('FILE_DATA'),k='/userfs/绘境解谜 · V0.1/painted_worlds_v01.json';
let v=await new Promise((res,rej)=>{let q=store.get(k);q.onsuccess=()=>res(q.result);q.onerror=rej;});if(!v)throw Error('no save record');if(state){v.contents=new TextEncoder().encode(JSON.stringify(state));v.timestamp=new Date();store.put(v,k);await new Promise((resolve,reject)=>{tx.oncomplete=resolve;tx.onerror=reject;});}db.close();return JSON.parse(new TextDecoder().decode(v.contents));}'''
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.environ['QA_CHROMIUM'],headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
  ctx=b.new_context(viewport={'width':844,'height':390},device_scale_factor=1,has_touch=True,is_mobile=True)
  url=f'http://127.0.0.1:{srv.server_port}/';page=ctx.new_page();page.goto(url);page.wait_for_timeout(7500)
  page.touchscreen.tap(29,363);page.wait_for_timeout(700);page.touchscreen.tap(169,144);page.wait_for_timeout(700);page.touchscreen.tap(210,185);page.wait_for_timeout(2400)
  # Stop V0.8 engine before injecting fixture into its real save record.
  page.goto(url+'version.json');page.wait_for_timeout(700)
  assert page.evaluate(JS,old)['scene']=='lamp_repair'
  WEB[0]=ROOT/'painted-worlds-v09-web';page.goto(url+'?v=090');page.wait_for_timeout(8500);page.screenshot(path=str(OUT/'migration-title.png'))
  page.touchscreen.tap(685,234);page.wait_for_timeout(2200);page.screenshot(path=str(OUT/'migration-lamp.png'))
  # Continue from old completed scene 12, not restarting.
  page.touchscreen.tap(665,353);page.wait_for_timeout(7000);page.screenshot(path=str(OUT/'migration-lane.png'))
  state=page.evaluate(JS,None)
  assert state['scene']=='lane',state
  assert state['inventory']==old['inventory'] and 'prologue_12_complete' in state['flags'],state
  print('PASS real IDB old checkpoint -> title Continue -> scene 13; inventory/flags preserved',flush=True)
  b.close()
finally:srv.shutdown()
