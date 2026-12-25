"""V0.9.2: complete compositions, vector-only; selected real objects double as hotspots."""
from pathlib import Path
import math,random,subprocess,tempfile
from PIL import Image
BASE=Path(__file__).resolve().parent
exec((BASE/'generate_scene_art.py').read_text().split('# 01 railway station')[0])
# Balanced pigment palette: structural shadow, then restrained directional strokes.
navy=['#1b2b3d','#273e51','#365568','#496474','#304b63']
wood=['#533b2d','#694c37','#866348','#9c7751','#76563e']
wall=['#434f53','#536365','#65706a','#767b6c','#555c59']
gold=['#9a7737','#ac8a46','#c6a45a','#ddbb6c','#e1c583']
green=['#263b36','#40554a','#495e4c','#61715a','#759074']
def grad(id,colors,axis='vertical'):
 x2,y2=('0%','100%') if axis=='vertical' else ('100%','0%')
 P.append(f'<defs><linearGradient id="{id}" x1="0%" y1="0%" x2="{x2}" y2="{y2}">' + ''.join(f'<stop offset="{i/(len(colors)-1)*100:.1f}%" stop-color="{c}"/>' for i,c in enumerate(colors))+'</linearGradient></defs>')
def glow(id,c):
 P.append(f'<defs><radialGradient id="{id}"><stop stop-color="{c}" stop-opacity=".46"/><stop offset="45%" stop-color="{c}" stop-opacity=".18"/><stop offset="100%" stop-color="{c}" stop-opacity="0"/></radialGradient></defs>')
def ambient(seed,night=False):
 start(seed)
 grad('base',['#263641','#536565','#766d5a'] if not night else ['#101e35','#27445b','#53646b'])
 rect(0,0,1000,560,'url(#base)')
 glow('warm','#e0ad64');glow('dim','#8194a1')
 for i in range(850):
  x=R.uniform(0,1000);y=R.uniform(0,560)
  brush(x,y,-.4 if not night else -.15,R.uniform(7,26),R.uniform(1.5,4),R.choice(navy+wall),R.uniform(.10,.33))
def texture_poly(d,c,pal,box,n=220,angle=0,outline=None):
 paint(d,c,pal,box,n,angle,(4,19),(1.6,5),outline)
def floor(vx=540,vy=407):
 texture_poly(f'M0 {vy}H1000V560H0Z','#584737',wood,(0,vy,1000,560),650,lambda x,y:math.atan2(y-vy,x-vx),( ) if False else None)
 # Board seams converge toward eye horizon.
 for x in range(-900,2000,125):line(f'M{vx} {vy-34}L{x} 560','#312f2d',1.6,.66)
 for yy in [vy+25,vy+57,vy+106,555]:line(f'M0 {yy}H1000','#3e342e',1.5,.6)
def panel(x,y,w,h,basecolor='#71533d',n=150):
 texture_poly(f'M{x} {y}h{w}v{h}h-{w}Z',basecolor,wood,(x,y,x+w,y+h),n,1.53,'#332d2b')
 line(f'M{x+4} {y+4}H{x+w-4}V{y+h-4}','#b18a5c',1.4,.60)
def arch_window(x,y,w,h,lit=False):
 rect(x,y,w,h,'#3b3029','#b18a61',2)
 rect(x+8,y+8,w-16,h-16,'#385469' if not lit else '#ad8150','#393836',2)
 if lit:
  ellipse(x+w*.5,y+h*.53,w*.46,h*.43,'url(#warm)')
  for i in range(20):
   brush(x+R.uniform(12,w-12),y+R.uniform(12,h-12),1.55,R.uniform(4,13),2,'#e6bb70',.28)
 line(f'M{x+w/2} {y+7}V{y+h-7}M{x+8} {y+h*.5}H{x+w-8}','#66513e',4)
 line(f'M{x-6} {y+h+4}H{x+w+6}','#b38b60',4)
def distant_sky():
 for i in range(85):
  x=R.uniform(0,1000);y=R.uniform(8,175)
  if R.random()<.17:ellipse(x,y,R.uniform(.7,1.5),R.uniform(.6,1.4),'#d6c397',op=.75)
 texture_poly('M0 221L110 174L205 201L315 156L421 201L545 161L665 205L801 176L1000 212V330H0Z','#3c505a',navy+wall,(0,150,1000,331),380,-.13)
def timber(x1,y1,x2,y2,th=5):
 line(f'M{x1} {y1}L{x2} {y2}','#302c29',th+2);line(f'M{x1} {y1}L{x2} {y2}','#9e7851',max(1,th*.30),.7)
