"""V0.9 painterly, environment-led plates. Original art primitives reused."""
from pathlib import Path
exec((Path(__file__).parent/'generate_scene_art.py').read_text().split('# 01 railway station')[0])
def txt(x,y,t,size=21,c='#e1c396'):
 P.append(f'<text x="{x}" y="{y}" font-family="Noto Serif CJK SC,serif" font-size="{size}" text-anchor="middle" fill="{c}">{t}</text>')
def moon(x,y):
 symbol(x,y,'left')
def window(x,y,w,h,lit):
 frame(x,y,w,h);rp(x+13,y+13,w-26,h-26,'#ba9055' if lit else '#21374b',gold if lit else navy,185,1.25)
 line(f'M{x+w/2} {y+10}V{y+h-10}M{x+10} {y+h/2}h{w-20}','#5b493d',7)
def distant(x,y):
 paint(f'M{x-65} {y}L{x} {y-46}L{x+76} {y}V{y+82}H{x-65}Z','#756449',wood,(x-65,y-46,x+76,y+82),125,-.5)
 window(x-41,y+8,37,41,True);window(x+17,y+8,36,41,False)
# Title: the empty station, two tracks and abandoned bench; no explanation or text in the artwork.
start(901);sky()
paint('M0 248L123 181L232 221L379 158L519 221L650 189L800 233L1000 171V405H0Z','#445966',wall,(0,155,1000,405),650,-.45,(11,29),(3,7))
paint('M0 372L562 279L1000 346V560H0Z','#6e6450',wood,(0,279,1000,560),1450,lambda x,y:math.atan2(y-279,x-560),(10,28),(3,7))
paint('M52 320L451 247L1000 326V366L449 273L49 356Z','#8d8272',wall,(49,245,1000,366),460,-.12)
for x,y,w,h in [(0,316,450,26),(478,256,522,10)]:
 line(f'M{x} {y}L{x+w} {y-h}','#d0b27d',4)
for i in range(15):
 q=i/14; y=310+q*q*250; mid=505-295*q*q; width=8+q*q*335
 line(f'M{mid-width/2} {y}L{mid+width/2} {y+4}','#55443b',2+q*9)
for d in ['M476 304L15 565','M520 305L354 560','M548 295L619 560']:
 line(d,'#283741',8);line(d,'#9c9680',2)
paint('M35 118L402 67L601 133L571 163L405 101L34 161Z','#394854',wall,(32,67,604,165),480,-.2)
for x,y in [(77,150),(212,132),(403,110),(548,155)]:line(f'M{x} {y}V{y+152}','#4a4944',8)
rp(92,285,180,28,'#9d7757',wood,190,.06);rp(92,323,180,25,'#886445',wood,160,.06);line('M113 323V380M251 323V380M113 348L251 348','#473d37',9)
lamp(330,177)
path('M169 309L198 302L210 314L179 322Z','#e3ce9c','#866c44',1.5);line('M169 309L191 316L198 302','#8b7654',1.2)
ellipse(840,91,32,32,'#d6b879','#e9ca81',2)
for i in range(260):brush(R.uniform(0,1000),R.uniform(381,560),-.15,R.uniform(8,24),4,R.choice(gold+wood),.52)
finish('title')
# Desk: painting of an empty chair, cap and folded bandage, not a human portrait.
start(95);room()
rp(63,60,358,360,'#624c3d',wood,330,.2,'#9c7a56');rp(79,76,326,325,'#455963',navy,620,-.4)
paint('M92 278L390 280V388H92Z','#9b875a',gold,(92,278,390,388),335,.05)
path('M169 137L300 147L298 249L317 271L317 353L299 354L294 279L192 279L179 354L162 354L168 257Z','#977145','#3d3e3a',4)
for y in [169,197,227]:line(f'M180 {y}L287 {y+8}','#bc9864',6)
paint('M163 253L299 246L318 274L190 291Z','#c19b61',gold,(163,246,318,291),130,.15,(5,16),(2,5),'#654b36')
path('M206 141Q233 112 260 136L272 151L192 154Z','#374547','#9d8c6e',3);ellipse(233,153,48,9,'#5b6257','#a88d62',2)
paint('M275 243L312 253L293 296L255 286Z','#ded4b5',['#c2b69a','#e3d9c2','#a9a38c'],(253,242,315,298),85,-.3,(4,10),(2,4))
rect(158,360,190,27,'#a28c6a','#52493d',1);line('M180 373L325 372','#74654f',4,.7)
rp(480,214,477,245,'#6a503e',wood,700,.3,'#403735');rp(573,245,264,165,'#c8ad80',['#ddc4a0','#bf9e71','#9d7951'],240,-.2,'#866b48');txt(705,284,'鸢尾旅店',24,'#594a3d')
for y in [314,339,362]:line(f'M608 {y}H798','#876f53',2,.7)
rect(865,271,48,65,'#354655','#92785b',2);ellipse(889,270,25,10,'#242d38');lamp(470,106)
finish('desk')
# Lane: gold spill down the wet stonework, three individual carvings.
start(913);sky()
paint('M0 64L455 110V428L0 500Z','#525957',wood+wall,(0,60,455,500),1200,-.3,(10,26),(3,7))
paint('M450 92L1000 26V437L455 426Z','#696250',wood+wall,(450,26,1000,440),1600,0,(8,24),(3,7))
paint('M0 450L455 426L1000 437V560H0Z','#485c61',wall,(0,427,1000,560),800,-.17)
for y in range(125,451,52):
 line(f'M0 {y}L451 {y+20}L1000 {y-18}','#424745',2,.7)
