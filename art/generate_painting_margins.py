"""Author new vector edge scenery that matches the existing brush-painted plates.
The original image is kept unchanged. Side art is independent, not stretched copies."""
from pathlib import Path
from PIL import Image
import random,math
root=Path(__file__).resolve().parents[1]
W,H=600,560
for scene in ['painting']:
 im=Image.open(root/'art'/f'{scene}.jpg').convert('RGB')
 for side in ['left','right']:
  rng=random.Random(scene+side)
  edge=125 if side=='left' else 875
  ref=[im.getpixel((edge,y)) for y in range(H)]
  def hexcolor(c):return '#'+''.join(f'{max(0,min(255,int(v))):02x}' for v in c)
  svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
  for y in range(0,H,4):
   samples=ref[max(0,y-3):min(H,y+7)]
   c=[sum(p[i] for p in samples)/len(samples) for i in range(3)]
   svg.append(f'<rect x="0" y="{y}" width="{W}" height="4" fill="{hexcolor(c)}"/>')
  for i in range(6800):
   x=rng.uniform(0,W);y=rng.uniform(0,H)
   edge_px=rng.randrange(125,180) if side=='left' else rng.randrange(820,875)
   # choose colors in a narrow band around the edge, with a painterly, oblique brush rhythm
   base=im.getpixel((edge_px,int(y)))
   edge_color=ref[int(y)]
   distance=(W-x) if side=="left" else x
   weight=.75 if distance<150 else .58
   c=[weight*base[k]+(1-weight)*edge_color[k]+rng.uniform(-13,13) for k in range(3)]
   angle=rng.uniform(-1.4,1.2) if y<340 else rng.uniform(-.8,.85)
   length=rng.uniform(6,19)
   dx,dy=math.cos(angle)*length,math.sin(angle)*length
   sw=rng.uniform(2,5)
   svg.append(f'<path d="M{x:.1f} {y:.1f}l{dx:.1f} {dy:.1f}" stroke="{hexcolor(c)}" stroke-width="{sw:.1f}" stroke-linecap="square" opacity="{rng.uniform(.65,.95):.2f}"/>')
  for y in range(0,H,3):
   c=ref[y]
   x=W-4 if side=='left' else 0
   svg.append(f'<rect x="{x}" y="{y}" width="4" height="3" fill="{hexcolor(c)}" opacity=".80"/>')
  svg.append('</svg>')
  (root/'assets/margins'/f'{scene}-{side}.svg').write_text(''.join(svg))
# Use Inkscape to render new vector brush illustrations, store compact JPEGs.
import subprocess,tempfile
for p in (root/'assets/margins').glob('*.svg'):
 with tempfile.TemporaryDirectory() as temp:
  raster=Path(temp)/'margin.png'
  subprocess.run(['inkscape',str(p),f'--export-filename={raster}'],check=True,stdout=subprocess.DEVNULL)
  Image.open(raster).convert('RGB').save(p.with_suffix('.jpg'),quality=82,optimize=True)
 p.unlink()