def lamp_on(x,y,s=1.0):
 P.append(f'<g transform="translate({x} {y}) scale({s}) translate(-{x} -{y})">')
 ellipse(x+44,y+48,86,95,'url(#warm)')
 path(f'M{x+21} {y+8}L{x+67} {y+8}L{x+77} {y+22}L{x+11} {y+22}Z','#7b654b','#3b3029',3)
 path(f'M{x+19} {y+23}L{x+69} {y+23}L{x+61} {y+80}H{x+27}Z','#dcb272','#745333',3)
 for xx in [x+29,x+58]:line(f'M{xx} {y+28}L{xx} {y+76}','#8a6843',2)
 ellipse(x+44,y+61,4,19,'#ffe5a1',op=.55)
 ellipse(x+44,y+86,39,9,'#7e6243','#392e2a',2);ellipse(x+44,y+91,43,6,'#463931')
 P.append('</g>')
def small_symbol(x,y,k,s=.42):
 P.append(f'<g transform="translate({x} {y}) scale({s}) translate(-{x} -{y})">');symbol(x,y,k);P.append('</g>')
def cup(x,y,s=1):
 P.append(f'<g transform="translate({x} {y}) scale({s})">')
 ellipse(0,16,38,10,'#cbb18a','#644d37',2);ellipse(0,15,24,7,'#716c59')
 path('M-19 -13Q0 -18 19 -13L15 13Q0 23 -15 13Z','#a1ada2','#5f6862',2)
 ellipse(0,-13,19,6,'#694d36','#d4c5a6',2)
 path('M17 -7Q36 -9 29 5Q25 12 17 10','none','#b1b9a9',4)
 line('M-13 -8L-10 8','#d2d0b8',2,.8)
 P.append('</g>')
def wood_table(top,edge):
 texture_poly(top,'#79583e',wood,(40,250,690,530),450,.08,'#49362e')
 texture_poly(edge,'#593f31',wood,(40,360,690,560),200,.06,'#342e29')
def paper(x,y,w,h,rot=0):
 P.append(f'<g transform="rotate({rot} {x+w/2} {y+h/2})">')
 texture_poly(f'M{x} {y}L{x+w} {y+3}L{x+w-5} {y+h}L{x+3} {y+h-5}Z','#c1a77b',['#d7c098','#b49a72','#a78b63','#d3b68a'],(x,y,x+w,y+h),120,-.2,'#7e6c52')
 for i in range(5):line(f'M{x+12} {y+16+i*max(6,(h-21)/6)}H{x+w-13-R.uniform(0,14)}','#756346',1,.5)
 P.append('</g>')
def book(x,y,w,h):
 path(f'M{x-5} {y+7}Q{x+w*.25} {y-7} {x+w*.5} {y+3}Q{x+w*.75} {y-7} {x+w+5} {y+7}V{y+h}Q{x+w*.75} {y+h-10} {x+w*.5} {y+h+4}Q{x+w*.25} {y+h-10} {x-5} {y+h}Z','#5d493b','#352c28',3)
 path(f'M{x} {y}Q{x+w*.25} {y-9} {x+w*.5} {y+5}Q{x+w*.75} {y-9} {x+w} {y}V{y+h-8}Q{x+w*.75} {y+h-13} {x+w*.5} {y+h-1}Q{x+w*.25} {y+h-13} {x} {y+h-8}Z','#d4c199','#a58a63',2)
 line(f'M{x+w*.5} {y+5}V{y+h-1}','#8b6d4d',2.5)
 for i in range(9):
  yy=y+14+i*(h-34)/9
  for x0,x1 in [(x+13,x+w*.5-13),(x+w*.5+13,x+w-12)]:line(f'M{x0} {yy}H{x1-R.uniform(0,11)}','#75644d',.95,.69)
def text(x,y,t,size=15,col='#dfc497',anchor='middle'):
 P.append(f'<text x="{x}" y="{y}" font-family="Noto Serif CJK SC,serif" font-size="{size}" text-anchor="{anchor}" fill="{col}">{t}</text>')
# 01 station interior. A real service window with view of platform, not an abstract map UI.
ambient(9201);floor(550,420)
path('M0 0H510V428H0Z','#4a554f');texture_poly('M0 0H510V428H0Z','#4a554f',wall,(0,0,510,428),280,-.18)
panel(19,38,482,320,'#5b4838',200)
rect(31,50,456,292,'#253b50');P.append('<defs><clipPath id="stationview"><rect x="31" y="50" width="456" height="292"/></clipPath></defs><g clip-path="url(#stationview)">')
grad('outside',['#233a51','#52666c']);rect(31,50,456,292,'url(#outside)')
path('M31 221L125 188L225 223L341 189L487 215V342H31Z','#445851')
path('M31 243L487 171V213L31 308Z','#8b7d65','#4a514e',2)
for yy,d in [(310,229),(327,241)]:
 line(f'M31 {yy}L487 {d}','#283943',6);line(f'M31 {yy-2}L487 {d-2}','#a4a18e',1.5)
for i in range(12):
 q=i/11;x=34+q*446; y=333-q*87
 line(f'M{x} {y}l{12-7*q} {-36+18*q}','#483d35',2.5)
