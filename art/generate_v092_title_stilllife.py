"""Hand-authored SVG oil-paint plates. No AI image generator. Render full panorama once,
then crop the central composition and true, independently drawn continuation margins."""
from pathlib import Path
import math, random, tempfile, subprocess
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
R=random.Random()
P=[]; ix=0
def start(seed):
 global P,ix
 R.seed(seed); ix=0;P=['<svg xmlns="http://www.w3.org/2000/svg" width="1720" height="560" viewBox="-360 0 1720 560">']
def path(d,c,stroke="none",sw=1,op=1):
 P.append(f'<path d="{d}" fill="{c}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" opacity="{op}"/>')
def line(d,c,sw=1,op=1):path(d,'none',c,sw,op)
def rect(x,y,w,h,c,stroke='none',sw=1,op=1):
 P.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
def ellipse(x,y,rx,ry,c,stroke='none',sw=1,op=1):
 P.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
def linear(name,stops,x1=0,y1=0,x2=0,y2=1):
 P.append(f'<defs><linearGradient id="{name}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{x}" stop-color="{c}"/>' for x,c in stops)+'</linearGradient></defs>')
 return 'url(#'+name+')'
def radial(name,stops):
 P.append('<defs><radialGradient id="'+name+'">'+''.join(f'<stop offset="{x}" stop-color="{c}" stop-opacity="{a}"/>' for x,c,a in stops)+'</radialGradient></defs>')
 return 'url(#'+name+')'
def brush(x,y,a,l,w,c,alpha):
 dx,dy=math.cos(a),math.sin(a); nx,ny=-dy,dx
 p=[(x-dx*l*.55+nx*w*.28,y-dy*l*.55+ny*w*.28),(x+dx*l*.3+nx*w*.53,y+dy*l*.3+ny*w*.53),(x+dx*l*.55+nx*w*.11,y+dy*l*.55+ny*w*.11),(x+dx*l*.36-nx*w*.5,y+dy*l*.36-ny*w*.5),(x-dx*l*.48-nx*w*.25,y-dy*l*.48-ny*w*.25)]
 path('M'+'L'.join(f'{a:.1f},{b:.1f}' for a,b in p)+'Z',c,op=f'{alpha:.2f}')
def paint(d,fill,colors,box,n=1000,angle=0,L=(6,22),W=(1.2,5),opacity=(.25,.64)):
 global ix
 ix+=1;k=f'clip{ix}'
 path(d,fill);P.append(f'<defs><clipPath id="{k}"><path d="{d}"/></clipPath></defs><g clip-path="url(#{k})">')
 a,b,c,e=box
 for i in range(n):
  x,y=R.uniform(a,c),R.uniform(b,e)
  brush(x,y,(angle(x,y) if callable(angle) else angle)+R.uniform(-.27,.27),R.uniform(*L),R.uniform(*W),R.choice(colors),R.uniform(*opacity))
 P.append('</g>')
def quad(q):return 'M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in q)+'Z'
def tex_quad(q,fill,colors,n=250,angle=0,L=(4,16),W=(1,3)):
 xs,ys=zip(*q);paint(quad(q),fill,colors,(min(xs),min(ys),max(xs),max(ys)),n,angle,L,W)
def vignette():
 g=radial('vignette',[(0,'#111d25',0),(.64,'#10191f',0),(1,'#0a1420',.42)])
 rect(-360,0,1720,560,g)
