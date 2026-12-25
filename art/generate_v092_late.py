"""Six V0.9.2 oil-vector scene rebuilds, editable geometry with deterministic brush textures.
No generated-image service, no imported photography. World coordinates 1000x560.
"""
from pathlib import Path
import math, random, subprocess, tempfile
from PIL import Image
BASE=Path(__file__).resolve().parent
exec((BASE/'generate_scene_art.py').read_text().split('# 01 railway station')[0])
names=[]
def grad(id, stops, x1=0,y1=0,x2=1,y2=1):
 P.append(f'<defs><linearGradient id="{id}" x1="{x1*100}%" y1="{y1*100}%" x2="{x2*100}%" y2="{y2*100}%">'+''.join(f'<stop offset="{z*100}%" stop-color="{c}"/>' for z,c in stops)+'</linearGradient></defs>')
 return f'url(#{id})'
def radial(id,color, opacity=.9):
 P.append(f'<defs><radialGradient id="{id}"><stop offset="0%" stop-color="{color}" stop-opacity="{opacity}"/><stop offset="47%" stop-color="{color}" stop-opacity="{opacity*.32}"/><stop offset="100%" stop-color="{color}" stop-opacity="0"/></radialGradient></defs>')
 return f'url(#{id})'
def tex(d,base,colors,box,n=300,a=0,l=(6,18),w=(1.5,4),outline=None):
 # Small varied impasto marks, translucent rather than hard geometric confetti.
 global C;C+=1;path(d,base)
 P.append(f'<defs><clipPath id="c{C}"><path d="{d}"/></clipPath></defs><g clip-path="url(#c{C})">')
 x0,y0,x1,y1=box
 for _ in range(n):
  x=R.uniform(x0,x1);y=R.uniform(y0,y1);angle=a(x,y) if callable(a) else a
  brush(x,y,angle+R.uniform(-.3,.3),R.uniform(*l),R.uniform(*w),R.choice(colors),R.uniform(.18,.48))
 P.append('</g>')
 if outline:line(d,outline,1.8,.85)
def block(x,y,w,h,base,colors,n=150,a=0,outline=None):tex(f'M{x} {y}h{w}v{h}h{-w}Z',base,colors,(x,y,x+w,y+h),n,a,outline=outline)
def glow(cx,cy,rx,ry,color='#edbe68',alpha=.65):
 global C;C+=1;ellipse(cx,cy,rx,ry,radial(f'g{C}',color,alpha))
def finish_scene(n):finish(n);names.append(n)
stone=['#7d7561','#8c8068','#5b615c','#666962','#a29070','#534d46']
blue=['#19324b','#364b63','#405b70','#294052','#5c7380']
greens=['#6c7954','#5d6848','#a69666','#495c4a','#88916a']
warm=['#a17c51','#654731','#9b6740','#bc9860','#4d362e','#d0a16b']
iron=['#374449','#68716a','#786c57','#28363a']
def bg_sky():
 block(0,0,1000,560,grad('sky',[(0,'#26364f'),(.7,'#405a66'),(1,'#82765e')],0,0,0,1),blue,1250,-.14)
 for i in range(80):
  x=R.uniform(0,1000);y=R.uniform(6,190);ellipse(x,y,R.uniform(.45,1.4),.65,R.choice(['#b9ac82','#8c9493','#c7af7d']),op=.6)
def masonry(d,box, rows=7, perspective=False):
 x0,y0,x1,y1=box
 tex(d,grad(f'm{C}',[(0,'#535c5c'),(.42,'#747064'),(1,'#3a4244')]),stone,box,950,0,(8,25),(2,6))
 global_dummy=0
 # irregular stonework, clipped into plane; each course carries bevel and hairline.
 cid=f'brick{C}';P.append(f'<defs><clipPath id="{cid}"><path d="{d}"/></clipPath></defs><g clip-path="url(#{cid})">')
 step=(y1-y0)/rows
 for i in range(rows+1):
  yy=y0+step*i
  # mildly sloped courses follow wall recession
  end_y=yy+((yy-220)*.075 if perspective else 0)
  line(f'M{x0} {yy}L{x1} {end_y}','#343c3d',2.8,.85);line(f'M{x0} {yy+2}L{x1} {end_y+2}','#a09279',1,.42)
  off=(i%2)*60
  for x in range(int(x0)-30+off,int(x1)+110,110):
   xx=x+R.uniform(-16,16);yy2=yy+((yy-220)*.075*(xx-x0)/(x1-x0) if perspective else 0)
   line(f'M{xx:.1f} {yy2:.1f}l{R.randint(-4,5)} {step:.1f}','#414547',2.0,.75)
   line(f'M{xx+2:.1f} {yy2:.1f}l{R.randint(-4,5)} {step:.1f}','#aba084',.7,.42)
 P.append('</g>')
def cobbles(vx=475,vy=217):
 d=f'M0 345L{vx-22} {vy}L{vx+43} {vy}L1000 363V560H0Z'
 tex(d,grad('wet',[(0,'#626b62'),(.7,'#3c5054'),(1,'#6c6b58')],0,0,0,1),stone+blue, (0,vy,1000,560),1100,lambda x,y:math.atan2(y-vy,x-vx), (7,29),(2,5))
 # actual plane grid with receding spacing; rows are irregular blocks
 for x in range(-600,1700,138):line(f'M{vx} {vy}L{x} 560','#252d33',1.65,.65)
 for y in [247,264,290,327,375,440,522]:
  line(f'M0 {y}Q{vx} {y-9} 1000 {y+6}','#272f34',2.0,.6);line(f'M0 {y+3}Q{vx} {y-6} 1000 {y+9}','#b0a386',.85,.3)
 for i in range(90):
  x=R.uniform(15,985);y=R.uniform(350,559);brush(x,y,-.08,R.uniform(5,25),1.7,R.choice(['#c0a16d','#78a3aa','#9a957f']),.32)