path('M38 111L282 85L487 128L487 148L282 112L38 149Z','#354650','#806f56',2)
for x,y in [(75,143),(173,130),(280,111),(389,132),(475,148)]:timber(x,y,x,y+104,5)
rect(344,177,104,23,'#35464e','#b29c76',1);text(396,194,'车站',14)
path('M298 226l65-11v9l-65 11Z','#94744f');line('M305 233v22M353 226v20','#463c34',4)
P.append('</g>');timber(259,51,259,344,9);timber(31,199,487,199,8)
panel(24,351,476,23,'#866548');panel(85,322,238,24,'#765540')
lamp_on(145,220,.98)
# Route map is a chart behind glass, true geography and tiny sign markers.
panel(524,107,451,275,'#674e37',200)
texture_poly('M537 120H962V369H537Z','#a59b7b',['#817f67','#a9a184','#b3a68a','#8f9379'],(537,120,962,369),380,.1)
path('M541 146Q612 165 656 132Q703 114 758 156T956 146','none','#557479',12,.85)
path('M553 330Q615 307 666 278Q745 222 808 276T949 323','none','#d0b78b',5)
path('M751 310Q760 274 741 222Q716 181 681 162','none','#baa179',4)
for x,y in [(610,240),(672,220),(803,202),(873,224),(912,269),(647,306),(925,344),(551,278)]:
 path(f'M{x} {y}l12 -8 11 8v13h-23Z','#625d4b','#464f43',1)
for x,k in [(615,'moon'),(767,'iris'),(906,'star')]:
 ellipse(x,292,21,21,'#4d5551','#d1b991',1.7);small_symbol(x,292,k,.54)
text(749,136,'旧街路线',17,'#665b48')
panel(561,418,370,26,'#6f523a');line('M580 444V527M912 444V527','#43352d',8)
finish('station')
# 02 Inn with domestic furniture, lit window and naturally seated innkeeper.
ambient(9202);floor(565,421)
ellipse(270,296,290,235,'url(#warm)')
texture_poly('M0 0H166V421H0Z','#384d49',green,(0,0,166,421),390,1.36)
panel(27,62,123,67,'#67543b');small_symbol(88,89,'iris',.62);text(88,119,'鸢尾旅店',15)
arch_window(180,59,212,236,False)
# Sill and real lantern stands on table.
panel(173,297,232,18,'#775a43');lamp_on(219,210,.86)
panel(720,116,254,295,'#674d39',400);panel(729,125,235,35,'#826449');text(848,149,'寄存柜',18)
for x,k in [(734,'left'),(814,'right'),(894,'star')]:
 panel(x,169,66,216,'#584537',60);line(f'M{x+8} 179h50v194h-50Z','#96734f',2)
 ellipse(x+32,242,18,18,'#404a43','#b99765',2);small_symbol(x+32,242,k,.42);ellipse(x+51,313,4,5,'#c7a16a')
# Seated figure in real position behind counter, face and hands softly lit.
texture_poly('M447 235Q423 259 427 352L440 394H629L639 348Q630 257 590 235Z','#62464d',['#523641','#73565b','#816063','#a27b72'],(423,231,640,394),380,1.47,'#3d3336')
texture_poly('M488 141Q490 118 520 112Q557 104 581 131L590 162L580 214L568 231L501 230L480 213Z','#827a6b',['#9b8d7e','#b1a79a','#777666','#c4b29a'],(479,110,590,233),180,-.7,'#514a43')
path('M503 144Q533 129 553 145Q572 152 568 178L572 188L562 193Q555 217 535 225Q515 219 504 200L497 177Z','#b99270','#86634f',1.7)
path('M504 151Q508 174 506 183L510 199L518 216Q500 207 497 185Q493 165 504 151Z','#966e57',op=.58)
line('M511 170Q521 165 528 170M544 170Q553 166 561 172','#5f5146',1.4);ellipse(520,175,3,3,'#344348');ellipse(552,175,3,3,'#344348')
line('M534 178L531 190Q536 194 541 190M521 204Q534 207 548 202','#855b4e',1.8)
path('M493 223L534 240L567 221L590 252L549 276L516 255L473 247Z','#a88c68','#71513e',2)
# Arms and folded hands resting on actual countertop.
path('M446 259Q460 258 475 281L497 328L527 339L520 356L476 351L450 315Z','#705459','#46333b',2)
path('M604 261Q619 268 625 291L607 342L559 356L546 338L583 323Z','#71545a','#48363e',2)
path('M498 332Q514 328 525 337L548 342L548 354L526 360L505 350Z','#b58c6b','#795847',1.5)
path('M566 334Q554 329 543 338L527 345L530 356L553 359L574 349Z','#b58c6b','#795847',1.5)
path('M368 349L673 339L721 365L342 375Z','#96734d','#49382e',2);panel(350,375,356,71,'#6b503d')
wood_table('M70 412L325 388L379 457L80 482Z','M80 482L379 457V479L80 503Z')
line('M101 498L91 560M352 482L369 560','#3e3028',8)
cup(157,424,.92);cup(287,435,.90);paper(223,405,46,29,-7)
finish('inn')
# 03 register cabinet: true wood joinery and integrated storage.
ambient(9203);floor(530,440)
panel(43,83,937,375,'#66513c',850)
line('M44 105H981M44 442H981','#b08a5d',7,.65)
panel(72,120,295,211,'#654b35',120);book(98,144,250,142)
for x,k in [(403,'left'),(594,'right'),(783,'star')]:
 panel(x,177,172,243,'#523d2f',150)
 line(f'M{x+11} 188H{x+161}V409H{x+11}Z','#9f8056',2.5)
 # Upper wooden panel and modest brass key emblem, not oversized buttons.
 panel(x+20,202,132,88,'#6c5137',75)
 ellipse(x+86,248,24,24,'#524b39','#b49866',2.5);small_symbol(x+86,248,k,.58)
 for y in [315,386]:
  rect(x+5,y,11,24,'#8e724c','#4b392c',1);ellipse(x+10,y+4,2,2,'#d2b37e')
 ellipse(x+139,347,9,9,'#b69762','#55412d',2);ellipse(x+139,350,2,4,'#39312a')
