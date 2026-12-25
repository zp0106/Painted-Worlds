"""V1.3.1: actual touch/click, physical pickups, rotated postmark and migration of lit-lamp checkpoint."""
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
  def flag(v):
   for _ in range(20):
    if v in state().get('flags',[]):return
    page.wait_for_timeout(250)
   raise AssertionError((name,'missing flag',v,state().get('scene'),state().get('puzzle_progress',{})))
  def go(x,y,scene):tap(x,y,4200);expect_scene(scene)
  tx=min(max(W*.67,16),W-360);ty=max(12,(H-328)/2)
  def title_continue():tap(tx+170,ty+219,1600,False)
  def open_bag():tap(42,H-40,600,False)
  dx=(W-720)/2;dy=(H-390)/2;mx=(W-660)/2;my=(H-470)/2
  def card_x(i):return dx+(87+135*i if len(state()['inventory'])==5 else 97+170*i)
  def choose(i):
   if isinstance(i,str):i=state()['inventory'].index(i)
   open_bag();tap(card_x(i),dy+120,1000,False)
  def inspect(i):open_bag();tap(card_x(i),dy+174,700,False);snap('inspect-'+str(i));tap(mx+562,my+421,700,False);tap(dx+610,dy+354,700,False)
  def combine(a,b,result):
   inv=state()['inventory'];i=inv.index(a);j=inv.index(b)
   open_bag();tap(dx+377,dy+28,1000,False)
   cx=(W-720)/2;cy=(H-430)/2
   stride=136 if len(inv)==5 else 164
   first=82 if len(inv)==5 else 96
   tap(cx+first+stride*i,cy+94,900,False);tap(cx+first+stride*j,cy+94,900,False)
   tap(cx+360,cy+350,2400,False);assert result in state()['inventory'],state()['inventory'];snap('combined-'+result)
   tap(cx+615,cy+400,900,False);tap(dx+610,dy+354,900,False)
  start();tap(tx+170,ty+163,7000,False);initial=page.evaluate(READ);assert initial,'old save not created'
  if os.environ.get('PW_POLISH_ONLY')=='1':
   active=NEW
   def panel(x,y):
    k=min(1.,(W-14)/970,(H-14)/526)
    tap((W-970*k)/2+x*k,(H-526*k)/2+y*k,900,False)
   def seed(scene,items,flags):
    f=initial['data'].copy();f.update(scene=scene,inventory=items,archived=[],flags=flags,sequence=[],journal=[],mechanisms={},puzzle_progress={},rules_version='1.3')
    page.evaluate(WRITE,{'name':initial['name'],'store':initial['store'],'key':initial['key'],'data':f})
    start('?v=131');title_continue();expect_scene(scene)
   if os.environ.get('PW_TRUTH_ONLY')=='1':
    seed('c1_truth',['letter','old_photo','dry_notice','flat_driver'],['prologue_complete','c1_lamp_lit','c1_words_found','c1_rain_print','c1_rain_letter','c1_timetable_proven','c1_photo_matched','chapter_title_seen:chapter_1'])
    snap('final-truth-light')
    tap(585,320);panel(185,116);panel(805,114);panel(520,355);panel(185,304);panel(520,236);panel(805,355);panel(864,498);flag('c1_truth_proven')
    snap('final-truth-solved');assert not errors,errors
    print(name,'PASS final exact build: same illuminated desk and true evidence puzzle',flush=True);browser.close();return
   seed('cabinet',['letter'],['letter_seen','mara_spoke','chapter_title_seen:prologue'])
   tap(230,220);snap('polish-register')
   panel(670,213);panel(670,321);panel(864,498);flag('deposit');assert not set(['key','glass','card']) & set(state()['inventory']);snap('open-cabinet')
   tap(489,350,1400);flag('deposit_card_taken');tap(451,242,1400);flag('deposit_key_taken');tap(525,242,1400);flag('deposit_glass_taken');snap('cabinet-collected')
   go(850,505,'street');assert 'signs' not in state()['flags'];choose('glass');tap(185,185,1300);flag('signs');snap('street-signs')
   seed('album',['letter','photo_left'],['desk_note','chapter_title_seen:prologue'])
   choose('photo_left');tap(300,330);snap('polish-fragment-initial')
   panel(775,186);panel(686,300);snap('polish-fragment-aligned');panel(864,498);flag('photo_joined');assert 'old_photo' not in state()['inventory'];snap('album-photo-visible');tap(392,320,1500);flag('album_photo_taken');assert 'old_photo' in state()['inventory']
   seed('c1_hiddenroom',['letter','old_photo','dry_notice'],['prologue_complete','c1_curtain_open','chapter_title_seen:chapter_1'])
   tap(880,291,1500);flag('c1_matches_taken');choose('matchbox');tap(397,290,1300);flag('c1_lamp_lit');snap('polish-lamp')
   choose('dry_notice');tap(397,290,1500);flag('c1_words_found')
   snap('lit-lamp-letter-read');seed('c1_hiddenroom',['letter','old_photo','dry_notice'],['prologue_complete','c1_curtain_open','c1_lamp_lit','chapter_title_seen:chapter_1']);choose('dry_notice');tap(397,290,1500);flag('c1_words_found');snap('legacy-lamp-recovered')
   seed('c1_pantry',['letter','old_photo'],['prologue_complete','chapter_title_seen:chapter_1']);tap(460,365);
   def post(x,y):
    k=min(1.,(W-14)/930,(H-14)/500);tap((W-930*k)/2+x*k,(H-500*k)/2+y*k,700,False)
   # Initial slots are already clockwise; rotate each to the same orientation.
   for x,y in [(155,190),(155,340),(305,340)]:post(x,y);post(787,332)
   snap('postmark-90');post(680,447);flag('c1_postmark_proven');snap('postmark-accepted')
   assert not errors,errors
   print(name,'PASS polished new interactions and visual feedback',flush=True);browser.close();return
  f=initial['data'];f.update(rules_version='1.2',scene='c1_clock',inventory=['letter','glass','old_photo'],archived=['key','card','moon_seal','photo_left','photo_right','repair_key','lamp_lens','brass_ring','mirror_plate','optical_reflector'],flags=['complete','painting_ready','studio_open','pigment_seen','photo_shown','mara_album_departed','prologue_complete','c1_entry_tracks','c1_fork_tracks','c1_fork_proven','c1_wind_free','c1_bridge_fixed','c1_path_proven','c1_house_found','c1_porch_coats','c1_porch_entered','c1_photo_matched','c1_part1_complete','c1_porch_departed','c1_husband_waiting','c1_window_clear','c1_window_view','c1_postmark_proven','c1_dates_linked','c1_timetable_proven','c1_work_interrupted','c1_latch_repaired','c1_window_fixed','c1_clock_note_seen','c1_dusk_reconstructed','c1_rainmemory_proven','c1_part2_complete','puzzle_complete:rainmemory','chapter_title_seen:prologue','chapter_title_seen:chapter_1'],sequence=[],journal=[],mechanisms={})
  page.evaluate(WRITE,{'name':initial['name'],'store':initial['store'],'key':initial['key'],'data':f})
  active=NEW;start('?v=131');assert 'painted-v131.pck' in page.content();title_continue();expect_scene('c1_clock')
  def panel(x,y):
   k=min(1.,(W-14)/970,(H-14)/526)
   tap((W-970*k)/2+x*k,(H-526*k)/2+y*k,700,False)
  go(850,505,'c1_rainhall');tap(620,480);flag('c1_rain_print');tap(675,390,1400);flag('c1_rain_letter');assert 'wet_notice' in state()['inventory']
  go(850,505,'c1_hiddenroom');tap(500,200);flag('c1_curtain_open');combine('wet_notice','blotter','dry_notice');tap(880,291,1800);flag('c1_matches_taken');choose('matchbox');tap(397,290,1500);flag('c1_lamp_lit');snap('lamp-lit');choose('dry_notice');tap(560,350,1500);flag('c1_words_found');snap('letter-revealed')
  go(850,505,'c1_truth');tap(330,320);tap(585,320);snap('truth-panel')
  panel(185,116);panel(805,114);panel(520,355)
  panel(185,304);panel(520,236);panel(805,355)
  snap('truth-evidence-linked');panel(864,498);flag('puzzle_complete:truth');snap('notice');assert 'hospital_notice' not in state()['inventory'];tap(580,325,1500);flag('hospital_notice_taken')
  go(850,505,'c1_farewell');tap(350,280);flag('c1_farewell');go(850,505,'c1_returnpath')
  go(850,505,'c1_exitframe');assert 'c1_return_tracks' not in state()['flags']
  choose('flat_driver');tap(150,240,1500);flag('c1_exit_mark_seen');tap(330,373);snap('projection-initial')
  for i in range(3):panel(865,224)
  for i in range(3):panel(713,336)
  snap('projection-aligned');panel(864,498);flag('puzzle_complete:exitlight');snap('frame-open')
  go(850,505,'c1_realstudio');tap(760,220);choose('old_photo');tap(295,370,1500);flag('c1_reality_inference')
  go(850,505,'c1_realinn');choose('old_photo');tap(535,230,1500);flag('c1_mara_recognized');tap(850,505,1200)
  flag('c1_chapter_done');flag('ch2_hospital_lead');snap('chapter-one-complete')
  assert set(['letter','old_photo','hospital_notice','flat_driver'])<=set(state()['inventory']) and state()['scene']=='c1_realinn'
  assert not errors,errors
  start('?v=131');title_continue();flag('c1_chapter_done');expect_scene('c1_realinn')
  print(name,'PASS old checkpoint, actual pointer finale, save reload',flush=True)
  if False:
   # Keep current session isolated. These snapshots target new mechanisms
   # independently rather than replaying dozens of unchanged narrative transitions.
   saved=page.evaluate(READ)
   def seed(scene,items,flags):
    f=saved['data'].copy();f.update(scene=scene,inventory=items,archived=[],flags=flags,sequence=[],journal=[],mechanisms={},puzzle_progress={},rules_version='1.3')
    page.evaluate(WRITE,{'name':saved['name'],'store':saved['store'],'key':saved['key'],'data':f})
    start('?v=131');title_continue();expect_scene(scene)
   seed('cabinet',['letter'],['letter_seen','mara_spoke','chapter_title_seen:prologue'])
   tap(230,220);snap('register-initial')
   panel(670,125);panel(670,365);panel(864,498);assert 'deposit' not in state()['flags']
   panel(670,213);panel(670,321);panel(864,498);flag('deposit');snap('register-solved')
   seed('album',['letter','photo_left'],['desk_note','chapter_title_seen:prologue'])
   choose('photo_left');tap(300,330);snap('fragment-initial')
   panel(775,186);panel(686,300);snap('fragment-aligned');panel(864,498);flag('photo_joined');assert 'old_photo' in state()['inventory']
   seed('c1_path',['letter','old_photo','mill_note'],['prologue_complete','c1_inside_note','c1_entry_tracks','c1_fork_tracks','c1_wind_free','c1_bridge_fixed','chapter_title_seen:chapter_1'])
   tap(545,410);snap('trail-initial')
   panel(670,169);panel(670,409);panel(864,498);flag('c1_path_proven');go(850,505,'c1_house')
   print(name,'PASS register, photo and trail actual new interactions',flush=True)
  browser.close()
try:
 for args in [('phone',844,390,True),('desktop',1280,800,False)]:
  if len(sys.argv)==1 or args[0]==sys.argv[1]:run(*args)
finally:srv.shutdown()
