"""First chapter: coherent vector-painted landscape and living spaces.
All 1720x560 compositions are authored once; center and side strips are real adjacent
crops in one projection, not independently smeared or stretched assets. No image model.
"""
from pathlib import Path
from PIL import Image
import math,random,subprocess,tempfile,os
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
 # Targeted regeneration avoids changing unrelated approved scenes.
 only=os.environ.get("PW_CH1_RENDER_ONLY","")
 if only and name not in only.split(","):return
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
def trace_shoe(x,y,s,angle,wide=False,chipped=False,shallow=False):
 # Actual two-part boot impression. A missing HEEL corner remains bare mud;
 # same chipped right boot repeats only on the paired trail in Entry and Fork.
 P.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({angle}) scale({s:.3f})">')
 edge='#af9b74' if not shallow else '#9e8c6e';ink='#494738' if wide else '#756850';opacity=.92 if wide else .75
 if wide:
  # broad squared toe, deep sole and slightly pointed instep
  toe='M-7 3Q-10 -6 -8 -17Q-4 -23 4 -22Q9 -20 9 -15L7 -3Q5 4 -7 3Z'
  heel='M-7 7H8V11L2 11L2 18H-7Z' if chipped else 'M-7 7H8V18H-7Z'
  path(toe,ink,edge,.9,opacity);path(heel,ink,edge,.9,opacity)
  # Two faint tread lines in the broad sole, and a deeper narrow inner wall.
  for yy in [-16,-10,-4]:line(f'M-5 {yy}H5','#938565',1.0,.65)
  if chipped:line('M8 11H2V18','#c2af83',1.25,.86)
  else:line('M-4 12H5','#807052',.8,.52)
 else:
  path('M-4 3Q-6 -5 -4 -14Q0 -20 4 -15L5 -1Q1 4 -4 3Z',ink,edge,.7,opacity)
  path('M-3 7H4L3 14H-4Z',ink,edge,.65,.72)
 P.append('</g>')
def evidence_tracks(points):
 for x,y,s in points:
  trace_shoe(x-s*10,y-s*13,s,-18,wide=True)
  trace_shoe(x+s*10,y,s,-18,wide=True,chipped=True)
  # A thinner, shallower traveller with toes turning slightly inward.
  trace_shoe(x+s*33,y-s*9,s*.85,-4,shallow=True)
  trace_shoe(x+s*47,y+s*6,s*.85,-28,shallow=True)
def old_single(x,y,s,angle):
 # A single weathered set at the wall, with full rounded heels, never the paired chipped track.
 trace_shoe(x,y,s,angle,shallow=True)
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
evidence_tracks([(610,300,.30),(565,322,.40),(522,349,.55),(478,392,.72),(445,430,.9),(424,479,1.16),(421,535,1.38)])
# A real, impossible standing threshold: thick painted timbers, feet in the soil,
# and the studio visible through a distinct perspective plane. Not a flat glass icon.
ellipse(121,342,104,15,'#3e3d32',op=.48);path('M35 345L196 307L228 321L75 359Z','#503d32',op=.50)
# far timber faces and the doorway's interior opening
path('M48 124L189 95L211 107V308L188 325L49 351L36 337V127Z','#594936','#45362b',2.7)
speckled_polygon('M48 124L189 95V325L49 351Z','#997951',ROOF+['#c3a371','#6c4e36'],(47,95,191,355),320,1.38)
path('M189 95L211 107V308L188 325Z','#624a37','#463a2f',2.0)
line('M199 110V313','#9c7e55',2.2,.72)
# interior is clipped to the inset trapezoid: a recognizable rear studio beyond.
C+=1;cid=f'entryPortal{C}';opening='M67 141L170 119V301L67 322Z'
P.append(f'<defs><clipPath id="{cid}"><path d="{opening}"/></clipPath></defs><g clip-path="url(#{cid})">')
path(opening,'#354b52')
speckled_polygon('M61 122L178 112V265L61 282Z','#475b5e',['#31434d','#576c66','#758379','#5d655c'],(55,111,180,282),210,-.14)
path('M59 274L179 254V333L58 348Z','#74563d','#423b31',1)
for xx in [50,74,102,128,157,190]:
 line(f'M125 255L{xx} 345','#4d3f33',1.5,.66)