for x in [58,966]:panel(x,456,20,29,'#543d2e',20)
finish('cabinet')
# 04 old street: three connected town houses with proper door/window and pavement.
ambient(9204,True);distant_sky()
texture_poly('M0 431L1000 390V560H0Z','#5c5d58',wall+wood,(0,390,1000,560),570,-.12)
for y in [440,472,515,558]:line(f'M0 {y}L1000 {y-30}','#796d5a',1.5,.65)
# Slanted sidewalks, walls terminate at ground rather than float.
path('M274 451L1000 417L1000 451L252 497Z','#847763','#51493c',2)
for x,y,w,h,r in [(303,190,180,248,68),(508,174,195,263,75),(744,188,192,250,68)]:
 path(f'M{x+w} {y}l32 -15v{h-3}l-32 12Z','#414a46','#333f43',1.5)
 texture_poly(f'M{x} {y}L{x+w/2} {y-r}L{x+w} {y}V{y+h+44}H{x}Z','#79786b',wall+wood,(x,y-r,x+w,y+h+44),340,-.16,'#4a4740')
 path(f'M{x-13} {y+6}L{x+w/2} {y-r-9}L{x+w+13} {y+6}L{x+w+2} {y+14}L{x+w/2} {y-r+9}L{x-1} {y+14}Z','#694d3d','#352e2c',2)
 for k in range(6):
  yy=y+9+k*34;line(f'M{x+3} {yy}H{x+w-3}','#5b6058',1,.4)
 # actual windows at first story, doors whose sizes match neighboring structures.
 arch_window(x+13,y+31,43,53,False)
 panel(x+49,y+109,w-98,147,'#4b5047',100)
 line(f'M{x+57} {y+114}V{y+248}M{x+w-57} {y+114}V{y+248}','#88765c',2)
 ellipse(x+w-58,y+180,5,5,'#cda970')
 # physical little house plaque; dynamic game overlay fills numerals.
 rect(x+w/2-25,y+49,50,28,'#887f60','#b09b70',2)
 path(f'M{x+44} {y+259}H{x+w-44}L{x+w-37} {y+271}H{x+37}Z','#7e7566','#514b42',1.4)
 # gutters and chimneys
 path(f'M{x+w-26} {y-19}v-40h16v54Z','#6d5144','#3b3a36',1)
 line(f'M{x+w-3} {y+17}v{h+26}','#575047',3)
# Narrow background building edges and a shadowed alley continuation.
path('M210 229L303 199V439L257 460L210 452Z','#52605b','#434d4b',1.5)
path('M207 224L255 178L307 191L303 207L255 197L217 236Z','#62483f','#3e403c',1.5)
for x,y in [(226,292),(255,269)]:arch_window(x,y,26,39,False)
path('M483 234L508 217V437L483 458Z','#454d47')
path('M703 227L744 205V432L703 456Z','#3e4946')
# Existing main animation target and lamp center remain.
line('M184 199V494','#353733',13);line('M184 205V494','#6f654f',3)
ellipse(184,496,32,7,'#3d403b');lamp_on(143,127,.91)
ellipse(184,462,118,35,'url(#warm)')
finish('street')
# 05 wood-floored atelier. A studio, not a puzzle board.
ambient(9205);floor(620,407)
ellipse(128,214,310,265,'url(#dim)')
arch_window(12,58,91,232,False)
for x,stage in [(101,1),(238,2),(375,3)]:
 panel(x,128,115,160,'#735b3e',90);rp(x+10,138,95,140,'#324b6a',navy,150,-.38)
 if stage>=2:texture_poly(f'M{x+10} 221L{x+47} 197L{x+105} 217V278H{x+10}Z','#b2914a',gold,(x+10,195,x+105,278),130,-.28)
 if stage>=3:texture_poly(f'M{x+34} 245L{x+26} 205L{x+43} 168L{x+62} 210L{x+56} 248Z','#3b584a',green,(x+25,167,x+63,248),100,-1.2)
 ellipse(x+84,157,9,9,'#d8b773')
 line(f'M{x+57} 125l0 -6','#a69173',1.5)
