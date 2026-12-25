"""Actual Chromium HTTP/canvas smoke: cold, warm, old stuck save, missing clue and one-room exit.
No user saves used. PW_WEB_DIR points at the candidate build.
"""
from pathlib import Path
import os,threading,http.server,sys,collections
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ["PW_WEB_DIR"]).resolve()
requests=collections.Counter()
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
 def log_message(self,*a):pass
 def do_GET(self):
  requests[self.path.split("?")[0]]+=1
  super().do_GET()
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),Handler)
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{srv.server_port}/"
READ="""async()=>{for(const info of await indexedDB.databases()){const db=await new Promise((ok,no)=>{let r=indexedDB.open(info.name);r.onsuccess=()=>ok(r.result);r.onerror=no});for(const st of db.objectStoreNames){let store=db.transaction(st).objectStore(st);let keys=await new Promise((ok,no)=>{let r=store.getAllKeys();r.onsuccess=()=>ok(r.result);r.onerror=no});let key=keys.find(k=>String(k).endsWith('painted_worlds_v01.json'));if(key){let val=await new Promise((ok,no)=>{let r=store.get(key);r.onsuccess=()=>ok(r.result);r.onerror=no});db.close();return {name:info.name,store:st,key,data:JSON.parse(new TextDecoder().decode(val.contents))}}}db.close()}return null}"""
WRITE="""async(s)=>{const db=await new Promise((ok,no)=>{let r=indexedDB.open(s.name);r.onsuccess=()=>ok(r.result);r.onerror=no});await new Promise((ok,no)=>{let tx=db.transaction(s.store,'readwrite');let store=tx.objectStore(s.store);let r=store.get(s.key);r.onsuccess=()=>{let v=r.result;v.contents=new TextEncoder().encode(JSON.stringify(s.data));v.timestamp=new Date();store.put(v,s.key)};tx.oncomplete=ok;tx.onerror=no});db.close()}"""
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get("QA_CHROMIUM") or None,headless=True,args=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-webgl","--ignore-gpu-blocklist"])
  ctx=browser.new_context(viewport={"width":844,"height":390},has_touch=True,is_mobile=True)
  page=ctx.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  def load():
   page.goto(url+"?v=132",wait_until="load",timeout=120000)
   page.wait_for_function("!document.getElementById('status')",timeout=120000)
   page.wait_for_timeout(900)
  load()
  page.wait_for_function("window.PWResourceCache && PWResourceCache.ready(pwCacheConfig)",timeout=30000)
  page.wait_for_timeout(1500)
  assert requests["/painted-v020.wasm"]>=1 and any(k.startswith("/chunks/") for k in requests),requests
  print("PASS cold real browser and durable pack/engine cache",flush=True)
  requests.clear();load()
  assert not any(k.startswith("/chunks/") or k.endswith(".pck") or k.endswith(".wasm") for k in requests),requests
  print("PASS warm real browser downloads zero game pack/engine bytes",flush=True)
  s=min(844/1000,390/560);W=844/s;H=390/s;ox=(W-1000)/2;oy=(H-560)/2
  def tap(x,y,wait=800,world=True):
   if world:x+=ox;y+=oy
   page.touchscreen.tap(x*s,y*s);page.wait_for_timeout(wait)
  tx=min(max(W*.67,16),W-360);ty=max(12,(H-328)/2)
  tap(tx+170,ty+163,6500,False);initial=page.evaluate(READ);assert initial,"no normal save created"
  f=initial["data"].copy();f.update(rules_version="1.3.1",scene="c1_truth",inventory=["letter","old_photo","dry_notice","flat_driver"],archived=["matchbox","wet_notice","blotter"],flags=["prologue_complete","c1_curtain_open","c1_words_found","c1_lamp_lit","c1_rain_letter","c1_notice_dried","c1_timetable_proven","c1_photo_matched","chapter_title_seen:prologue","chapter_title_seen:chapter_1"],sequence=[],journal=[],mechanisms={},puzzle_progress={})
  page.evaluate(WRITE,{**initial,"data":f});load()
  tap(tx+170,ty+219,1600,False)
  def state():return page.evaluate(READ)["data"]
  def scene(id):
   for _ in range(20):
    if state()["scene"]==id:return
    page.wait_for_timeout(300)
   raise AssertionError((id,state()["scene"]))
  def flag(id):
   for _ in range(20):
    if id in state()["flags"]:return
    page.wait_for_timeout(300)
   raise AssertionError((id,state()["scene"],state()["flags"]))
  def panel(x,y):
   k=min(1.,(W-14)/970,(H-14)/526);tap((W-970*k)/2+x*k,(H-526*k)/2+y*k,700,False)
  scene("c1_hiddenroom")
  tap(850,505);assert "c1_truth_proven" not in state()["flags"]
  tap(105,448,4400);scene("c1_rainhall")
  tap(642,490,1000);flag("c1_rain_print");tap(850,505,4400);scene("c1_hiddenroom")
  tap(850,505)
  panel(185,116);panel(805,114);panel(520,355)
  panel(185,304);panel(520,236);panel(805,355)
  panel(864,498);flag("c1_truth_proven");scene("c1_hiddenroom")
  assert "hospital_notice" not in state()["inventory"]
  tap(642,355,1400);flag("hospital_notice_taken");tap(850,505,4400);scene("c1_farewell")
  assert not errors,errors
  print("PASS actual old stuck save, collect only missing clue, solve in same room, explicit pickup & exit",flush=True)
  browser.close()
finally:srv.shutdown()
