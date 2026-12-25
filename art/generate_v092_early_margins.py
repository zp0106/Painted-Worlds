"""Extend only the ten rebuilt plates. Keep scene6's original margins untouched.
Directional pigment marks transition from the actual edge colors into peripheral space.
"""
from pathlib import Path
from PIL import Image
import random,math,subprocess,tempfile
root=Path(__file__).resolve().parents[1]
scenes=['station','inn','cabinet','street','studio','threshold','frame_back','album','florist','crossing']
W,H=360,560
def hx(c):return '#'+''.join(f'{max(0,min(255,round(v))):02x}' for v in c)
for scene in scenes:
 im=Image.open(root/'art'/f'{scene}.jpg').convert('RGB')
 for side in ['left','right']:
  r=random.Random(scene+side+'092')
  edge=0 if side=='left' else 999
  ref=[im.getpixel((edge,y)) for y in range(H)]
  sv=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
  for y in range(0,H,2):
   samples=ref[max(0,y-2):min(H,y+3)]
   c=[sum(p[i] for p in samples)/len(samples) for i in range(3)]
   sv.append(f'<rect x="0" y="{y}" width="{W}" height="2" fill="{hx(c)}"/>')
  for i in range(1650):
   x=r.uniform(0,W);y=r.uniform(0,H)
   dist=(W-x) if side=='left' else x
   source=im.getpixel((min(32,int(dist*.15)) if side=='left' else 999-min(32,int(dist*.15)),int(y)))
   near=ref[int(y)]
   w=min(.42,dist/240)
   c=[(1-w)*near[k]+w*source[k]+r.uniform(-12,12)*min(1,dist/45) for k in range(3)]
   angle=r.uniform(-.4,.22) if y<410 else r.uniform(-.17,.2)
   length=r.uniform(5,24);dx=math.cos(angle)*length;dy=math.sin(angle)*length
   sv.append(f'<path d="M{x:.1f} {y:.1f}l{dx:.1f} {dy:.1f}" stroke="{hx(c)}" stroke-width="{r.uniform(1.5,4):.1f}" stroke-linecap="square" opacity="{r.uniform(.15,.55):.2f}"/>')
  sv.append('</svg>')
  with tempfile.TemporaryDirectory() as tmp:
   svg=Path(tmp)/'margin.svg';png=Path(tmp)/'margin.png';svg.write_text(''.join(sv))
   subprocess.run(['inkscape',str(svg),'--export-filename='+str(png)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   Image.open(png).convert('RGB').save(root/'assets/margins'/f'{scene}-{side}.jpg',quality=81,optimize=True)