# Work table and palette cups at actual depth.
wood_table('M69 389L514 371L567 468L86 506Z','M86 506L567 468V489L86 527Z')
line('M110 525V560M542 493V560','#403126',8)
for x,pal,basec in [(180,navy,'#335b82'),(330,gold,'#cda34f'),(474,green,'#446953')]:
 ellipse(x+4,459,37,24,'#372f2a',op=.45);ellipse(x,449,35,24,'#755a43','#b1966d',2.2);ellipse(x,448,29,18,basec)
 for _ in range(48):
  a=R.random()*math.tau;r=R.uniform(0,20);brush(x+math.cos(a)*r,448+math.sin(a)*r*.65,-.44,R.uniform(3,9),2,R.choice(pal),.64)
# brushes/rag/ceramic pot, ordinary non-interaction objects
path('M92 399l55 -7 10 16 -44 13Z','#a59a7a','#766c53',1)
for j in range(4):line(f'M{91+j*9} 387l{32+j*4} -15','#b49968',2)
ellipse(515,415,17,6,'#bbc1a2','#5e6456',1);path('M498 414l4 31h25l5 -31Z','#777b68','#4a524a',2)
for j in range(4):line(f'M514 418l{(j-1.5)*11} {-52-j*6}','#917450',2.5)
# Real easel, near canvas with unobtrusive frame latch at old coordinates.
path('M720 82L638 534H658L746 121L851 535H871L786 83Z','#7e5d3f','#473529',3)
panel(586,111,366,292,'#695039',190);rp(598,123,342,268,'#2b4762',navy,510,lambda x,y:math.atan2(y-185,x-780)+math.pi/2)
ellipse(856,174,33,33,'#e4bf73');ellipse(856,174,43,43,'url(#warm)')
texture_poly('M600 296L699 259L749 282L839 258L938 286V389H600Z','#b9974a',gold,(600,255,938,389),450,-.67)
texture_poly('M648 365Q634 288 658 207Q697 285 677 365Z','#385d4d',green,(634,205,700,366),160,-1.17)
path('M784 290L836 268L885 288V318H784Z','#dac6a0','#71583e',2)
path('M778 291L835 262L892 290L885 295L835 273L784 298Z','#865441','#6e4637',1.5)
rect(850,298,14,15,'#edc183')
finish('studio')
# 07 threshold: the small farmhouse from the reference painting, seen across the yard.
ambient(9207,True);distant_sky()
texture_poly('M0 350Q240 305 500 338Q770 308 1000 329V560H0Z','#a48a4c',gold,(0,301,1000,560),1250,lambda x,y:-1.1+.3*math.sin(x*.01))
# Narrow path to the door on front wall.
texture_poly('M478 451L544 451L674 560H390Z','#8a816b',wall+wood,(390,450,674,560),260,.1)
# The two illuminated/quiet apertures belong to the same building.
texture_poly('M92 170L500 94L914 172V453H92Z','#8b8473',wall+wood,(92,92,914,453),630,-.2,'#504d45')
path('M914 172L970 151V421L914 453Z','#5b6158','#3c4645',2)
path('M875 189L882 88H916V194Z','#73574b','#463e35',2);panel(876,83,46,12,'#786456',30)
texture_poly('M65 177L501 78L942 177L929 197L501 111L82 198Z','#755141',wood,(65,77,943,199),520,-.46,'#423a34')
for yy in [212,255,300,346,394,443]:
 line(f'M95 {yy}H913','#6e7067',1,.4)
for x in [116,146,446,506,548,823,869]:
 line(f'M{x} 204v24m-12 42v24m16 56v24m-14 46v24','#5d645d',1.5,.38)
