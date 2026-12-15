"""Re-UV the indexed export without changing any point, face or shading normal."""
import bpy,math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh_io import *
bpy.ops.wm.read_factory_settings(use_empty=True)
groups=[[],[],[]]
for name,g,mid,P,N,I in source():
    m=bpy.data.meshes.new(name);m.from_pydata(xyz(P).tolist(),[],I.tolist());m.update()
    m.polygons.foreach_set('use_smooth',np.ones(len(I),dtype=bool))
    m.normals_split_custom_set_from_vertices(xyz(N).tolist())
    m.uv_layers.new(name='UVMap')
    o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
    groups[g].append(o)
for g,group in enumerate(groups):
    print('UNWRAP',g,len(group),flush=True)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in group:ob.select_set(True)
    bpy.context.view_layer.objects.active=group[0]
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians((66,42,57)[g]),margin_method='ADD',island_margin=.0035,area_weight=.18,correct_aspect=False,scale_to_bounds=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    for name,grp,mid,P,N,I in source():
        if grp!=g:continue
        m=bpy.data.objects[name].data
        idx=np.empty(I.size,np.int32);m.loops.foreach_get('vertex_index',idx);assert np.array_equal(idx,I.reshape(-1))
        uv=np.empty((I.size,2),np.float32);m.uv_layers.active.data.foreach_get('uv',uv.ravel())
        # The minute eyelid and nostril cap triangles may collapse in Smart UV.
        # Keep them in the same texel, but with a finite UV derivative.
        uv=uv*.99+.005
        triuv=uv.reshape(-1,3,2)
        du=triuv[:,1]-triuv[:,0];dv=triuv[:,2]-triuv[:,0]
        bad=np.abs(du[:,0]*dv[:,1]-dv[:,0]*du[:,1])<1e-18
        triuv[bad,1]=triuv[bad,0]+[.000001,0]
        triuv[bad,2]=triuv[bad,0]+[0,.000001]
        m.uv_layers.active.data.foreach_set('uv',uv.ravel())
        m.calc_tangents(uvmap='UVMap')
        tan=np.empty((I.size,3),np.float32);sg=np.empty(I.size,np.float32)
        m.loops.foreach_get('tangent',tan.ravel());m.loops.foreach_get('bitangent_sign',sg)
        fallback=np.linalg.norm(tan,axis=1)<.7
        if fallback.any():
            nn=xyz(N)[idx[fallback]]
            tt=np.cross(nn,np.eye(3)[np.argmin(abs(nn),axis=1)])
            tan[fallback]=tt/np.linalg.norm(tt,axis=1,keepdims=True)
        sg[sg==0]=1
        # Store Blender convention. glTF UV and tangent conversion occurs in pack.py.
        t=np.column_stack((tan,sg))
        vmap,rev=np.unique(np.column_stack((idx,uv.view(np.int32),np.round(t*100000).astype(np.int32))),axis=0,return_index=True,return_inverse=True)[1:]
        newI=rev.reshape(-1,3).astype(np.uint32)
        uv=uv[vmap];t=t[vmap];pi=idx[vmap]
        assert np.array_equal(pi[newI],I)
        assert np.all(np.isfinite(uv)) and np.all(np.isfinite(t))
        np.savez(tup(name),idx=pi,tri=newI,tan=t,uv=uv)
        print(name,len(pi),len(P),uv.min(),uv.max(),np.count_nonzero(fallback),flush=True)
print('READY')