# rear easel holds a complete little moonlit painting, with the familiar three studies behind.
for x,y in [(76,167),(101,162)]:
 path(f'M{x} {y}l20 -4v24l-20 5Z','#987351','#4e4638',1.3);path(f'M{x+3} {y+3}l14 -3v15l-14 3Z','#35577a');path(f'M{x+3} {y+14}l14 -3v7l-14 3Z','#b19b59')
path('M128 153L162 146V211L128 216Z','#a08056','#3f3e36',2.3)
path('M132 157L158 151V204L132 210Z','#294d70');ellipse(151,166,3.8,3.8,'#e1cc88');path('M132 187L158 177V204L132 210Z','#b5a05d')
line('M136 215L132 251M157 212L164 247','#92734f',2.7)
# actual wooden workroom table, paint dishes and softly lit timber floor
path('M70 253L113 235L137 254L79 277Z','#9c754b','#4a3d2e',1.4)
path('M79 277L137 254V260L79 284Z','#6a4c34');line('M84 281v23M132 264v22','#5c4431',3)
for xx,yy,col in [(89,260,'#547d94'),(108,251,'#c3a667'),(122,253,'#668361')]:ellipse(xx,yy,5.4,2.1,col,'#ba9d68',.7)
P.append('</g>')
# deeply beveled front timbers, separate inner lip and four grounded feet.
line(opening,'#493b2d',7,.9);line('M68 141L170 119V301L68 322Z','#e3bc78',2.5,.93)
for d in ['M52 128L187 100','M54 135L56 342','M177 113L178 309','M56 338L181 313']:
 line(d,'#caa36c',2,.74)
path('M46 338L69 332L80 351L40 361L29 351Z','#66513a','#473b2d',1.5)
path('M183 310L210 305L225 321L188 335Z','#755c40','#473b2d',1.5)
glow_at(116,213,103,'#e9c481',.20)
line('M67 141L170 119V301L67 322','#f2d193',1.2,.72)
# wheat immediately in front makes the feet part of the same ground plane.
for x,y in [(34,360),(53,357),(72,356),(183,338),(207,333),(220,327)]:
 for j in range(5):
  xx=x+j*2.7;line(f'M{xx} {y+3}q5 -11 9 -24',R.choice(WHEAT),1.1,.78)
render('c1_entry')
# 02: three plausible rural routes in one continuous landscape. No puzzle barricade.
night(1002,moon=(763,90),h=240)
# Different land uses on the slopes: cool windbreak at left; open wheat on the high ridge;
# a low pasture and hedge at right. Each route leads somewhere and remains walkable.
d='M-360 235Q-25 199 185 222Q286 237 359 273L309 304Q110 313 -60 299L-360 285Z'
speckled_polygon(d,'#68725d',LEAF+EARTH+['#788063','#92916c'],(-360,195,359,314),800,.17)
d='M720 255Q872 217 1092 235Q1240 247 1360 228V355Q1081 349 921 333Q817 303 720 255Z'
speckled_polygon(d,'#758067',LEAF+['#777a53','#9a945f','#a59b60','#455b48'],(712,217,1360,358),900,-.04)
# A hedgerow curves with the low field and leaves a broad OPEN gate gap.
for x in list(range(708,851,12))+list(range(950,1361,13)):
 y=250+(x-870)*.10+6*math.sin(x*.013)
 for j in range(10):
  xx=x+R.uniform(-12,13);yy=y+R.uniform(-14,6)
  ellipse(xx,yy,R.uniform(4,12),R.uniform(2,7),R.choice(['#435846','#536951','#667858','#3b5947','#7c815e']),op=.85)