# Perspective-grounded windows. Left dark with chair silhouette, right lit with sheer curtain.
arch_window(190,203,215,163,False);arch_window(578,203,211,163,True)
# The dark room is visible THROUGH the opening. Chair feet stand on the floor; front sill masks the lower frame.
rect(200,213,195,142,'#293941')
path('M200 329L395 316V355H200Z','#4b483e')
# legs behind the nearer seat plane
line('M300 314L299 346M260 310L257 343','#564d38',5)
path('M264 252L307 254V306L325 315L313 323L309 350H304L306 321L280 321L277 350H271L273 321L257 313Z','#817053','#37382f',1.7)
line('M263 272L307 274M264 287L307 289','#ae966d',2,.85)
line('M297 212V355M200 284H395','#66513e',4)
line('M184 370H411','#b48b60',4)
path('M588 213Q617 235 621 267V355H588Z','#d9c59c',op=.41);path('M779 213Q749 235 748 267V355H779Z','#d9c59c',op=.40)
path('M654 275Q656 249 679 242Q701 250 700 273L713 332H646Z','#656153',op=.38)
panel(449,239,116,212,'#6e5e4b',125);ellipse(550,359,5,5,'#bb9e71')
line('M463 252H550V433H463Z','#8e7e64',2)
path('M438 452H579L594 467H427Z','#7b7465','#544e43',1.4)
for x in [106,135,828,851,889]:line(f'M{x} 449l-6 -23l13 10m-7 13l-9 -11','#657355',2)
ellipse(858,83,31,31,'#dec181');ellipse(858,83,55,55,'url(#warm)')
finish('threshold')
# 08: a large canvas actually laid backwards along the wooden table.
ambient(9208);floor(540,414)
texture_poly('M35 92L955 92L980 466L20 466Z','#796048',wood,(20,90,980,466),850,.08,'#3e352c')
# A workbench with an old frame: its long back battens and reinforced brass corner angles.
path('M342 104L841 100L865 447L327 447Z','#d0bb95','#6e553a',3)
texture_poly('M349 108L835 108L855 440L337 440Z','#928265',['#a69980','#97846a','#b3a284','#806e55'],(336,106,856,440),400,1.5)
# stretcher beams with genuine grain and canvas edge
panel(348,120,477,48,'#795c3e',180);panel(337,170,45,273,'#745639',135);panel(807,170,44,271,'#745639',135);panel(382,337,425,100,'#775a3d',280)
for x,y in [(360,140),(813,140),(352,421),(828,421)]:
 path(f'M{x-6} {y-6}h28v10h-17v23h-11Z','#a58858','#554631',1.5);ellipse(x+2,y+1,2,2,'#c5a979')
# Keep the clue on a work-note, use rubbed arcs and stop marks instead of instructional arrows.
book(78,133,234,221)
for xx,ang in [(126,0),(195,math.pi),(267,math.pi/2)]:
 ellipse(xx,237,24,24,'#bba884','#82704d',1)
 dx,dy=math.cos(ang),math.sin(ang)
 line(f'M{xx+dx*22} {237+dy*22}L{xx+dx*31} {237+dy*31}','#756145',4,.8)
 for j in range(5):
  a=ang-.28+j*.14;line(f'M{xx+math.cos(a)*23} {237+math.sin(a)*23}L{xx+math.cos(a)*27} {237+math.sin(a)*27}','#8f7558',1.4,.7)
for xx,ang in [(419,0),(570,math.pi),(721,math.pi/2)]:
 ellipse(xx,240,44,44,'#4a4035','#aa9168',4)
 ellipse(xx,240,32,32,'#6e5940','#856948',2)
 dx,dy=math.cos(ang),math.sin(ang)
 line(f'M{xx+dx*44} {240+dy*44}L{xx+dx*50} {240+dy*50}','#bead83',4,.7)
 for phi in [-.35,-.17,.08,.25]:
  a=ang+phi;line(f'M{xx+math.cos(a)*45} {240+math.sin(a)*45}L{xx+math.cos(a)*49} {240+math.sin(a)*49}','#9c8563',1.1,.6)
