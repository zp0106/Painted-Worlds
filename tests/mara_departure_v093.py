"""Browser regression using a saved album checkpoint, then real clicks and reload."""
from pathlib import Path
import os, threading, http.server
from functools import partial
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops, ImageStat
web=Path(os.environ['PW_WEB_DIR']).resolve();out=Path(os.environ['QA_OUT']).resolve();out.mkdir(parents=True,exist_ok=True)
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(web)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{srv.server_port}/'
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.environ['QA_CHROMIUM'],headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
  ctx=b.new_context(viewport={'width':1000,'height':560},has_touch=True,is_mobile=True)
  page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  def start():
   page.goto(base,wait_until='load',timeout=90000);page.wait_for_function("!document.getElementById('status')",timeout=90000);page.wait_for_timeout(1200)
  def tap(x,y,wait=1000):page.touchscreen.tap(x,y);page.wait_for_timeout(wait)
  def snap(name):page.screenshot(path=str(out/(name+'.png')))
  def saved():
   return page.evaluate('''async()=>{for(const info of await indexedDB.databases()){const db=await new Promise((ok,no)=>{let r=indexedDB.open(info.name);r.onsuccess=()=>ok(r.result);r.onerror=no});for(const st of db.objectStoreNames){let tx=db.transaction(st);let store=tx.objectStore(st);let keys=await new Promise((ok,no)=>{let r=store.getAllKeys();r.onsuccess=()=>ok(r.result);r.onerror=no});let key=keys.find(k=>String(k).endsWith('painted_worlds_v01.json'));if(key){let val=await new Promise((ok,no)=>{let r=store.get(key);r.onsuccess=()=>ok(r.result);r.onerror=no});db.close();return {name:info.name,store:st,key,data:JSON.parse(new TextDecoder().decode(val.contents))}}}db.close()}return null}''')
  start();tap(810,279,6000);page.wait_for_function('document.querySelector("canvas")!==null');page.wait_for_timeout(1500)
  initial=saved();assert initial, 'No persisted normal starting save';print('save located',initial['key'],flush=True)
  fixture=initial['data'];fixture.update(scene='album',inventory=['letter','glass','old_photo'],archived=['key','card','moon_seal','photo_left','photo_right'],flags=['complete','painting_ready','studio_open','pigment_seen','album_half','portrait_seen','combined:old_photo'],sequence=[],journal=[],mechanisms={})
  page.evaluate('''async(s)=>{const db=await new Promise((ok,no)=>{let r=indexedDB.open(s.name);r.onsuccess=()=>ok(r.result);r.onerror=no});await new Promise((ok,no)=>{let tx=db.transaction(s.store,'readwrite');let store=tx.objectStore(s.store);let r=store.get(s.key);r.onsuccess=()=>{let v=r.result;v.contents=new TextEncoder().encode(JSON.stringify(s.data));v.timestamp=new Date();store.put(v,s.key)};tx.oncomplete=ok;tx.onerror=no});db.close()}''',{'name':initial['name'],'store':initial['store'],'key':initial['key'],'data':fixture})
  start();tap(810,335,5500);snap('mara-waiting');assert saved()['data']['scene']=='album'
  tap(42,520,800);tap(140+97+170*2,85+120,800);tap(798,270,2700);snap('mara-photo-dialogue');assert 'photo_shown' in saved()['data']['flags'];assert 'mara_album_departed' not in saved()['data']['flags']
  tap(850,505,7500);assert saved()['data']['scene']=='florist' and 'mara_album_departed' in saved()['data']['flags'];snap('flower-shop')
  tap(100,447,7500);assert saved()['data']['scene']=='album';snap('mara-departed')
  def diff(a,b,region):
   aa=Image.open(out/(a+'.png')).convert('RGB').crop(region);bb=Image.open(out/(b+'.png')).convert('RGB').crop(region)
   return sum(ImageStat.Stat(ImageChops.difference(aa,bb)).mean)
  assert diff('mara-waiting','mara-departed',(740,140,858,408))>25, 'Mara sprite remains visible'
  tap(798,270,1500);snap('empty-door-no-dialogue');assert diff('mara-departed','empty-door-no-dialogue',(740,140,858,408))<7
  start();tap(810,335,5000);snap('mara-departed-reload');assert 'mara_album_departed' in saved()['data']['flags'];assert diff('mara-departed','mara-departed-reload',(740,140,858,408))<7
  assert not errors,errors;print('PASS real browser: Mara talks, returns to counter, empty room on revisit and reload, no ghost interaction',flush=True)
  b.close()
finally:srv.shutdown()
