"""V1.1.2 — connected cottage interiors and physically projected bedroom.
Uses existing deterministic vector brush vocabulary. No image model, no assets fetched.
The two living room camera crops literally share the same scene primitives.
"""
from pathlib import Path
import math,random,subprocess,tempfile,os
from PIL import Image
BASE=Path(__file__).resolve().parent
rooms=(BASE/'generate_v110_rooms.py').read_text()
exec(rooms[:rooms.index('# 09 Living room')])
exec(rooms[rooms.index('def jar('):rooms.index('def pantry(')])
back=(BASE/'generate_v110_backrooms.py').read_text()
exec(back[back.index('def stonewall('):back.index('def iris_stitch(')])
exec(back[back.index('def woodface('):back.index('def workshop(')])
from spatial_geometry import project,polygon,bounds as pbounds,quad,wall_quad,rect_light,to_level,clip_rect,VP,F,EYE,WALL_Z,LIGHT
A=BASE.parent/'assets'/'margins'
CROP=(385.0,54.0,1.35) # world x,y and camera magnification; no warping.
def emit112(name,close=False):
    if close:
        x,y,k=CROP
        vb=f'{x-360/k:.5f} {y:.5f} {1720/k:.5f} {560/k:.5f}'
    else:vb='-360 0 1720 560'
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td);ss=tmp/'art.svg';pp=tmp/'art.png'
        ss.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1720" height="560" viewBox="{vb}">'+''.join(P[1:])+'</svg>',encoding='utf-8')
        subprocess.run(['inkscape',str(ss),'--export-filename='+str(pp)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        im=Image.open(pp).convert('RGB')
        assert im.size==(1720,560)
        im.crop((360,0,1360,560)).save(BASE/f'{name}.jpg',quality=89,optimize=True)
        im.crop((0,0,360,560)).save(A/f'{name}-left.jpg',quality=85,optimize=True)
        im.crop((1360,0,1720,560)).save(A/f'{name}-right.jpg',quality=85,optimize=True)
    print(name,flush=True)

def mill_silhouette(x,y,s):
    P.append(f'<g transform="translate({x} {y}) scale({s})">')
    path('M-20 9L-14 -37L11 -41L23 9Z','#a99b81','#5e5142',1.35)
    path('M-19 -34L-1 -53L16 -40L11 -34Z','#795a45','#514538',1.25)
    rect(-4,-9,10,18,'#534639');rect(-7,-27,7,11,'#3c5973')
    P.append('<g transform="translate(-1 -34) rotate(26)">')
    for n in range(4):
        P.append(f'<g transform="rotate({90*n})">')
        path('M-3 -2L-5 -39L6 -39L4 -2Z','#ac8e63','#635340',1.1)
        for yy in [-11,-20,-29]:line(f'M-4 {yy}H5','#756145',.8)
        P.append('</g>')
    P.append('</g>');ellipse(-1,-34,5,5,'#9e845d','#534437',1);P.append('</g>')

def living_window(clear):
    # The ordinary window sits above a usable table, at the same elevation in both views.
    x,y,w,h=590,116,208,155
    plank(f'M{x-8} {y-8}H{x+w+8}V{y+h+7}H{x-8}Z',(x-8,y-8,x+w+8,y+h+7),'#74573f',400,1.45)
    rect(x,y,w,h,'#263d50','#a8885e',3.0)
    global C;C+=1;clip=f'view{C}'
    P.append(f'<defs><clipPath id="{clip}"><rect x="{x+5}" y="{y+5}" width="{w-10}" height="{h-10}"/></clipPath></defs><g clip-path="url(#{clip})">')
    grad('fieldSky112',['#263c5b','#48698a','#879697']);rect(x+3,y+3,w-6,h-6,'url(#fieldSky112)')
    for j in range(500):
        xx=R.uniform(x+5,x+w-5);yy=R.uniform(y+5,y+87)
        brush(xx,yy,.11+.42*math.sin(xx*.06+yy*.03),R.uniform(4,14),R.uniform(1,2.3),R.choice(SKY),.5)
    glow_at(756,145,24,'#e6d6b2',.26);ellipse(756,145,7.4,7.4,'#e7d8b1')
    speckled_polygon('M590 197Q645 185 680 197Q728 185 798 194V272H590Z','#596f65',LEAF,(590,184,798,272),190,.1)
    speckled_polygon('M590 209Q688 202 798 207V272H590Z','#aa8c4b',WHEAT,(590,202,798,272),500,.15)
    # A true path from the bottom edge to the windmill on the far field.
    mud('M712 209Q708 223 698 237L669 270H713Q705 251 719 232L719 209Z',(668,208,720,272))
    cypress(704,208,.085);mill_silhouette(722,208,.48)
    for j in range(86):
        xx=R.uniform(597,793);yy=R.uniform(212,267)
        if 660<xx<720 and yy>234:continue
        line(f'M{xx:.1f} {yy:.1f}l-1 -{R.uniform(2,6):.1f}',R.choice(WHEAT),.65,.75)
    P.append('</g>')
    rng=R.getstate()
    if not clear:
        P.append(f'<g clip-path="url(#{clip})">')
        rect(x+5,y+5,w-10,h-10,'#b9c5bc',sw=0);P[-1]=P[-1].replace('/>',' opacity=".75"/>')
        for j in range(230):
            xx=R.uniform(x+6,x+w-6);yy=R.uniform(y+6,y+h-6)
            brush(xx,yy,1.4,R.uniform(3,13),R.uniform(1,2.4),R.choice(['#c9d1c0','#98aba7','#d0d6c9']),.25)
        P.append('</g>')
    R.setstate(rng)
    line('M694 118V269M593 193H795','#5e4938',6);line('M694 118V269M593 190H795','#b39b76',1.65,.7)
    path('M777 190Q786 187 789 193L788 200L778 203L773 197Z','#b49a66','#62513b',1)
    path('M581 270H807L816 282H572Z','#9e8467','#5b4937',1.6);line('M578 280H811','#d1b58a',1.3,.7)
    # Small, naturally hanging curtains, tied back to actual hooks.
    line('M567 107H821','#514032',4.2);ellipse(568,107,4,4,'#ab9369');ellipse(821,107,4,4,'#ab9369')
    for d in ['M571 110H607Q600 156 598 196Q616 226 606 266L574 272Q585 206 576 174Z','M782 110H817Q810 157 811 196Q795 226 802 267L823 272Q813 210 819 163Z']:
        speckled_polygon(d,'#c2ad8c',['#99866c','#d5c19d','#a99374','#b8a183'],(566,107,826,273),285,1.44)
    line('M578 115Q593 156 589 193M588 201Q582 236 584 263M809 115Q803 162 805 193M805 202L812 264','#8d785e',1.3,.72)
    line('M576 196L603 195M799 196L818 196','#a18455',3,.9)

def pantry_door_from_living():
    # Open doorway on the same wall immediately right of the window.
    # The far shelf, brown counter and white jars establish the room beyond.
    path('M840 405V105H975V405Z','#5a4836','#ad8e65',5)
    rect(850,115,115,285,'#514c3e')
    path('M850 115L870 141V325L850 400Z','#64543e')
    path('M965 115L949 142V325L965 400Z','#79644c')
    rect(870,141,79,184,'#8a8065')
    path('M870 325H949L965 400H850Z','#6d563c','#514332',1)
    # Far right pantry shelves, like the shelves visible after entering.
    for yy in [199,249,305]:
        rect(903,yy,44,4,'#6f543c','#493b2c',.7)
        for xx in [910,923,936]:
            rect(xx-4,yy-14,8,14,'#ae9f7f','#605943',.7);ellipse(xx,yy-14,3.8,1.5,'#c0b396')
    path('M873 269H901L909 282H867Z','#9d8154','#56442f',1)
    path('M867 282H909V326H867Z','#76583b','#4f3d2f',1)
    P.append('<g transform="translate(887 270) scale(.12) translate(-453 -357)">');basket();P.append('</g>')
    glow_at(907,241,104,'#d6bb7c',.16)
    path('M972 115L1025 141V401L972 400Z','#765437','#483829',2)
    line('M987 126V396M1008 138V395','#a38258',1.4,.7)
    ellipse(983,268,3.6,4.6,'#b8a06e','#665236',.8)
    path('M834 405H981L997 422H821Z','#9c8768','#60513d',1.7)
    line('M837 408H977','#c6ad84',1.2,.65)

def living(clear):
    room_base(11209,floor_vp=(500,214));glow_at(193,312,230,'#efbb77',.26)
    # Recognizable left-side fireplace and mantel, same place in both framings.
    rect(-210,105,238,298,'#463c30','#8e7354',6);path('M-196 115H16V396H-196Z','#7c6c54')
    hearth(95,200,155,191)
    panel(128,73,104,94,'#776045',100);rect(140,84,80,70,'#596653')
    path('M141 127Q169 99 181 117L220 107V154H141Z','#9c8b56');ellipse(206,96,6,6,'#c0b485')
    path('M473 76H519V155H473Z','#735439','#4b3f30',2)
    ellipse(496,100,16,16,'#ae9a74','#584b38',1.8);line('M496 100L495 87M496 100L504 105','#5d4b36',1.4)
    line('M496 119V143','#99815c',1.4);ellipse(496,142,5,5,'#ba9059')
    living_window(clear)
    # Substantial four-legged window table, enough space below to see the wall and skirting.
    desk_simple(600,314,183);paper(619,324,53,24,-7);cup_local(755,329,.60)
    # A domestic book, candle and modest wall shelf finish the space; no invented clues.
    path('M680 322L711 320L722 332L690 337Z','#786451','#594539',1.1)
    line('M686 333L716 328','#c6b293',1.05,.7)
    pantry_door_from_living()
    # Side of a low fitted cupboard on the far right of the wide view, not a blank corridor.
    plank('M1052 296H1216L1238 326H1035Z',(1035,296,1238,326),'#9b815a',310)
    path('M1035 326H1238V408H1035Z','#755638','#4c3a2a',2)
    line('M1137 331V405','#51412c',1.8);ellipse(1127,353,3,4,'#b99c66');ellipse(1147,353,3,4,'#b99c66')
    # chairs, rug and small tea table, shared across views and states
    speckled_polygon('M238 440Q450 422 625 437L689 506Q467 552 196 526Z','#735d49',['#6f5a47','#8d795b','#a08a6a','#5d5241'],(196,419,690,553),900,.0)
    line('M240 449Q455 429 624 446L675 502Q462 537 211 520Z','#a28d68',2.0,.7)
    armchair(350,407,.86,shade='#73684d',front=False);widow(350,182,.72)
    P.append('<g transform="translate(350 407) scale(.86)">');chair_arms();P.append('</g>')
    armchair(505,396,.88,shade='#79674c')
    ellipse(432,476,41,6,'#322c24',op=.4);path('M425 380H440L439 469H426Z','#674a33','#44372a',2)
    ellipse(432,377,40,12,'#ad885c','#503c2c',2);cup_local(431,364,.75)
    emit112('c1_living_clear' if clear else 'c1_living')
    emit112('c1_window_clear' if clear else 'c1_window',True)

# Reuse the pantry's exact existing shelves, basket and papers. Replace the
# generic doorway with a real reverse view containing matching room anchors.
pantry_source=rooms[rooms.index('def pantry('):rooms.index("for mode in ['base','reconstructed']:pantry(mode)")]
a=pantry_source.index(' # Timber shelves');b=pantry_source.index(' for x in [675,965]:',a)
pantry_source=pantry_source[:a]+''' # Return view through the same wooden doorway, looking obliquely into living room.
 path('M100 401V105H253V401Z','#5a4836','#ad8e65',5)
 rect(110,115,133,285,'#7d6f58')
 path('M110 115L128 140V316L110 400Z','#67543f')
 path('M243 115L228 140V316L243 400Z','#79644c')
 rect(128,140,100,176,'#ad9877')
 # The clear four-pane living window and its tied-back curtains are recognizable from here.
 path('M139 164L210 151V227L139 230Z','#77583a','#b99c74',2)
 path('M145 169L205 159V221L145 224Z','#416581')
 path('M145 207L205 199V221L145 224Z','#a58b4e')
 line('M176 164V223M145 196L205 190','#684f3a',2.6)
 path('M136 160L148 165V221L137 233Z','#c2ad8c');path('M208 150L218 149V231L207 225Z','#c2ad8c')
 path('M131 231L215 227L222 234L129 238Z','#9e8467','#66543a',1)
 # The recognizable small wooden table beneath it and cup, seen across the threshold.
 path('M143 254L208 247L222 263L133 269Z','#a28257','#654c34',1.3)
 path('M133 269L222 263V272L133 279Z','#755438','#4b392a',1)
 line('M143 278V313M213 272V309','#6f4e34',4);cup_local(203,253,.26)
 path('M128 316H228L243 400H110Z','#73583e','#514332',1)
 line('M143 319L128 399M189 319L199 399M218 319L231 399','#554634',1,.65)
 glow_at(181,227,93,'#e2c99b',.16)
 path('M93 401H259L267 419H85Z','#9c8768','#60513d',1.5)
 line('M97 406H257','#c6ad84',1.2,.65)
''' +pantry_source[b:]
pantry_source=pantry_source.replace("render('c1_pantry' if mode=='base' else 'c1_pantry_'+mode,mode!='base')","emit112('c1_pantry' if mode=='base' else 'c1_pantry_'+mode)")
exec(pantry_source)

# Projected bedroom: all objects and light are computed from one pinhole camera.
def poly3(verts,color,stroke=None,sw=1.5,op=1.):
    path(polygon(verts),color,stroke,sw,op)
def paint3(verts,color,pal,count=400,angle=.13):
    speckled_polygon(polygon(verts),color,pal,pbounds(verts),count,angle)
def line3(a,b,col,sw=1.5,op=1):
    x,y=project(a);u,v=project(b);line(f'M{x:.2f} {y:.2f}L{u:.2f} {v:.2f}',col,sw,op)
def box(x0,x1,y0,y1,z0,z1,col,top,side=None,n=240):
    face=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)]
    if x0>0:poly3([(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],side or col,'#574635',1.0)
    if x1<0:poly3([(x1,y0,z0),(x1,y0,z1),(x1,y1,z1),(x1,y1,z0)],side or col,'#574635',1.0)
    paint3(face,col,['#967754','#846443','#a48258','#72543a','#9b7953'],n,.10 if x1-x0>.22 else 1.40)
    poly3(face,'none','#584534',1.65)
    paint3(quad(x0,x1,y1,z0,z1),top,['#9d805c','#b5986d','#826447','#947451','#a38b62'],max(60,n//2),.12)
    poly3(quad(x0,x1,y1,z0,z1),'none','#634e38',1.1)
def bedroom_background():
    wide_start(11215);grad('bedwall',['#67665b','#9b896e','#a8957a'])
    ground=project((0,0,WALL_Z))[1]
    rect(-360,0,1720,560,'url(#bedwall)')
    speckled_polygon(f'M-360 0H1360V{ground:.2f}H-360Z','#9b896e',WALL+['#8b816c','#a79577','#72786c'],(-360,0,1360,ground),4600,.24)
    speckled_polygon(f'M-360 {ground:.2f}H1360V560H-360Z','#6b5745',wood+EARTH,(-360,ground,1360,560),3300,lambda x,y:math.atan2(y-VP[1],x-VP[0]))
    for i in range(-25,26):
        line3((i*.48,0,7.2),(i*.48,0,1.2),'#493d32',1.65,.7)
    for z in [6.6,5.9,5.25,4.6,3.95,3.3]:
        line3((-12,0,z),(12,0,z),'#574334',1.3,.62)
    rect(-360,ground-13,1720,13,'#68543f');line(f'M-360 {ground-13:.2f}H1360','#b89a71',1.8,.72)
    rect(-360,0,1720,21,'#6c5741');line('M-360 20H1360','#b89a71',1.7,.66)
    path(f'M73 0H105V{ground:.2f}H73Z','#65513d','#48382c',1.8);line(f'M81 0V{ground:.2f}','#ad8c62',1.6,.7)
    glow_at(299,287,300,'#d7c5a1',.12)

# Window position in bedroom wall, in metres. Ordinary height above floor.
WX0,WX1,WY0,WY1=1.03,2.49,1.05,2.48
B0,B1,Z0,Z1=-1.36,.44,3.60,5.65
MT=.74
def window112(opened):
    base=wall_quad(WX0,WX1,WY0,WY1)
    poly3(wall_quad(WX0-.08,WX1+.08,WY0-.08,WY1+.08),'#6d543a','#533e2d',2)
    poly3(base,'#3c5870','#9f815d',3)
    bx,by,ex,ey=pbounds(base)
    global C;C+=1;cid=f'bedWindow{C}';P.append(f'<defs><clipPath id="{cid}"><path d="{polygon(base)}"/></clipPath></defs><g clip-path="url(#{cid})">')
    grad('bedsky',['#23395b','#54788d','#9b9e86']);rect(bx,by,ex-bx,ey-by,'url(#bedsky)')
    for _ in range(360):
        xx=R.uniform(bx,ex);yy=R.uniform(by,ey)
        brush(xx,yy,.15+.3*math.sin(xx*.045+yy*.08),R.uniform(3,12),R.uniform(1,2),R.choice(SKY if yy<by+(ey-by)*.63 else WHEAT),.45)
    speckled_polygon(f'M{bx} {by+(ey-by)*.69}Q{(bx+ex)/2} {by+(ey-by)*.56} {ex} {by+(ey-by)*.68}V{ey}H{bx}Z','#a58b4f',WHEAT,(bx,by+(ey-by)*.55,ex,ey),260,.18)
    ellipse(ex-24,by+26,9,9,'#ded6b4')
    P.append('</g>')
    mid=(WX0+WX1)/2;ym=(WY0+WY1)/2
    line3((mid,WY0,WALL_Z),(mid,WY1,WALL_Z),'#6c5038',4.5)
    line3((mid,ym,WALL_Z),(WX1,ym,WALL_Z),'#6c5038',4.2)
    if opened:
        # The left leaf is rotated on the LEFT jamb into the room, in world coordinates.
        L=mid-WX0;theta=math.radians(54)
        endx=WX0+L*math.cos(theta);endz=WALL_Z-L*math.sin(theta)
        sash=[(WX0,WY0,WALL_Z),(endx,WY0,endz),(endx,WY1,endz),(WX0,WY1,WALL_Z)]
        poly3(sash,'#6b8c98','#735438',3,.66)
        line3((WX0,ym,WALL_Z),(endx,ym,endz),'#735438',3)
        line3((endx-.04,ym-.09,endz),(endx-.04,ym+.09,endz),'#b3a06d',3)
    else:
        line3((WX0,ym,WALL_Z),(mid,ym,WALL_Z),'#6c5038',4.2)
        line3((mid-.11,ym-.08,WALL_Z),(mid-.03,ym+.05,WALL_Z),'#ad9760',3)
    # Proper sill depth, casement fixed in wall rather than perched on it.
    poly3(quad(WX0-.10,WX1+.10,WY0-.055,WALL_Z-.22,WALL_Z+.02),'#ac916c','#654d33',1.5)
    line3((WX0-.1,WY0-.055,WALL_Z-.22),(WX1+.1,WY0-.055,WALL_Z-.22),'#d2b78a',1.3,.9)
    # Normal curtains above sill at either side; small domestic detail.
    left,top=project((WX0-.12,WY1+.04,WALL_Z));right,bottom=project((WX1+.12,WY0-.04,WALL_Z))
    line(f'M{left-8:.1f} {top-4:.1f}H{right+8:.1f}','#69503a',3.7)
    for x,sign in [(left,-1),(right,1)]:
        d=f'M{x:.1f} {top:.1f}l{sign*19} 0 Q{x+sign*11:.1f} {(top+bottom)/2:.1f} {x+sign*23:.1f} {bottom+17:.1f}L{x:.1f} {bottom+17:.1f}Q{x+sign*5:.1f} {(top+bottom)/2:.1f} {x:.1f} {top:.1f}Z'
        path(d,'#bca78b','#8d775a',1.2,.88)

def panes(opened):
    mid=(WX0+WX1)/2;ym=(WY0+WY1)/2
    if opened:
        return [(wall_quad(WX0+.045,mid-.038,WY0+.05,WY1-.04),.43),(wall_quad(mid+.045,WX1-.035,WY0+.05,ym-.035),.18),(wall_quad(mid+.045,WX1-.035,ym+.035,WY1-.04),.18)]
    return [(wall_quad(a,b,c,d),.11) for a,b in [(WX0+.04,mid-.04),(mid+.04,WX1-.04)] for c,d in [(WY0+.045,ym-.035),(ym+.035,WY1-.045)]]
def hull_xz(points,y):
    # Monotone chain for projected bed-volume silhouette.
    pts=sorted(set((round(p[0],7),round(p[2],7)) for p in points))
    def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[];hi=[]
    for p in pts:
        while len(lo)>1 and cross(lo[-2],lo[-1],p)<=0:lo.pop()
        lo.append(p)
    for p in pts[::-1]:
        while len(hi)>1 and cross(hi[-2],hi[-1],p)<=0:hi.pop()
        hi.append(p)
    return [(x,y,z) for x,z in lo[:-1]+hi[:-1]]
def bed_shadow(y=0):
    corners=[(x,h,z) for x in [B0,B1] for z in [Z0,Z1] for h in [.23,MT]]
    corners +=[(x,h,Z1) for x in [B0,B1] for h in [.48,1.22]]
    ps=[to_level(p,y) for p in corners if p[1]>=y]
    return clip_rect(hull_xz(ps,y),-9,9,1.1,7.2)
def floor_light(opened):
    # Occlude cast rays using a bed volume projected onto the floor. The mask
    # prevents bright light painting straight through the wooden frame.
    sh=bed_shadow()
    d=polygon(sh)
    P.append(f'<defs><mask id="bedShadow112" maskUnits="userSpaceOnUse" x="-360" y="0" width="1720" height="560"><rect x="-360" y="0" width="1720" height="560" fill="white"/><path d="{d}" fill="black"/></mask></defs><g mask="url(#bedShadow112)">')
    for pane,intensity in panes(opened):
        q=rect_light(pane,0,(-8,8,1.2,7.2))
        if len(q)>=3:P.append(f'<path d="{polygon(q)}" fill="#bdcce1" opacity="{intensity:.3f}" filter="url(#lightFeather112)"/>')
    P.append('</g>')
    if opened:poly3(sh,'#252c33',None,0,.14)
def surface_light(opened,y,area):
    for pane,intensity in panes(opened):
        hit=rect_light(pane,y,area)
        if len(hit)>=3:
            P.append(f'<path d="{polygon(hit)}" fill="#c7d6e8" opacity="{intensity*.78:.3f}" filter="url(#lightFeather112)"/>')
            # Thin color echo on the cloth rather than an isolated light icon.
            poly3(hit,'#e2dbc0',None,0,intensity*.12)
def fabric_top(verts,col,pal,n):
    paint3(verts,col,pal,n,.12);poly3(verts,'none','#8b826e',1.1)
def pillow(x0,x1,z0,z1,used):
    # Soft rounded corners projected from a shared horizontal plane.
    y=MT+.15;r=.09
    def pt(x,z):return project((x,y,z))
    points=[pt(x0+r,z0),pt(x1-r,z0),pt(x1,z0),pt(x1,z0+r),pt(x1,z1-r),pt(x1,z1),pt(x1-r,z1),pt(x0+r,z1),pt(x0,z1),pt(x0,z1-r),pt(x0,z0+r),pt(x0,z0)]
    def fmt(v):return f'{v[0]:.2f} {v[1]:.2f}'
    d='M'+fmt(points[0])+'L'+fmt(points[1])+'Q'+fmt(points[2])+' '+fmt(points[3])+'L'+fmt(points[4])+'Q'+fmt(points[5])+' '+fmt(points[6])+'L'+fmt(points[7])+'Q'+fmt(points[8])+' '+fmt(points[9])+'L'+fmt(points[10])+'Q'+fmt(points[11])+' '+fmt(points[0])+'Z'
    # A filled cushion has a curved front face, not a thin line on the mattress.
    fl=project((x0+.035,MT+.02,z0));fr=project((x1-.035,MT+.02,z0))
    ul=project((x0+.07,y,z0+.03));ur=project((x1-.07,y,z0+.03))
    fd='M'+fmt(fl)+'Q'+fmt(project((x0-.015,MT+.10,z0)))+' '+fmt(ul)+'L'+fmt(ur)+'Q'+fmt(project((x1+.015,MT+.10,z0)))+' '+fmt(fr)+'Q'+fmt(project(((x0+x1)/2,MT+.005,z0)))+' '+fmt(fl)+'Z'
    fx=[fl[0],fr[0],ul[0],ur[0]];fy=[fl[1],fr[1],ul[1],ur[1]]
    speckled_polygon(fd,'#bcb29b',['#c9bfa7','#b2a992','#d3c8ae','#a79f89'],(min(fx),min(fy),max(fx),max(fy)),95,.12)
    line(fd,'#9a8f77',1.0,.78)
    if used:
        midx=(fl[0]+fr[0])/2;midy=(fl[1]+ul[1])/2
        line(f'M{fl[0]+10:.2f} {midy:.2f}Q{midx-10:.2f} {midy+4:.2f} {midx+12:.2f} {midy:.2f}','#9b9885',1.25,.6)
    else:
        line(f'M{ul[0]+6:.2f} {ul[1]+3:.2f}Q{(ul[0]+ur[0])/2:.2f} {ul[1]+1:.2f} {ur[0]-6:.2f} {ur[1]+3:.2f}','#d4c9b2',1.2,.8)
    xy=list(zip(*points));box2=(min(xy[0]),min(xy[1]),max(xy[0]),max(xy[1]))
    speckled_polygon(d,'#d4c6ab',['#e0d3b7','#b9b39d','#c8bda3','#d7c9ae'],box2,250,.08)
    line(d,'#a69a82',1.15,.8)
    if used:
        # Creases/dent on used pillow, all coordinates on pillow's plane.
        for a,b in [((x0+.13,y,z0+.13),(x1-.13,y,z1-.16)),((x0+.15,y,z1-.14),(x1-.16,y,z0+.2)),((x0+.22,y,z0+.2),(x0+.33,y,z1-.17))]:line3(a,b,'#8e9a87',1.3,.65)
        poly3(quad(x0+.18,x1-.19,y,z0+.17,z1-.16),'#9da28d',None,0,.21)
def bedroom(opened):
    bedroom_background()
    P.append('<defs><filter id="lightFeather112" x="-35%" y="-35%" width="170%" height="170%"><feGaussianBlur stdDeviation="2.0"/></filter></defs>')
    # rug and small chest grounded in same camera
    rug=quad(.65,2.9,.009,2.95,5.8)
    paint3(rug,'#7b745c',['#92886b','#656b5d','#a69776','#827961'],750,.2)
    poly3(rug,'none','#514e3c',1.4)
    floor_light(opened)
    if opened:
        pane=panes(True)[0][0]
        # Sides of the same ray bundle projected into the room, slight dusty atmosphere.
        side=[pane[1],pane[2],to_level(pane[2],0),to_level(pane[1],0)]
        poly3(side,'#c6d4e7',None,0,.047)
    window112(opened)
    # Small framed print above bedside wall, modest furnishings elsewhere.
    poly3(wall_quad(-2.85,-1.85,1.35,2.18),'#7f674d','#5b4634',2)
    poly3(wall_quad(-2.78,-1.92,1.43,2.10),'#637967','#b49972',1.2)
    poly3([(-2.78,1.43,WALL_Z),(-2.78,1.67,WALL_Z),(-2.50,1.78,WALL_Z),(-2.28,1.69,WALL_Z),(-1.92,1.78,WALL_Z),(-1.92,1.43,WALL_Z)],'#a1925e')
    x,y=project((-2.11,1.96,WALL_Z));ellipse(x,y,5,5,'#c8b58b')
    # cabinet on right: four feet, distinct drawers and quieter wood grain.
    for x in [2.63,3.34]:
        for z in [4.94,5.48]:box(x,x+.08,0,.12,z,z+.07,'#705238','#9d805b',n=80)
    box(2.60,3.48,.12,.86,4.90,5.55,'#79593e','#a4885f','#654a34',340)
    for y in [.34,.58]:
        line3((2.63,y,4.899),(3.44,y,4.899),'#503d2c',1.5)
    for y in [.24,.46,.71]:
        px,py=project((3.04,y,4.898));ellipse(px,py,4,3.2,'#b9a16a','#6a543d',.8)
    # A plain folded cloth rests on the chest top.
    fabric_top(quad(2.85,3.30,.87,5.02,5.40),'#a99c7b',['#c1b294','#8f8266','#b9ae90'],120)
    # bedside table to left of bed, physically four legs and a drawer.
    for xx in [-2.06,-1.56]:
        for zz in [4.16,4.72]:box(xx,xx+.07,0,.61,zz,zz+.07,'#765639','#9c825b',n=65)
    box(-2.10,-1.48,.50,.69,4.10,4.78,'#825f42','#a4875e','#654e37',300)
    px,py=project((-1.79,.59,4.10));ellipse(px,py,4,3,'#b2a06a','#655137',.7)
    # candle, small scale, drawn on the actual table top
    cx,cy=project((-1.80,.69,4.42));ellipse(cx,cy,17,5,'#a68d64','#584838',1)
    rect(cx-5,cy-17,10,16,'#cbb390','#a68c64',.8);ellipse(cx,cy-17,5,2,'#d8c29b');line(f'M{cx} {cy-18}v-4','#564738',1.2)
    # Actual bed footprint, headboard and four leg positions in metre units.
    for xx in [B0,B1-.08]:
        box(xx,xx+.08,0,1.22,Z1-.07,Z1+.01,'#795338','#b6986d',n=110)
    box(B0+.07,B1-.07,.43,1.18,Z1-.09,Z1+.02,'#8a6847','#a88a5e',n=450)
    for j in range(1,9):
        x=B0+.12+j*(B1-B0-.24)/9;line3((x,.51,Z1-.09),(x,1.10,Z1-.09),'#694e35',1.05,.6)
    # Rear feet support the bed frame; both sides and head board meet same footprint.
    box(B0,B1,.30,.53,Z0,Z1,'#775237','#a28760','#5f4731',n=620)
    # Mattress exact rectangular cuboid: horizontal top and same outline as frame.
    mx0,mx1=B0+.04,B1-.04;mz0,mz1=Z0+.025,Z1-.075
    front=[(mx0,.53,mz0),(mx1,.53,mz0),(mx1,MT,mz0),(mx0,MT,mz0)]
    paint3(front,'#b0a28a',['#cabda0','#8f8976','#a89d83','#d1c6af'],320,.13)
    poly3(front,'none','#756750',1.2);fabric_top(quad(mx0,mx1,MT,mz0,mz1),'#c5b89b',['#bfaf93','#d2c6aa','#a99b82','#d8c9ab'],900)
    # Two pillows aligned with the mattress and headboard, with realistic thickness.
    pillow(mx0+.085,(mx0+mx1)/2-.04,mz1-.49,mz1-.08,True)
    pillow((mx0+mx1)/2+.04,mx1-.085,mz1-.49,mz1-.08,False)
    # Blanket covers feet and middle, deliberately not floating or diagonally cut.
    bz1=mz1-.53;bt=MT+.014
    top=quad(mx0,mx1,bt,mz0+.005,bz1)
    fabric_top(top,'#827e64',['#96977d','#b2a58a','#727760','#6d786a','#adac90','#908d6f'],1200)
    for j in range(7):
        xx=mx0+.15+j*(mx1-mx0-.3)/6
        line3((xx,bt,mz0+.05),(xx+.023,bt,bz1-.05),'#6b7565',1.25,.62)
    # Hem hangs straight over the mattress front face, terminating above the floor.
    hem=[(mx0,.52,mz0-.005),(mx1,.52,mz0-.005),(mx1,bt,mz0-.005),(mx0,bt,mz0-.005)]
    paint3(hem,'#737760',['#8e9077','#9c997d','#68735f','#857c64'],350,1.40)
    line3((mx0,.545,mz0-.006),(mx1,.545,mz0-.006),'#bab18c',1.25,.72)
    # Illuminate the real fabric surfaces with the same directional rays as the floor.
    surface_light(opened,bt,(mx0,mx1,mz0+.005,bz1))
    surface_light(opened,MT+.15,((mx0+mx1)/2+.04,mx1-.085,mz1-.49,mz1-.08))
    # Front legs and level lower footboard, with sightline to the mattress and pillows.
    for xx in [B0,B1-.08]:box(xx,xx+.08,0,.70,Z0-.02,Z0+.08,'#795338','#b6986d',n=110)
    box(B0+.075,B1-.075,.18,.62,Z0-.021,Z0+.065,'#8a6847','#aa8c60',n=480)
    poly3([(B0+.13,.23,Z0-.024),(B1-.13,.23,Z0-.024),(B1-.13,.57,Z0-.024),(B0+.13,.57,Z0-.024)],'#9b7953','#674d36',1.2,.88)
    for j in range(1,8):
        x=B0+.12+j*(B1-B0-.24)/8;line3((x,.24,Z0-.026),(x,.56,Z0-.026),'#80603c',1.1,.68)
    line3((B0+.08,.59,Z0-.023),(B1-.08,.59,Z0-.023),'#be9d70',1.4,.65)
    emit112('c1_bedroom_fixed' if opened else 'c1_bedroom')

if __name__=='__main__':
    if os.environ.get('PW112_BED_ONLY')=='1':bedroom(False);bedroom(True)
    else:living(False);living(True);pantry('base');pantry('reconstructed');bedroom(False);bedroom(True)