panel(420,359,330,85,'#664b34',210);ellipse(585,401,13,8,'#bca16a','#3b3028',2)
finish('frame_back')
# 10 the inn back room: album on a realistically low, approachable desk; fireplace and a doorway.
ambient(9210);floor(610,413)
ellipse(139,340,350,285,'url(#warm)')
# brick surround, warm fire within hearth
texture_poly('M20 93L177 93V403H20Z','#6c5748',wood+wall,(20,93,178,403),290,0,'#4a3f36')
path('M43 181Q97 119 153 181V395H43Z','#2b2b2b','#94785e',6)
for y in [113,145,177,215,253,292,330,369,400]:line(f'M20 {y}H177','#4f4942',1.5,.6)
path('M77 371l32 -12l19 14l-10 9H68Z','#704a32','#302923',1.4);ellipse(96,340,86,108,'url(#warm)')
path('M76 366Q68 345 91 318Q91 349 108 335Q118 349 114 367Z','#aa7642',op=.75)
panel(10,93,177,19,'#8a6647')
# Distant wooden door, two meter scale relative to the album
panel(706,126,178,281,'#76543c',230);rect(721,140,147,255,'#2c302d','#b7986a',2)
path('M722 139L765 163V395L723 395Z','#866547','#4d3b2e',2)
ellipse(750,274,5,7,'#b9a16a','#544638',1)
arch_window(902,103,80,169,False)
# wallpaper ribs and lit wall
for x in [226,381,537,676,895]:line(f'M{x} 34V409','#2c3b3a',1.4,.38)
wood_table('M72 315L480 258L645 403L73 468Z','M73 468L645 403V437L73 504Z')
path('M96 494V560H120L138 489M580 443V560H601L613 441Z','#4f382c','#332c27',2)
path('M174 299Q245 281 314 273Q393 250 472 277L462 368Q397 358 320 387Q240 387 174 369Z','#d4bc91','#7d6348',2.7)
line('M314 273L320 387','#7e674d',3.5)
for y in range(310,353,8):line(f'M188 {y}L291 {y-10}','#8b7656',1.1,.6)
path('M323 304L417 286L427 344L343 354L335 335L346 329Z','#b5a080','#6f5c49',2)
path('M342 307L407 296L414 337L354 344Z','#52616a')
cup(552,352,.75);paper(504,303,57,30,-11)
line('M168 368L174 372M468 367L460 378','#765c43',2,.8)
finish('album')
# 11 flower shop: a recognizable florist, shelf, folded paper, plants, human shopkeeper.
ambient(9211,True);distant_sky()
texture_poly('M20 53H980V457H20Z','#3c514c',green+wall,(20,52,980,457),560,-.12)
texture_poly('M20 43L980 43L1000 99H0Z','#72523e',wood,(0,42,1000,100),220,.07,'#493e34')
for x in range(33,980,110):line(f'M{x} 46l-30 50','#aa8258',2,.38)
panel(58,77,332,357,'#554c3c',230);rect(73,92,302,328,'#45534b','#a38b62',2)
# A shelf in the lit interior behind the keeper: vases, a tiny framed botanical print.
panel(82,151,279,12,'#806244',70);panel(94,108,63,38,'#6c5740',30)
for x in [112,324]:
 path(f'M{x-12} 122Q{x-15} 138 {x-8} 148H{x+8}Q{x+15} 138 {x+12} 122Z','#7c876b','#4c5b4e',1.5)
 line(f'M{x} 127l6 -30m-6 20l-10 -9','#78946e',2)
# Human silhouette with authentic head/shoulder relations, existing animation eyes/mouth align.
texture_poly('M95 267L143 232L196 219L252 219L302 241L327 274V410H91Z','#5f594d',wood+green,(90,218,330,412),330,1.48,'#34372e')
path('M171 138Q196 114 230 111Q267 112 279 140L280 165L275 211L256 235L203 235L177 212Z','#9b785e','#5e5144',2)
path('M171 138Q184 102 227 101Q270 108 284 144L291 147L165 151Z','#4d574b','#333c35',2)
line('M190 147Q220 139 258 147','#77806b',4,.6)
path('M177 163Q190 155 198 158L201 187Q195 213 206 231L188 220L177 191Z','#80624f',op=.64)
line('M193 157L213 155M238 156L258 160','#54493e',1.8);ellipse(205,161,3,3,'#32433f');ellipse(247,161,3,3,'#32433f')
line('M225 170L220 187L229 191M210 205Q226 209 244 204','#815e51',1.8)
path('M195 202Q226 216 263 199L260 226L234 241L204 231Z','#86816e','#655d50',1.4)
for i in range(55):
 x=R.uniform(207,254);y=R.uniform(211,231);brush(x,y,1.4,R.uniform(4,10),1.4,R.choice(['#b9b19b','#bab7a0','#6d7164']),.65)
path('M113 275Q130 268 145 291L177 346L214 361L203 382L152 371L123 335Z','#6d6550','#453e30',2)
path('M290 274Q312 269 321 293L309 348L270 375L249 359L281 337Z','#6a634f','#453d31',2)
path('M174 346Q190 344 205 354L226 369Q229 375 215 382L194 377L172 366Z','#b08b6b','#735548',1.5)
path('M271 349Q256 345 240 357L221 369Q219 377 232 382L252 376L276 363Z','#b08b6b','#735548',1.5)
for n in range(3):
 line(f'M{198+n*4} {356+n*3}l13 8','#765746',1)
 line(f'M{248-n*4} {356+n*3}l-13 8','#765746',1)
