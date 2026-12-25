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
panel(24,351,476,23,'#866548')
# The writing table is in front of the window. Back legs are behind the apron.
ellipse(260,525,209,15,'#252320',op=.35)
for x in (96,413):
 path(f'M{x-8} 397L{x+8} 397L{x+10} 494L{x-3} 494Z','#4e382b','#322a24',1)
path('M62 431L80 431L78 553L62 554Z','#5b412f','#362b25',2)
path('M445 433L462 429L465 550L451 552Z','#5b412f','#362b25',2)
texture_poly('M84 325H420L474 414H35Z','#79573b',wood,(35,325,474,414),540,.04,'#3f2e25')
texture_poly('M35 414H474V436H35Z','#533b2e',wood,(35,414,474,436),190,.02,'#342820')
line('M44 416H467','#c29461',2,.68)
for y,x1,x2 in [(343,73,431),(365,61,444),(389,49,458)]:line(f'M{x1} {y}H{x2}','#4b392c',1,.54)
# Local warm illumination lies on the tabletop, not hanging in air.
ellipse(215,355,137,50,'url(#warm)')
ellipse(185,345,43,10,'#35281e',op=.65)
# Stable brass kerosene reservoir, chimney and visible flame. The base touches the table.
ellipse(185,342,37,7,'#68492e','#342921',2)
path('M150 335Q151 320 167 315L203 315Q219 322 220 335L215 341H155Z','#937041','#4c3829',2)
ellipse(185,321,29,8,'#b78e52','#6b5030',1.6)
path('M167 312L171 304H199L203 312Z','#6c553b','#403023',1.7)
ellipse(185,278,70,75,'url(#warm)')
path('M174 239H196L196 255Q206 270 204 285L199 304H171L166 285Q164 270 174 255Z','#e4c28a','#8c7755',2,.63)
path('M178 253Q173 275 177 294','none','#fff0bd',2.5,.67)
ellipse(185,282,11,23,'#f5cd74',op=.7)
path('M185 293Q175 286 185 265Q193 282 188 291Z','#fff0ac')
ellipse(185,304,15,3,'#7e5a37','#493829',1)
path('M173 236H197L201 240H169Z','#896a43','#453629',1.7)
line('M156 337Q183 342 214 336','#d4ad6b',1.5,.70)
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
# Match the painting entered in scene 06, with its real 27:20 aspect ratio.
panel(586,111,366,292,'#695039',190)
rect(602,130,334,254,'#3b3228','#bf9665',2)
rect(607,137,324,240,'#273b50','#49382d',1)
# Exact crop is placed after rasterization, so no stylized redraw enters the frame.
finish('studio')

# Deterministic PNG rendering and exact crop of the user-provided 756x560 painting.
for name in ['station','studio']:
 p=BASE/(name+'.svg')
 with tempfile.TemporaryDirectory() as tmp:
  out=Path(tmp)/'scene.png'
  subprocess.run(['inkscape',str(p),'--export-filename='+str(out)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  im=Image.open(out).convert('RGB')
  if name=='studio':
   original=Image.open(BASE/'painting.jpg').convert('RGB').crop((122,0,878,560))
   im.paste(original.resize((324,240),Image.Resampling.LANCZOS),(607,137))
  im.save(p.with_suffix('.jpg'),quality=92,optimize=True)
 p.unlink()
