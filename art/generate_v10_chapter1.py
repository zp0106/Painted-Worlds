"""First chapter: coherent vector-painted landscape and living spaces.
All 1720x560 compositions are authored once; center and side strips are real adjacent
crops in one projection, not independently smeared or stretched assets. No image model.
"""
from pathlib import Path
from PIL import Image
import math,random,subprocess,tempfile
BASE=Path(__file__).resolve().parent
# Reuse previous approved brush / anatomy helpers, not their baked scenes.
exec((BASE/'generate_v093_mara.py').read_text().split('# Inn: preserve layout')[0])
A=BASE.parent/'assets'/'margins';A.mkdir(exist_ok=True)
SKY=['#182d52','#26476b','#375c84','#547d9a','#78949d','#465b78','#8d9e9b']
WHEAT=['#644c37','#8d7138','#ad8a43','#cea14f','#d8ad60','#aa8847','#6d7160','#e2bc73','#9a733c']
EARTH=['#544b42','#70634c','#918163','#aa9775','#615a4c','#87795b']
LEAF=['#1b3634','#294b40','#3d5847','#62745a','#1e363c','#8b8b64']
WALL=['#8b7763','#ad9780','#b8a38a','#d1bc94','#6e6a60','#a08b75']
ROOF=['#624d40','#856345','#a1774e','#987c52','#594941','#b39061']

def wide_start(seed):
 start(seed);P[0]='<svg xmlns="http://www.w3.org/2000/svg" width="1720" height="560" viewBox="-360 0 1720 560">'

def speckled_polygon(d,c,pal,bounds,n=400,ang=.2):paint(d,c,pal,bounds,n,ang,(3,21),(1.1,4.5))
def glow_at(x,y,r,colour='#e9bc69',op=.35):
 global C;C+=1;g=f'halo{C}';P.append(f'<defs><radialGradient id="{g}"><stop stop-color="{colour}" stop-opacity="{op}"/><stop offset=".44" stop-color="{colour}" stop-opacity="{op*.42}"/><stop offset="1" stop-color="{colour}" stop-opacity="0"/></radialGradient></defs>');ellipse(x,y,r,r,f'url(#{g})')
