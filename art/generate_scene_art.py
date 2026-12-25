import math, random
from pathlib import Path
from PIL import Image
BASE=Path(__file__).resolve().parent
ART=BASE
W,H=1000,560
R=random.Random()
P=[];C=0
def start(seed):
 global P,C
 R.seed(seed);P=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 560" width="1000" height="560">'];C=0
def finish(name): (ART/f'{name}.svg').write_text(''.join(P)+'</svg>',encoding='utf-8')
def path(d,fill,stroke='none',width=1,op=1):P.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" opacity="{op}" stroke-linejoin="round" stroke-linecap="round"/>')
def rect(x,y,w,h,c,stroke='none',sw=1):P.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>')
def ellipse(x,y,rx,ry,c,stroke='none',sw=1,op=1):P.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
def line(d,c,w=2,op=1):path(d,'none',c,w,op)
def brush(x,y,a,l,w,c,op):
 dx,dy=math.cos(a),math.sin(a);nx,ny=-dy,dx
 pts=[(x-dx*l*.5+nx*w*.4,y-dy*l*.5+ny*w*.4),(x+dx*l*.45+nx*w*.5,y+dy*l*.45+ny*w*.5),(x+dx*l*.54-nx*w*.15,y+dy*l*.54-ny*w*.15),(x+dx*l*.38-nx*w*.45,y+dy*l*.38-ny*w*.45),(x-dx*l*.5-nx*w*.43,y-dy*l*.5-ny*w*.43)]
 path('M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'Z',c,op=round(op,2))
def paint(d,base,colors,box,n=250,angle=0,length=(7,25),width=(3,8),outline=None):
 global C;C+=1
 path(d,base);P.append(f'<defs><clipPath id="c{C}"><path d="{d}"/></clipPath></defs><g clip-path="url(#c{C})">')
 x0,y0,x1,y1=box
 for _ in range(n):
  x=R.uniform(x0,x1);y=R.uniform(y0,y1)
  a=(angle(x,y) if callable(angle) else angle)+R.uniform(-.32,.32)
  brush(x,y,a,R.uniform(*length),R.uniform(*width),R.choice(colors),R.uniform(.35,.9))
 P.append('</g>')
 if outline:line(d,outline,2,.8)
def rp(x,y,w,h,base,colors,n=120,angle=0,outline=None):
 paint(f'M{x} {y}h{w}v{h}h-{w}Z',base,colors,(x,y,x+w,y+h),n,angle,outline=outline)
navy=['#183250','#203d60','#365780','#496b8d','#25496d','#617e9b']
wood=['#5a443a','#74523e','#906847','#583b35','#a27b55','#604b3c']
gold=['#a67c35','#bf9341','#d7ae59','#e3be70','#efcf87','#967947']
wall=['#465566','#586274','#6c726f','#394957','#7a8077','#334a60']
green=['#344a46','#455b50','#657062','#78917b','#254742']
def sky():
 paint('M0 0H1000V560H0Z','#244163',navy,(0,0,W,H),2400,lambda x,y: math.atan2((y-145)*1.2,x-(730 if x>500 else 260))+math.pi/2,(8,33),(3,10))
 for x,y in [(42,60),(245,41),(481,65),(690,38),(895,42)]:
  for a in range(7):brush(x+6*math.cos(a*.9),y+6*math.sin(a*.9),a*.9+1.57,10,3,R.choice(gold),.9)
  ellipse(x,y,3,3,'#f8daa0')
def room(seed=0):
 rp(0,0,1000,560,'#4e5862',wall,2500,-.2)
 paint('M0 410L1000 410V560H0Z','#665042',wood,(0,409,1000,560),900,lambda x,y:math.atan2(y-415,x-470),(10,27),(3,8))
 line('M0 410H1000','#3b3837',6)
 for x in range(-300,1400,150):line(f'M500 410L{x} 560','#443b38',2,.55)
 for y in [445,480,525]:line(f'M0 {y}H1000','#4d4238',2,.66)
def lamp(x,y):
 ellipse(x+44,y+34,72,73,'#d4aa54',op=.12);ellipse(x+44,y+34,53,57,'#eab85d',op=.14)
 path(f'M{x+16} {y+5}L{x+71} {y+5}L{x+82} {y+20}L{x+4} {y+20}Z','#806744','#392f2c',3)
 rect(x+17,y+22,56,67,'#e6bc66','#a47845',4)
 for a in range(22):brush(x+R.uniform(20,70),y+R.uniform(25,84),1.4,R.uniform(8,25),4,R.choice(['#ffe1a0','#efc979','#f7d58c']),.8)
 line(f'M{x+44} {y+19}V{y+89}','#785937',3)
 path(f'M{x+10} {y+89}H{x+78}L{x+68} {y+100}H{x+22}Z','#7c6040','#322d2e',3)
def frame(x,y,w,h):
 rp(x,y,w,h,'#74563e',wood,90,0,'#2b3036');rect(x+10,y+10,w-20,h-20,'#273b50','#bc955b',2)
def symbol(x,y,kind):
 if kind=='iris':
  path(f'M{x} {y+19}Q{x-30} {y-10} {x-8} {y-27}Q{x} {y-8} {x+8} {y-27}Q{x+30} {y-10} {x} {y+19}Z','#cbb1d3','#e3cda4',2);line(f'M{x} {y+14}v21','#93ac83',4)
 elif kind=='star':
  pts=[]
  for i in range(12):
   a=i*math.pi/6-math.pi/2;r=24 if i%2==0 else 10;pts.append((x+math.cos(a)*r,y+math.sin(a)*r))
  path('M'+'L'.join(f'{a},{b}' for a,b in pts)+'Z','#e1b766','#f5dba1',1.5)
 else:
  ellipse(x,y,26,26,'#dcba76');ellipse(x+9,y-3,22,22,'#2f4152')
  if kind=='left':path(f'M{x-27} {y-10}L{x-16} {y-4}L{x-27} {y+3}Z','#2f4152')
  if kind=='right':path(f'M{x+5} {y-25}L{x+15} {y-14}L{x+19} {y-25}Z','#2f4152')
def cabinet_box(x,y,w,h,kind):
 rp(x,y,w,h,'#554b44',wood,240,1.44,'#312e2a')
 rect(x+10,y+10,w-20,h-20,'#423b37','#a47d59',3)
 ellipse(x+w/2,y+h*.46,43,43,'#293b4b','#ba9868',2);symbol(x+w/2,y+h*.46,kind)
 ellipse(x+w*.83,y+h*.7,7,8,'#ceab65','#544433',1)
# 01 railway station
start(28);room()
paint('M20 30Q260 -30 513 30V365H20Z','#1d304c',navy,(0,0,520,365),950,-.4)
rp(31,50,460,304,'#273f5b',navy,470,lambda x,y:math.atan2(y-150,x-250)+1.57)
# The window overlooks a deserted railway platform, not a generic room view.
paint('M35 300L105 253L180 278L230 232L291 275L371 253L491 300V350H35Z','#3b6571',green,(35,220,491,350),330,-.75)
# Distant station canopy and platform in perspective.
paint('M49 170L197 128L462 157L480 185L185 159L49 203Z','#53636b',wall,(45,125,480,205),170,-.12,(5,16),(2,5),'#253b4a')
for xx,yy in [(76,188),(179,163),(308,168),(452,180)]:
 line(f'M{xx} {yy}L{xx} 282','#5d5e55',5)
paint('M35 276L491 242V279L35 322Z','#8a8270',['#797e75','#9a906f','#626e71','#b3a280'],(35,242,491,322),300,-.07,(8,23),(3,6),'#4b5052')
line('M35 314L491 274','#cbb480',3)
# Paired rails and ties converge toward the far end of the platform.
for i in range(10):
 x=40+i*45; y=329-i*4.1
 line(f'M{x} {y+8}L{x+22} {y-12}','#553f37',5,.9)
line('M35 340L491 294','#293b48',7);line('M35 325L491 281','#283a47',6)
line('M35 336L491 291','#9a9e95',2);line('M35 322L491 278','#a0a49b',2)
# Station placard and a bench beneath the roof.
rect(317,171,128,31,'#263d50','#be9a65',2)
P.append('<text x="381" y="193" font-family="Noto Serif CJK SC,serif" font-size="20" text-anchor="middle" fill="#e5c799">车 站</text>')
rect(346,245,60,8,'#765b46','#3f4f50',1);line('M356 252V270M396 252V265','#554c40',4)
line('M31 207H491M261 51V353','#76593e',13)
line('M35 354H490','#d7ab61',4)
rp(92,335,220,33,'#9d7346',wood,120,0);lamp(150,205)
frame(515,108,470,329)
for x,kind in [(560,'moon'),(714,'iris'),(855,'star')]:
 rp(x,230,114,118,'#3a4c51',green,55,.3,'#b68d56');symbol(x+57,284,kind)
line('M570 169Q702 145 774 180T946 174','#d3ad6b',2.5)
line('M609 185Q700 203 741 192T923 207','#83a398',3)
rp(10,447,980,75,'#645042',wood,350,0)
finish('station')
# 02 inn
start(12);room()
rp(0,0,150,410,'#395a60',green,500,1.53)
rp(718,110,259,296,'#443a36',wood,400,1.55,'#261f21')
# Advance the old random sequence separately to preserve the existing Mara portrait and room.
saved_p_len=len(P);saved_rng=R.getstate();saved_c=C
for yy in [132,225,318]:
 for xx in [739,816,894]:rp(xx,yy,63,74,'#5a493e',wood,35,1.57,'#b38f68')
old_room_rng=R.getstate()
del P[saved_p_len:];C=saved_c;R.setstate(saved_rng)
for xx,kind in [(734,'left'),(814,'right'),(894,'star')]:
 rp(xx,165,66,200,'#5a493e',wood,80,1.57,'#b38f68')
 ellipse(xx+33,241,21,21,'#293b4b','#ba9868',1)
 P.append(f'<g transform="translate({xx+33} 241) scale(.48) translate({-(xx+33)} -241)">');symbol(xx+33,241,kind);P.append('</g>')
 ellipse(xx+51,313,4,5,'#ceab65')
rect(735,121,227,31,'#7a6245','#b38f68',1)
P.append('<text x="848" y="142" font-family="Noto Serif CJK SC,serif" font-size="19" text-anchor="middle" fill="#e5ca95">寄存柜</text>')
rect(15,70,135,75,'#3b4e57','#bd9a69',2)
P.append('<g transform="translate(82 96) scale(.7) translate(-82 -96)">');symbol(82,96,'iris');P.append('</g>')
P.append('<text x="82" y="134" font-family="Noto Serif CJK SC,serif" font-size="19" text-anchor="middle" fill="#e5ca95">鸢尾旅店</text>')
R.setstate(old_room_rng)
# warm corridor window
rp(189,55,208,256,'#263d58',navy,300,-.6,'#987246')
line('M293 55V312M189 183H397','#a07f55',8)
lamp(220,235)
# woman, single consistent design, warm dark shawl and gray hair
paint('M447 233 Q423 262 427 386H635Q632 267 592 232Z','#644450',['#543848','#714850','#875758','#543b4b','#986b62'],(425,232,637,386),550,1.46,(5,18),(2,6),'#342b37')
paint('M490 135 Q515 113 546 118 Q577 125 589 152L584 215L568 236L510 233L484 211Z','#a98f79',['#8b817b','#c0ada0','#d0b8a0','#a18b82','#d4c4a9'],(478,112,590,239),370,-.7,(3,14),(2,5),'#463b3d')
paint('M500 144Q522 131 546 140Q567 150 568 170L573 187L566 194Q558 222 538 225Q511 218 503 197L495 179Z','#c99e75',['#b98265','#d5ac82','#d8b590','#93695b','#e4b78c'],(493,138,575,227),240,-.5,(3,10),(1.5,4),'#765949')
line('M510 171Q519 166 526 170M545 170Q555 166 562 172','#674f45',2.1)
ellipse(520,175,3,4,'#37464a');ellipse(552,175,3,4,'#37464a')
line('M534 177L531 190L538 191M521 204Q534 207 548 202','#8d5c51',2)
path('M493 223L534 240L567 221L590 252L549 276L516 255L473 247Z','#b49365','#7b5a42',2)
rp(368,345,305,90,'#775943',wood,330,0,'#3a3331')
rp(80,412,302,83,'#6d523e',wood,400,0,'#382f2b')
for xx in [154,291]:
 ellipse(xx,442,42,18,'#c9a36d','#9a7647',2);ellipse(xx,442,25,10,'#697381','#e7cba0',3)
rect(140,408,27,27,'#abb6a5','#6c725f',2);ellipse(153,409,14,5,'#604e3d');line('M168 416Q182 418 168 430','#acae98',4)
line('M110 467L95 550M355 467L372 550','#3b332d',8)
finish('inn')
# 03 close-up cupboard
start(21);room()
rp(50,77,930,391,'#604c43',wood,1800,1.55,'#3b3030')
frame(83,130,283,172);rp(107,152,235,123,'#d1b68a',['#c3a77b','#dfc89b','#b69b73'],150,.1)
line('M224 150V276','#887355',2)
for y in [171,189,210,231,252]:line(f'M123 {y}H207M240 {y}H324','#756d57',1.1)
for x,k in [(403,'left'),(594,'right'),(783,'star')]:cabinet_box(x,177,172,243,k)
 # No painted UI frames: the navigation is drawn once in the reserved floor area.
finish('cabinet')
# 04 street night
start(36);sky()
paint('M0 436L1000 417V560H0Z','#74694d',gold,(0,410,1000,560),1100,-.08,(9,33),(3,8))
for x in range(-300,1500,90):line(f'M500 420L{x} 560','#4d5360',2,.5)
for x,y,w,h,r in [(303,200,180,241,82),(508,182,195,258,88),(744,200,192,240,76)]:
 paint(f'M{x} {y}L{x+w/2} {y-r}L{x+w} {y}V{y+h+44}H{x}Z','#7d7b67',wall,(x,y-r,x+w,y+h+44),520,-.33)
 paint(f'M{x-14} {y+9}L{x+w/2} {y-r-9}L{x+w+15} {y+9}Z','#694d45',wood,(x-20,y-r-16,x+w+20,y+18),300,-.8,outline='#393b46')
 rp(x+49,y+97,w-98,153,'#293e4a',navy,180,1.5,'#9f7c56')
 ellipse(x+w-58,y+180,5,5,'#cfac65')
 rect(x+w/2-25,y+49,50,28,'#82745a','#a18c67',2)
 rect(x+12,y+30,39,45,'#374c5d','#aa9469',3)
 line(f'M{x+31} {y+31}V{y+74}','#977653',3)
line('M184 205V496','#3a3634',13)
ellipse(184,502,36,8,'#51483f',op=.9)
lamp(143,127)
finish('street')
# 05 artist studio
start(52);room()
for x in [73,523]:
 rect(x,62,7,351,'#333d43')
# study cards
for x,stage in [(101,1),(238,2),(375,3)]:
 frame(x,128,115,160);rp(x+12,140,91,136,'#345a85',navy,240,-.3)
 if stage>=2:rp(x+12,215,91,61,'#ad8939',gold,180,-.64)
 if stage>=3:paint(f'M{x+38} 240L{x+26} 184L{x+43} 151L{x+63} 199L{x+58} 242Z','#426252',green,(x+25,150,x+65,243),145,-1.0)
 ellipse(x+83,157,10,10,'#e8c35d')
rp(86,393,475,113,'#735740',wood,700,0,'#332f2e')
for x,pal,base in [(180,navy,'#335b82'),(330,gold,'#cda34f'),(474,green,'#446953')]:
 ellipse(x,452,43,32,'#382e29','#aa8c5c',3);ellipse(x,447,34,24,base)
 for _ in range(75):
  a=R.random()*6.283;r=R.uniform(0,24);brush(x+math.cos(a)*r,447+math.sin(a)*r*.7,-.5,R.uniform(4,11),3,R.choice(pal),.75)
# easel
path('M711 86L633 531H657L739 131L843 531H867L784 85Z','#765b45','#342e2c',3)
frame(586,111,366,292)
rp(600,125,338,264,'#263f5a',navy,900,lambda x,y:math.atan2(y-170,x-800)+1.57)
ellipse(857,175,34,34,'#e5ba65')
paint('M600 292L695 260L750 279L839 255L938 280V389H600Z','#c6a34f',gold,(600,252,938,389),600,-.65)
paint('M648 365Q635 288 657 208Q697 285 677 365Z','#345e53',green,(635,205,700,366),260,-1.17)
path('M784 290L836 268L885 288V318H784Z','#dfc89a','#71583e',2)
line('M782 290L835 264L887 290','#8f5f45',6)
rect(850,298,14,15,'#f7d38a')
finish('studio')
# final uses original concept art, letterboxed to 1000x560 without distortion,
# materialized original is a separate input copied by the build step.