# Windbreak trees at different depths. Organic brush silhouettes, visible joined trunks,
# cool foliage and irregular branches, leaving the path visible beside the copse.
def copse_tree(x,y,h,spread,seed):
 rng=random.Random(seed);w=spread
 # crown mass organically clipped; trunk fixed on the earth, not floating
 tx=x+rng.uniform(-6,6);tr=y-h*.64
 ellipse(x+10,y+2,w*.58,4+h*.024,'#3d493d',op=.38)
 path(f'M{x-4} {y}Q{tx-7} {y-h*.36} {tx-3} {tr}L{tx+3} {tr}Q{tx+5} {y-h*.35} {x+5} {y}Z','#5d4e3d','#3b4436',1.1)
 for dx,dy in [(-w*.33,-h*.21),(w*.31,-h*.14),(-w*.11,-h*.31)]:
  line(f'M{tx} {y-h*.39}Q{tx+dx*.4} {tr+dy*.4} {tx+dx} {tr+dy}','#65523e',max(1,h*.025),.82)
 for j in range(230):
  xx=rng.gauss(x,w*.28);yy=rng.gauss(y-h*.73,h*.18)
  if ((xx-x)/(w*.62))**2+((yy-(y-h*.73))/(h*.39))**2<1:
   brush(xx,yy,rng.uniform(-.9,.8),rng.uniform(3,13),rng.uniform(2,5),rng.choice(['#28483e','#3b5746','#536947','#72815a','#4c6350','#8b8f67']),rng.uniform(.37,.82))
for i,(x,y,h,w) in enumerate([(-120,229,102,89),(-64,234,84,65),(-23,244,114,89),(21,235,76,64),(57,245,99,83),(113,234,88,73),(145,250,67,63),(211,245,88,78),(247,250,57,52)]):
 copse_tree(x,y,h,w,2002+i)
# The same route is drawn as one connected perspective surface — no intersecting seams,
# width progressively narrows as each path approaches the horizon.
trail='M350 560Q380 478 444 419Q408 399 365 377Q258 333 147 288Q120 278 87 275L97 251Q131 256 157 273Q315 309 469 361Q502 302 558 263L580 247L601 247L611 263Q573 303 558 354Q634 337 744 302Q837 274 904 255L922 243L940 246Q925 267 911 280Q805 325 701 381Q623 414 575 422Q630 478 677 560Z'
speckled_polygon(trail,'#88755b',EARTH+['#a69470','#6d604d','#8f8066'],(80,243,950,560),1840,lambda x,y:.15+math.atan2(y-250,x-512)*.18)
line(trail,'#625c47',1.25,.58)
# Grass and stubble along irregular outside shoulders, never rows across the path.
for x,y in [(355,550),(377,504),(407,464),(442,418),(403,395),(354,374),(304,350),(250,326),(198,306),(145,286),(99,273),(151,264),(228,286),(302,307),(382,335),(469,360),(500,308),(554,263),(605,264),(570,329),(559,354),(646,337),(747,300),(838,273),(903,254),(939,249),(907,282),(833,316),(730,366),(638,410),(601,442),(644,503),(675,550)]:
 for j in range(5):
  xx=x+j*2.1
  line(f'M{xx} {y+2}q-3 -7 3 -15',R.choice(LEAF+WHEAT),.85,.78)
# The left destination is a woodcutting clearing: small two-wheeled cart parked on the
# shoulder with logs and open track around it, not an object blocking passage.
P.append('<g transform="translate(216 264) scale(.67)">')
ellipse(0,10,62,8,'#514c3f',op=.48)
path('M-45 -31L36 -38L50 -24L-35 -15Z','#8e6c44','#4d4231',1.4)
path('M-35 -15L50 -24V-9L-35 0Z','#6f5335','#443d2e',1.6)
path('M-45 -31L-35 -15V0L-45 -16Z','#92754d','#554630',1.3)
for yy in [-26,-35,-42]:
 path(f'M-36 {yy}L31 {yy-6}L39 {yy+1}L-29 {yy+8}Z','#88714b','#524534',1.3);ellipse(34,yy-2,6.5,4.6,'#b09265','#665638',.8)
for xx in [-25,35]:
 ellipse(xx,5,16,16,'#695438','#3e3d30',2.2)
 ellipse(xx,5,11.8,11.8,'none','#ac8859',1.3)
 for k in range(6):
  a=k*math.tau/6;line(f'M{xx} 5l{10*math.cos(a):.1f} {10*math.sin(a):.1f}','#a48556',1.4,.9)
 ellipse(xx,5,3,3,'#5a5741','#bc9d65',.8)
line('M48 -14L84 4M48 -9L79 10','#9f7d50',3.2,.9);P.append('</g>')
# Two narrow wheel ruts remain on the left shoulder: coherent cart width and perspective.
for dd in ['M425 393Q353 353 275 323Q241 290 208 270','M440 403Q363 365 286 335Q249 302 221 278']:
 line(dd,'#645a45',2.15,.73);line(dd,'#b09a73',.65,.45)