def lantern(x,y,s=1,lit=False):
 # Hexagonal street lantern, lens center sits at local (0,0); actual top bracket and stem.
 P.append(f'<g transform="translate({x} {y}) scale({s})">')
 if lit:glow(0,1,86,77,'#efbb65',.82)
 path('M-24 -31L-16 -38L15 -38L29 -29L24 -23H-25Z','#222e31','#80755b',1.6)
 path('M-31 -24L-24 -32L25 -32L31 -24L23 -18H-22Z','#3f423b','#a08a5f',1.4)
 path('M-22 -18L-16 25H16L24 -18Z','#756949' if lit else '#304245','#b79a65' if lit else '#746b55',1.5)
 path('M-20 -17L-8 -16L-6 23L-15 23Z','#e6b45c' if lit else '#4b5a5a',op=.7)
 path('M-6 -17L8 -17L6 23H-5Z','#f9d99a' if lit else '#526461',op=.85)
 path('M10 -16L22 -17L15 23H8Z','#b88a49' if lit else '#3f4f51',op=.88)
 line('M-8 -18L-6 25M8 -18L6 25','#454331',2)
 path('M-17 25H17L23 30H-24Z','#514d3b','#a89266',1.3)
 path('M-8 30H8L5 40H-6Z','#323f3e','#82795c',1)
 if lit:
  glow(0,1,25,35,'#ffddb5',.55)
 P.append('</g>')
def wall_lamp(y=145,x=568,lit=False):
 # cast-iron post planted on curb; arm and lantern share one support.
 ellipse(x-21,476,34,7,'#202c30',op=.55)
 path(f'M{x-32} 473L{x-28} 457L{x-14} 451L{x-12} {y+28}L{x-2} {y+28}L{x+1} 452L{x+11} 459L{x+16} 472Z','#303a3d','#887d63',1.35)
 line(f'M{x-23} 458L{x-17} {y+31}','#8b8b6f',2,.54)
 path(f'M{x-22} {y+32}Q{x-33} {y+13} {x-26} {y-12}Q{x-22} {y-40} {x} {y-47}L{x+8} {y-47}L{x+8} {y-38}L{x} {y-38}Q{x-17} {y-28} {x-17} {y-14}Q{x-20} {y+10} {x-7} {y+25}Z','#35403e','#877f62',1.8)
 lantern(x+23,y,1.22,lit)
def small_book(x,y,w=225,h=90):
 path(f'M{x+5} {y+8}L{x+w+12} {y-5}L{x+w+32} {y+h}L{x+18} {y+h+18}L{x-1} {y+h+8}Z','#43362e',op=.7)
 path(f'M{x} {y}L{x+w} {y-12}L{x+w+22} {y+h}L{x+12} {y+h+14}Z','#8b6e4f','#372e27',2)
 path(f'M{x+4} {y+3}L{x+w-4} {y-9}L{x+w+16} {y+h-6}L{x+13} {y+h+7}Z','#b9aa86','#76654d',1.1)
 line(f'M{x+w/2} {y-3}l11 {h+3}','#8b775a',1.2)
 for i in range(5):
  yy=y+15+i*12
  line(f'M{x+19} {yy}l{w*.37} -6M{x+w*.57+8} {yy-5}l{w*.34} -5','#70654c',.85,.55)
 for i in range(25):brush(x+R.uniform(12,w),y+R.uniform(4,h),.08,R.uniform(3,9),.7,'#8c7d62',.25)
def iron_handle(cx,cy,scale=1):
 P.append(f'<g transform="translate({cx} {cy}) scale({scale})">')
 ellipse(-24,0,5,6,'#283338','#a99368',1);ellipse(24,0,5,6,'#283338','#a99368',1)
 path('M-24 0Q-6 8 0 8Q12 8 24 0','none','#baa679',5);line('M-22 -1Q0 6 22 -1','#e4c79b',.9,.6)
 P.append('</g>')
def iron_dial(cx,cy,r):
 ellipse(cx,cy,r+3,r+3,'#233338','#8f8065',1.7)
 ellipse(cx,cy,r,r,'#636c60','#a79b77',1.2)
 ellipse(cx,cy,r*.73,r*.73,'#454c45','#3d433e',1)
 for i in range(12):
  t=i*math.pi/6;xx=cx+math.cos(t)*r*.91;yy=cy+math.sin(t)*r*.91
  line(f'M{xx:.1f} {yy:.1f}l{-math.cos(t)*r*.13:.1f} {-math.sin(t)*r*.13:.1f}','#b9ac8b',1.1,.75)
