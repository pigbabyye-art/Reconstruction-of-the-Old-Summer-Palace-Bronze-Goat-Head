from mesh_io import *
# Consolidate all triangles into one coordinate frame for ray queries.
verts=[];triangles=[];start=0
for k,(n,g,m,p,no,i) in enumerate(source()):
    d=get(n);idx=d['idx'];v=xyz(p);nor=xyz(no)
    # Mean normal variation along the incident edges. Isolate convex ridges.
    a,b=i.ravel(),np.roll(i,-1,axis=1).ravel()
    e=v[b]-v[a]
    bend=np.sum(e*(nor[b]-nor[a]),axis=1)/np.maximum(1e-12,np.sum(e*e,axis=1))
    def avg(x):return np.bincount(a,x)/np.maximum(1,np.bincount(a))
    bend=avg(np.clip(bend,-250,250))
    for it in range(3):bend=.4*bend+.6*avg(bend[b])
    attrs=np.column_stack([v[idx],nor[idx],d['tan'],d['uv'],bend[idx],np.full(len(idx),g),np.full(len(idx),m),np.full(len(idx),k)]).astype('<f4')
    verts.append(attrs)
    triangles.append(d['tri']+start);start+=len(idx)
V=np.concatenate(verts);F=np.concatenate(triangles)
with (cache/'surface.bin').open('wb') as file:
    np.array([len(V),len(F)],'<u4').tofile(file);V.tofile(file);F.astype('<u4').tofile(file)
print(V.shape,F.shape)