def render(name,variant=False):
 with tempfile.TemporaryDirectory() as tmp:
  ss=Path(tmp)/'scene.svg';pp=Path(tmp)/'scene.png';ss.write_text(''.join(P)+'</svg>',encoding='utf-8');subprocess.run(['inkscape',str(ss),'--export-filename='+str(pp)],check=True,stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
  im=Image.open(pp).convert('RGB');assert im.size==(1720,560),im.size
  im.crop((360,0,1360,560)).save(BASE/f'{name}.jpg',quality=88,optimize=True)
  if not variant:
   im.crop((0,0,360,560)).save(A/f'{name}-left.jpg',quality=84,optimize=True);im.crop((1360,0,1720,560)).save(A/f'{name}-right.jpg',quality=84,optimize=True)
 print(name,flush=True)

def night(seed,moon=(786,100),h=262):
 wide_start(seed);grad('skygrad',['#142343','#23436b','#567992','#c3ad87']);rect(-360,0,1720,560,'url(#skygrad)')
 # curved, impasto sky across the entire field; each sweep follows the moon.
 for i in range(4250):
  x=R.uniform(-360,1360);y=R.uniform(-20,h+25);r=math.hypot(x-moon[0],y-moon[1]);theta=math.atan2((y-moon[1])*1.25,(x-moon[0])*.8)+math.pi/2 if r<170 else .13+.47*math.sin(x*.011+y*.021)+.24*math.sin(y*.047-x*.005)
  brush(x,y,theta+R.uniform(-.36,.36),R.uniform(9,37),R.uniform(1.7,5.4),R.choice(SKY),R.uniform(.17,.63))
 glow_at(*moon,110,'#e1c78b',.44);ellipse(*moon,32,32,'#dacc91','#b5aa74',2)
 for i in range(160):
  r=R.uniform(2,30);a=R.uniform(0,2*math.pi);brush(moon[0]+r*math.cos(a),moon[1]+r*math.sin(a),a+1.57,R.uniform(6,14),R.uniform(1,3),R.choice(['#efdea6','#cfbf88','#b7a975','#e6cf91']),.65)
 for x,y in [(-190,75),(-47,123),(124,58),(294,96),(452,43),(609,130),(913,45),(1060,103),(1280,55)]:
  glow_at(x,y,18,'#e8d6a0',.30);ellipse(x,y,1.7,1.7,'#eae1bf')
 # layered distant hills and scattered hedgerows
 for j,(base,col,pal) in enumerate([(h-26,'#4f6972',['#46606a','#677d7c','#79867f','#555e6e']),(h+5,'#56685d',['#3b554d','#60715e','#7d8063','#4f6158'])]):
  pts=[(-380,base+20)]+[(x,base+math.sin(x*.009+j*2)*13+math.sin(x*.021)*5) for x in range(-360,1361,45)]+[(1380,base+20),(1380,560),(-380,560)]
  d='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+'Z';speckled_polygon(d,col,pal,(-360,base-30,1360,base+65),800,.22)
 # foreground wheat. Individual distant stalks become palpable near camera.
 d=f'M-360 {h+8}Q220 {h-18} 560 {h+15}T1360 {h-4}V560H-360Z'
 speckled_polygon(d,'#9a7b45',WHEAT,(-360,h-20,1360,560),4700,lambda x,y: .20+math.sin(x*.012+y*.017)*.45)
 for i in range(2600):
  x=R.uniform(-365,1365);y=R.uniform(h+12,565);q=(y-h)/(565-h);l=5+q*q*40;dx=3+q*13+math.sin(x*.018)*4
  col=R.choice(WHEAT);line(f'M{x:.1f} {y:.1f}Q{x+dx*.45:.1f} {y-l*.54:.1f} {x+dx:.1f} {y-l:.1f}',col,0.65+q*1.1,.72)
  if q>.28:
   for z in (-1,1):
    line(f'M{x+dx:.1f} {y-l:.1f}l{z*(2+q*4):.1f} {-2-q*5:.1f}',R.choice(['#d8b665','#cda654','#8b6c3b']),.65+q*.65,.8)

def mud(d,box):
 speckled_polygon(d,'#857359',EARTH,box,900,lambda x,y:.17+math.atan2(y-220,x-500)*.22)
 line(d,'#5c5946',1.5,.38)
def footprints(x,y,s,ang=0,deep=True):
 P.append(f'<g transform="translate({x} {y}) rotate({ang}) scale({s})">')
 # heel and tapered sole, not dots; molded into earth with thin raised edge
 for j in [-1,1]:
  ox=j*9;oy=0 if j>0 else -12
  path(f'M{ox-4} {oy+4}q-3 -10 0 -17q6 -8 10 -1l-1 16q-4 6 -9 2Z','#4b493e' if deep else '#72644c','#a99a77',.65,.88 if deep else .64)
  path(f'M{ox-3} {oy+8}l8 1l-1 7l-7 -1Z','#4c4a3e' if deep else '#73684f',op=.75)
 P.append('</g>')
def track_line(points):
 for x,y,s in points:
  footprints(x,y,s,-18,True);footprints(x+s*24,y+s*5,s*.76,-17,False)
def cypress(x,y,s):
 P.append(f'<g transform="translate({x} {y}) scale({s})">')
 path('M-11 4Q-4 -51 -6 -125Q-5 -164 4 -212Q10 -147 19 -108L12 -47L14 3Z','#453d33','#262f2e',2)
 d='M-4 -222Q-12 -180 -41 -156Q-21 -154 -48 -121Q-65 -101 -47 -100Q-75 -64 -47 -60Q-63 -34 -29 -33L-19 -8Q-2 9 16 -13L32 -38Q54 -39 42 -67Q65 -80 41 -100Q58 -114 25 -153Q35 -171 12 -182Z'
 speckled_polygon(d,'#284938',LEAF,(-75,-225,65,8),1050,lambda a,b:math.atan2(b+220,a-2)+.5)
 line('M-7 -17Q-4 -2 -19 7L-43 11M5 -12Q15 0 36 7','#534832',4,.78);P.append('</g>')
def distant_home(x,y,s):
 P.append(f'<g transform="translate({x} {y}) scale({s})">');ellipse(0,71,90,11,'#544d3e',op=.45)
 path('M-70 3L-12 -46L80 3V73H-70Z','#9b8b6d','#4b5149',2);path('M-80 3L-15 -54L91 3L81 10L-16 -38L-72 10Z','#5d5048','#3e4444',2);path('M55 -22V-47H69V-13Z','#826349');rect(-14,25,26,48,'#514b43');rect(34,24,25,27,'#debd73','#706550',2);line('M46 24V51M34 37H59','#6d5941',1.5);glow_at(47,37,34,'#e9b76d',.34);P.append('</g>')
# 01: the familiar original motif, now sensed at ground level, frame behind.
night(1001,moon=(753,91),h=260)
mud('M360 560Q362 439 448 353Q535 302 663 272L686 275Q556 321 516 368Q480 430 558 560Z',(330,270,700,560))
cypress(272,321,1.06);distant_home(697,246,.40)
track_line([(610,300,.30),(565,322,.40),(522,349,.55),(478,392,.72),(445,430,.9),(424,479,1.16),(421,535,1.38)])
# standing plane beyond left foreground; visible wood and transparent warm border
path('M55 312L54 117L164 98L165 291Z','#293d4b','#94745a',5,.62);line('M61 309V123L160 105V289','#d9b981',3,.9);glow_at(105,201,75,'#e7c295',.21);line('M56 312L37 327M165 291L184 303','#5c493b',2,.8)
render('c1_entry')
# 02: branching terrain, one continuous paired track. Real perspective and water at right.
night(1002,moon=(763,90),h=252);cypress(643,269,.48);distant_home(855,244,.28)
mud('M370 560L643 560Q608 478 561 396Q559 338 609 272L579 259Q520 295 499 342Q381 281 164 276L124 306Q339 336 439 405Q385 438 145 508L41 560Z',(0,245,690,560))
mud('M464 413Q628 341 786 320L908 295L937 330Q775 365 622 445L541 481Z',(450,285,950,480))
# Dry stacked stone wall stops left route; low realistic height, individual blocks.
for j in range(3):
 for i in range(6):
  x=65+i*38+(j%2)*12;y=260+j*17;path(f'M{x} {y}l34 -3l5 16l-38 4Z',R.choice(['#747770','#656c64','#93938a','#83877b']),'#4a534e',1.2)
ellipse(832,343,74,28,'#506c78','#717764',2,.92)
for i in range(34):brush(R.uniform(780,883),R.uniform(326,356),-.02,R.uniform(6,38),R.uniform(.7,2.5),R.choice(['#78939b','#324d5f','#aaa48a']),.72)
track_line([(554,296,.29),(541,320,.39),(528,350,.50),(506,390,.72),(488,435,.95),(477,500,1.2)])
for x,y,z in [(350,376,.7),(290,352,.55),(230,324,.45)]:footprints(x,y,z,-52,True)
for i in range(8):ellipse(669+i*19,416-i*10,3.5,2,'#5d574a',op=.78);ellipse(676+i*19,410-i*10,2.1,2,'#5d574a',op=.78)
render('c1_fork')
# 03: a believable wooden tower, working shaft and brake. Dynamic blades isolated.
def mill(free=False):
 night(1003,moon=(777,96),h=248);mud('M225 560L693 560Q620 487 583 374L524 351Q501 440 225 560Z',(220,345,705,560));cypress(190,302,.67);distant_home(910,241,.33)
 ellipse(575,410,155,25,'#49483c',op=.55)
 speckled_polygon('M492 162L636 162L679 401H457Z','#8f7961',ROOF,(458,157,681,407),1000,.73)
 path('M636 162L702 194L730 399L679 401Z','#6a6256','#49463e',2);speckled_polygon('M477 162L563 95L654 162Z','#594d48',ROOF,(476,94,654,164),400,-.15)
 for yy in range(183,398,23):line(f'M{491-(yy-180)*.13:.1f} {yy}L{637+(yy-180)*.16:.1f} {yy+1}','#584d42',1.7,.77)
 path('M533 402V319Q533 303 550 299H582V402Z','#544638','#443a32',1.5);line('M549 305V399M566 305V399','#806344',2,.7)
 rect(586,227,33,43,'#384b50','#b29b77',2);line('M602 227V270M586 247H619','#78654a',2)
 # Small mechanism mounted to tower. Brake rod goes from collar to ground fixture.
 ellipse(566,178,19,19,'#71543b','#433a31',3);ellipse(566,178,7,7,'#b99667','#493f33',1.5)
 line('M499 298Q455 318 421 338Q405 347 418 370','#af9871',4,.85);line('M424 369Q429 393 403 398','#b29a73',3,.84)
 if free:
  path('M507 371L606 368L606 382L506 386Z','#b89566','#493c2f',2);track_line([(687,425,.5),(711,471,.8),(730,524,1.1)])
 else:
  path('M485 393L550 321L562 330L497 405Z','#b89566','#493c2f',2)
  # stationary blades share same geometric drawing as dynamic variant
  P.append('<g transform="translate(566 178) rotate(27)">');blades();P.append('</g>')
 render('c1_mill_free' if free else 'c1_mill',free)
def blades():
 for a in [0,90,180,270]:
  P.append(f'<g transform="rotate({a})">')
  path('M-5 -18L-5 -128L5 -128L5 -18Z','#98734c','#443d35',1.7)
  path('M6 -29L6 -124L35 -115L34 -39Z','#ac9a74','#5b5645',1.2,.9)
  for y in range(-116,-29,14):line(f'M6 {y}L34 {y+4}','#6d654f',1.55,.9)
  line('M17 -121V-33M28 -118V-38','#7a7058',1.4,.85);P.append('</g>')
 ellipse(0,0,12,12,'#937049','#4c4034',2);ellipse(0,0,5,5,'#b9a278')
mill(False);mill(True)
# Save reusable blades as local vector overlay, not an external image.
start(1003);P[0]='<svg xmlns="http://www.w3.org/2000/svg" width="280" height="280" viewBox="-140 -140 280 280">';blades();(BASE.parent/'assets/items/c1_mill_blades.svg').write_text(''.join(P)+'</svg>',encoding='utf-8')
# 04: same stream and bridge geometry in the before/after states, wedge is removed from mud.
def bridge(mode):
 night(1004,moon=(741,92),h=240);cypress(178,269,.62);distant_home(858,227,.30)
 # The channel bisects the terrain. 1.1m wide bridge seen from bank, vanishing toward far path.
 mud('M-360 392Q214 333 491 274Q709 235 1360 235V370Q893 316 539 392Q230 490 -360 510Z',(-360,236,1360,510))
 stream='M-360 416Q279 351 467 306Q760 237 1360 265L1360 358Q825 306 574 366Q263 465 -360 515Z'
 speckled_polygon(stream,'#315465',['#304e60','#66828b','#899b99','#4d6972','#2a475b'],(-360,250,1360,515),2000,-.09)
 for k in range(65):
  x=R.uniform(-360,1360);y=320+80*math.sin(x*.004+1.8)+R.uniform(-16,16);brush(x,y,-.10,R.uniform(6,38),R.uniform(1,3),R.choice(['#95a6aa','#546f7a','#73949a']),.35)
 # board ends converge naturally; near deck lands against soil, far deck on dry bank.
 path('M367 417L464 288L594 278L667 390L627 419Z','#634b38','#443e33',2)
 for i in range(10):
  q=i/10;q2=(i+1)/10;y1=413-125*q;y2=413-125*q2;lx=371+93*q;rx=660-66*q;l2=371+93*q2;r2=660-66*q2
  off=11 if mode!='fixed' and i==2 else 0
  path(f'M{lx} {y1+off}L{rx} {y1-10+off}L{r2} {y2-10+off}L{l2} {y2+off}Z',R.choice(['#987a56','#b29568','#8b704e','#a7885c']),'#584635',1.3)
  line(f'M{lx+9} {y1-5+off}L{rx-8} {y1-14+off}','#c0a376',1.2,.72)
 for x,y,s in [(378,412,1),(656,395,.95),(465,288,.58),(593,279,.56)]:
  path(f'M{x-5*s} {y+20*s}V{y-69*s}L{x+5*s} {y-72*s}V{y+15*s}Z','#73563c','#494033',1.6);line(f'M{x-2*s} {y-65*s}V{y+10*s}','#b79366',1.6,.8)
 line('M378 348L465 248M656 329L593 240','#997d57',5,.95);line('M378 357L465 254M656 338L593 247','#5a4734',2,.85)
 # realistic small wedge in mud beside the near rail; post-fix wedge in support.
 if mode=='before':path('M300 447L346 429L352 442L302 460Z','#bc9464','#564435',1.6);path('M302 460L352 442V447L302 465Z','#785637')
 if mode=='fixed':path('M391 408L425 397L428 405L391 418Z','#b68e5d','#514031',1.6)
 track_line([(674,250,.30),(730,233,.24),(375,449,.75),(349,508,1.08)])
 render({'before':'c1_bridge','empty':'c1_bridge_empty','fixed':'c1_bridge_fixed'}[mode],mode!='before')
for mode in ['before','empty','fixed']:bridge(mode)
# 05: the shadow points one way, paired physical impressions another. Moving window light in UI.
night(1005,moon=(247,82),h=245);cypress(225,269,.95);distant_home(754,199,.72)
mud('M371 560Q364 451 421 371Q505 295 715 244L746 247Q624 302 594 356Q562 435 654 560Z',(355,216,752,560))
# Footprints: real physical impressions extend toward the cottage; false branch is an elongated dark silhouette.
track_line([(705,253,.29),(645,279,.38),(602,311,.51),(566,356,.76),(541,410,.90),(533,482,1.15),(545,533,1.35)])
path('M211 260Q270 262 341 285Q400 313 468 351L463 366Q367 345 295 316L241 284Z','#38474e',op=.31)
for j in range(5):ellipse(264+j*28,283+j*11,10+j*.6,3.8,'#43514e',op=.33)
path('M362 345l5 -77l5 -1l5 77Z','#6a5140','#3a3b33',1.6);render('c1_path')
# 06: warm cottage facade. The window and front door align with the porch space.
night(1006,moon=(765,75),h=274);cypress(146,334,.85)
mud('M250 560Q403 505 469 418L555 412Q633 501 790 560Z',(230,407,810,560))
ellipse(535,435,380,22,'#4d4a3c',op=.55)
speckled_polygon('M244 213L514 140L826 208V419H244Z','#b19c7d',WALL,(243,139,830,420),2300,.06)
path('M826 208L919 244V411L826 419Z','#827968','#565548',2);speckled_polygon('M826 208L919 244V411L826 419Z','#827968',WALL,(826,207,920,420),500,.12)
# pitched roof extends on both sides; roof tiles and chimney have structural forms
speckled_polygon('M203 226L507 112L849 199L928 237L831 223L513 137L243 231Z','#775d47',ROOF,(200,110,930,238),1700,.20)
path('M814 189V114L849 122V199Z','#816958','#554b43',2);rect(809,109,43,10,'#614f43');for_y=[127,139,151,163,175]
for y in for_y:line(f'M816 {y}l30 7','#ae9272',1.4,.65)
# closed, substantial wooden door and warm window
path('M440 419V239Q514 214 586 239V419Z','#5d4a3b','#4f473a',3)
for x in range(450,588,23):line(f'M{x} 240V417','#997a59',2,.8)
rect(442,240,144,11,'#a58b67');ellipse(570,335,4,5,'#b5a16c')
arch_window(655,226,165,139,True);glow_at(737,296,110,'#ecc98b',.31)
# side small shuttered window, gutters, stone sill and threshold.
arch_window(281,252,103,105,False);line('M278 360H390','#8d7657',4);path('M431 417H594L612 435H415Z','#8b8070','#554e40',2)
for k in range(25):
 x=R.uniform(255,815);y=R.uniform(367,419);brush(x,y,0,R.uniform(15,40),R.uniform(3,7),R.choice(['#9e9079','#847d6c','#b8aa8b']),.72)
# paired shoes have worn approach impressions in mud
track_line([(470,434,.74),(507,454,.85),(480,490,1.10)])
for x,y in [(361,394),(630,411),(882,417)]:
 for j in range(9):line(f'M{x+j*2} {y}Q{x+j*2-5} {y-12} {x+j*2+1} {y-18}',R.choice(LEAF),1.3,.8)
render('c1_house')
# 07/08: interior palette warms, single common structure and one intentional NPC.
def room_base(seed,porch=False):
 wide_start(seed);grad('interior',['#3d4547','#756b53','#af9773']);rect(-360,0,1720,560,'url(#interior)')
 speckled_polygon('M-360 0H1360V405H-360Z','#80705b',WALL+['#5e6257','#7a7761'],(-360,0,1360,405),4500,.28)
 speckled_polygon('M-360 405H1360V560H-360Z','#63503b',wood+EARTH,(-360,405,1360,560),3200,lambda x,y:math.atan2(y-380,x-555))
 for x in range(-1600,2600,150):line(f'M555 365L{x} 560','#42382f',1.6,.7)
 for y in [430,461,506,556]:line(f'M-360 {y}H1360','#42362c',1.7,.65)
 rect(-360,384,1720,17,'#5e4a36');line('M-360 384H1360','#b2966d',2,.7)
 rect(-360,0,1720,21,'#57483a');line('M-360 20H1360','#b29771',2,.65)
 # a beam at real scale; extends to floor, not floating
 path('M80 0H110V405H80Z','#5e4b39','#3c342c',2);line('M86 4V403','#9b7b55',2,.75)
 glow_at(671,240,350,'#f0c77c',.38)

def coat(x,y,col,short=False):
 P.append(f'<g transform="translate({x} {y}) scale({.86 if short else 1})">');ellipse(0,-3,4,4,'#886c4b');line('M0 -4Q-10 -14 -19 7L-65 30H65L20 8Z','#5e4936',2)
 d='M-37 18L-76 49L-56 136L-30 126L-35 212Q0 229 40 212L33 125L59 136L79 47L39 18L16 6Q0 23 -16 6Z';speckled_polygon(d,col,[col,'#635644','#51473d','#9b8566','#827961'],(-80,5,80,228),900,1.45)
 path('M-18 7L0 31L-15 52L-30 18Z','#ab9876','#66533f',1.2,.8);path('M18 7L0 31L16 52L31 18Z','#ab9876','#66533f',1.2,.8)
 line('M0 31L3 215M-32 72Q-12 91 -26 116M36 73Q14 94 25 115','#b49c77',1.8,.62)
 for j in range(4):ellipse(4,64+j*33,2.7,2.7,'#493b2d')
 P.append('</g>')
room_base(1007,True)
# door opening, light, timber frame and actual hinge.
path('M520 405V99H758V405Z','#342e28','#8f7353',7);rect(535,112,211,291,'#8a7252');path('M535 112L573 141V320L535 403Z','#655845','#473e34',1.5);path('M746 112L711 141V320L746 403Z','#786347','#564837',1.5);path('M573 141H711V320H573Z','#ae9369');path('M573 320H711L746 403H535Z','#886449','#665139',1.5);line('M584 324L566 403M620 324L614 403M660 324L672 403M700 324L727 403','#5e4b38',1.3,.7);glow_at(640,280,201,'#efd59b',.32)
path('M746 113L817 151V405L746 402Z','#73563d','#3f362b',2);line('M763 129V401M788 145V401','#a48760',2,.65);ellipse(758,270,4,5,'#b79a6c')
path('M512 405H771L789 426H497Z','#9a8061','#6d5742',2)
# Same character language as Mara, but transformed coat colours and natural feet placement.
ellipse(636,508,55,8,'#2e2b26',op=.48);P.append('<g transform="translate(636 199) scale(.62) translate(-534 -110)">');beg=len(P);mara_common(True);mara_hands();end=len(P)
for i in range(beg,end):
 for old,new in [('#644851','#655e43'),('#503744','#4b4c3d'),('#785862','#7e7555'),('#876469','#8f815f'),('#a17b75','#ad9b76'),('#503c43','#51493b'),('#49373b','#443b30'),('#71555b','#71684b'),('#72555c','#72674b'),('#635054','#6b6049')]:P[i]=P[i].replace(old,new)
P.append('</g>')
# Coats hang from a sturdy wooden rail; darker long raincoat and smaller damp shawl.
path('M142 91H448V105H142Z','#6c4f35','#4c3a2d',2);line('M146 93H444','#ac8f65',1.5,.7)
coat(243,112,'#66503d');coat(378,114,'#847e67',True)
# Cloth dampness is subtle, not an icon; real umbrella and firewood under the rail.
line('M361 274Q375 302 413 290','#514d40',2.4,.52)
path('M355 399L414 383L454 413L393 435Z','#6d5337','#473a29',2)
for j in range(10):
 x=366+j*7;y=400+R.uniform(-6,5);line(f'M{x} {y}l{-18+R.uniform(0,8):.1f} -20','#92704a',5,.9)
line('M460 389L480 261Q482 252 490 262','#574839',4,.85);path('M467 304L490 309L480 389L460 389Z','#6f6c58','#554839',1.5)
render('c1_porch')
# Dining room: table exactly grounded, matching plates, distinctive edge crack and chair backs.
def chair(x,y,s=1,side=1):
 P.append(f'<g transform="translate({x} {y}) scale({s*side} {s})">')
 path('M-42 -7L-32 -99Q0 -116 30 -99L42 -7L37 71H29L22 5L-22 5L-30 73H-39Z','#755136','#44372b',2)
 path('M-24 -94Q0 -104 24 -94V-27H-24Z','#91714e','#5e4632',2)
 for i in [-15,0,15]:line(f'M{i} -90V-30','#6e5138',3,.8)
 path('M-42 -9L14 -15L44 -3L-28 8Z','#b08b5b','#5d4531',2);path('M-28 8L44 -3V12L-28 24Z','#805b3b')
 line('M-32 15L-29 69M33 9L30 65','#a87c53',2,.65);P.append('</g>')
def cup_local(x,y,s=1):
 P.append(f'<g transform="translate({x} {y}) scale({s})">');ellipse(0,13,21,6,'#b9ad92','#7f715c',1);path('M-12 -7Q-12 15 0 14Q12 15 12 -7Z','#e0d5b8','#a79578',1.3);ellipse(0,-7,12,4,'#554837','#b3a185',1);path('M12 -3Q26 -2 17 7L12 8','none','#d7c8a8',3);P.append('</g>')
def kitchen(matched=False):
 room_base(1008)
 arch_window(682,85,210,190,True);glow_at(786,183,220,'#edc17e',.35)
 # Stone hearth and grounded ledge, shelves and pantry goods.
 speckled_polygon('M125 194L282 194V394H125Z','#806b57',WALL,(123,192,283,396),650,.3)
 path('M153 274Q204 213 254 274V391H153Z','#353832','#62563f',3);ellipse(204,360,52,43,'#d18e47',op=.24);path('M185 373Q169 346 198 312Q200 341 213 332Q237 346 222 373Z','#cf945a',op=.7);path('M129 193H278V205H129Z','#705033','#46362a',2)
 rect(317,105,253,12,'#755237');forx=[336,374,421,473,524]
 for x in forx:
  h=R.uniform(28,49);path(f'M{x+5} {105-h}h15v8q7 5 7 17v{h-25:.1f}q-12 5 -25 0v{-h+25:.1f}q0 -12 4 -17Z','#a49a7c','#635442',1.5);ellipse(x+12,105-h,8,2.7,'#c0ad87');rect(x+5,105-h+16,15,10,'#c4b18e',op='') if False else None
 # Chairs sit on near/far side. Preserve full furniture silhouettes.
 chair(238,339,.93,1);chair(789,378,1.04,-1)
 ellipse(498,489,291,30,'#3d342d',op=.45)
 # Table: tabletop and side are adjacent; perspective is consistent with the floor.
 speckled_polygon('M284 270L681 270L735 390L225 390Z','#b08a59',wood+['#a17b51','#c19b68','#82613d'],(225,267,735,392),1600,.05)
 path('M225 390H735V414H225Z','#87613d','#483729',2);path('M241 414H267V533H246Z','#695039','#48382c',2);path('M694 414H720L715 532H692Z','#695039','#48382c',2)
 line('M235 392H729','#c59c6c',2.3,.75);line('M265 419L264 526M704 419V526','#a47a4f',2.3,.6)
 # Crack is a specific angled fork in the tabletop, and visible in revised old photo as the same detail.
 line('M612 374l-20 -10l-18 3l-15 -10M593 364l-1 -9','#5a4630',2.5,.82)
 # Two table settings positioned opposite each other, seen on perspective plane.
 for cx,cy,s in [(378,330,1.0),(581,314,.90)]:
  ellipse(cx,cy,42*s,17*s,'#d3c5a0','#8e7c60',1.4);ellipse(cx,cy,34*s,12*s,'#c9b58d','#a0916d',1.1);line(f'M{cx-53*s} {cy-15*s}L{cx-48*s} {cy+13*s}','#877866',2.2,.9)
 cup_local(392,279,.83);cup_local(554,267,.83)
 # folded cloth, ceramic jar, spoon rack
 path('M451 307L485 297L509 316L470 326Z','#ddd1b0','#998968',1.2);path('M645 286Q635 269 648 259L672 260Q685 272 676 289Z','#b3956d','#6e5a40',1.5);ellipse(661,260,10,3,'#745d41')
 if matched:
  for j in range(3):line(f'M{553+j*4} 255Q{544+j*6} 245 {556+j*3} 232Q{565+j*4} 223 {553+j*2} 215','#e1d1aa',1.9,.22)
 render('c1_kitchen_matched' if matched else 'c1_kitchen',matched)
kitchen(False);kitchen(True)