# Small open pasture gate on the right. The gate leaf is swung along the hedge, so the
# approach visibly continues through the gap; the fence is a real property boundary.
for x,y,h in [(855,278,34),(898,275,32),(947,264,27),(994,270,29),(1038,275,30)]:
 path(f'M{x-3} {y}V{y-h}L{x+3} {y-h-2}V{y}Z','#735e42','#424b3a',1.2)
 line(f'M{x-1} {y-3}V{y-h+3}','#b0986a',.9,.75)
line('M765 257L855 255L898 253M947 243L994 249L1038 255L1090 258','#9b875b',2.9,.9)
line('M765 268L855 267L898 264M947 254L994 260L1038 266L1090 270','#756344',2.6,.87)
# swung-open timber gate, oblique to the path and resting with its hinge on right post
path('M947 241L983 227L981 250L947 263Z','none','#a08d61',2)
line('M948 247L982 234M948 254L981 242M949 261L982 229','#9e8b5f',1.6,.9)
for x,y in [(947,265),(898,276),(855,279)]:ellipse(x,y,8,2.2,'#4e5944',op=.55)
# Central destination stands on a small slope; familiar windmill design, recognizable
# crossed sail frame at natural distant scale instead of a tiny abstract sign.
P.append('<g transform="translate(586 251) scale(.46)">')
ellipse(1,6,48,9,'#535745',op=.43)
path('M-33 4L-20 -83H22L39 4Z','#9a896e','#55574a',1.6)
path('M22 -83L40 -72L56 4H39Z','#736e58','#4a5249',1.7)
path('M-24 -83L1 -112L28 -83Z','#6c5745','#4a4b3d',1.6)
path('M-5 4V-21Q-5 -30 5 -30Q15 -30 15 -21V4Z','#574c39','#443e31',1.2)
P.append('<g transform="translate(2 -77) rotate(27)">');line('M0 -58V58M-58 0H58','#69573d',4.4)
for k in range(4):
 P.append(f'<g transform="rotate({90*k})">');path('M4 -13V-53L17 -50L17 -19Z','#9b8b6a','#545545',1.1,.88);line('M5 -32L16 -29M5 -43L16 -40','#675f49',.8,.82);P.append('</g>')
ellipse(0,0,7,7,'#b39768','#685640',1.3);P.append('</g></g>')
# Center trail repeats precisely the distinctive missing heel plus lighter companion
# visible at Chapter 1's entry. Left is a SINGLE old boot trail beside wheel tracks.
evidence_tracks([(571,279,.27),(556,304,.34),(544,332,.45),(525,367,.62),(505,402,.76),(488,446,1.03),(477,509,1.24)])
for i,(x,y,z) in enumerate([(415,382,.72),(380,362,.65),(350,347,.57),(317,331,.52),(289,318,.45),(263,306,.40),(237,294,.36)]):
 old_single(x+(i%2)*5,y,z,-57)
def paw(x,y,s,a):
 P.append(f'<g transform="translate({x} {y}) rotate({a}) scale({s})">')
 ellipse(0,3,4.9,3.7,'#4c5145','#a09372',.55,.88)
 for xx,yy in [(-5,-2),(-2,-6),(2,-6),(5,-2)]:ellipse(xx,yy,1.7,2.05,'#434c43',op=.86)
 P.append('</g>')
for i,(x,y,z) in enumerate([(632,408,.79),(660,391,.73),(688,374,.65),(716,360,.59),(745,346,.54),(776,333,.48),(807,319,.43),(837,303,.38),(866,286,.34),(901,271,.30)]):
 paw(x,y,z,55);paw(x+10*z,y+7*z,z*.92,55)
