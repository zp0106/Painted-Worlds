from pathlib import Path
import sys
import http.server, threading, os, time
from functools import partial
from playwright.sync_api import sync_playwright
from PIL import Image,ImageStat
ROOT=Path(__file__).resolve().parents[2];WEB=Path(os.environ.get('PW_WEB_DIR', ROOT/'painted-worlds-v093-web'))
OUT=Path(os.environ.get('QA_OUT', '/tmp'));OUT.mkdir(parents=True,exist_ok=True)
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(WEB)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
def play(w,h,name,mobile=False):
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get('QA_CHROMIUM',p.chromium.executable_path),headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
  page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1,has_touch=mobile,is_mobile=mobile)
  errors=[];media=[];page.on('response',lambda r:media.append((r.url,r.status)) if 'prologue.ogg' in r.url else None);page.on('pageerror',lambda e:errors.append(str(e)));page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  page.add_init_script("""(() => {
 window.__audioStarts=[];if(!window.AudioBufferSourceNode)return;
 const start=AudioBufferSourceNode.prototype.start;
 AudioBufferSourceNode.prototype.start=function(...args){const d=this.buffer?.duration||0;const r=start.apply(this,args);window.__audioStarts.push({d,loop:this.loop,ctx:this.context});return r;};
 })();""")
  page.goto(f'http://127.0.0.1:{srv.server_port}/',wait_until='load',timeout=90000)
  page.wait_for_function("!document.getElementById('status')",timeout=90000)
  page.wait_for_timeout(800)
  def snap(n):
   if not os.environ.get('PW_FAST') or n in ['start','letter-on-desk','inn','album','studio','combination-revealed','combination-wrong','painting','threshold','frame-back','frame-open','desk','florist','lane','tools','optics','studies','crossing','lamp-before','lamp-lit','portal','cross-before','end','reload-title','resumed-ending','offline-title','offline-ending']:page.screenshot(path=f'{OUT}/pw093-{name}-{n}.png')
  snap('start')
  scale=min(w/1000,h/560);W=w/scale;H=h/scale;zoom=min(W/1000,H/560);ox=(W-1000*zoom)/2;oy=(H-560*zoom)/2
  def tap(x,y,wait=400,world=True):
   if world:x=x*zoom+ox;y=y*zoom+oy
   (page.touchscreen.tap if mobile else page.mouse.click)(x*scale,y*scale)
   page.wait_for_timeout(int(wait*(1.7 if name in ("wide-phone","desktop") else 1.2)))
  # Dock stays as a single safe bottom-left control; modal calls never obscure a puzzle.
  bagx=12;bagy=H-68
  dx=(W-720)/2;dy=(H-390)/2
  def bag():
   tap(bagx+30,bagy+28,500,False);snap('bag')
  def item(i):
   bag();tap(dx+97+170*i,dy+120,500,False)
  def transition(x,y,wait=4300):
   tap(x,y,wait)
  # Title starts in a new game; first time continue is disabled.
  tx=min(max(W*.67,16),W-360);ty=max(12,(H-328)/2)
  tap(tx+170,ty+163,5800,False);snap('station')
  item(0);tap(185,282,1800);snap('letter-on-desk')
  tap(760,290,1000);snap('transition-station-inn')
  # New reusable transition shows narrative before the destination. Tap Continue.
  tap(W/2,H*.67+21,1100,False);snap('inn')
  tap(535,250);snap('mara-talking');tap(535,250);transition(850,290,4300)
  tap(215,216);tap(480,270,3000);snap('cabinet');transition(850,505,4700)
  item(2);tap(185,190,1800);snap('street')
  item(1);transition(600,370,5800);snap('studio')
  tap(280,220);tap(180,450,500);snap('blocked-blue')
  # Inspect the card independently. There must be no contextual recipe button.
  bag();tap(dx+97+170*2,dy+174,500,False)
  mx=(W-660)/2;my=(H-470)/2
  tap(mx+92,my+421,750,False);snap('card-back-no-tool-hint')
  tap(mx+562,my+421,700,False)
  # Neutral two-slot workbench: try an unrelated pair, then a valid pair.
  tap(dx+377,dy+28,700,False);snap('combination-empty')
  cx=(W-720)/2;cy=(H-430)/2
  tap(cx+96,cy+93,450,False);tap(cx+424,cy+93,450,False)
  tap(cx+360,cy+350,600,False);snap('combination-wrong')
  # Remove letter and select blue glass; no UI hint marks it as a valid partner.
  tap(cx+96,cy+93,350,False);tap(cx+260,cy+93,350,False)
  tap(cx+360,cy+350,1700,False);snap('combination-revealed')
  a=Image.open(f'{OUT}/pw093-{name}-combination-revealed.png').convert('RGB')
  b=Image.open(f'{OUT}/pw093-{name}-combination-wrong.png').convert('RGB')
  from PIL import ImageChops
  assert sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)>0.6,(name,'neutral combination did not reveal a result')
  tap(cx+615,cy+399,700,False)
  tap(dx+610,dy+29,700,False);snap('journal')
  jx=(W-720)/2;jy=(H-430)/2
  tap(jx+609,jy+390,700,False)
  tap(dx+610,dy+354,700,False)
  # Ensure bottom part of blue plate is also directly clickable, not merely its exposed edge.
  tap(180,487);snap('blue-selected');tap(330,450);tap(474,450,900)
  bag();snap('completed-clue');tap(dx+610,dy+354,700,False)
  transition(768,250,4700);snap('painting')
  art=Image.open(f'{OUT}/pw093-{name}-painting.png').convert('RGB')
  for x in (int(w*.035),int(w*.965)):
   region=art.crop((x,int(h*.18),x+5,int(h*.72)))
   assert sum(ImageStat.Stat(region).stddev)>10, (name,'painting still blank at edge',x)
  # Compare several distinctive patches from the original painting (moon, tree roots,
  # and roof) at their un-cropped world coordinates, not the viewport's center.
  ref=Image.open(ROOT/'painted-worlds-v093'/'art'/'painting.jpg').convert('RGB')
  for px,py in [(731,69),(213,509),(552,304)]:
   v=ImageStat.Stat(ref.crop((px-10,py-10,px+10,py+10))).mean
   ax=(px*zoom+ox)*scale;ay=(py*zoom+oy)*scale;rr=max(3,int(10*zoom*scale))
   actual=ImageStat.Stat(art.crop((int(ax)-rr,int(ay)-rr,int(ax)+rr,int(ay)+rr))).mean
   assert sum(abs(a-b) for a,b in zip(actual,v))<80,(name,'original picture crop mismatch',px,py,actual,v)
  print(name,'full original picture patches match',flush=True)
  transition(610,330,4700);snap('threshold')
  tap(682,247);tap(312,308);transition(850,505,4700);snap('frame-back')
  tap(180,220);tap(419,240)
  for _ in range(3):tap(570,240)
  for _ in range(2):tap(721,240)
  tap(585,398,2100);snap('frame-open');transition(850,505,4700);snap('desk')
  tap(230,210)
  def inspect_front(i):
   bag();tap(dx+97+170*i,dy+174,600,False)
   tap(mx+562,my+421,600,False)
   tap(dx+610,dy+354,600,False)
  def combine_two(i,j):
   bag();tap(dx+377,dy+28,600,False)
   tap(cx+96+164*i,cy+93,500,False);tap(cx+96+164*j,cy+93,500,False)
   tap(cx+360,cy+350,1800,False);snap('new-combination-'+str(i)+str(j))
   tap(cx+615,cy+399,600,False);tap(dx+610,dy+354,600,False)
  inspect_front(0);inspect_front(2);combine_two(0,2)
  tap(700,315);transition(850,505,4700);snap('album')
  item(2);tap(320,325,1900);combine_two(2,3)
  item(2);tap(798,270,1500);transition(850,505,4700);snap('florist')
  tap(225,211);item(2);tap(225,211,1100);tap(690,144);bag();tap(dx+97+170*2,dy+174,600,False);tap(mx+92,my+421,750,False);tap(mx+562,my+421,600,False);tap(dx+610,dy+354,600,False);tap(722,345,1900)
  transition(850,505,4700);snap('lamp')
  item(3);tap(267,352,3500)
  item(3);tap(591,145,2700)
  tap(873,210);tap(564,341);tap(564,341)
  snap('lamp-before');tap(563,398,1300);snap('lamp-lit')
  transition(850,505,4700);snap('lane')
  tap(225,112);item(1);tap(220,220,1500);snap('relief-revealed')
  tap(523,276);tap(679,276,1900);transition(850,505,4700);snap('tools')
  tap(245,295);tap(712,380,1900)
  # 5 active items: neutral compact row (letter, glass, photo, ring, plate).
  bag();tap(dx+377,dy+28,650,False);snap('five-item-bench')
  tap(cx+82+136*3,cy+93,450,False);tap(cx+82+136*4,cy+93,450,False)
  tap(cx+360,cy+350,1800,False);snap('reflector-combined')
  tap(cx+615,cy+399,700,False);tap(dx+610,dy+354,700,False)
  transition(850,505,4700);snap('optics')
  tap(180,170);item(3);tap(466,251,1500);tap(645,335);tap(850,349,1400)
  transition(850,505,4700);snap('studies')
  tap(270,220);tap(730,220);tap(272,380);transition(725,380,4700);snap('portal')
  item(3);tap(581,253,1800);transition(850,505,4700);snap('crossing')
  tap(501,220);tap(500,435);snap('cross-before');tap(850,505,1300);snap('end')
  # Actual end checkpoint appears dark over center.
  rect=(int(w*.32),int(h*.35),int(w*.68),int(h*.65))
  bef=ImageStat.Stat(Image.open(f'{OUT}/pw093-{name}-cross-before.png').convert('L').crop(rect)).mean[0]
  aft=ImageStat.Stat(Image.open(f'{OUT}/pw093-{name}-end.png').convert('L').crop(rect)).mean[0]
  print(name,'18-mirror checkpoint before/after',bef,aft,'errors',errors,flush=True)
  assert aft<bef*.8,(name,bef,aft)
  assert not media, (name,'music unexpectedly relies on a standalone HTTP request',media)
  print(name,'audio playback nodes',page.evaluate("window.__audioStarts.map(x=>({d:x.d,loop:x.loop,state:x.ctx.state}))"),flush=True)
  assert page.evaluate("window.__audioStarts.some(x=>x.d>120 && x.loop && x.ctx.state==='running')"), (name,'original looping music did not start')
  assert not [e for e in errors if 'WebGL' not in e and 'favicon' not in e and 'AudioContext' not in e],errors
  page.reload(wait_until='load');page.wait_for_timeout(4500);snap('reload-title')
  tap(tx+170,ty+219,1500,False);snap('resumed-ending')
  assert sum(ImageStat.Stat(ImageChops.difference(Image.open(f'{OUT}/pw093-{name}-reload-title.png').convert('RGB'),Image.open(f'{OUT}/pw093-{name}-resumed-ending.png').convert('RGB'))).mean)>4
  # The second visit populates immutable resources. Verify offline reload.
  page.evaluate("navigator.serviceWorker.ready")
  page.context.set_offline(True)
  page.reload(wait_until='load');page.wait_for_timeout(4200);snap('offline-title')
  tap(tx+170,ty+219,1500,False);snap('offline-ending')
  assert page.locator('canvas').is_visible()
  page.context.set_offline(False)
  # No black side strips.
  im=Image.open(f'{OUT}/pw093-{name}-start.png').convert('RGB')
  for x in (3,w-4):
   v=ImageStat.Stat(im.crop((x,h//3,x+3,h//3*2))).mean
   assert sum(v)>35,(name,x,v)
  print(name,'verified no blank sides and reload',flush=True);browser.close()
try:
 for w,h,name,mobile in [(844,390,'phone',True),(1536,559,'wide-phone',True),(1280,800,'desktop',False)]:
  if len(sys.argv)==1 or sys.argv[1]==name:play(w,h,name,mobile)
finally:srv.shutdown()