for x in range(20,1010,115):
 line(f'M{x} 110v319','#4a4840',2,.4)
path('M37 0L145 0L443 415L55 335Z','#dbb77b',op=.17)
rp(60,85,325,250,'#756c59',wall+wood,430,-.1,'#9e8b69');txt(220,113,'风化刻痕',18)
ellipse(222,225,78,78,'#61665b','#a18e72',3)
for x,k in [(523,'star'),(679,'left'),(835,'iris')]:
 rp(x-53,221,106,110,'#5f5345',wood,130,.2,'#b6a17b')
 ellipse(x,276,38,38,'#263d4c','#c0a575',3);symbol(x,276,k)
path('M925 65L985 52V428L925 435Z','#4c483b','#887453',3)
finish('lane')
# Tool room: practical objects, log and drawer.
start(914);room();rp(22,52,955,355,'#554f46',wood,1250,.1)
rp(85,100,325,228,'#a99672',['#c9b693','#d3c3a0','#a3916a'],450,.15,'#715543');txt(247,145,'维修记录',27,'#63513e')
ellipse(184,212,36,36,'#cbb084','#92734f',2);ellipse(184,212,22,22,'#b59d74','#92734f',2);path('M211 193l-10 14 10 4','#b59d74')
path('M259 193L299 184L326 224L283 238Z','#8b9a9c','#655c4d',2);line('M224 212H258','#81684a',3)
for y in [267,287,305]:line(f'M120 {y}H373','#79664b',2)
rp(499,176,466,262,'#71533e',wood,710,.1,'#3f3a35');rp(540,260,350,115,'#5e4b3e',wood,210,.15,'#bb9968');ellipse(714,315,29,12,'#a3885d','#4a3f32',3)
for x in [572,657,759,852]:line(f'M{x} 135v70','#987750',4)
finish('tools')
# Optics: actual arrow and dark window outline on the receiving plate.
start(915);room();rp(30,74,940,343,'#655341',wood,1200,.1,'#3d3b36')
rp(77,104,230,221,'#c8b78e',['#d9c7a5','#b7a480','#a89168'],260,.15,'#8c7352');txt(192,139,'光路草图',21,'#66523f')
line('M104 242L180 196L278 196M278 196l-16 -10M278 196l-16 10','#80663f',6)
ellipse(180,196,18,18,'#a49e88','#796744',3)
rp(360,142,185,200,'#5b4b3e',wood,230,.12,'#9d8360');ellipse(450,241,62,62,'#263d4d','#bba079',4);ellipse(450,241,39,39,'#3c555c','#7f8c84',2)
ellipse(650,250,67,67,'#534638','#b69a70',5);ellipse(650,250,49,49,'#776146','#ac8f65',2);line('M718 250h17','#e6c487',6)
window(763,128,177,192,False);rp(766,354,170,80,'#544a3d',wood,120,0,'#bc9d69');txt(850,399,'试光',22)
finish('optics')
# Studies: identical composition, light and dark are switched; floor selectors integrated.
start(916);room()
for x,lit in [(90,False),(545,True)]:
 frame(x,83,365,310);rp(x+15,98,335,280,'#3a515d',navy,600,-.2)
 paint(f'M{x+18} 280L{x+347} 280V375H{x+18}Z','#94804b',gold,(x+18,280,x+347,375),350,-.1)
 window(x+44,145,110,125,lit);window(x+210,145,110,125,not lit)
 rp(x+100,402,165,60,'#66513c',wood,150,.1,'#b09564');txt(x+182,438,'左幅' if x==90 else '右幅',23)