render('c1_fork')
# 03: a believable wooden tower, working shaft and brake. Dynamic blades isolated.
def mill(free=False):
 night(1003,moon=(777,96),h=248);mud('M225 560L693 560Q620 487 583 374L524 351Q501 440 225 560Z',(220,345,705,560));cypress(190,302,.67);distant_home(910,241,.33)
 ellipse(575,410,155,25,'#49483c',op=.55)
 speckled_polygon('M492 162L636 162L679 401H457Z','#8f7961',ROOF,(458,157,681,407),1000,.73)
 path('M636 162L702 194L730 399L679 401Z','#6a6256','#49463e',2);speckled_polygon('M477 162L563 95L654 162Z','#594d48',ROOF,(476,94,654,164),400,-.15)
 for yy in range(183,398,23):line(f'M{491-(yy-180)*.13:.1f} {yy}L{637+(yy-180)*.16:.1f} {yy+1}','#584d42',1.7,.77)
 # Sturdy arched entrance into the tower. Functional hardware, broad jamb,
 # door meets the stone threshold; no loose plank covers its opening.
 path('M524 403V318Q524 292 557 291Q590 292 590 318V403Z','#5c4b3b','#4b4033',2.7)
 path('M533 399V319Q533 301 557 300Q581 301 581 319V399Z','#6e543b','#3f382e',1.8)
 for x in [542,556,570]:line(f'M{x} {308 if x==556 else 317}V398','#ab885a',1.5,.75)
 line('M533 320Q533 301 557 300Q581 301 581 319','#c1a574',2,.75)
 for y in [332,377]:path(f'M536 {y}H545V{y+6}H536Z','#41443b','#a69975',.8)
 ellipse(574,354,4.5,5.5,'#b7a477','#4d4330',1.2);path('M515 400H596L604 409H506Z','#a08c70','#655747',1.8)
 line('M515 402H596','#d0b88f',1.3,.75)
 rect(586,227,33,43,'#384b50','#b29b77',2);line('M602 227V270M586 247H619','#78654a',2)
 # Small mechanism mounted to tower. Brake rod goes from collar to ground fixture.
 ellipse(566,178,19,19,'#71543b','#433a31',3);ellipse(566,178,7,7,'#b99667','#493f33',1.5)
 line('M499 298Q455 318 421 338Q405 347 418 370','#af9871',4,.85);line('M424 369Q429 393 403 398','#b29a73',3,.84)
 if free:
  path('M475 386L510 371L514 377L479 395Z','#a48158','#4e4134',1.5);track_line([(687,425,.5),(711,471,.8),(730,524,1.1)])
 else:
  path('M471 392L511 347L520 354L483 405Z','#b89566','#493c2f',2)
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
# 03b: inside the mill. All five states share one locked seed and identical background.
# The repair clue on the bench, a short hanging rope, an iron hook, and the actual brake
# are grounded physical objects. Collection states differ only where their object was.
def mill_interior(mode='base'):
 wide_start(1013)
 grad('mill_room',['#363e3d','#746451','#b49a72']);rect(-360,0,1720,560,'url(#mill_room)')
 # Deep timber tower, perspective runs to the back wall and floor seam.
 speckled_polygon('M-360 0H1360V424H-360Z','#766a55',WALL+['#56594e','#795d45','#584b3b'],(-360,0,1360,424),3700,.18)
 speckled_polygon('M-360 424L1360 416V560H-360Z','#63503c',wood+EARTH,(-360,416,1360,560),2600,lambda x,y:math.atan2(y-401,x-531))
 for x in range(-1600,2600,168):line(f'M531 400L{x} 560','#3d392e',1.7,.71)
 for y in [441,475,515,550]:line(f'M-360 {y}H1360','#493d31',1.9,.65)
 # Thick wall sill and beam cage, structural post ends enter floor and ceiling.
 path('M-360 0H1360V29L-360 40Z','#574737','#302f29',2.4)
 line('M-360 32L1360 22','#b18d60',2.4,.65)
 path('M-360 401L1360 393V417L-360 426Z','#5c4934','#40382d',2)
 for xx in [-289,64,782,1200]:
  path(f'M{xx} -2H{xx+24}L{xx+20} 418L{xx-5} 423Z','#5a4838','#3e352c',2)
  for i in range(6):line(f'M{xx+6+i*2} 9L{xx+2+i*2} 408',R.choice(ROOF),.85,.53)
 # Window at left, cool moonlight over the bench, slight amber working light.
 arch_window(112,88,166,155,False);glow_at(197,153,174,'#bcbf9b',.32)
 path('M112 246L289 238L304 251L98 260Z','#9b8464','#544b3a',1.7)
 path('M191 246L248 246L455 431L301 437Z','#c9bd91',op=.09)
 # Timber crossbeam and shaft with mounted collars: load-bearing from wall post to post,
 # no floating gears. Vertical spindle drives a real large cog.
 speckled_polygon('M289 70L774 67V105L289 111Z','#71563a',wood+ROOF,(289,66,774,111),370,.03)
 line('M296 77L766 72','#b18c62',2.2,.76)
 path('M312 110L342 109L317 207L295 208Z M732 105L758 104L764 203L742 209Z','#6d5237','#49392c',2)
 # rear axial shaft and collar, raking light creates solid radius.
 path('M515 103L554 101L562 284L521 291Z','#674e36','#473b2c',2)
 line('M522 106L529 280','#b29364',3,.68);line('M548 106L554 282','#3e3528',2)
 ellipse(538,128,27,12,'#4d4e41','#a59a75',2);ellipse(539,115,27,12,'#797a68','#4c5046',1.7)
 # full large wood gear appears attached to axle, with irregular individual teeth and spokes.
 cx,cy=538,222;r=91
 for k in range(20):
  P.append(f'<g transform="translate({cx} {cy}) rotate({k*18})">')
  path('M-9 -88L-10 -105L10 -105L9 -88Z','#a08154','#53412e',1.2);line('M-8 -102H8','#c7a87a',.8,.72);P.append('</g>')
 ellipse(cx+5,cy+7,96,92,'#302c24',op=.50)
 ellipse(cx,cy,r,r,'#85663e','#4d3d2b',2.8)
 ellipse(cx,cy,r-12,r-12,'#685337','#b29566',1.7)
 ellipse(cx,cy,r-24,r-24,'#3c4438','#56412c',1.7)
 for k in range(8):
  P.append(f'<g transform="translate({cx} {cy}) rotate({k*45})">')
  path('M-8 -68H10L12 -17H-12Z','#a08355','#5b442c',1.5)
  line('M-4 -64L-4 -18','#d0ad74',1.15,.64);P.append('</g>')
 ellipse(cx,cy,36,36,'#8a6c47','#4b3a2b',2.6)
 ellipse(cx,cy,19,19,'#596156','#a6a386',2)
 ellipse(cx,cy,7,7,'#baaa84','#584c37',1.3)
 # timber strut directly under the gear assembly, tied to a solid floor bearing.
 path('M517 283H557L561 400L516 402Z','#72573a','#413427',2.2)
 path('M494 396L577 390L603 411L487 419Z','#8d7351','#48382a',1.8)
 for k in range(5):line(f'M{523+k*6} 289V394','#9c7850',1,.55)
 # authentic small brake block presses on wheel rim. Pivot lever and real metal catch
 # live at its right-hand side, accessible from the room floor.
 path('M594 258L627 266L618 294L590 290Z','#594834','#443528',2.3)
 ellipse(615,279,7,7,'#b5a581','#504b38',1.6)
 if mode=='fixed':
  path('M610 280L650 329L640 338L600 296Z','#ad8658','#4c3a2b',2.2)
  line('M642 330Q659 348 656 374Q655 391 636 402','#baa170',6.5,.93)
  line('M643 330Q659 348 656 374Q655 391 636 402','#ddd2a3',1.6,.85)
  path('M636 402q-6 11 -16 6q-6 -5 0 -11','none','#b2b8a6',4.2)
  ellipse(618,404,5.5,4.4,'none','#5c6c60',2)
 else:
  path('M610 280L651 299L647 312L605 296Z','#ad8658','#4c3a2b',2.2)
  line('M650 302q10 5 15 15','#aa936a',2.4,.62)
 line('M610 285L642 304','#d2ae79',1.8,.65)
 # workbench top and real cabinet legs under it, with a folded repair note and tool.
 ellipse(309,460,207,19,'#322e27',op=.45)
 speckled_polygon('M171 291L417 281L506 344L136 358Z','#9b7448',wood+['#b99562','#be9e70','#856541'],(136,280,509,360),780,.04)
 path('M136 358L506 344V369L136 384Z','#795637','#483827',2.5)
 path('M151 382L183 381L175 475H146Z M448 368L481 366V471L450 475Z','#664a32','#453427',2)
 line('M157 386V470M455 374V470','#a37a51',1.8,.69)
 # repair notebook on left; plain worn writing and diagram of the mechanism, no direct arrows.
 d='M185 306L316 298L354 335L212 347Z'
 path(d,'#c7b78c','#65553e',1.7)
 path('M185 306L316 298L319 302L188 310Z','#dec99a');line('M247 303L275 342','#9b875f',1.35)
 for i in range(5):line(f'M{198+i*2} {315+i*4}l37 -3','#736b53',.85,.67)
 ellipse(292,315,12,7,'none','#77684b',1);line('M292 315L314 326M286 309L298 326','#7d6d50',1)
 # a small iron hook sits on the tabletop, removed only after acquisition.
 if mode not in ('hook_taken','both_taken','fixed'):
  path('M427 335Q440 340 442 334Q444 328 438 324Q432 321 427 327L420 339Q415 349 429 352Q440 352 449 346','none','#424e47',5.8)
  path('M427 334Q440 339 442 333Q444 327 438 323Q432 320 427 326L420 338Q415 348 429 351Q440 351 449 345','none','#a8b2a1',2.3)
  line('M427 351L448 345','#c3c3a1',1,.6)
 # hanging rope, coiled and suspended from a hook mounted to the timber wall.
 path('M655 152H739V165H655Z','#684f36','#463729',1.4)
 ellipse(689,161,4.4,4.4,'#9b8d65','#514b36',1)
 path('M689 164q9 11 13 2','none','#5a6254',3.8)
 if mode not in ('rope_taken','both_taken','fixed'):
  for k in range(4):
   dx=k*3.5
   path(f'M{690+dx} 172Q{660+dx} 190 {665+dx} 236Q{672+dx} 261 {700+dx} 244Q{716+dx} 223 {700+dx} 177Z','none','#7a6241',6.7)
   path(f'M{690+dx} 172Q{660+dx} 190 {665+dx} 236Q{672+dx} 261 {700+dx} 244Q{716+dx} 223 {700+dx} 177Z','none','#bda371',3.2)
  path('M698 242q15 18 5 42q-2 5 2 12','none','#af9364',6)
  line('M698 242q15 18 5 42q-2 5 2 12','#d2b986',1.6,.8)
 # right door returns to the moonlit hill. Wooden frame, clear sill and handle.
 path('M820 420V204Q820 174 879 163Q937 174 937 204V420Z','#4b3d30','#a18a66',4)
 path('M831 417V208Q831 184 879 177Q927 184 927 208V417Z','#74573d','#40342a',2)
 for x in [844,862,880,898,916]:line(f'M{x} {190 if x==880 else 206}V415','#a17b55',1.7,.73)
 path('M832 249H924V264H832Z M832 366H924V382H832Z','#89633f','#55402d',1.4)
 path('M838 265L912 366L907 373L832 274Z','#94714a','#59422c',1.6)
 line('M831 206Q831 184 879 177Q927 184 927 208','#cab08a',2.1,.78)
 ellipse(916,316,6,7,'#bfac78','#50452f',1.8)
 line('M927 211V415','#c6bc91',2.6,.45)
 path('M813 418H942L954 434H804Z','#94846b','#564a39',2)
 # A small corner lantern and shadow, subtle warm ambience; no clutter in puzzle areas.
 path('M359 150V202H388V150Z','#62513f','#433b2f',1.5);path('M361 150h25l7 9h-36Z','#514839','#b49b70',1.3)
 rect(363,160,22,33,'#e0b46c','#7d623f',1.3);line('M374 160V193','#80613d',1)
 line('M373 150Q371 134 390 134','#77705a',2.4);glow_at(374,178,112,'#f1c67c',.26)
 # Floor scratches, straw in corners and worn timber grain add tactile detail.
 for x,y in [(89,409),(759,409),(981,422),(-40,442),(1096,434)]:
  for j in range(16):
   xx=x+R.uniform(-15,22);yy=y+R.uniform(-4,7)
   line(f'M{xx:.1f} {yy:.1f}l{R.uniform(4,19):.1f} {R.uniform(-9,3):.1f}',R.choice(WHEAT),.9,.64)
 render('c1_mill_inside' if mode=='base' else 'c1_mill_inside_'+mode,mode!='base')
