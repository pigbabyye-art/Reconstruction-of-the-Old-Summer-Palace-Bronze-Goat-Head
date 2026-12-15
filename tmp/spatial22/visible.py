exec(open('tmp/spatial22/base.py').read())
import ctypes as c
raster=c.CDLL('tmp/spatial22/depth.dylib').raster
raster.argtypes=[c.c_void_p,c.c_void_p,c.c_int,c.c_int,c.c_int,c.c_int,c.c_void_p,c.c_void_p]
raster.restype=None
def idx(i):
  a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
  return n.frombuffer(s,{5123:'<u2',5125:'<u4',5121:'<u1'}[a['componentType']],a['count'],28+size+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3).astype(n.int32)
T={o['name']:idx(d['meshes'][o['mesh']]['primitives'][0]['indices']) for o in d['nodes']}
def gid(name):
    if name.startswith("R03_"):return 1 if "_L" in name else 2
    if name=="R01_Eye_R":return 3
    if name.startswith("R04"):return 4
    if name=="R01_Face":return 5
    if name.startswith("R08_"):return 6
    if name.startswith("R07_L") and any(q in name for q in ('palm','thumb')):return 7
    if name.startswith('R07_R_draped'):return 8
    return 9
def measure(a,el,show=False):
    view=[a,el,*p[2:]]
    az,e=n.deg2rad([a,el])
    towards=n.array([n.sin(az)*n.cos(e),-n.sin(e),-n.cos(az)*n.cos(e)])
    scale=10;origin=n.array([2370,2930])
    width,height=290*scale,260*scale
    depth=n.full((height,width),-1e6);ids=n.zeros((height,width),n.int32)
    aux=n.full_like(depth,-1e6);auxids=n.zeros_like(ids)
    ear_depth=n.full_like(depth,-1e6);earids=n.zeros_like(ids)
    for name in D:
      if name.startswith(('R10','R11','R12')):continue
      points=D[name]
      uv=proj(points,view)
      buf=n.ascontiguousarray(n.c_[(uv-origin)*scale,(points-[400,0,400])@towards])
      tri=T[name]
      g=gid(name)
      raster(buf.ctypes.data,tri.ctypes.data,len(tri),g,width,height,depth.ctypes.data,ids.ctypes.data)
      if g==1:raster(buf.ctypes.data,tri.ctypes.data,len(tri),g,width,height,ear_depth.ctypes.data,earids.ctypes.data)
      else:raster(buf.ctypes.data,tri.ctypes.data,len(tri),g,width,height,aux.ctypes.data,auxids.ctypes.data)
    y,x=n.where(ids==1)
    frac=100*len(x)/earids.sum()
    if len(x): ext=n.array([x.min(),x.max(),y.min(),y.max()])/scale+[2370,2370,2930,2930]
    else:ext='hidden'
    print(round(a,1),round(el,1),'far visible % area of far-only',round(frac,2),'px²',len(x)/scale**2,'xy',ext)
    if show:
      for num in [2,3,4,5,6,7,8]:
        y,x=n.where(ids==num)
        if len(x):
            ext=n.array([x.min(),x.max(),y.min(),y.max()])/scale+[2370,2370,2930,2930]
            print(num,ext)
      Y,X=n.where(ids==6);x=X/scale+origin[0];y=Y/scale+origin[1];i=n.arange(x.min()+4,x.max()-4,1);mid=n.array([(y[(x>=k)&(x<k+1)].max()+y[(x>=k)&(x<k+1)].min())/2 for k in i])
      print("rod",n.ptp(x),n.rad2deg(n.arctan(n.polyfit(i,mid,1)[0])))
measure(*p[:2],True)
for a,el in [(-49.35,10.26),(-50,9.3),(-48,11.3),(-49,0),(-49,25),(-40,10),(-34,10),(-20,10),(0,10)]:measure(a,el)