finish('studies')
# Portal: two broad windows in the painted world, right dark until optical apparatus works.
start(917);room();frame(120,46,760,394)
rp(136,62,728,360,'#2c425d',navy,1080,-.3)
paint('M138 321L862 295V422H138Z','#b18c47',gold,(138,294,862,422),880,-.1)
paint('M220 180L513 91L790 176V354H220Z','#695943',wood,(220,91,790,354),520,.1)
window(290,170,170,190,True);window(565,170,170,190,False)
lamp(863,204);finish('portal')
# Crossing: threshold and the wheatland beyond, clear motif echoes scene 06.
start(918);sky()
paint('M0 318L1000 274V560H0Z','#b18d4c',gold,(0,274,1000,560),1700,lambda x,y:.12+.6*math.sin(x*.019),(9,28),(3,7))
path('M0 0H382V401L200 560H0Z','#2e3c44','#5d5140',2);path('M632 0H1000V560H805L632 401Z','#303e45','#5b5040',2)
for i in range(850):
 x=R.choice([R.uniform(0,370),R.uniform(644,1000)]);y=R.uniform(0,560);brush(x,y,1.4,R.uniform(12,36),R.uniform(3,7),R.choice(wall+wood),.62)
rp(382,45,250,60,'#70523e',wood,185,.12,'#b18b5f')
paint('M395 404L605 404L756 560H241Z','#757265',wall,(241,403,756,560),380,.18)
ellipse(500,435,43,28,'#6f6251','#c6a56d',3);P.append('<g transform="translate(500 435) scale(.66) translate(-500 -435)">');moon(500,435);P.append('</g>')
distant(519,218)
ellipse(553,122,23,23,'#e2c67e','#f3d795',2)
finish('crossing')
# Compact original item sprites (not people).
items=BASE.parent/'assets'/'items'
for name,body in {
 'brass_ring':'<circle cx="120" cy="90" r="59" fill="#624a32" stroke="#d0aa67" stroke-width="14"/><circle cx="120" cy="90" r="38" fill="#263b45" stroke="#896a49" stroke-width="4"/><path d="M166 45l24 23-21 14-15-22Z" fill="#263b45" stroke="#b28d51" stroke-width="3"/>',
 'mirror_plate':'<path d="M58 45L143 24 182 119 90 153Z" fill="#6e929d" stroke="#ad986c" stroke-width="7"/><path d="M81 48L149 35 157 57 91 134Z" fill="#d1e2da" opacity=".55"/><path d="M157 64l-12 12 22 12" fill="none" stroke="#a48a64" stroke-width="5"/>',
 'optical_reflector':'<circle cx="120" cy="90" r="65" fill="#5c4b38" stroke="#d2a963" stroke-width="11"/><path d="M74 56L145 41 171 118 95 139Z" fill="#7f9fa8" stroke="#d4c69e" stroke-width="5"/><path d="M84 58l61-13-39 81-12-13Z" fill="#d6e4dd" opacity=".6"/>',
 'moon_mark':'<circle cx="120" cy="90" r="55" fill="#d2b978"/><circle cx="140" cy="83" r="47" fill="#3b515b"/><path d="M68 75l26 11-27 15Z" fill="#3b515b"/>'
 }.items():
 (items/(name+'.svg')).write_text('<svg xmlns="http://www.w3.org/2000/svg" width="240" height="180" viewBox="0 0 240 180">'+body+'</svg>')
# Rasterize each independent source.
import subprocess,tempfile
for name in ['title','desk','lane','tools','optics','studies','portal','crossing']:
 p=BASE/(name+'.svg')
 with tempfile.TemporaryDirectory() as tmp:
  png=Path(tmp)/'scene.png'
  subprocess.run(['inkscape',str(p),f'--export-filename={png}'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  Image.open(png).convert('RGB').save(p.with_suffix('.jpg'),quality=86,optimize=True)
 p.unlink()