for state in ('base','rope_taken','hook_taken','both_taken','fixed'):mill_interior(state)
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
# 05: a continuous weathered low fence follows the田埂, not an isolated stake.
# Moon is left of the tree, so EVERY moon shadow falls down-right away from it.
night(1005,moon=(202,82),h=245);distant_home(754,199,.72)
mud('M371 560Q364 451 421 371Q505 295 715 244L746 247Q624 302 594 356Q562 435 654 560Z',(355,216,752,560))
# Shadows are cast on ground only: tree root at (254,294), long narrow trunk shadow
# and leaf silhouette project to lower right. Real paired boot dents are drawn separately.
shadowcol='#364549'
path('M242 287Q250 291 266 291L399 375L386 381Q316 339 242 300Z',shadowcol,op=.26)
path('M303 327Q324 331 347 340Q361 336 376 350L392 351L420 367L432 379L414 382L406 372L386 372L373 361L353 359L349 351L331 347Z',shadowcol,op=.15)
# low rough fence runs along the LEFT field shoulder; height and spacing reduce with distance.
posts=[(279,513,65),(323,449,54),(365,397,44),(408,354,35),(451,324,28),(494,301,22),(537,283,18)]
# Cast shadows from exactly each physical fence post's foot onto the same moon direction.
# Rails also cast a corresponding pair of thin diagonal lines joining shadow endpoints.
shadow_tips=[]
for x,y,h in posts:
 dx=h*1.18;dy=h*.61
 path(f'M{x-4} {y-1}L{x+dx-3:.1f} {y+dy:.1f}L{x+dx+5:.1f} {y+dy+3:.1f}L{x+4} {y+3}Z',shadowcol,op=.27)
 shadow_tips.append((x+dx,y+dy))
