"""Tiny pinhole camera + 3-D directional light math for vector paintings.
Coordinates are metres: x right, y height, z depth from camera.
No new runtime dependency; artwork generation only.
"""
from math import isfinite
F=700.0
EYE=1.60
VP=(500.0,220.0)
WALL_Z=7.2
LIGHT=(-.82,-1.0,-1.95)

def project(p):
    x,y,z=p
    assert z>0.15 and all(isfinite(v) for v in p)
    return VP[0]+F*x/z,VP[1]+F*(EYE-y)/z

def to_level(p,y,ray=LIGHT):
    t=(y-p[1])/ray[1]
    return p[0]+ray[0]*t,y,p[2]+ray[2]*t

def quad(x0,x1,y,z0,z1):
    return [(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]

def wall_quad(x0,x1,y0,y1,z=WALL_Z):
    return [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]

def clip_rect(poly,x0,x1,z0,z1):
    # Sutherland–Hodgman, preserving the plane height and only interpolating edges.
    out=list(poly)
    for axis,edge,sgn in [(0,x0,1),(0,x1,-1),(2,z0,1),(2,z1,-1)]:
        inp,out=out,[]
        if not inp:break
        a=inp[-1]
        for b in inp:
            ia=(a[axis]-edge)*sgn>=-1e-8;ib=(b[axis]-edge)*sgn>=-1e-8
            if ia!=ib:
                t=(edge-a[axis])/(b[axis]-a[axis]);out.append(tuple(a[i]+t*(b[i]-a[i]) for i in range(3)))
            if ib:out.append(b)
            a=b
    return out

def polygon(p):
    return 'M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in map(project,p))+'Z'

def bounds(p):
    x,y=zip(*map(project,p));return min(x),min(y),max(x),max(y)

def rect_light(pane,y,area=None):
    hit=[to_level(p,y) for p in pane]
    return clip_rect(hit,*area) if area else hit
