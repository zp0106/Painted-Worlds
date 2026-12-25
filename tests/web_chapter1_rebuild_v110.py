"""Full V1.1 rebuilt eight distinct puzzles using genuine pointer interactions and V1.0.3 save migration."""
from pathlib import Path
import os,threading,http.server,sys
from playwright.sync_api import sync_playwright
from PIL import Image,ImageStat,ImageChops
OLD=Path(os.environ['PW_LEGACY_DIR']).resolve();NEW=Path(os.environ['PW_WEB_DIR']).resolve();OUT=Path(os.environ['QA_OUT']).resolve();OUT.mkdir(parents=True,exist_ok=True)
active=OLD
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(active),**kw)
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{srv.server_port}/'
INIT='''(()=>{window.__music=[];const start=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){let d=this.buffer?.duration||0;let r=start.apply(this,a);if(this.loop&&d>120)window.__music.push({d,ctx:this.context,node:this});return r}})()'''
READ='''async()=>{for(const info of await indexedDB.databases()){const db=await new Promise((ok,no)=>{let r=indexedDB.open(info.name);r.onsuccess=()=>ok(r.result);r.onerror=no});for(const st of db.objectStoreNames){let store=db.transaction(st).objectStore(st);let keys=await new Promise((ok,no)=>{let r=store.getAllKeys();r.onsuccess=()=>ok(r.result);r.onerror=no});let key=keys.find(k=>String(k).endsWith('painted_worlds_v01.json'));if(key){let val=await new Promise((ok,no)=>{let r=store.get(key);r.onsuccess=()=>ok(r.result);r.onerror=no});db.close();return {name:info.name,store:st,key,data:JSON.parse(new TextDecoder().decode(val.contents))}}}db.close()}return null}'''
WRITE='''async(s)=>{const db=await new Promise((ok,no)=>{let r=indexedDB.open(s.name);r.onsuccess=()=>ok(r.result);r.onerror=no});await new Promise((ok,no)=>{let tx=db.transaction(s.store,'readwrite');let store=tx.objectStore(s.store);let r=store.get(s.key);r.onsuccess=()=>{let v=r.result;v.contents=new TextEncoder().encode(JSON.stringify(s.data));v.timestamp=new Date();store.put(v,s.key)};tx.oncomplete=ok;tx.onerror=no});db.close()}'''
def run(name,w,h,mobile):
 global active;active=OLD
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ['QA_CHROMIUM'],headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
  ctx=browser.new_context(viewport={'width':w,'height':h},has_touch=mobile,is_mobile=mobile);ctx.add_init_script(INIT)
  page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  s=min(w/1000,h/560);W=w/s;H=h/s;ox=(W-1000)/2;oy=(H-560)/2
  factor=1.05 if mobile else 1.10
  def start(variant=''):
   page.goto(url+variant,wait_until='load',timeout=90000);page.wait_for_function("!document.getElementById('status')",timeout=90000);page.wait_for_timeout(1000)
  def tap(x,y,wait=700,world=True):
   if world:x+=ox;y+=oy
   (page.touchscreen.tap if mobile else page.mouse.click)(x*s,y*s);page.wait_for_timeout(int(wait*factor))
  def snap(n):page.screenshot(path=str(OUT/(name+'-'+n+'.png')))
  def state():
   v=page.evaluate(READ);return v['data'] if v else {}
  def expect_scene(id):
   assert state().get('scene')==id,(name,'scene',id,state().get('scene'));snap(id);print(name,id,flush=True)
  def flag(v):assert v in state().get('flags',[]),(name,'missing flag',v,state().get('scene'))
  def go(x,y,scene):tap(x,y,4200);expect_scene(scene)
  tx=min(max(W*.67,16),W-360);ty=max(12,(H-328)/2)
  def title_continue():tap(tx+170,ty+219,1600,False)
  def open_bag():tap(42,H-40,600,False)
  dx=(W-720)/2;dy=(H-390)/2;mx=(W-660)/2;my=(H-470)/2
  def card_x(i):return dx+(87+135*i if len(state()['inventory'])==5 else 97+170*i)
  def choose(i):open_bag();tap(card_x(i),dy+120,700,False)
  def inspect(i):open_bag();tap(card_x(i),dy+174,700,False);snap('inspect-'+str(i));tap(mx+562,my+421,700,False);tap(dx+610,dy+354,700,False)
  def combine_envelope():
   open_bag();tap(dx+377,dy+28,700,False)
   cx=(W-720)/2;cy=(H-430)/2
   tap(cx+82+136*3,cy+94,700,False);tap(cx+82+136*4,cy+94,700,False)
   tap(cx+360,cy+350,1700,False);assert 'opened_envelope' in state()['inventory'];snap('envelope-opened')
   tap(cx+615,cy+400,700,False);tap(dx+610,dy+354,700,False)
  start();tap(tx+170,ty+163,7000,False);initial=page.evaluate(READ);assert initial,'old save not created'
  f=initial['data'];f.update(scene='c1_kitchen',inventory=['letter','glass','old_photo'],archived=['key','card','moon_seal','photo_left','photo_right','repair_key','lamp_lens','brass_ring','mirror_plate','optical_reflector'],flags=['complete','painting_ready','studio_open','pigment_seen','photo_shown','mara_album_departed','prologue_complete','c1_entry_tracks','c1_fork_tracks','c1_fork_proven','c1_wind_free','c1_bridge_fixed','c1_path_proven','c1_house_found','c1_porch_coats','c1_porch_entered','c1_photo_matched','c1_part1_complete','chapter_title_seen:prologue','chapter_title_seen:chapter_1'],sequence=[],journal=[],mechanisms={})
  page.evaluate(WRITE,{'name':initial['name'],'store':initial['store'],'key':initial['key'],'data':f})
  active=NEW;target=os.environ.get('PW_TARGET_STEM','painted-v112');start('?v='+target.rsplit('-',1)[-1]);assert target+'.pck' in page.content();title_continue();expect_scene('c1_kitchen')
  if target in ('painted-v111','painted-v112'):
   go(108,447,'c1_porch');flag('c1_porch_departed');snap('porch-empty');go(108,447,'c1_house');tap(350,295);flag('c1_house_window');tap(490,441);flag('c1_house_shoes');go(510,320,'c1_porch');go(850,505,'c1_kitchen')
  page.wait_for_function('window.__music.some(x=>x.d>230&&x.d<245&&x.ctx.state==="running")',timeout=20000)
  def panel(x,y,w,h,cap=True,wait=700):
   k=min(W/w,H/h)
   if cap:k=min(k,1.)
   # 1112 panel deliberately reserves a 14-unit safe border.
   if w==930:k=min(1.,(W-14)/w,(H-14)/h)
   tap((W-w*k)/2+x*k,(H-h*k)/2+y*k,wait,False)
  def check_progress(id,key,value):
   data={}
   for attempt in range(16):
    data=state().get('puzzle_progress',{}).get(id,{})
    if data.get(key)==value:return
    page.wait_for_timeout(250)
   snap('unexpected-'+id+'-'+key);assert data.get(key)==value,(id,key,data,value)
  def completed(id):
   for _ in range(18):
    if 'puzzle_complete:'+id in state().get('flags',[]):return
    page.wait_for_timeout(250)
   snap('unexpected-'+id+'-completion');flag('puzzle_complete:'+id)
  def explore_living_window():
   go(850,505,'c1_living');tap(350 if target=='painted-v112' else 430,300,800);flag('c1_husband_waiting')
   if target=='painted-v112':
    go(690,190,'c1_window');tap(710,250);assert state()['scene']=='c1_window' and 'c1_window_clear' not in state()['flags'];snap('fogged-window')
    tap(480,195,1000);flag('c1_window_view');snap('cleared-window')
    go(710,250,'c1_pantry');snap('pantry-visible-return');go(178,250,'c1_window');snap('returned-clear-window')
    go(108,447,'c1_living');snap('returned-clear-living');go(690,190,'c1_window')
   else:
    go(850,505,'c1_window')
    if target=='painted-v111':
     tap(699,259);tap(850,505);assert state()['scene']=='c1_window' and 'c1_window_clear' not in state()['flags'];snap('fogged-window')
    tap(495,194,1000);flag('c1_window_view');snap('cleared-window')
  def solve_postmark():
   go(710 if target=='painted-v112' else 850,250 if target=='painted-v112' else 505,'c1_pantry');tap(468,350);snap('puzzle-postmark-initial')
   coords=[(157,190),(307,190),(157,340),(307,340)]
   def piece(i):panel(*coords[i],930,500)
   for a,b,expected in [(0,1,[0,2,3,1]),(1,3,[0,1,3,2]),(2,3,[0,1,2,3])]:
    piece(a);piece(b);check_progress('postmark','pieces',expected)
   for i,times,direction in [(0,1,'l')]:
    piece(i)
    for _ in range(times):panel(788 if direction=='r' else 569,333,930,500)
    piece(i)
   check_progress('postmark','turns',[0,0,0,0]);snap('puzzle-postmark-complete')
   panel(681,447,930,500,True,700);completed('postmark')
  def solve_ledger():
   go(850,505,'c1_desk');tap(720,170);snap('puzzle-ledger-initial')
   for r,(d,h) in enumerate(zip([0,1,2],[2,3,0])):
    panel(542+113*d,122.5+120*r,930,500);panel(538+102*h,165.5+120*r,930,500)
   check_progress('ledger','dates',[23,24,25]);check_progress('ledger','times',[19,21,7]);snap('puzzle-ledger-solved')
   panel(712,470,930,500,True,700);completed('ledger')
  def explore_yard():
   go(850,505,'c1_yard');tap(540,220,1100);flag('c1_laundry_moved');snap('cloth-cleared')
  def solve_workbench():
   go(850,505,'c1_workshop');tap(337,345);tap(535,345);snap('puzzle-workbench-initial')
   panel(89.5,149,920,490);panel(150.5,359,920,490);panel(150.5,359,920,490)
   check_progress('workbench','jaws',[1,3,2]);snap('puzzle-workbench-solved')
   panel(815,462,920,490,True,700);completed('workbench');snap('workbench-released')
  def explore_bedroom():
   go(850,505,'c1_bedroom');tap(680 if target=='painted-v112' else 780,220,1200);flag('c1_window_fixed');snap('window-open')
  def solve_rainmemory():
   go(850,505,'c1_clock');tap(260,374);tap(570,180);snap('puzzle-rainmemory-initial')
   # Actual event controls are scrambled, not printed in solution order.
   panel(800,221,1000,560,False);panel(800,317,1000,560,False);panel(800,173,1000,560,False)
   panel(917,373,1000,560,False);panel(917,373,1000,560,False);panel(800,269,1000,560,False)
   check_progress('rainmemory','hour',9);check_progress('rainmemory','events',[{'kind':'wait'},{'kind':'delivery'},{'kind':'darken'},{'kind':'stop','hour':9}])
   snap('puzzle-rainmemory-solved');panel(900,502,1000,560,False,700);completed('rainmemory')
   tap(850,505,1000);flag('c1_part2_complete');snap('stage2-complete')
  for solve in [explore_living_window,solve_postmark,solve_ledger,explore_yard,solve_workbench,explore_bedroom,solve_rainmemory]:
   solve();print(name,solve.__name__,'PASS',flush=True)
  assert state()['inventory']==['letter','glass','old_photo'] and state()['scene']=='c1_clock'
  assert not errors,errors
  starts=page.evaluate('window.__music.filter(x=>x.d>230&&x.d<245).length');assert starts==1,starts
  start('?v='+target.rsplit('-',1)[-1]);title_continue();flag('c1_part2_complete');assert state()['scene']=='c1_clock';snap('resumed')
  page.evaluate('navigator.serviceWorker.ready');page.wait_for_timeout(900);ctx.set_offline(True);start('?v='+target.rsplit('-',1)[-1]);title_continue();flag('c1_part2_complete')
  print(name,'PASS old checkpoint + four varied puzzles and four exploration beats + original music + save reload + offline',flush=True);browser.close()
try:
 for args in [('phone',844,390,True),('desktop',1280,800,False)]:
  if len(sys.argv)==1 or args[0]==sys.argv[1]:run(*args)
finally:srv.shutdown()
