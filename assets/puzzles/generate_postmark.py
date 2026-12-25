"""Original torn postal receipt artwork. The four pieces are one SVG composition
clipped by complementary, irregular torn edges, not independently numbered cards.
Reproducible and vector-only; no external source images or fonts."""
from pathlib import Path
import random
OUT=Path(__file__).resolve().parent
r=random.Random(1112)
def shape(points):return 'M'+'L'.join(f'{x:g},{y:g}' for x,y in points)+'Z'
# Shared seam segments, physically complementary. They differ in direction and
# notches so no piece can fit the wrong interior edge.
Vtop=[(150,4),(147,25),(154,42),(140,61),(159,73),(150,88),(155,102),(143,117),(153,132),(150,150)]
Vbot=[(150,150),(158,166),(144,178),(148,196),(139,212),(157,230),(146,248),(152,268),(150,296)]
Hleft=[(3,150),(24,144),(40,154),(57,142),(73,158),(90,150),(104,143),(122,157),(137,145),(150,150)]
Hright=[(150,150),(167,157),(183,143),(196,151),(209,160),(228,144),(243,151),(258,139),(276,155),(298,150)]
TL=[(3,150),(1,119),(4,89),(1,56),(6,31),(4,6),(34,3),(68,7),(95,2),(123,7)]+Vtop+Hleft[-2::-1]
TR=Vtop+Hright[1:]+[(296,120),(300,91),(296,68),(299,39),(294,5),(267,1),(240,6),(204,2),(178,5)]
BL=Hleft+Vbot[1:]+[(122,300),(97,296),(61,298),(34,295),(6,299),(2,273),(5,245),(2,218),(6,182)]
BR=Hright+[(294,181),(299,207),(296,239),(299,271),(295,298),(269,294),(239,299),(211,295),(180,300)]+Vbot[::-1]
# Fixed exterior receipt silhouette is naturally irregular. All marks are drawn once.
outer=[(4,6),(34,3),(68,7),(95,2),(123,7),(150,4),(178,5),(204,2),(240,6),(267,1),(294,5),(299,39),(296,68),(300,91),(296,120),(298,150),(294,181),(299,207),(296,239),(299,271),(295,298),(269,294),(239,299),(211,295),(180,300),(150,296),(122,300),(97,296),(61,298),(34,295),(6,299),(2,273),(5,245),(2,218),(6,182),(3,150),(1,119),(4,89),(1,56),(6,31)]
base=[f'<path d="{shape(outer)}" fill="url(#paper)" stroke="#9d8157" stroke-width="1.4"/>']
def line(d,c,w=1,o=1):
    base.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{o}" stroke-linejoin="round" stroke-linecap="round"/>')
def fill(d,c,o=1):
    base.append(f'<path d="{d}" fill="{c}" opacity="{o}"/>')
for i in range(550):
    x,y=r.uniform(0,300),r.uniform(0,300);dx=r.uniform(1,6);dy=r.uniform(-1.2,1.2)
    line(f'M{x:.1f},{y:.1f}l{dx:.1f},{dy:.1f}',r.choice(['#d8c39a','#ab8f62','#b99d70','#ead5ad']),r.uniform(.3,.9),r.uniform(.13,.36))
# Registration line and fine stationery frame; distinctive asymmetrical crease
line('M17 22H282V281H17Z','#806c4e',1.7,.53)
line('M17 22L27 33M282 281L271 270','#967c54',1.1,.63)
# Letter carries a blue postage label, inked rows, actual dispatch stamp.
fill('M217 25h57v49h-57Z','#9d9d8b',.67)
line('M219 26H272V72H219Z','#536a6d',1.1,.7)
for i in range(4):
    line(f'M{220+i*3} 30V68','#c4c2a4',.52,.67)
