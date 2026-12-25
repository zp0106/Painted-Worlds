"""Actual V0.9.3/V1.0 -> V1.0.1 same-origin save upgrade, chapter-one real clicks and audio.
The old completed checkpoint is a fixture of the actual V0.9.3 save format; no claim
of re-playing the prologue from zero in this particular focused test.
"""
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
  factor=1.30 if mobile else 1.60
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
  def go(x,y,scene):tap(x,y,5000);expect_scene(scene)
  tx=min(max(W*.67,16),W-360);ty=max(12,(H-328)/2)
  def title_continue():tap(tx+170,ty+219,1600,False)
  def open_bag():tap(42,H-40,600,False)
  dx=(W-720)/2;dy=(H-390)/2;mx=(W-660)/2;my=(H-470)/2
  def card_x(i):return dx+(87+135*i if len(state()['inventory'])==5 else 97+170*i)
  def choose(i):open_bag();tap(card_x(i),dy+120,700,False)
  def inspect(i):open_bag();tap(card_x(i),dy+174,700,False);snap('inspect-'+str(i));tap(mx+562,my+421,700,False);tap(dx+610,dy+354,700,False)
  def combine_rope_hook():
   open_bag();tap(dx+377,dy+28,700,False)
   cx=(W-720)/2;cy=(H-430)/2
   tap(cx+82+136*3,cy+94,700,False);tap(cx+82+136*4,cy+94,700,False)
   tap(cx+360,cy+350,1700,False);assert 'mill_pull' in state()['inventory'];snap('rope-hook-combined')
   tap(cx+615,cy+400,700,False);tap(dx+610,dy+354,700,False)
  start();tap(tx+170,ty+163,5800,False);initial=page.evaluate(READ);assert initial,'old save not created'
  # A completed previous-version checkpoint uses prior schema and objects, never fabricated future flags.
  f=initial['data'];f.update(scene='crossing',inventory=['letter','glass','old_photo'],archived=['key','card','moon_seal','photo_left','photo_right','repair_key','lamp_lens','brass_ring','mirror_plate','optical_reflector'],flags=['complete','painting_ready','studio_open','pigment_seen','photo_shown','mara_album_departed','cross_voice_seen','cross_mark_seen','prologue_complete'],sequence=[],journal=[],mechanisms={});page.evaluate(WRITE,{'name':initial['name'],'store':initial['store'],'key':initial['key'],'data':f})
  replay_only=bool(os.environ.get('PW_LEGACY_REPLAY'));notice_only=bool(os.environ.get('PW_NOTICE_ONLY'))
  if notice_only:
   f['scene']='c1_kitchen';f['flags']+=['c1_porch_entered','c1_porch_coats','c1_table_seen','inspected:old_photo:front'];page.evaluate(WRITE,{'name':initial['name'],'store':initial['store'],'key':initial['key'],'data':f})
  if replay_only:
   f['scene']='c1_mill_inside';f['flags']+=['c1_wind_free','c1_bridge_fixed','c1_photo_matched','c1_part1_complete','c1_entry_tracks','c1_fork_left','c1_fork_right','c1_fork_tracks','c1_fork_proven','c1_path_proven','c1_house_found']
   page.evaluate(WRITE,{'name':initial['name'],'store':initial['store'],'key':initial['key'],'data':f})
  active=NEW;start('?v=102');assert os.environ.get('PW_EXPECT_PACK','painted-v102.pck') in page.content();title_continue()
  if replay_only:
   expect_scene('c1_mill_inside');flag('c1_part1_complete');flag('c1_wind_free');snap('legacy-before')
   tap(870,505,1800);flag('c1_replay_active');snap('legacy-replay')
   tap(264,320);tap(692,230,2400);tap(432,336,2400);tap(620,280)
   assert 'mill_rope_item' in state()['inventory'] and 'mill_hook' in state()['inventory']
   inspect(3);inspect(4);combine_rope_hook();choose(3);tap(620,280,2400)
   flag('c1_wind_free');flag('c1_part1_complete');assert 'c1_replay_active' not in state()['flags'] and 'mill_pull' not in state()['inventory'];snap('legacy-repaired')
   assert state()['inventory']==['letter','glass','old_photo'];start('?v=102');title_continue();flag('c1_part1_complete');flag('c1_wind_free');assert state()['scene']=='c1_mill_inside';assert 'c1_replay_active' not in state()['flags'];assert not errors,errors
   print(name,'PASS real browser old solved save optional windmill repair and preservation after reload',flush=True);browser.close();return
  if notice_only:
   expect_scene('c1_kitchen');tap(391,278);tap(790,330);choose(2);tap(486,345,2200);flag('c1_photo_matched');snap('notice-fit');assert not errors,errors;print(name,'PASS final notice layout and unchanged photo interaction',flush=True);browser.close();return
  expect_scene('crossing');assert state()['inventory']==['letter','glass','old_photo']
  page.wait_for_function('window.__music.some(x=>x.d>200&&x.d<210&&x.ctx.state==="running")',timeout=20000)
  if os.environ.get('PW_CHAPTER_CARD'):
   tap(855,505,500)
   page.wait_for_function("async()=>{const info=await indexedDB.databases();for(const dbInfo of info){const db=await new Promise((ok,no)=>{const r=indexedDB.open(dbInfo.name);r.onsuccess=()=>ok(r.result);r.onerror=no});for(const n of db.objectStoreNames){const st=db.transaction(n).objectStore(n);const keys=await new Promise((ok,no)=>{const r=st.getAllKeys();r.onsuccess=()=>ok(r.result);r.onerror=no});const k=keys.find(x=>String(x).endsWith('painted_worlds_v01.json'));if(k){const v=await new Promise((ok,no)=>{const r=st.get(k);r.onsuccess=()=>ok(r.result);r.onerror=no});db.close();return JSON.parse(new TextDecoder().decode(v.contents)).flags.includes('chapter_title_seen:chapter_1')}}db.close()}return false}",timeout=20000)
   # Capture successive rendered frames; a durable save flag may precede the
   # first painted frame, especially under concurrent headless browser load.
   for card_frame in range(8):
    page.wait_for_timeout(450);snap('chapter1-card-'+str(card_frame))
   page.wait_for_timeout(2200);expect_scene('c1_entry')
   if os.environ.get('PW_CHAPTER_CARD_ONLY'):
    flag('chapter_title_seen:chapter_1');assert not errors,errors;print(name,'PASS first chapter title flag and entry',flush=True);browser.close();return
  else:go(855,505,'c1_entry')
  page.wait_for_function('window.__music.some(x=>x.d>230&&x.d<245&&x.ctx.state==="running")',timeout=15000)
  print(name,'chapter music started',page.evaluate('window.__music.map(x=>({d:x.d,state:x.ctx.state}))'),flush=True)
  if name=='wide' and os.environ.get('PW_WIDE_SMOKE'):
   im=Image.open(OUT/(name+'-c1_entry.png')).convert('RGB')
   for x in (3,w-6):
    assert sum(ImageStat.Stat(im.crop((x,h//3,x+3,h*2//3))).stddev)>10, 'blank edge'
   assert not errors,errors
   print(name,'PASS old save chapter entry, panoramic side art and correct looping music',flush=True);browser.close();return
  tap(850,505);assert state()['scene']=='c1_entry'
  tap(105,195);tap(466,390);go(850,505,'c1_fork')
  tap(560,300);assert state()['scene']=='c1_fork'
  tap(180,300);tap(820,335);tap(505,420);tap(315,385);assert state()['scene']=='c1_fork';tap(650,390);assert state()['scene']=='c1_fork';go(560,300,'c1_mill')
  tap(566,182);tap(412,355);tap(490,380);tap(850,505);assert state()['scene']=='c1_mill'
  go(560,350,'c1_mill_inside');tap(264,320);tap(692,230,2400);tap(432,336,2400)
  assert 'mill_rope_item' in state()['inventory'] and 'mill_hook' in state()['inventory']
  tap(620,280);inspect(3);inspect(4);combine_rope_hook();choose(3);tap(620,280,2400)
  flag('c1_wind_free');assert 'mill_pull' not in state()['inventory'];snap('mill-inside-fixed')
  go(876,310,'c1_mill');snap('mill-released')
  go(100,447,'c1_fork');flag('c1_wind_free');go(560,300,'c1_mill');flag('c1_wind_free')
  go(850,505,'c1_bridge');tap(520,330);tap(320,444,2400);assert 'wood_wedge' in state()['inventory']
  # Observe then use actual same bridge support, not a separate unlabeled pixel.
  choose(3);tap(520,330,1200);assert 'c1_bridge_fixed' not in state()['flags']
  choose(3);inspect(3);choose(3);tap(520,330,2600);flag('c1_bridge_fixed');assert 'wood_wedge' not in state()['inventory'];snap('bridge-fixed')
  tap(690,245);go(850,505,'c1_path');tap(245,100);tap(320,455);tap(756,225);tap(310,365);assert state()['scene']=='c1_path'
  go(538,400,'c1_house');tap(490,441);tap(738,295);go(510,320,'c1_porch')
  tap(275,220);tap(635,300);go(850,505,'c1_kitchen');tap(462,350);tap(391,278);tap(790,340);inspect(2);choose(2);tap(486,345,2600);flag('c1_photo_matched');assert 'old_photo' in state()['inventory'];snap('photo-matched')
  tap(850,505,1600);flag('c1_part1_complete');snap('stage-done')
  print(name,'music loop starts',page.evaluate('window.__music.map(x=>({d:x.d,state:x.ctx.state}))'),flush=True)
  assert page.evaluate('window.__music.filter(x=>x.d>230&&x.d<245).length')==1,(name,'music restarted between scenes')
  assert not errors,errors
  # reload at saved chapter end; the correct music starts directly, and offline remains playable.
  start('?v=102');title_continue();flag('c1_part1_complete');assert state()['scene']=='c1_kitchen';page.wait_for_function('window.__music.some(x=>x.d>230&&x.d<245&&x.ctx.state==="running")',timeout=20000);snap('resumed')
  page.evaluate('navigator.serviceWorker.ready');page.wait_for_timeout(1200);ctx.set_offline(True);start('?v=102');title_continue();flag('c1_part1_complete');page.wait_for_function('window.__music.some(x=>x.d>230&&x.d<245&&x.ctx.state==="running")',timeout=20000);snap('offline-resumed');assert state()['scene']=='c1_kitchen'
  print(name,'PASS 8 principal scenes + windmill interior, old checkpoint, backtracking, actual score, reload and offline resume',flush=True);browser.close()
try:
 for args in [('phone',844,390,True),('desktop',1280,800,False),('wide',1536,559,True)]:
  if len(sys.argv)==1 or args[0]==sys.argv[1]:run(*args)
finally:srv.shutdown()
