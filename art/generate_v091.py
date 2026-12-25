"""V0.9.1 vector refinement. Reuse prior brush primitives; no image generation."""
from pathlib import Path
import subprocess,tempfile
from PIL import Image
base=Path(__file__).resolve().parent
src=(base/'generate_v09.py').read_text()
# Rebuild title geometry: paired rails converge to a single visible point, never disappear mid-track.
a=src.index('for i in range(15):');b=src.index("paint('M35 118",a)
src=src[:a]+'''vp=(610,270)
for i in range(18):
 q=(i/17)**2;y=270+q*290
 l=610+(35-610)*q;r=610+(410-610)*q
 line(f'M{l-25*q} {y}L{r+25*q} {y}', '#514137', max(1,9*q))
for end in [35,410]:
 line(f'M610 270L{end} 560','#263641',8);line(f'M610 270L{end} 560','#a5a28a',2)
'''+src[b:]
src=src.replace('lamp(330,177)',"line('M374 108V182','#433b37',5);line('M374 108V182','#b39769',1);lamp(330,177)")
src=src.replace("path('M169 309L198 302L210 314L179 322Z','#e3ce9c','#866c44',1.5);line('M169 309L191 316L198 302','#8b7654',1.2)","")
src=src.replace("paint('M275 243L312 253L293 296L255 286Z','#ded4b5',['#c2b69a','#e3d9c2','#a9a38c'],(253,242,315,298),85,-.3,(4,10),(2,4))","""path('M250 263Q265 255 280 264L303 282Q299 298 286 300L250 279Z','#c9bea5','#827962',2)
ellipse(250,271,17,13,'#eee5ca','#827962',2);ellipse(250,271,10,7,'#baa98e','#827962',1);ellipse(250,271,4,3,'#6d6858')
for i in range(5):line(f'M{260+i*7} {264+i*3}q-5 8 -4 16','#aaa087',1,.7)""")
src=src.replace("txt(220,113,'风化刻痕',18)", "line('M80 123l40 -13 50 6 52 -10 60 11 78 -8','#655e53',2,.55)")
src=src.replace("line('M104 242L180 196L278 196M278 196l-16 -10M278 196l-16 10','#80663f',6)","line('M104 242L180 196','#80663f',5);rect(261,174,19,47,'#a99b78','#7b6a4f',2);ellipse(271,196,7,12,'#e2c591',op=.64)")
exec(src.split('# Compact original item sprites')[0])
# Existing second group: refine album perspective, realistic florist and lamp.
ext=(base/'generate_prologue_extension.py').read_text()
a=ext.index('# 10:');b=ext.index('finish(\'album\')',a)+len("finish('album')")
newalbum="""# 10 foreground desk with readable album, normal-sized distant doorway.
start(107);room()
rp(0,70,185,336,'#574b41',wood,390,1.5,'#423a33')
rp(706,126,178,281,'#685542',wood,410,1.5,'#382f29')
rect(721,139,147,256,'#3d3431','#b89b6b',3)
path('M722 140L762 161V394L722 395Z','#8f6e50','#4a3d32',3);ellipse(749,273,5,7,'#bda16c')
paint('M72 315L480 258L645 403L73 468Z','#785840',wood,(72,258,645,468),760,.12,(8,25),(3,7),'#4c3930')
paint('M73 468L645 403V437L73 504Z','#5f4436',wood,(73,403,645,504),220,.05)
path('M100 495V560H120L141 489M580 445V560H602L613 441','#533b31','#3c312b',3)
path('M174 299Q245 281 314 273Q393 250 472 277L462 368Q397 358 320 387Q240 387 174 369Z','#d0b68a','#8c7251',3)
line('M314 273L320 387','#7e674d',4)
for y in range(310,356,10):line(f'M188 {y}L291 {y-10}','#8b7656',1.4,.6)
path('M323 304L417 286L427 344L343 354L335 335L346 329Z','#b5a080','#6f5c49',2)
path('M342 307L407 296L414 337L354 344Z','#52616a')
ellipse(550,367,29,10,'#b78b5c','#574535',2);ellipse(550,351,17,17,'#736b61','#c8b18a',2)
finish('album')"""
ext=ext[:a]+newalbum+ext[b:]
# Replace flower labels with physically plausible bouquets, hands, handwritten ledger.
a=ext.index('# Old receipt with clearly');b=ext.index("line('M0 456",a)
ext=ext[:a]+'''# Forearms emerge from coat sleeves and rest on the shop counter.
paint('M111 277Q124 269 144 293L173 356L211 365L204 391L153 382Q127 374 113 332Z','#686451',wood,(110,269,211,392),150,.5)
paint('M290 278Q315 278 320 298L310 357L271 380L249 362L281 337Z','#686451',wood,(249,278,322,381),135,-.65)
path('M177 353Q190 348 206 359L226 368Q229 377 213 384L191 380L172 369Z','#b48869','#765747',2)
path('M270 354Q257 350 241 360L221 369Q218 379 234 385L254 379L275 366Z','#b48869','#765747',2)
for n in range(3):
 line(f'M{198+n*5} {360+n*3}l13 9','#775b4c',1)
 line(f'M{248-n*5} {360+n*3}l-13 9','#775b4c',1)
rp(500,98,400,120,'#bbaa88',['#d5c29b','#a79069','#e1c9a0'],260,.2,'#8a7358')
text_at(700,122,'旧订单',19,'#675442')
for yy,t in [(150,'十月廿二　　三枝　红绳'),(177,'十月廿三　　三枝　麻绳'),(204,'十月廿四　　两枝　麻绳')]:text_at(700,yy,t,19,'#594937')
for x,count,cord in [(572,3,'#a75a4d'),(720,3,'#bd9a68'),(872,2,'#bd9a68')]:
 path(f'M{x-60} 286L{x-34} 424H{x+34}L{x+60} 286Z','#93866b','#594b3a',3,.85)
 for j in range(count):
  xx=x+(j-(count-1)/2)*25; yy=260+(j%2)*13
  line(f'M{x+j*5-8} 382Q{xx} 318 {xx} {yy}','#789078',5)
  path(f'M{xx} {yy+27}Q{xx-35} {yy+5} {xx-15} {yy+33}Z','#607b57')
  for k in range(5):
   ang=k*math.tau/5;ellipse(xx+8*math.cos(ang),yy+8*math.sin(ang),8,4,'#a99bbb','#817086',1)
  ellipse(xx,yy,5,5,'#bba56c')
 line(f'M{x-36} 345Q{x} 363 {x+36} 345','#67513d',9)
 line(f'M{x-36} 345Q{x} 363 {x+36} 345',cord,5)
 line(f'M{x} 354q-24 -24 -19 -2q11 13 19 2q20 -20 20 -4q-7 15 -20 4l13 26',cord,3)
'''+ext[b:]
ext=ext.replace("text_at(240,306,'维修盒',23,'#bc9d6c');","")
ext=ext.replace("line('M735 398v17','#e3b875',6)","line('M735 398v17','#8e8063',3)")
ext=ext.replace("rect(802,122,145,134,'#726247','#aa8d62',2)\nline('M873 145V217M873 217l-15 -18M873 217l15 -18','#e3c18a',6)\ntext_at(874,242,'刻线',19,'#ead0ab')", """paint('M802 122L947 122V256H802Z','#776e60',wall+wood,(802,122,947,256),325,-.2,(7,21),(2,5))
ellipse(873,220,26,15,'#bba578',op=.48)
path('M851 224Q870 204 890 223Q870 232 851 224Z','#c3aa7b',op=.66)
line('M802 170H947M802 215H947','#524b43',2,.65)
line('M584 275V365Q585 377 610 387L685 395','#725d46',8);line('M385 395L490 418L584 365','#54483b',5)""")
# Run only the modified extension scenes (same deterministic primitives).
prefix=ext[:ext.index('# 07:')];body=ext[ext.index('# 10 foreground'):];exec(prefix+body)
scenes=['title','desk','lane','tools','optics','studies','portal','crossing','album','florist','lamp_repair']
for name in scenes:
 p=base/(name+'.svg')
 with tempfile.TemporaryDirectory() as tmp:
  png=Path(tmp)/'a.png';subprocess.run(['inkscape',str(p),'--export-filename='+str(png)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  Image.open(png).convert('RGB').save(p.with_suffix('.jpg'),quality=86,optimize=True)
 p.unlink()