for (a,b),(c,d) in zip(shadow_tips,shadow_tips[1:]):
 line(f'M{a:.1f} {b:.1f}L{c:.1f} {d:.1f}',shadowcol,2.6,.18)
# Plant the cypress trunk; it overlaps its own shadow at the root and grows behind the fence.
cypress(254,294,.95)
# Rails connect posts continuously, their upper and lower edges slope in perspective.
for k,(x,y,h) in enumerate(posts[:-1]):
 nx,ny,nh=posts[k+1]
 for f in [.76,.37]:
  w1=6.5*h/65+1.6;w2=6.5*nh/65+1.6
  d=f'M{x+2} {y-h*f:.1f}L{nx+1} {ny-nh*f:.1f}L{nx+1} {ny-nh*f+w2:.1f}L{x+2} {y-h*f+w1:.1f}Z'
  path(d,'#8b714c','#514537',.95)
  line(f'M{x+3} {y-h*f+1:.1f}L{nx} {ny-nh*f+1:.1f}','#b3a078',.9,.67)
# Grounded split posts, weathered top end-grain and continuous highlight facing moon.
for x,y,h in posts:
 w=7.4*h/65+2
 path(f'M{x-w/2:.1f} {y}L{x-w*.47:.1f} {y-h+4:.1f}L{x+1:.1f} {y-h:.1f}L{x+w*.52:.1f} {y-h+3:.1f}L{x+w*.49:.1f} {y+1:.1f}Z','#775e40','#463e33',1.2)
 line(f'M{x-w*.31:.1f} {y-2}L{x-w*.27:.1f} {y-h+6:.1f}','#b69a6d',1.05,.84)
 for z in [.35,.72]:
  ellipse(x+1,y-h*z,1.15,1.15,'#43463b',op=.94)
 # vegetation grows around bases but leaves gate-like sightline between posts
 for j in range(8):
  xx=x+R.uniform(-7,7);yy=y+R.uniform(-2,4);line(f'M{xx:.1f} {yy:.1f}q-3 -5 3 {-R.uniform(7,16):.1f}',R.choice(LEAF+WHEAT),.85,.86)
# Distinct wide chipped+companion prints continue the established evidence trail.
evidence_tracks([(705,253,.28),(645,279,.36),(602,311,.49),(566,356,.67),(541,410,.84),(533,482,1.04),(545,533,1.26)])
# Small natural texture on the path, subtle shadows rather than a second painted trail.
for i in range(16):
 x=R.uniform(392,451);y=R.uniform(389,458)
 brush(x,y,.45,R.uniform(3,10),1.3,R.choice(EARTH),.37)
render('c1_path')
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
  h=R.uniform(28,49);path(f'M{x+5} {105-h}h15v8q7 5 7 17v{h-25:.1f}q-12 5 -25 0v{-h+25:.1f}q0 -12 4 -17Z','#a49a7c','#635442',1.5);ellipse(x+12,105-h,8,2.7,'#c0ad87')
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