# Counter top anchors both hands; behind is a display of real florist items.
path('M73 386L375 381L420 413L45 424Z','#95744e','#49372c',2)
panel(52,418,350,40,'#6c4f37')
# Order is a single old ledger hanging by clip, text integrated.
panel(500,96,400,122,'#6d523b',200)
texture_poly('M510 108H890V209H510Z','#c1af8b',['#d1bd98','#a88f6f','#d3c19e','#b4a07c'],(510,108,890,209),130,.08)
ellipse(700,109,4,4,'#544438');text(700,124,'旧订单',18,'#6a5440')
for yy,t in [(150,'十月廿二　　三枝　红绳'),(176,'十月廿三　　三枝　麻绳'),(201,'十月廿四　　两枝　麻绳')]:text(700,yy,t,17,'#63533f')
# Bouquet display table at foreground and actual loose flowers/twined wraps.
panel(491,407,463,32,'#85714c',170);line('M509 439V522M935 439V522','#44382c',8)
for x,count,cord in [(572,3,'#ab5546'),(720,3,'#c5a170'),(872,2,'#c5a170')]:
 ellipse(x,409,46,10,'#4f4839',op=.7)
 # Long paper cone around stems, realistic folds, tied with a small cord.
 path(f'M{x-51} 284Q{x-14} 273 {x+43} 282L{x+26} 404Q{x} 421 {x-24} 404Z','#ae9f7f','#74694f',2)
 path(f'M{x-51} 284L{x-24} 404L{x+1} 389Z','#8f8268',op=.72)
 line(f'M{x+2} 294L{x+26} 404','#ccb38a',1.8,.7)
 for j in range(count):
  xx=x+(j-(count-1)/2)*25;yy=254+(j%2)*14
  line(f'M{x+j*4-4} 397Q{xx} 325 {xx} {yy+4}','#69876c',3.5)
  path(f'M{xx} {yy+30}Q{xx-28} {yy+4} {xx-17} {yy+33}Q{xx-3} {yy+39} {xx} {yy+30}Z','#607d59')
  path(f'M{xx} {yy+24}Q{xx+25} {yy+4} {xx+16} {yy+26}Z','#6c8869')
  for k in range(5):
   an=k*math.tau/5;ellipse(xx+8*math.cos(an),yy+8*math.sin(an),8,4,'#a89bb6','#7d6e87',.8)
  ellipse(xx,yy,4,4,'#c2a95f')
 line(f'M{x-38} 345Q{x} 355 {x+33} 345','#504739',7)
 line(f'M{x-38} 345Q{x} 355 {x+33} 345',cord,3.5)
 line(f'M{x} 352q-18 -19 -18 -4q6 12 18 4q18 -16 17 -4q-4 10 -17 4l10 20',cord,2)
# innocuous glass jar and folded wrap at edge of counter without billboard.
path('M425 347H464L460 402H429Z','#71877b','#a1ae8a',2,.66);ellipse(444,346,20,5,'#899d87','#cbb994',1)
for k in range(3):line(f'M{442+k*6} 360l{(k-1)*15} -65','#708b66',3)
texture_poly('M0 460L1000 460V560H0Z','#5a5346',wood+wall,(0,460,1000,560),350,-.08)
finish('florist')
# 18 threshold: inside the old frame, view through a genuine door opening, not a flat rectangle.
ambient(9218,True);distant_sky()
texture_poly('M0 311Q281 280 545 321T1000 300V560H0Z','#ac8b48',gold,(0,280,1000,560),1120,-.9)
texture_poly('M488 351L536 349L626 560H398Z','#9c876a',wall+wood,(397,349,627,560),350,.1)
# distant stone farmhouse related to frame in scene17 and chapter 1.
texture_poly('M421 215L516 177L611 215V316H421Z','#8a8271',wall+wood,(421,177,611,316),180,-.2,'#514e45')
path('M410 219L515 168L621 219L615 228L515 188L417 226Z','#7d5140','#47352f',2)
arch_window(440,235,40,46,True);arch_window(550,235,40,46,False)
panel(506,241,24,75,'#66543f',35)
ellipse(560,111,27,27,'#d8bc82');ellipse(560,111,50,50,'url(#warm)')
# Jambs recede at the edges, shadows supply the depth and moving-in feel.
texture_poly('M0 0H365L390 402L205 560H0Z','#27373a',wall+wood,(0,0,390,560),850,1.3,'#44403a')
texture_poly('M641 0H1000V560H795L620 402Z','#293a3d',wall+wood,(620,0,1000,560),850,1.3,'#43413b')
path('M335 0L370 0L397 403L359 432Z','#6a503a','#3c312a',2)
path('M629 0L665 0L644 432L606 403Z','#73583f','#3d332a',2)
panel(365,42,275,55,'#73543b',120)
texture_poly('M394 403L605 403L799 560H204Z','#83766a',wall+wood,(204,403,799,560),520,.2,'#524f45')
for y in [430,473,535]:line(f'M{394-(y-403)*1.2} {y}H{605+(y-403)*1.2}','#685f51',2.2,.7)
ellipse(500,435,38,24,'#6d5f4a','#b89b62',2);small_symbol(500,435,'left',.66)
finish('crossing')
# Deterministic vector sources -> compact JPEGs, preserving original reference exactly.
for name in ['station','inn','cabinet','street','studio','threshold','frame_back','album','florist','crossing']:
 p=BASE/(name+'.svg')
 with tempfile.TemporaryDirectory() as tmp:
  out=Path(tmp)/'scene.png';subprocess.run(['inkscape',str(p),'--export-filename='+str(out)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  Image.open(out).convert('RGB').save(p.with_suffix('.jpg'),quality=88,optimize=True)
 p.unlink()