fill('M228 59q12 -10 16 -25q13 19 25 25Z','#6d8278',.76)
line('M227 61H265M229 64H264','#b7b9a3',1.1,.71)
# Postmark ring in aged wine-red ink, centered over the four actual fragments.
base.append('<g opacity=".83" stroke="#855b4b" fill="none"><circle cx="150" cy="147" r="92" stroke-width="3"/><circle cx="150" cy="147" r="83" stroke-width="1.2"/>')
for j in range(28):
    import math
    a=j*2*math.pi/28;x=150+86*math.cos(a);y=147+86*math.sin(a)
    x2=150+91*math.cos(a);y2=147+91*math.sin(a)
    base.append(f'<path d="M{x:.2f} {y:.2f}L{x2:.2f} {y2:.2f}" stroke-width=".8"/>')
base.append('</g>')
# Postal cancellation lines extend beyond ring and tear seams.
for i in range(3):
    y=118+i*26
    line(f'M214 {y}q13 -5 25 0t22 0t22 0','#805a4a',1.7,.68)
# Ring heading uses simple invented non-language bearing marks, like inked serif station stamp.
line('M104 96H196M96 103H204','#84594a',1.25,.62)
for x in [111,122,133,144,155,166,177,188]:
    line(f'M{x} 91l0 -8l5 2l-2 7','#855b4b',1.35,.72)
# Render actual old block-printed numerals entirely as vector strokes. Their
# middle is on the horizontal tear line; the slash falls through central rip.
digits={
 '1':'M5 5L11 0V29M5 29H17',
 '0':'M5 0H13Q18 0 18 5V24Q18 29 13 29H5Q0 29 0 24V5Q0 0 5 0Z',
 '2':'M0 5Q1 0 7 0H12Q17 0 17 6Q17 10 12 15L1 25V29H18',
 '4':'M15 29V0L0 20H20',
 '/':'M1 31L16 -2',
}
for ch,x in [('1',92),('0',114),('/',143),('2',163),('4',185)]:
    base.append(f'<g transform="translate({x} 133)"><path d="{digits[ch]}" fill="none" stroke="#805646" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" opacity=".91"/></g>')
line('M103 190H196','#855b4b',1.2,.68)
# Distinctive ink smudge and fold creases bridge every inner seam.
line('M21 215Q103 211 151 218T279 216','#726950',1.4,.65)
line('M21 236L139 235M163 235Q218 233 281 239','#726950',1.15,.52)
line('M35 252L176 255M185 255H252','#726950',1.05,.47)
line('M76 7L88 294M10 101L292 113','#937d59',1,.36)
line('M80 8L92 292M8 103L292 115','#efddad',1.6,.39)
# Tiny stains, worn edge fibers and wax smudge are part of one object.
fill('M43 182Q50 173 59 180T71 196Q62 205 48 198Z','#ad8459',.21)
fill('M184 49Q197 42 202 53T189 62Z','#a48257',.22)
for i in range(80):
    x,y=r.uniform(5,295),r.uniform(5,295)
    if x<18 or x>281 or y<18 or y>281:line(f'M{x:.1f} {y:.1f}l{r.uniform(1,3):.1f} 1','#e9d0a2',.45,.6)
for i,pts in enumerate([TL,TR,BL,BR]):
    d=shape(pts);x0=(i%2)*150-12;y0=(i//2)*150-12
    # Keep a few small true gaps between fibres by using a fine border,
    # while retaining matching edges in assembled configuration.
    a=f'<svg xmlns="http://www.w3.org/2000/svg" width="174" height="174" viewBox="{x0} {y0} 174 174"><defs><linearGradient id="paper" x1="0" y1="0" x2="1" y2=".95"><stop stop-color="#dcca9c"/><stop offset=".5" stop-color="#c4aa78"/><stop offset="1" stop-color="#d6bf91"/></linearGradient><clipPath id="piece"><path d="{d}"/></clipPath></defs><g clip-path="url(#piece)">'+''.join(base)+f'</g><path d="{d}" fill="none" stroke="#8b7551" stroke-width=".90" opacity=".75" stroke-linejoin="round"/></svg>'
    (OUT/f'postmark_piece_{i}.svg').write_text(a,encoding='utf8')
print("Four physical paper fragments generated.")