def gate_mark(x,y,k,scale=1,color='#625e4e',alpha=.95):
 P.append(f'<g transform="translate({x} {y}) scale({scale})" opacity="{alpha}">')
 if k=='moon':
  path('M8 -23Q-20 -24 -23 1Q-24 22 3 24Q-6 14 -2 6L-15 -2L-6 -8Q-2 -17 8 -23Z','none',color,3)
 elif k=='star':
  pts=[]
  for i in range(10):
   a=i*math.pi/5-math.pi/2;r=23 if i%2==0 else 9;pts.append((r*math.cos(a),r*math.sin(a)))
  line('M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in pts)+'Z',color,3)
 else:
  line('M0 24V3Q-23 4 -17 -18Q-6 -8 0 -21Q6 -8 17 -18Q23 4 0 3',color,3)
 P.append('</g>')
# 12 · repair at the mouth of a real lane. Stone/copper/brass, not UI widgets.
start(9212);bg_sky()
tex('M0 34L299 117L420 218V394L0 485Z','#3c474b',blue+stone,(0,34,420,485),650,.16,(9,22),(2,5))
masonry('M1000 26L642 105L607 215V411L1000 501Z',(607,26,1000,501),9,True)
tex('M0 344L456 214L1000 355V560H0Z',grad('street12',[(0,'#4d5d60'),(1,'#6a6655')],0,0,0,1),stone+blue,(0,214,1000,560),1100,lambda x,y:math.atan2(y-214,x-458),(7,25),(2,4))
for x in range(-550,1700,135):line(f'M455 215L{x} 560','#3b4441',1.9,.55)
for y in [254,295,348,412,486,548]:line(f'M0 {y}Q480 {y-8} 1000 {y+4}','#333f42',2,.57)
# The street ends at a real gable-front building, with masonry under the dark doorway.
tex('M324 132L383 99L443 132V222L324 259Z','#716e58',stone,(324,99,443,259),200,0,(4,12),(1,3),'#3d4842')
path('M311 139L382 86L458 129L448 140L383 103L321 151Z','#424d43','#313e3a',1.9)
path('M355 160L407 147V229L355 243Z','#2f3940','#786b50',1.3)
for xx in [366,381,395]:line(f'M{xx} {157-(xx-355)*.25}V{240-(xx-355)*.3}','#6b6953',1.1,.58)
path('M414 148L432 145V178L414 183Z','#344a52','#a49776',1.0)
line('M423 147V180','#766b52',1.2)
# darker shuttered window bays in the close left building
for j,(x,y,w,h) in enumerate([(23,150,74,109),(138,171,59,88),(246,193,37,68)]):
 path(f'M{x} {y}l{w} 14v{h}l-{w} -7Z','#324642','#77735d',1.5)
 for k in range(4):
  yy=y+18+k*h*.2;line(f'M{x+4} {yy}l{w-8} 8','#8b8e75',1,.55)

path('M0 96L110 102L302 153L332 171L95 126L0 127Z','#394b4c','#29383b',2)
for x in [28,143,235]:line(f'M{x} {104+x*.2}V{280+x*.1}','#3c4240',5)
# inset clue wall: shallow old seal carved into stone; off while lamp is unlit.
path('M788 148L952 123V310L789 281Z','#6b6855','#474943',2.0);path('M799 158L940 137V295L798 271Z','#68695a',op=.66)
for i in range(130):brush(R.uniform(805,935),R.uniform(153,271),R.uniform(-.25,.25),R.uniform(3,12),2.2,R.choice(stone),.28)
gate_mark(864,232,'moon',.8,'#4d524d',.33)
# repair box sits directly on masonry curb, connected via metal conduit at pavement.
path('M72 411L178 335L372 345L410 420L196 455Z','#303a3b',op=.55)
path('M170 305L329 288L367 308L190 332Z','#887f66','#373d3d',1.8)
tex('M170 305L190 332V420L170 395Z','#454d45',iron,(170,305,190,420),120,1.5,(3,8),(1,3))
tex('M190 332L367 308V398L190 420Z','#666d5b',iron+stone,(190,308,367,420),220,-.14,(4,13),(1,2),'#343b39')
path('M201 342L356 321V388L201 409Z','#4f5c52','#9b9776',1.2)
line('M190 333L367 308','#b3a789',2.6)
ellipse(277,370,12,10,'#8b794e','#393c32',1.5);ellipse(277,368,3,4,'#292d2a')
line('M277 371v5','#292d2a',2.7)
for yy in [354,391]:line(f'M198 {yy}l12 -2','#9c9274',3)
# Ground conduit from box to lamppost, attached to pole with a saddle
line('M367 386Q411 401 418 430Q462 461 548 460','#242f32',5);line('M367 384Q410 399 418 428Q462 459 548 458','#8e8a73',1.6,.7)
wall_lamp(140,565,False)
# dial and switch at a workable height on post, held by bolted housing.
path('M537 314L578 310L593 325V405L538 412Z','#444e4b','#9b9172',1.4)
iron_dial(564,341,23)
rect(545,376,36,23,'#2f3b3c','#928971',1.5);ellipse(562,388,9,6,'#b6a27b','#272f30',1.3);line('M562 388l8 -8','#d2bb8d',3)
finish_scene('lamp_repair')
# 13 · turn to face the same stone wall. Same lantern now in the left foreground.
start(9213);bg_sky()
masonry('M0 0H1000V428L0 479Z',(0,0,1000,479),9,True)
# roof/parapet line and street end reveal depth, the right-hand door integrated into the wall
path('M0 0L1000 21V49L0 26Z','#353f41','#677263',2)
tex('M0 429L1000 407V560H0Z',grad('lane_pavement',[(0,'#65706b'),(1,'#465457')],0,0,0,1),stone+blue,(0,407,1000,560),800,.05,(5,23),(2,4))
for y in [443,478,531]:line(f'M0 {y+10}L1000 {y-10}','#29383a',2.0,.75)
for i in range(8):line(f'M{80+i*153} 432L{20+i*178} 560','#313b3d',1.8,.58)
# distant next door, old iron hinge and frame
path('M916 109L996 126V409L916 413Z','#343936','#9b9075',2)
tex('M929 125L985 137V395L929 401Z','#4b4b3e',warm,(929,125,985,401),230,1.5,(5,13),(2,3))
for xx in [941,954,968,982]:line(f'M{xx} 139V392','#292f2d',1.45,.8)
ellipse(943,260,5,8,'#a58b5e','#30312b',1.5)
# light from same hexagon lantern; moved left into near foreground by viewpoint.
glow(210,216,300,245,'#e3b969',.44);path('M87 110L314 131L413 346L92 303Z','#f0c071',op=.10)
# relief stone is embedded within rows, not a floating plaque
path('M122 111L335 103L377 134V311L125 325Z','#797360','#454844',1.7)
path('M131 125L337 117L365 139V298L139 311Z','#787765',op=.68)
for i in range(310):brush(R.uniform(142,360),R.uniform(135,300),R.uniform(-.2,.2),R.uniform(4,12),R.uniform(1,3),R.choice(stone),.40)
ellipse(230,220,76,74,'none','#595f56',2,.67);ellipse(230,220,71,69,'none','#a29575',.7,.66)
gate_mark(230,220,'moon',1.6,'#626859',.54)
gate_mark(198,250,'star',.47,'#a6a085',.33);gate_mark(266,252,'iris',.5,'#99967a',.35)
# Three old inset iron weights in a long stone lock - same wall, physically fitting the grooves.
# Individual mechanical stones embedded in the same masonry course, not an interface panel.
for x in [522,679,835]:
 path(f'M{x-60} 222L{x+60} 219L{x+58} 332L{x-58} 335Z','#77735e','#53564c',1.5)
 line(f'M{x-58} 224L{x+57} 221','#a09577',1,.48)

for i,x in enumerate([522,679,835]):
 ellipse(x,276,38,37,'#525c54','#938c70',1.35)
 ellipse(x+2,278,34,34,'#3f4c48','#5c675b',1.2)
 ellipse(x,275,31,30,'#777862','#283835',1.2)
 gate_mark(x,275,['star','moon','iris'][i],.68,'#bea877',.82)
 for j in range(26):
  a=R.random()*math.tau;r=R.uniform(20,31);brush(x+r*math.cos(a),275+r*math.sin(a),a+math.pi/2,R.uniform(2,7),1.3,R.choice(stone),.43)
# Same lantern, at nearer scale; it hangs on a wrought iron arm anchored to wall.
line('M52 27V434','#293638',11);line('M50 28V434','#87866c',2,.7)
path('M47 75Q48 24 88 24L92 30Q64 41 65 75Z','#414940','#9c8c68',1.3)
lantern(88,77,.82,True)
finish_scene('lane')
# Comfortable lived-in workshop interior, directional window light, timber construction.
def workshop_wall():
 block(0,0,1000,560,grad('workwall',[(0,'#3b4b48'),(.55,'#69766b'),(1,'#303e3d')],0,0,1,1),['#47554e','#6b725f','#7a7867','#374a45','#657065'],1800,-.12)
 # continuous skirting, horizon below the bench
 path('M0 417L1000 407V560H0Z','#5d5443','#3d4139',2)
 tex('M0 418L1000 407V560H0Z','#655646',warm+stone,(0,407,1000,560),900,lambda x,y:math.atan2(y-409,x-490),(6,23),(2,4))
 for x in range(-700,1700,150):line(f'M490 409L{x} 560','#393b32',1.9,.69)
 for y in [443,486,535]:line(f'M0 {y}L1000 {y-5}','#322f29',1.5,.57)
 line('M0 414L1000 405','#988363',6,.68)
 # wood rafters and rear shelf
 tex('M0 0H1000V31L0 39Z','#534c3d',warm,(0,0,1000,39),280,.01,(5,18),(1,3))
 line('M0 35L1000 28','#292e2c',3)
def workshop_window(x=37,y=77,w=165,h=152):
 path(f'M{x-8} {y-9}L{x+w+9} {y-4}V{y+h+10}L{x-7} {y+h+9}Z','#4a4135','#b39c70',2)
 block(x,y,w,h,grad(f'window{C}',[(0,'#68828c'),(1,'#a18d63')],0,0,0,1),blue+stone,160,-.2)
 line(f'M{x+w*.48} {y}V{y+h}M{x} {y+h*.47}H{x+w}','#665847',5)
 path(f'M{x-10} {y+h}H{x+w+15}L{x+w+20} {y+h+10}H{x-15}Z','#827654','#4c473a',1.6)
def bench(xl=65,xr=935,yupper=250,yfront=320):
 # actual table perspective top and apron/legs, cabinet attaches to right.
 d=f'M{xl} {yfront}L{xl+91} {yupper}L{xr-61} {yupper-10}L{xr} {yfront-8}Z'
 tex(d,grad(f'bench{C}',[(0,'#b19464'),(.48,'#866547'),(1,'#705339')],0,0,1,1),warm,(xl,yupper-10,xr,yfront),600,-.08,(6,21),(1.5,4),'#4c3a2d')
 path(f'M{xl} {yfront}L{xr} {yfront-8}V{yfront+24}L{xl} {yfront+33}Z','#715438','#3c352b',2)
 line(f'M{xl+6} {yfront+2}L{xr-7} {yfront-6}','#c59b61',2,.7)
 for x in [xl+30,xr-50]:
  path(f'M{x} {yfront+31}h31L{x+24} 522L{x+2} 526Z','#604b36','#433a2d',2);line(f'M{x+6} {yfront+36}L{x+8} 517','#b19467',1.8,.58)
 return d
def hammer(x,y,s=1):
 P.append(f'<g transform="translate({x} {y}) scale({s}) rotate(21)">')
 path('M-4 -31L4 -31L6 46Q4 54 -3 52L-6 -31Z','#95714b','#4b3c2e',1.5)
 path('M-24 -37L12 -39L20 -29L20 -19L-24 -20Z','#82847a','#2f3a38',1.3)
 path('M-24 -38L-31 -30L-24 -21Z','#a3a498','#4d5750',1.2);line('M-20 -35L14 -35','#b7b7a4',2)
 P.append('</g>')
def wrench(x,y,s=1):
 P.append(f'<g transform="translate({x} {y}) scale({s}) rotate(-13)">')
 path('M-6 44Q-8 38 -4 30L-4 -14Q-21 -22 -17 -39L-7 -27L6 -27L16 -39Q21 -22 4 -14L4 32Q9 38 5 44Z','#8f968d','#394744',1.5)
 line('M-4 -16L-3 32','#c5c3b0',1,.7)
 P.append('</g>')
def pliers(x,y,s=1):
 P.append(f'<g transform="translate({x} {y}) scale({s}) rotate(14)">')
 path('M-6 3L-15 -27L-8 -31L2 -12L10 -31L17 -27L5 2L17 49L9 52L0 17L-9 52L-16 49Z','#68766e','#2c403e',1.3)
 line('M-10 26L-13 47M9 24L13 47','#a38453',4.3);ellipse(0,3,5,5,'#c0a574','#4a4b41',1.2)
 P.append('</g>')
# 14 · toolshed: worktable, graphite record, set of familiar repair tools and cabinet.
start(9214);workshop_wall();workshop_window(35,57,210,161)
glow(146,176,290,218,'#c8ad71',.35)
# wall shelves and hooks
path('M296 81L957 73L950 84L293 92Z','#745e43','#3c372d',1.6)
path('M302 89L326 89V112L302 99Z M923 82L939 82V106L923 96Z','#493f32')
for j,(x,w,h,c) in enumerate([(324,42,54,'#596c5e'),(377,35,43,'#a78b5e'),(421,48,61,'#75664b')]):
 path(f'M{x} 79V{79-h}Q{x+w*.5} {73-h} {x+w} {79-h}V79Z',c,'#333d37',1.5)
 ellipse(x+w/2,79-h,w*.5,4,'#aea17a','#555547',1)
 rect(x+7,40-h/3,w-14,22,'#a5a18a','#55594b',.8)
# wood hook rail with realistic hand tools
block(518,110,370,22,'#775f43',warm,120,-.03, '#3e3a2e')
for x in [574,651,727,802]:
 ellipse(x,119,4.5,4.5,'#bfaa78','#43483d',1.3)
hammer(574,171,.83);wrench(652,176,.8);pliers(727,174,.82)
line('M802 133v66','#8a815f',3);ellipse(802,202,12,8,'#786b4f','#333b34',1.5)
# actual broad bench and drawers
bench(52,964,255,325)
# record flat on counter; brass tracings in margins
small_book(116,270,228,65)
ellipse(210,290,27,12,'none','#8b7953',1.6,.7)
path('M189 283L210 292L204 298','#bbaa80','#8b7953',1.2)
# bench-top vice anchored by its lower plate and paired jaws.
path('M779 304L852 292L869 309L792 325Z','#45483b','#343b31',1.5)
for x,y in [(791,306),(842,295),(858,309),(803,318)]:ellipse(x,y,3.6,2.8,'#b6ab8d','#4b4c3e',.8)
path('M802 297V267L821 258L849 270V301Z','#687268','#3b483d',1.6)
path('M799 263L850 252L868 258L816 273Z','#8c9283','#4a5344',1.4)
path('M813 255L826 247L843 249L840 258Z','#b3b1a0','#5f6556',1.2)
line('M835 281L860 281','#9ca28c',5);line('M857 267L861 294','#b8b7a0',3.2)
# small scattered screws and file, lantern pieces on wood
for x,y in [(409,287),(433,284),(471,293)]:
 ellipse(x,y,4,2,'#c0b597','#4c4a39',.8);line(f'M{x-3} {y}h6','#5d5e4c',.7)
path('M490 290L550 280L558 285L503 300Z','#90958a','#3f4a3a',1.3)
line('M552 282L579 277','#b98d4b',7)
# cabinet under counter, separate frames and drawer pulls
tex('M531 344L920 338V519L532 528Z','#644d39',warm,(531,338,920,528),530,.05,(5,17),(1,4),'#3b342d')
path('M548 352L899 345V414L548 421Z','#8c6b48','#4a3e2d',2);line('M555 355L894 348','#bca172',1.6,.66)
iron_handle(727,385,1.0)
path('M548 433L716 429V510L548 516Z','#79583f','#4b3c2e',2)
path('M732 429L899 425V506L732 511Z','#79583f','#4b3c2e',2)
iron_handle(632,472,.78);iron_handle(811,466,.78)
# Near floor tool crate grounded, side supports
path('M170 467L287 459L339 480V527L173 538Z','#634e38','#38352c',2)
line('M173 483L339 480M179 501L336 497M178 519L336 514','#a38356',1.5,.63)
finish_scene('tools')
# 15 · workbench in next bay. Lamp, rotating optical holder, receiving sheet on easel.
start(9215);workshop_wall()
workshop_window(32,50,160,141)
glow(134,133,260,215,'#aabda7',.30)
# study papers attached to left wall with tack and hand-drawn full layout (not an instruction button)
path('M83 102L278 95L284 221L80 229Z','#c2b18b','#665e48',1.6)
ellipse(90,112,3,3,'#696959','#302f2e',.7);ellipse(269,104,3,3,'#696959','#302f2e',.7)
# recorded hardware shapes: lamp left, slanted reflector center, receiving drawing right.
line('M104 188L125 152L145 187Z M125 184V208M116 208H137','#74684f',1.6,.8)
line('M170 148l-17 29l23 10l16 -32Z M173 180V207M163 208H186','#74684f',1.8,.75)
line('M228 142L257 138V189L228 193Z M242 140V191M229 173L255 169','#756b53',1.6,.85)
line('M143 170L168 169','#9b885e',1.0,.5);line('M187 168L227 163','#a19165',1.1,.55)
for y in [204,215]:line(f'M95 {y}L151 {y-3}M192 {y-7}L269 {y-9}','#8e8263',.85,.48)
# table top and actual receiving painting easel behind right end
bench(53,958,294,379)
path('M803 185L828 192L791 437H775Z','#6c553d','#3b3c33',2)
path('M894 186L882 194L924 430L942 437Z','#684f37','#3e3b32',2)
path('M765 112L931 106V278L763 289Z','#766448','#393d35',2)
path('M774 121L922 116V267L773 278Z','#d0c09b','#b19970',1.3)
# pale ghost of a cottage elevation already on receiving sheet; correct dark mark appears only after aligning.
line('M788 189L838 149L910 188V248L788 259Z','#a59979',1.1,.7)
for x in [807,871]:line(f'M{x} 198l22 -2v29l-22 3Z M{x+11} 196v30','#998968',.9,.6)
line('M843 249V209L861 206V246','#a59470',1.1,.6)
path('M763 283L933 273L938 283L758 297Z','#8e704b','#473c2d',1.5)
# actual desk lamp left of holder, stable foot and directional metal shade
ellipse(331,354,61,14,'#342e29',op=.7);ellipse(328,345,48,13,'#827759','#453d2f',1.8)
path('M315 345L321 266Q322 247 342 236L347 242Q333 254 333 267L338 345Z','#61685a','#a79365',1.5)
path('M315 238Q345 203 376 217L398 235L398 261Q367 268 322 253Z','#58665b','#9e9070',2)
ellipse(398,248,10,13,'#ad955e','#353d35',1.5);ellipse(398,248,5,9,'#d0b982')
# rotating reflector support, mounted into actual bench with brass collar
ellipse(466,347,48,12,'#443a2f','#a18b62',2)
path('M454 347V264L463 247H474L481 264V347Z','#606c5f','#a99c74',1.5)
ellipse(466,248,51,51,'#384647','#a79469',2.2);ellipse(466,248,38,38,'#4e605d','#b4a27a',1.5)
path('M442 217L481 207L490 279L451 287Z','#71817b','#b0a07a',1.5,op=.88)
line('M447 223L480 214M453 280L487 273','#c1c2aa',1.2,.65)
# actual mechanical remote control connected by wheeled gearing/rod
path('M477 280L621 325L626 333L481 288Z','#7f816c','#414639',1.4)
path('M610 319L656 319L683 342L656 357L606 347Z','#605a49','#aa9470',1.4)
iron_dial(645,335,26)
# cable to low foot switch, button/lever is a physical control
line('M344 354Q431 370 578 368T831 345','#353b31',3);line('M343 353Q430 367 579 366T831 344','#9a8969',.9,.8)
path('M814 341L883 335L907 353L836 364Z','#5f5b4b','#3a3b31',1.8)
ellipse(857,348,13,7,'#a29370','#424536',1.4);line('M857 348l13 -13','#c4b486',4)
finish_scene('optics')
# Shared full cottage landscape art; the same environment is reproduced in the two studies and main portal.
def cottage_landscape(prefix, dark='right'):
 # normalized local 1000x560. Frame scale done by caller.
 block(0,0,1000,560,grad(prefix+'sky',[(0,'#253956'),(.52,'#466478'),(1,'#8b8666')],0,0,0,1),blue,1400,-.11)
 glow(724,82,135,110,'#c4b383',.26);ellipse(724,81,32,31,'#cfc096','#d9c99d',1.2)
 for i in range(39):
  x=R.uniform(30,970);y=R.uniform(12,155);ellipse(x,y,R.uniform(.7,1.7),.9,'#cebc8d',op=.72)
 tex('M0 208Q150 128 300 217T626 189Q803 139 1000 219V340H0Z','#466169',blue+greens,(0,138,1000,340),440,-.15,(7,24),(2,5))
 tex('M0 245Q188 205 360 259T680 255Q855 207 1000 267V391H0Z','#5a6f5c',greens+stone,(0,207,1000,391),730,.14,(6,24),(2,6))
 tex('M0 327Q237 291 490 338Q742 272 1000 320V560H0Z',grad(prefix+'field',[(0,'#777d54'),(.9,'#8e763f')],0,0,0,1),gold+greens,(0,283,1000,560),1500,lambda x,y:math.atan2(y-320,x-555)+math.pi/2,(8,26),(2,5))
 # earthen footpath leading to house door, width follows path to near field
 tex('M512 344Q568 390 497 441Q420 481 365 560H611Q579 485 600 451Q640 396 542 344Z','#ac9166',warm+stone,(365,344,640,560),420,lambda x,y:math.atan2(y-344,x-533),(7,23),(1.5,4))
 # house in center-midground with gabled roof, proper walls, side face, stone foundations.
 path('M253 300L663 315L740 347L299 354Z','#344d43',op=.62)
 tex('M280 190L472 110L666 190V344L280 348Z','#b5ac93',stone+['#9e9175','#c1b59b','#7f7d6b'],(280,110,666,348),660,.04,(5,17),(1.8,3),'#4d4b3d')
 # Visible gable masonry and restrained mortar lines continue behind the eaves.
 for yy in [143,162,184,208,230,322]:
  left=280+max(0,(190-yy)*2.25);right=666-max(0,(190-yy)*2.25)
  if right>left:line(f'M{left:.1f} {yy}L{right:.1f} {yy+1.5}','#837f6b',1.15,.44)
 tex('M666 185L743 218V331L666 344Z','#8a8371',stone+['#877c64','#a09782'],(666,185,743,344),235,.33,(5,12),(1,3),'#43443b')
 path('M268 194L472 94L684 193L666 208L471 118L282 208Z','#695042','#3c3f37',2)
 tex('M472 94L684 193L769 219L551 120Z','#7e5240',['#a56d4c','#8c5c44','#694436','#975f45','#594536'],(472,94,769,219),700,.45,(6,21),(2,4),'#423b33')
 for i in range(7):
  y=129+i*10;line(f'M{472+(y-97)*2} {y}L{555+(y-97)*2} {y+28}','#483a31',1,.45)
 path('M579 123L579 84L599 80L608 86L608 143Z','#6f6550','#3e4943',1.7)
 path('M575 82L603 77L613 82L605 88L575 89Z','#675f4d','#9e8b67',1)
 # small door center, steps and limestone lintels
 path('M461 244L530 243V344L461 345Z','#675947','#3c453d',2)
 path('M469 250L522 249V343H469Z','#526250','#8a8060',1.4)
 for x in [481,495,509]:line(f'M{x} 251V340','#37433d',1.05,.7)
 ellipse(514,299,3.8,3.8,'#c1a26b','#564e3a',1)
 path('M448 346L542 344L555 356L437 358Z','#8b8469','#514f40',1.2)
 # matched real windows, window to left and right of door are exact size.
 for pos,k in [(350,'left'),(612,'right')]:
  x=pos-41;y=235;w=82;h=78;on=k!=dark
  if on:glow(pos,y+h*.5,82,70,'#efbd68',.22)
  path(f'M{x-6} {y-6}H{x+w+6}V{y+h+6}H{x-6}Z','#867857','#47493e',1.6)
  block(x,y,w,h, grad(prefix+k,[(0,'#f2cb86' if on else '#273b52'),(.9,'#c9a355' if on else '#374f69')],0,0,0,1),gold if on else blue,110,-.2)
  line(f'M{x+w/2} {y}V{y+h}M{x} {y+h*.52}H{x+w}','#5f5b47',3.2)
  path(f'M{x-8} {y+h+2}H{x+w+8}l-4 7h{-w-8}Z','#938566','#554e3f',1.4)
  if on:
   line(f'M{x+9} {y+5}L{x+17} {y+30}M{x+50} {y+5}L{x+58} {y+32}','#e5d4a2',1.15,.7)
 # side wall little shutter and stone foundation
 path('M699 247L724 252V293L699 289Z','#4d5e58','#b09b72',1.4);line('M713 251V291','#82795f',2)
 line('M280 339L666 335L743 322','#685b48',5,.64)
 # dark irregular tree on left and thick grasses; oil strokes follow organic limbs.
 path('M82 425Q108 327 93 230L109 178L125 221Q117 319 132 416L154 427Z','#43534b','#343f3d',1.7)
 for d in ['M112 283Q51 232 42 155','M115 264Q176 226 198 154','M112 226Q83 172 111 127','M111 240Q164 180 156 116']:line(d,'#4b5a4b',8,.8)
 for _ in range(390):
  x=R.gauss(118,57);y=R.gauss(181,54)
  if ((x-118)/115)**2+((y-181)/112)**2<1:
   brush(x,y,R.uniform(-.65,.8),R.uniform(8,28),R.uniform(4,10),R.choice(['#3e584b','#4e6852','#637958','#8b9164','#41564b']),R.uniform(.36,.85))
 for _ in range(630):
  x=R.uniform(0,1000);y=R.uniform(390,560)
  # do not seed wheat blades across the footpath
  if 410<x<603 and y>437:continue
  hh=R.uniform(4,19)*(y/470)
  brush(x,y,-1.25,R.uniform(5,hh+5),R.uniform(1.5,3.8),R.choice(gold+greens),R.uniform(.35,.76))
 # low split rail fence disappearing into mid-ground at right.
 for x,y in [(822,355),(880,362),(949,377),(1011,396)]:
  line(f'M{x} {y-22}L{x-2} {y+25}','#695b44',5.2,.85)
 line('M820 343L1010 380M820 355L1010 393','#8d7950',3,.82)
def paint_frame(x,y,w,h,prefix,dark):
 # hanging real canvas with frame in perspective; content stays in its bounds.
 path(f'M{x+6} {y+10}h{w+8}v{h+9}h{-w-8}Z','#292d2b',op=.55)
 tex(f'M{x} {y}h{w}v{h}h{-w}Z','#866246',warm,(x,y,x+w,y+h),230,.06,(5,12),(1.3,3),'#453a2d')
 rect(x+7,y+7,w-14,h-14,'#c2a56b','#574832',1.1)
 rect(x+14,y+14,w-28,h-28,'#3e473e','#d2af72',1)
 scale=min((w-32)/1000,(h-32)/560)
 ww=1000*scale;hh=560*scale;ox=x+(w-ww)/2;oy=y+(h-hh)/2
 P.append(f'<g transform="translate({ox} {oy}) scale({scale})">')
 cottage_landscape(prefix,dark)
 P.append('</g>')
 # mat-shadow along frame edges
 line(f'M{x+13} {y+h-13}V{y+13}H{x+w-13}','#403b31',1.8,.73)
 return ox,oy,scale
# 16 · complete twin paintings of the same cottage and differing lit windows.
start(9216);workshop_wall()
# two canvases hung on real wall, slim print ledge beneath with legitimate plaques
line('M268 41V100M727 41V100','#333c37',1.7,.75)
paint_frame(81,100,384,234,'studyL','left')
paint_frame(535,100,384,234,'studyR','right')
path('M58 342L944 336V348L58 356Z','#6a543b','#3b382f',2)
path('M88 356L113 355L109 383L90 377Z M867 349L892 349L888 377L870 371Z','#70573b','#3b382f',1.3)
path('M183 362H362V400H183Z','#554f3d','#a59974',1.5)
path('M637 362H816V400H637Z','#554f3d','#a59974',1.5)
# Identifiable empty brass nameplates, not obvious correct/incorrect UI symbols
for x in [190,644]:
 rect(x,365,165,33,'#a09170','#554a39',1.4)
 ellipse(x+8,381,3,3,'#746549','#ded1a8',.8);ellipse(x+157,381,3,3,'#746549','#ded1a8',.8)
 for y in [375,386]:line(f'M{x+27} {y}h111','#6f6650',1.3,.66)
finish_scene('studies')
# 17 · same cottage at larger scale, still a real painting with balanced foreground.
start(9217);workshop_wall()
# smaller studio objects (paint pot, leaning brush handle) at the margins anchor the frame in its room.
path('M32 414V376L78 361L103 378V413Z','#6f5c42','#413b30',1.8)
ellipse(75,375,16,9,'#ac9670','#574e3b',1.4)
line('M71 374L59 294','#c8aa76',4)
path('M57 297L53 283L62 278L66 295Z','#5a665c','#444f43',1)
x,y,sc=paint_frame(92,40,816,435,'portal','right')
print('portal window centers',x+350*sc,y+274*sc,x+612*sc,y+274*sc,'scale',sc)
# easel support visible below frame and baseboard, with slight shadow
path('M183 474L202 473L177 552H152Z M767 472L788 472L814 551H791Z','#725b40','#443b31',1.7)
finish_scene('portal')
# Tiny transparent state plates authored in world coordinates rather than placeholder rectangles.
def overlay(name,fn):
 global P,C
 P=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 560" width="1000" height="560">'];C=0;fn()
 (BASE.parent/'assets'/'items'/f'{name}.svg').write_text(''.join(P)+'</svg>')
def box_open():
 path('M190 331L367 308L371 275L189 298Z','#746d58','#b5a882',2)
 path('M201 342L356 321V388L201 409Z','#283c3b','#96896c',1.6)
 # Empty recessed cradle: opening the box has already transferred the lens to inventory.
 ellipse(276,357,36,22,'#394239','#80765d',2)
 ellipse(276,357,29,17,'#1f302e','#596653',1.1)
 path('M241 356Q275 330 311 357','#283c36','#6b6953',.8,.66)
 path('M247 366Q276 380 304 366','none','#918269',1,.52)
def lens_installed():
 # fits actual hexagon lantern at center (588,140)
 ellipse(588,140,20,28,'#7f938d','#c4c7a7',1.5);line('M579 119L580 161','#dad5b7',2,.55)
def lamp_beam():
 # Correct repair makes wall seal visible: glow, subtle light cone and relit panes.
 glow(849,229,230,175,'#edb36b',.45)
 path('M596 130L924 151L952 288L597 157Z','#f6c477',op=.16)
 lantern(588,140,1.22,True)
 gate_mark(864,232,'moon',.8,'#dcba7b',.8)
def drawer_empty():
 path('M548 352L899 345V414L548 421Z','#363e36','#635740',2)
 path('M558 359L891 352V399L558 409Z','#4d5548','#877657',1.6)
 path('M548 418L899 410L924 442L569 453Z','#8b6849','#483f31',2)
 iron_handle(739,436,1)
def optics_mounted():
 ellipse(466,248,31,32,'#918f74','#c8b98c',1.8)
 path('M446 219L482 215L486 275L450 280Z','#9badab','#d9d7ae',1.8)
 line('M450 225L478 220M454 270L481 267','#e3e4cf',1.4,.72)
def optics_beam():
 path('M404 242L460 237L472 249L403 253Z','#fff2a3',op=.25)
 path('M473 238L872 205L884 235L475 253Z','#f3e6a7',op=.20)
 glow(876,220,83,78,'#fce4b0',.62)
 # actual receiver shows dark RIGHT window outline after test
 path('M871 197L894 195V225L871 228Z','#496782','#887b5e',1.1)
 line('M882 196V227M871 210L894 208','#bdb590',1.3)
def reveal_relief():
 glow(230,220,78,74,'#74b7ca',.36)
 gate_mark(230,220,'moon',1.6,'#b8d7c6',.92)
def ring_dark():
 ellipse(679,276,34,31,'#263938','#b1a17b',2)
 ellipse(679,276,22,20,'#1e302e','#696f5d',1.2)
def study_selected():
 rect(644,365,165,33,'#a79b71','#d0c09a',1.7)
 for y in [375,386]:line(f'M671 {y}h111','#776846',1.3,.75)
def portal_opened():
 # Main image window center (computed), now glows in place; no giant floating square.
 cx=92+816/2+(612-500)*sc;cy=y if False else 40+435/2+(274-280)*sc
 glow(cx,cy,66,62,'#f7d28a',.76)
 ellipse(cx,cy,30,27,'#d7c8a4',op=.15)
for key,fn in [('v092_box_open',box_open),('v092_lens_installed',lens_installed),('v092_lamp_beam',lamp_beam),('v092_drawer_empty',drawer_empty),('v092_optics_mounted',optics_mounted),('v092_optics_beam',optics_beam),('v092_relief_glow',reveal_relief),('v092_ring_empty',ring_dark),('v092_study_selected',study_selected),('v092_portal_open',portal_opened)]:overlay(key,fn)
# Render editable vectors to compact JPEGs; keep source as this script and existing primitive module.
def raster(svg,dst,quality=87):
 with tempfile.TemporaryDirectory() as tmp:
  png=Path(tmp)/'scene.png'
  subprocess.run(['inkscape',str(svg),'--export-filename='+str(png)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  Image.open(png).convert('RGB').save(dst,quality=quality,optimize=True)
for n in names:
 p=BASE/(n+'.svg');raster(p,p.with_suffix('.jpg'));p.unlink()
# Paint independent margins matching each edge tone and physical layers; first 12 px smoothly match edge.
def margin(n,side):
 im=Image.open(BASE/(n+'.jpg')).convert('RGB');rng=random.Random('v092'+n+side)
 W,H=360,560;edge=0 if side=='left' else 999;ref=[im.getpixel((edge,y)) for y in range(H)]
 def color(c):return '#'+''.join(f'{max(0,min(255,int(v))):02x}' for v in c)
 parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
 for y in range(H):
  samples=ref[max(0,y-2):min(H,y+3)]
  c=[sum(p[i] for p in samples)/len(samples) for i in range(3)]
  parts.append(f'<rect x="0" y="{y}" width="{W}" height="1.15" fill="{color(c)}"/>')
 for i in range(1650):
  x=rng.uniform(0,W);y=rng.uniform(0,H)
  near=rng.randrange(3,45) if side=='left' else rng.randrange(955,996)
  bc=im.getpixel((near,int(y)));ec=ref[int(y)]
  dist=W-x if side=='left' else x;factor=min(1,dist/48)
  c=[(.53*bc[k]+.47*ec[k])+rng.uniform(-13,13)*factor for k in range(3)]
  angle=rng.uniform(-.28,.23);length=rng.uniform(7,25);dx=math.cos(angle)*length;dy=math.sin(angle)*length
  parts.append(f'<path d="M{x:.1f} {y:.1f}l{dx:.1f} {dy:.1f}" stroke="{color(c)}" stroke-width="{rng.uniform(1.5,4.5):.1f}" stroke-linecap="square" opacity="{factor*rng.uniform(.15,.58):.2f}"/>')
 # Ensure the actual seam pixel edge matches exactly before JPEG quantization.
 for y,co in enumerate(ref):
  xx=W-1 if side=='left' else 0
  parts.append(f'<rect x="{xx}" y="{y}" width="1" height="1" fill="{color(co)}"/>')
 parts.append('</svg>')
 dst=BASE.parent/'assets'/'margins'/f'{n}-{side}.jpg'
 with tempfile.TemporaryDirectory() as tmp:
  svg=Path(tmp)/'m.svg';svg.write_text(''.join(parts));raster(svg,dst,82)
for n in names:
 for side in ['left','right']:margin(n,side)
