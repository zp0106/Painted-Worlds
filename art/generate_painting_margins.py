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
  edge=122 if side=='left' else 877
  ref=[im.getpixel((edge,y)) for y in range(H)]
  def hexcolor(c):return '#'+''.join(f'{max(0,min(255,int(v))):02x}' for v in c)
  svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
  for y in range(0,H,4):
   samples=ref[max(0,y-3):min(H,y+7)]
   c=[sum(p[i] for p in samples)/len(samples) for i in range(3)]
   svg.append(f'<rect x="0" y="{y}" width="{W}" height="4" fill="{hexcolor(c)}"/>')
  for i in range(7600):
   x=rng.uniform(0,W);y=rng.uniform(0,H)
   edge_px=rng.randrange(125,180) if side=='left' else rng.randrange(820,875)
   # choose colors in a narrow band around the edge, with a painterly, oblique brush rhythm
   base=im.getpixel((edge_px,int(y)))
   edge_color=ref[int(y)]
   distance=(W-x) if side=="left" else x
   weight=.75 if distance<150 else .58
   c=[weight*base[k]+(1-weight)*edge_color[k]+rng.uniform(-13,13) for k in range(3)]
   # Extend the original sky's swirling direction, the mountain ridge and wheat strokes separately.
   if y<270:
    local_x=(x-W) if side=='left' else x
    angle=math.atan2((y-145)*.78,local_x+(190 if side=='left' else -155))+math.pi/2+rng.uniform(-.52,.52)
   elif y<345:angle=-.45+rng.uniform(-.6,.6)
   else:angle=-.95+rng.uniform(-.7,.7)
   length=rng.uniform(8,26) if y<275 else rng.uniform(8,19)
   dx,dy=math.cos(angle)*length,math.sin(angle)*length
   sw=rng.uniform(3,7) if y<275 else rng.uniform(2.5,6)
   svg.append(f'<path d="M{x:.1f} {y:.1f}l{dx:.1f} {dy:.1f}" stroke="{hexcolor(c)}" stroke-width="{sw:.1f}" stroke-linecap="square" opacity="{rng.uniform(.65,.95):.2f}"/>')
  for y in range(0,H,2):
   for j in range(0,28,2):
    source_x=(122+min(j,23)) if side=='left' else (877-min(j,23))
    c=im.getpixel((source_x,y))
    x=W-2-j if side=='left' else j
    opacity=(1-j/28)**1.5
    svg.append(f'<rect x="{x}" y="{y}" width="2" height="2" fill="{hexcolor(c)}" opacity="{opacity:.3f}"/>')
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
