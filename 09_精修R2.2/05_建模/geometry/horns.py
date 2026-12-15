"""Cubic Bezier spine, parallel-transport frames and tapered cross sections."""
import json,math,hashlib
from geometry import Vector,axes,root,grid
from math import sin,cos,pi
from pathlib import Path
def make(ctrl,sections,sides,detail=True):
    a,b,c,d=map(Vector,ctrl)
    out={'controls':ctrl,'centers':[],'rings':[],'frames':[],'sections':sections,'sides':sides}
    n=Vector((0,0,1))
    for i in range(sections+1):
        t=i/sections;u=1-t
        p=u**3*a+3*t*u*u*b+3*t*t*u*c+t**3*d
        deriv=3*(u*u*(b-a)+2*u*t*(c-b)+t*t*(d-c))
        n,q=axes(deriv,n)
        r=19.85*(1-t**1.46)**.92+.36
        if detail:
            # Shallow chisel relief, not a claim about counted growth rings.
            r*=1+.10*math.exp(-((t-.077)/.123)**2)
        ring=[]
        for j in range(sides):
            phi=2*pi*j/sides
            off=0
            if detail:
                ang=t*7.4+2.0*t*t+.055*sin(2*phi+5*t)
                off=(.008*cos(2*pi*ang)+.001*cos(4*pi*ang))*(1-t)**1.45+.011*sin(5*phi+2*t)+.004*sin(8*phi-3*t)
            # Shallow oval, with a gradual compression across the leaning plane.
            vec=n*cos(phi)*.952+q*sin(phi)*1.082
            if detail:
                lateral=Vector((.656,0,-.755))
                lateral=lateral-lateral.dot(deriv.normalized())*deriv.normalized()
                vec-=.105*vec.dot(lateral)*lateral
            point=p+vec*r*(1+off)
            ring.append(list(point))
        out['centers'].append(list(p));out['rings'].append(ring)
        out['frames'].append([list(n),list(q),list(deriv.normalized())])
    return out
def build(detail=True,write=True):
    controls=json.loads((root/'双角控制点.json').read_text())
    results=[];reports=[]
    for k,ctrl in enumerate(controls):
        for ns,nr in [(24,12),(48,18),(96,32)]:
            vec=make(ctrl,ns,nr,detail)
            frames=vec['frames']
            dots=[Vector(a[0]).dot(Vector(b[0])) for a,b in zip(frames,frames[1:])]
            jac=[Vector(v[0]).cross(Vector(v[1])).dot(Vector(v[2])) for v in frames]
            assert min(dots)>0 and min(jac)>.999
            reports.append(dict(horn=k,sections=ns,sides=nr,min_frame_dot=min(dots),min_handedness=min(jac)))
            if not detail and ns==24:coarse=vec
        if not detail:vec=coarse
        label=('Left','Right')[k]
        ob=grid('R02_Horn_'+label,vec['rings'],'horn')
        me=ob.data;me.calc_loop_triangles()
        vec['name']=ob.name
        vec['vertices']=[list(v.co) for v in me.vertices]
        vec['normals']=[list(v.normal) for v in me.vertices]
        vec['triangles']=[list(t.vertices) for t in me.loop_triangles]
        vec['sha256']=hashlib.sha256(json.dumps(vec['rings']).encode()).hexdigest()
        results.append(vec)
    if write:
        out=root/'process';out.mkdir(exist_ok=True)
        f='horns.json' if detail else 'horns_coarse.json'
        (out/f).write_text(json.dumps({'version':'R2.2','drawing':'R2.0','part':'R02','framesTest':reports,'horns':results,'axes':'controls/centers/rings: R2 drawing; vertices/normals: Blender Z up, origin at underside; indices: zero-based.'},separators=(',',':')))
    return results

