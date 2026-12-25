"""Checks the same projection and directional light used by the actual scene renderer."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'art'))
from spatial_geometry import *
x0,x1,z0,z1=-1.36,.44,3.6,5.65
for h in [.0,.54,.74,1.22]:
 q=quad(x0,x1,h,z0,z1);p=[project(v) for v in q]
 assert abs(p[0][1]-p[1][1])<1e-8 and abs(p[2][1]-p[3][1])<1e-8
 # each receding edge converges to the level-specific vanishing point, identical width scale.
 assert abs((p[1][0]-p[0][0])/(p[2][0]-p[3][0])-z1/z0)<1e-8
 for a,b in [(0,3),(1,2)]:
  cross=(p[a][0]-VP[0])*(p[b][1]-VP[1])-(p[a][1]-VP[1])*(p[b][0]-VP[0])
  assert abs(cross)<1e-7
for pane in [wall_quad(1.03,1.73,1.05,2.48),wall_quad(1.79,2.49,1.05,2.48)]:
 for h in [0,.74]:
  hits=rect_light(pane,h)
  for p,o in zip(hits,pane):
   t=(p[1]-o[1])/LIGHT[1]
   assert abs(p[0]-o[0]-LIGHT[0]*t)<1e-8 and abs(p[2]-o[2]-LIGHT[2]*t)<1e-8
  for p in rect_light(pane,h,(x0,x1,z0,z1)):
   assert x0-1e-8<=p[0]<=x1+1e-8 and z0-1e-8<=p[2]<=z1+1e-8 and abs(p[1]-h)<1e-8
assert len(rect_light(wall_quad(1.03,1.73,1.05,2.48),.74,(x0,x1,z0,z1)))>=3
print('PASS: rectangular bed layers share one projection; window rays hit true floor and bed surface; clipping obeys geometry')