def render(kind):
 out=ROOT/'art';svg=''.join(P)+'</svg>'
 with tempfile.TemporaryDirectory() as d:
  d=Path(d);(d/'render.svg').write_text(svg);subprocess.run(['inkscape',str(d/'render.svg'),'-o',str(d/'render.png')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  im=Image.open(d/'render.png').convert('RGB');assert im.size==(1720,560)
  im.crop((360,0,1360,560)).save(out/f'{kind}.jpg',quality=91,optimize=True,subsampling=0)
  if kind=='title':im.save(out/'title-wide.jpg',quality=88,optimize=True,subsampling=0)
  else:
   im.crop((0,0,360,560)).save(ROOT/'assets/margins/desk-left.jpg',quality=88,optimize=True)
   im.crop((1360,0,1720,560)).save(ROOT/'assets/margins/desk-right.jpg',quality=88,optimize=True)

# TITLE - a side view of an abandoned station at dusk, looking along the platform.
# All long ground lines meet one point FAR outside the picture. Two physical rails never meet in the plate.
start(92091)
sky=linear('sky',[(0,'#152b46'),(.53,'#35495a'),(1,'#8a7564')])
paint('M-360 0H1360V560H-360Z',sky,['#1e3651','#294763','#3f5870','#68717c','#ad8770'],(-360,0,1360,300),7000,lambda x,y:.12+.35*math.sin(x*.004+y*.016),(8,48),(2,9),(.08,.38))
# Moon the muted reflected source in the night sky; small, naturally atmospheric, no symbolic decoration.
gl=radial('moon_haze',[(0,'#e0cf9a',.40),(.28,'#caba8c',.14),(1,'#b4b1a0',0)])
ellipse(505,84,111,88,gl);ellipse(505,84,29,31,'#dccca0',op=.91)
for _ in range(145):
 x,y=R.uniform(476,534),R.uniform(53,115)
 if ((x-505)/29)**2+((y-84)/31)**2<.88:brush(x,y,-.24,R.uniform(2,8),R.uniform(.6,2),R.choice(['#f0ddac','#c8b998','#bfae83']),.30)
# Hills behind station. Large coherent contour with directional broken brushwork.
paint('M-360 214Q-260 183-164 201Q-74 174 18 200Q102 149 186 173Q264 193 360 164Q446 140 530 171Q615 193 706 163Q826 195 940 174Q1040 156 1127 185L1360 195V305H-360Z','#3c4651',['#4e5b66','#56626a','#35404b','#6d6a63'],(-360,140,1360,300),3100,.11,(9,32),(2,6),(.22,.57))
paint('M-360 254Q-40 205 170 222T625 229T1080 215L1360 241V318H-360Z','#2d4248',['#3c5051','#56615c','#6f7362','#293d44'],(-360,198,1360,320),3600,-.09,(6,26),(1.4,5),(.25,.63))
# Far line of trees, with non-uniform trunks and foliage silhouette.
for j in range(80):
 x=-360+j*22+R.uniform(-10,10);y=250-0.018*x+R.uniform(-7,8);h=R.uniform(20,55)
 line(f'M{x:.1f} {y:.1f}l1 {-h:.1f}','#37464a',R.uniform(1.5,3),.85)
 for k in range(16):
  q=k/16;brush(x+R.uniform(-1,1)*(1-q)*13,y-h*q,-.38,R.uniform(4,18)*(1.1-q),R.uniform(2,7),R.choice(['#3c4d4c','#33474a','#465858','#59635a']),.73)
# Station building and canopy at left: a substantial façade and roof support.
tex_quad([(-360,151),(240,171),(240,310),(-360,337)],'#71655b',['#6c6057','#8a7664','#a08a6d','#4d5357'],2600,-.1,(5,21),(1.4,4))
tex_quad([(-360,111),(206,135),(274,172),(-360,155)],'#34434a',['#435157','#645f55','#727066','#293b45'],1200,.04,(8,25),(2,5))
# Wall plinth and slat panels.
path('M-360 291L240 277V310L-360 337Z','#514e49')
for x in range(-337,240,43):
 y=155+(x+360)*.036
 line(f'M{x} {y:.1f}L{x} {317-(x+360)*.046:.1f}','#544d45',1,.44)
# Door and a single quiet station office window in correct proportions.
tex_quad([(-120,191),(-23,196),(-23,320),(-120,326)],'#514d46',['#675a4d','#3d4545','#776653'],250,1.5,(4,16),(1,3))
path('M-113 198L-30 202V314L-113 320Z','#36454a');line('M-71 200V316','#99846c',1.6,.63)
rect(-82,270,4,8,'#ba9366')
tex_quad([(38,205),(132,208),(132,251),(38,250)],'#867358',['#aa8f68','#7e6b56','#796c5e'],220,.02,(4,11),(1,2))
path('M44 210L125 213V244L44 244Z','#253c4a');line('M84 212V244M44 226L125 228','#746653',2)
# Platform canopy eaves and columns are physically grounded on the platform.
tex_quad([(-360,107),(240,142),(362,179),(-254,153)],'#273a43',['#344651','#56594f','#676359','#344044'],1500,.06,(7,25),(2,5))
path('M-254 153L362 179V188L-254 162Z','#5c554a')
for x,y,bottom in [(-226,160,351),(71,174,329),(294,183,317)]:
 path(f'M{x-4} {y}L{x+4} {y+.4}L{x+3} {bottom}L{x-4} {bottom+1}Z','#4e4b40','#273a40',1)
 line(f'M{x-2} {y+2}L{x-1} {bottom-2}','#a18d63',1.1,.68)
# Platform floor and edge, all long lines follow x-perspective.
V=2350; Y=220
def dY(x,y0):return Y+(y0-Y)*(V-x)/V
def ground(y0a,y0b):return quad([(-360,dY(-360,y0a)),(1360,dY(1360,y0a)),(1360,dY(1360,y0b)),(-360,dY(-360,y0b))])
paint(ground(321,389),'#7c7564',['#9b8d73','#575952','#74766b','#b29a75','#686b64'],(-360,245,1360,415),3900,.05,(6,29),(1,4),(.23,.64))
# Paving bands and natural worn tile joints.
for y0 in [330,350,376]:
 line(f'M-360 {dY(-360,y0):.1f}L1360 {dY(1360,y0):.1f}','#555a54',1.9,.48)
for x in range(-355,1330,48):
 line(f'M{x} {dY(x,322):.1f}L{x+28} {dY(x+28,389):.1f}','#555d55',1.3,.43)
paint(ground(389,401),'#545c56',['#6a6c5f','#908671','#37474a'],(-360,270,1360,432),900,-.08,(6,21),(1,4),(.24,.66))
line(f'M-360 {dY(-360,388):.1f}L1360 {dY(1360,388):.1f}','#c5ae7f',2.3,.79)
# Ballast bed: slate, ochre and dark gray ground, not a flat band.
paint(ground(401,585),'#4a514f',['#646858','#777467','#8a7d65','#333e42','#4d5960','#9b8971'],(-360,270,1360,610),8000,-.2,(4,15),(1.5,4.8),(.22,.73))
# Paired rails across frame. Perspective consistent; no overlaid X crossing or apparent sharp termination.
farY,nearY=433,517
for x in range(-415,1430,31):
 # Perspectival tie width plus oblique depth. Top follows gauge and converges with rail system.
 z=(V-x)/V
 a=(x,dY(x,farY-22));b=(x+10*z,dY(x+10*z,farY-22));c=(x+39*z,dY(x+39*z,nearY+24));dd=(x+28*z,dY(x+28*z,nearY+24))
 path(quad([a,b,c,dd]),'#4b4540', '#3b3e3d',1,.90)
 line(f'M{a[0]:.1f} {a[1]:.1f}L{dd[0]:.1f} {dd[1]:.1f}','#91816c',1.1,.61)
for y0 in [farY,nearY]:
 d=f'M-370 {dY(-370,y0):.2f}L1370 {dY(1370,y0):.2f}'
 line(d,'#273840',9);line(d,'#6c797b',5.2);line(f'M-370 {dY(-370,y0)-2:.2f}L1370 {dY(1370,y0)-2:.2f}','#b3aa97',1.7,.85)
# Foreground dry weeds, variegated brush marks; tracks extend beyond the frame.
paint(ground(558,1350),'#4b5048',['#646b50','#857957','#494f42','#757b63','#ab8c64'],(-360,320,1360,610),3400,-.8,(5,22),(1.4,3.5),(.20,.57))
# Main lamp: cast-iron post planted on platform and continuous bracket; warm light follows actual glass and nearby pavement.
x,y=398,160;base=dY(x,373)
halo=radial('lamp_halo',[(0,'#f7d992',.45),(.27,'#ebbf79',.20),(.6,'#ddb16d',.085),(1,'#c29c69',0)])
ellipse(397,178,139,121,halo)
floorhalo=radial('floor_halo',[(0,'#ddc788',.29),(.45,'#d7b27a',.13),(1,'#bd9764',0)])
ellipse(387,334,132,26,floorhalo)
path(f'M366 {base+4:.1f}Q374 {base-1:.1f} 382 {base+4:.1f}L382 {base+8:.1f}H366Z','#333e42')
line(f'M374 {base+2:.1f}L374 132Q374 119 388 119Q414 119 414 142L414 149','#293740',8)
line(f'M372 {base-2:.1f}V132Q372 116 390 116Q417 116 417 142','#8a805f',1.8,.91)
# Lamp body hangs from the bracket.
line('M414 142V153','#4d4b42',3)
path('M397 154L415 146L432 154L436 161H393Z','#50513f','#29363a',1.8)
path('M396 162L432 162L428 191L400 192Z',linear('glass',[(0,'#f3d694'),(.54,'#e4b76d'),(1,'#c29358')]),'#57513d',1.8)
line('M414 161V192M397 162L400 191M431 162L428 191','#62553d',1.8)
path('M398 191H431L425 196H405Z','#6e6349','#3f4340',1)
# Empty bench below the canopy: legs, side profiles, backrest and seat drawn with shared perspective.
# bench back against station wall; silhouette angled slightly and grounded on tile plane.
path('M106 337L112 305L117 305L113 338Z','#343c38')
path('M249 325L251 295L257 295L255 326Z','#343c38')
path('M132 355L136 325L142 325L141 354Z','#42433b')
path('M276 343L278 315L285 315L284 342Z','#42433b')
line('M112 307L130 343M252 297L275 332','#4d4a3d',3)
for yy in [275,285,295]:
 tex_quad([(110,yy),(251,yy-10),(251,yy-3),(110,yy+8)],'#8e785d',['#a18c6b','#715e4d','#bc9e70'],140,-.06,(5,20),(1,2))
tex_quad([(108,308),(251,298),(278,317),(132,328)],'#998160',['#ba9a73','#806b54','#6e5b4b'],260,-.08,(4,19),(1.4,3))
path('M132 328L278 317V323L132 334Z','#5b5244')
line('M108 308L132 328L278 317','#c3a379',1.9,.83)
line('M109 273L108 310M251 263V300','#554d41',3.4)
ellipse(190,349,89,9,'#303d3e',op=.28)
# A few dead leaves on the platform, subtle nocturnal character.
for _ in range(45):
 x=R.uniform(-320,1350);y=R.uniform(dY(x,329),dY(x,383));
 brush(x,y,R.uniform(-.7,.7),R.uniform(3,7),R.uniform(1,2.2),R.choice(['#b59863','#735f45','#967954']),.7)
vignette();render('title')

# DESK - a believable atelier table with a framed oil painting propped above it.
start(92009)
wallgrad=linear('atelier_wall',[(0,'#383e45'),(.48,'#515451'),(1,'#75685a')])
paint('M-360 0H1360V560H-360Z',wallgrad,['#3b494e','#66706a','#716b60','#87775f','#49545b'],(-360,0,1360,560),8500,.17,(5,24),(1.4,5.3),(.16,.46))
# Background light entering from left; no invented mirror or person.
h=radial('desk_walllight',[(0,'#b69b6c',.22),(.5,'#b6a47b',.065),(1,'#8c886f',0)])
ellipse(64,173,600,440,h)
# Vertical wall join and brick/brush details recede behind desk.
line('M-145 0V393M914 0V393','#2d393e',3,.42)
for k in range(5):
 line(f'M-360 {340+k*8}H1360','#4b4b43',.7,.14)
# Painter's heavy old desk, one connected working surface. 
tex_quad([(-360,244),(12,238),(1040,235),(1360,246),(1360,560),(-360,560)],'#665344',['#74614d','#987d5f','#524940','#ab8e67','#615747'],7600,.04,(9,32),(1.8,5.8))
line('M-360 244L1360 242','#383c37',3,.67)
# The desk front edge at lower foreground leaving UI navigation readable.
path('M-360 518L1360 516V560H-360Z','#493d33')
line('M-360 516L1360 514','#b19369',3.1,.75)
# Table planks, cracks and grain; macro bands converge according to surface.
for yy in [268,307,357,400,436,483]:
 line(f'M-360 {yy-4}L1360 {yy+2}','#423d35',1.4,.58)
# Painting leans against the wall; subtle lower contact shadow.
ellipse(242,399,239,15,'#2b302e',op=.46)
tex_quad([(63,56),(435,52),(443,412),(57,416)],'#6b503c',['#71553d','#9a7952','#b59363','#4d4033'],1250,1.5,(4,20),(1.6,4.2))
path('M72 65L426 61L433 402L67 408Z','#b69a65')
path('M81 74L417 70L424 392L76 397Z','#473f32')
# Inner canvas uses a coherent realistic scene: light from upper left strikes floor and an empty chair.
CAN='M85 82L413 78L420 386L81 391Z'
paint(CAN,linear('canvas_wall',[(0,'#596871'),(.58,'#72837d'),(1,'#958c73')]),['#576b76','#7a8d86','#9d9b7e','#67777d','#495f6c'],(81,78,420,391),2200,-.12,(4,15),(1.1,4),(.25,.70))
# Floor and back wall division, single lit window-shaped pool of light conveyed as texture, not a second object.
paint('M82 265L417 252L420 386L81 391Z','#a39169',['#91825f','#bcaa7b','#ba9d6b','#706c57','#887b60'],(81,250,420,392),1700,.15,(4,17),(1.2,4),(.22,.75))
for a,b in [(118,81),(165,106),(210,175),(258,232),(307,313),(352,408)]:
 line(f'M{a} 264L{b} 389','#796c53',1.3,.54)
for k in [295,331,370]:line(f'M82 {k}L419 {k-9}','#766953',1.0,.47)
shine=radial('canvas_shine',[(0,'#e6d8aa',.51),(.6,'#dbcb94',.1),(1,'#bead89',0)])
ellipse(140,162,125,105,shine)
path('M85 175L204 161L279 260L414 366L246 381L87 274Z','#d9c894',op=.11)
# Chair casts one floor shadow anchored at all four feet.
path('M160 325L260 310L327 346L364 377L206 378L160 342Z','#494d43',op=.28)
# Four legs: rear, far corner, near left, near right. Chair turned 3/4 but verticals upright.
# Rear legs and stiles rise together; shape intentionally continuous, no floating detail.
leg_dark='#6e573e'; leg_mid='#9b7750'; leg_light='#b28b5c'
def leg(a,b,c,d,fill):
 path(quad([a,b,c,d]),fill,'#574e3e',1.5)
 line(f'M{a[0]} {a[1]}L{d[0]} {d[1]}','#c3a475',1.35,.80)
leg((166,236),(175,236),(169,327),(162,329),leg_mid)
leg((260,228),(269,228),(273,322),(266,324),leg_dark)
# Rear posts, back rails. Seat is low; back height proportions based on traditional rush chair.
tex_quad([(165,148),(175,148),(175,256),(166,257)],'#97764e',['#b58e5e','#745d44','#bfa579'],170,1.4,(3,10),(1,2))
tex_quad([(258,139),(268,138),(269,239),(260,241)],'#8e6f4b',['#b68d61','#6d5b43','#c0a077'],150,1.4,(3,9),(1,2))
for y in [154,179,204]:
 tex_quad([(174,y),(259,y-8),(260,y+6),(175,y+15)],'#a57e52',['#c5a16c','#8c704f','#bc9462','#d2ad75'],145,-.1,(4,14),(1,2.7))
 line(f'M175 {y}L259 {y-8}','#d5b782',1.1,.76)
# Lower stretchers connect leg pairs physically.
line('M168 302L267 293','#715b40',6)
line('M168 302L267 293','#ae8a5d',2)
line('M169 302L205 342M267 293L303 327','#795f42',5)
# Four close vertical feet and seat. The seat plane follows the same perspective throughout.
leg((203,264),(214,264),(205,366),(195,369),leg_mid)
leg((298,252),(309,252),(319,348),(310,350),leg_mid)
tex_quad([(166,236),(268,227),(310,251),(201,267)],'#b89961',['#c9b27a','#a88b5c','#d4bd7d','#826c47'],380,-.16,(2,9),(1,2.8))
# Rush weave subtly tapered toward far edge.
for k in range(9):
 q=k/9
 x1=166+(201-166)*q;y1=236+(267-236)*q
 x2=268+(310-268)*q;y2=227+(251-227)*q
 line(f'M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}','#8a744c',.8,.55)
path('M201 267L310 251V260L202 277Z','#8a6946')
path('M166 236L201 267L202 277L166 246Z','#a17d50')
line('M166 236L201 267L310 251','#d5bb81',2.2,.78)
# Gentle visible rubbed-out signature directly in lower right of the canvas, not a floating label.
path('M339 368Q368 362 401 367L402 379Q369 383 338 379Z','#c5b08a',op=.34)
for k in range(22):
 x=R.uniform(339,401);y=R.uniform(364,380)
 brush(x,y,-.05,R.uniform(6,16),R.uniform(1,2.5),R.choice(['#ab9675','#7e755b','#c2b08a']),.52)
line(CAN,'#3e403a',1.4,.68)
# Frames reflect light on near angles.
line('M63 56L435 52L443 412','#b3976c',2.5,.72)
line('M57 416L443 412','#352f2b',4,.77)
# The old note at right: laid flat on a tilted desk surface within existing hitbox.
path('M576 276L813 251L839 376L607 416Z','#292d29',op=.32)
tex_quad([(573,270),(810,245),(835,370),(604,409)],'#b59c71',['#d2bc8a','#c5ad7c','#95805b','#c6aa7a'],1560,-.18,(3,14),(1,3))
path('M573 270L810 245L800 254L583 278Z','#d1bc8d',op=.6)
for k in range(5):
 y=301+17*k;w=[154,178,147,111,165][k]
 line(f'M{603+2*k} {y}q{w*.38:.1f} -9 {w:.1f} -17','#705e48',2,.59)
 for j in range(12):
  x=606+2*k+j*w/12
  line(f'M{x:.1f} {y-(x-606)*.10:.1f}l2 -1 3 2','#806c4d',.9,.65)
# Small closed inkwell sits on the same tabletop, tangential to the clue envelope but not inside the hotspot.
ellipse(892,367,25,7,'#3c3c36',op=.47)
path('M875 333Q890 329 910 333V360Q893 366 875 360Z','#3e4440','#303b3c',1.3)
ellipse(892,334,17,6,'#806c52','#403f37',1.4)
ellipse(892,329,9,3,'#3b4442','#af9268',1.2)
line('M878 339L880 359','#b2a082',2,.63)
# A pencil rests on wood rather than floating.
line('M822 430L913 415','#393d38',4.3)
line('M823 429L907 415','#ae895c',2.1,.87)
path('M907 415L919 412L913 417Z','#d1b17b','#78634b',.7)
# Quiet additional surface light.
vignette();render('desk')
