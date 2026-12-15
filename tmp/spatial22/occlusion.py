"""Orthographic depth check for visible far ear, hand and object. CLI: python3 occlusion.py A.glb [az el].
Compares projected pixel coverage after occlusion against each part's isolated coverage.
The scale is in V02 image pixels, inferred from K14-K18 under a fixed orthographic approximation.
Pass the same camera and scale when comparing two different meshes.
"""
import numpy as np
from pathlib import Path
import sys,json,struct,hashlib
def unpack(source):
    n=struct.unpack_from('<I',source,12)[0]
    doc=json.loads(source[20:20+n])
    def at(i):
        item=doc['accessors'][i]
        view=doc['bufferViews'][item['bufferView']]
        offset=28+n+view.get('byteOffset',0)+item.get('byteOffset',0)
        assert view.get('byteStride',0)==0
        dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[item['componentType']]
        width={'SCALAR':1,'VEC3':3}[item['type']]
        return np.frombuffer(source,dtype,item['count']*width,offset)
    for node in doc['nodes']:
        assert not set(node)&{'rotation','translation','matrix','scale'}
        q=doc['meshes'][node['mesh']]['primitives'][0]
        vertices=at(q['attributes']['POSITION']).reshape(-1,3)*[500,-500,-500]+[400,1000,400]
        yield node['name'],vertices,at(q['indices']).reshape(-1,3)
def channels(name):
    if name.startswith('R03_') and '_L' in name:return 'far'
    if name.startswith('R08_'):return 'object'
    if name.startswith('R07_L_') and ('palm' in name or 'thumb' in name):return 'hand'
    return 'rest'
def draft(name,xyz,t,az,el,scale):
    a,e=np.radians([az,el]);ca,sa,ce,se=np.cos(a),np.sin(a),np.cos(e),np.sin(e)
    coords=(xyz-[400,0,400])@np.array([[ca,se*sa,sa*ce],[0,ce,-se],[sa,-se*ca,-ca*ce]])
    coords[:,:2]=coords[:,:2]*scale+[2514.64204,2968.93101]
    return channels(name),coords,t
def raster(verts,tri,depth):
    height,width=depth.shape
    out=depth.ravel()
    # Only process pixel centers inside the triangle's axis-aligned bounds.
    for start in range(0,len(tri),4096):
        faces=verts[tri[start:start+4096]]
        lo=np.ceil(faces[:,:,:2].min(axis=1)-.5).astype(int).clip(0,[width,height])
        hi=np.floor(faces[:,:,:2].max(axis=1)+.5).astype(int).clip(0,[width,height])
        size=(hi-lo).clip(0)
        n=size[:,0]*size[:,1]
        end=np.cumsum(n)
        if end[-1]==0:continue
        i=np.repeat(np.arange(len(n)),n)
        k=np.arange(end[-1])-(end-n)[i]
        x=lo[i,0]+k%size[i,0]
        y=lo[i,1]+k//size[i,0]
        a,b,c=faces.transpose(1,0,2)
        u=b-a;v=c-a
        den=u[:,0]*v[:,1]-u[:,1]*v[:,0]
        dx=x+.5-a[i,0];dy=y+.5-a[i,1]
        with np.errstate(divide='ignore',invalid='ignore'):
            p=(dx*v[i,1]-dy*v[i,0])/den[i]
            q=(u[i,0]*dy-u[i,1]*dx)/den[i]
        valid=(p>=0)&(q>=0)&(p+q<=1)&(abs(den[i])>=1e-11)
        j=i[valid]
        depth_value=a[j,2]+p[valid]*u[j,2]+q[valid]*v[j,2]
        np.maximum.at(out,(y*width+x)[valid],depth_value)
def check(data,az=-49.35,el=10.26,scale=.331512663,ss=10):
    mesh=[draft(k,v,t,az,el,scale) for k,v,t in unpack(data)]
    def coverage(keys):
        selected=np.vstack([v[:,:2] for part,v,t in mesh if part in keys])
        origin=np.floor(selected.min(axis=0))-1
        shape=np.ceil(selected.max(axis=0)-origin+1).astype(int)[::-1]*ss
        stack={k:np.full(shape,-np.inf) for k in [*keys,'other']}
        for part,v,t in mesh:
            k=part if part in keys else 'other'
            coords=v.copy();coords[:,:2]=(coords[:,:2]-origin)*ss
            if (coords[:,:2].max(axis=0)<0).any() or (coords[:,:2].min(axis=0)>shape[::-1]).any():continue
            raster(coords,t,stack[k])
        scene=np.maximum.reduce(list(stack.values()))
        out={}
        for k in keys:
            isolated=np.isfinite(stack[k]);visible=isolated&(stack[k]==scene)
            yy,xx=np.nonzero(visible)
            out[k]=dict(visible_percent=round(100*visible.sum()/isolated.sum(),3),visible_area=visible.sum()/ss**2,
                        width=round((np.ptp(xx)+1)/ss,3) if len(xx) else 0,
                        lex=round(origin[0]+xx.min()/ss,3) if len(xx) else None)
            if k=='object' and len(xx):
                # Fit the visible shaft, omitting the end contours within 4 pixels.
                first=xx.min();last=xx.max()
                left=int(first+4*ss);right=int(last-4*ss)
                ticks=np.arange(left,right,ss)
                mid=np.array([(yy[(xx>=x)&(xx<x+ss)].max()+yy[(xx>=x)&(xx<x+ss)].min())/2
                              if ((xx>=x)&(xx<x+ss)).any() else np.nan for x in ticks])
                good=np.isfinite(mid)
                slope=np.polyfit(ticks[good],mid[good],1)[0]
                out[k]['axis_deg']=round(float(np.degrees(np.arctan(slope))),3)
        return out
    result={'sha256':hashlib.sha256(data).hexdigest(),'azimuth':az,'elevation':el,'px_per_drawing_unit':scale,
            'samples_per_axis':ss,**coverage(['far']),**coverage(['object','hand'])}
    result['hand_object_dx']=round(result['hand']['lex']-result['object']['lex'],3)
    return result
if __name__=='__main__':
    print(json.dumps(check(Path(sys.argv[1]).read_bytes(),*map(float,sys.argv[2:])),indent=2))
