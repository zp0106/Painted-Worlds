from pathlib import Path
import http.server, threading, os, time
from functools import partial
from playwright.sync_api import sync_playwright
from PIL import Image,ImageStat
ROOT=Path(__file__).resolve().parents[2];WEB=ROOT/'painted-worlds-v06-web'
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(WEB)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
def play(w,h,name,mobile=False):
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get('QA_CHROMIUM',p.chromium.executable_path),headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
  page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1,has_touch=mobile,is_mobile=mobile)
  errors=[];media=[];page.on('response',lambda r:media.append((r.url,r.status)) if 'prologue.ogg' in r.url else None);page.on('pageerror',lambda e:errors.append(str(e)));page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  page.goto(f'http://127.0.0.1:{srv.server_port}/',wait_until='load',timeout=90000)
  page.wait_for_timeout(5500)
  def snap(n):page.screenshot(path=f'/tmp/pw06-{name}-{n}.png')
  snap('start')
  scale=min(w/1000,h/560);W=w/scale;H=h/scale;zoom=min(W/1000,H/560);ox=(W-1000*zoom)/2;oy=(H-560*zoom)/2
  def tap(x,y,wait=400,world=True):
   if world:x=x*zoom+ox;y=y*zoom+oy
   (page.touchscreen.tap if mobile else page.mouse.click)(x*scale,y*scale)
   page.wait_for_timeout(int(wait*(1.7 if name=="wide-phone" else 1.2)))
  # Dock stays as a single safe bottom-left control; modal calls never obscure a puzzle.
  bagx=12;bagy=H-68
  dx=(W-720)/2;dy=(H-390)/2
  def bag():
   tap(bagx+30,bagy+28,500,False);snap('bag')
  def item(i):
   bag();tap(dx+97+170*i,dy+120,500,False)
  item(0);tap(200,271,1800);tap(760,290,1300);snap('inn')
  tap(535,250);snap('mara-talking');tap(535,250);tap(850,290,1300)
  tap(215,216);tap(480,270,3000);snap('cabinet');tap(850,470,1400)
  item(2);tap(185,190,1800);snap('street')
  item(1);tap(600,370,2400);snap('studio')
  # Investigate required evidence first, then use the same select→target interaction.
  tap(280,220)
  tap(180,450,500);snap('blocked-blue')
  item(1) # blue glass is now selected
  bag();snap('active-card')
  tap(dx+97+170*2,dy+120,500,False) # click current card, not a retired object
  mx=(W-660)/2;my=(H-470)/2
  tap(mx+92,my+421,750,False);snap('card-back')
  tap(mx+242,my+421,500,False);snap('card-zoom')
  tap(mx+330,my+180,1700,False);snap('card-revealed') # use selected tool on the card itself
  a=Image.open(f'/tmp/pw06-{name}-card-revealed.png').convert('RGB')
  b=Image.open(f'/tmp/pw06-{name}-card-zoom.png').convert('RGB')
  from PIL import ImageChops
  assert sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)>0.6,(name,'item overlay not changed')
  tap(mx+562,my+421,700,False)
  tap(dx+610,dy+29,700,False);snap('journal')
  jx=(W-720)/2;jy=(H-430)/2
  tap(jx+609,jy+390,700,False)
  tap(dx+610,dy+354,700,False)
  # Ensure bottom part of blue plate is also directly clickable, not merely its exposed edge.
  tap(180,487);snap('blue-selected');tap(330,450);tap(474,450,900)
  bag();snap('completed-clue');tap(dx+610,dy+354,700,False)
  tap(768,250,1400);snap('painting')
  art=Image.open(f'/tmp/pw06-{name}-painting.png').convert('RGB')
  for x in (int(w*.035),int(w*.965)):
   region=art.crop((x,int(h*.18),x+5,int(h*.72)))
   assert sum(ImageStat.Stat(region).stddev)>10, (name,'painting still blank at edge',x)
  # Compare several distinctive patches from the original painting (moon, tree roots,
  # and roof) at their un-cropped world coordinates, not the viewport's center.
  ref=Image.open(ROOT/'painted-worlds-v06'/'art'/'painting.jpg').convert('RGB')
  for px,py in [(731,69),(213,509),(552,304)]:
   v=ImageStat.Stat(ref.crop((px-10,py-10,px+10,py+10))).mean
   ax=(px*zoom+ox)*scale;ay=(py*zoom+oy)*scale;rr=max(3,int(10*zoom*scale))
   actual=ImageStat.Stat(art.crop((int(ax)-rr,int(ay)-rr,int(ax)+rr,int(ay)+rr))).mean
   assert sum(abs(a-b) for a,b in zip(actual,v))<80,(name,'original picture crop mismatch',px,py,actual,v)
  print(name,'full original picture patches match',flush=True)
  tap(610,330,1100);snap('end')
  # Actual end checkpoint appears dark over center.
  rect=(int(w*.32),int(h*.35),int(w*.68),int(h*.65))
  bef=ImageStat.Stat(Image.open(f'/tmp/pw06-{name}-painting.png').convert('L').crop(rect)).mean[0]
  aft=ImageStat.Stat(Image.open(f'/tmp/pw06-{name}-end.png').convert('L').crop(rect)).mean[0]
  print(name,'checkpoint before/after',bef,aft,'errors',errors,flush=True)
  assert aft<bef*.8,(name,bef,aft)
  assert any(c==200 for _,c in media), (name,'background music did not load',media)
  assert not [e for e in errors if 'WebGL' not in e and 'favicon' not in e and 'AudioContext' not in e],errors
  page.reload(wait_until='load');page.wait_for_timeout(4500);snap('reload')
  # The second visit populates immutable resources. Verify offline reload.
  page.evaluate("navigator.serviceWorker.ready")
  page.context.set_offline(True)
  page.reload(wait_until='load');page.wait_for_timeout(4200);snap('offline')
  assert page.locator('canvas').is_visible()
  page.context.set_offline(False)
  # No black side strips.
  im=Image.open(f'/tmp/pw06-{name}-start.png').convert('RGB')
  for x in (3,w-4):
   v=ImageStat.Stat(im.crop((x,h//3,x+3,h//3*2))).mean
   assert sum(v)>35,(name,x,v)
  print(name,'verified no blank sides and reload',flush=True);browser.close()
try:
 play(844,390,'phone',True)
 play(1536,559,'wide-phone',True)
 play(1280,800,'desktop')
finally:srv.shutdown()
