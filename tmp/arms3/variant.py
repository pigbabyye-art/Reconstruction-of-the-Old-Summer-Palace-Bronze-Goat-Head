from pathlib import Path
f=Path(__file__).parent
s=(f/'first.py').read_text()
s=s.replace('rings.append(row)','''# 袖口前抬以避开叠襟与膝头；下沿仍与袍身相接。
        shift=max(0.,min(1.,(s-.56)/.4))
        shift=shift*shift*(3-2*shift)
        delta=(-9,-9,-16) if high else (9,-7,-12)
        rings.append([add(p,mul(delta,shift)) for p in row])''')
s=s.replace('(513,460,282)','(504,451,266)').replace('(312,563,272)','(321,556,260)')
s=s.replace('(.40*sin(w*6+.4*s)+.42*cos(w*9+2*s)','(.27*sin(w*6+.4*s)+.36*cos(w*9+2*s)').replace('-.7*exp(-((1+sin(w*8-1.2*s))*2.75)**2)','-.88*exp(-((1+sin(w*8-1.2*s))*2.9)**2)').replace('.098*grooves-.075*crease','.143*grooves-.12*crease')
s=s.replace('(-10,1.04)','(-10,1.04)').replace('(6,1.08),(-6,1.066)','(8,1.08),(6,1.075),(5,1.025),(3,1.025),(2,1.067),(-6,1.066)')
s=s.replace('(493,451,241,15,15),(479,446,229,12,12)','(493,447,240,15,15),(479,439,228,12,12)').replace('(465,444,224,11,11),(455,446,222,10,10),(449,450,222,8,9),(447,453,225,5,6),(447,454,227,2,3)','(465,436,224,11,11),(455,438,221,10,10),(447,441,222,8,9),(443,444,225,5,6),(442,445,227,2,3)')
s=s.replace('name=\'R\'','''# 低掌稍向袍面收指。
        for i in range(1,5):
            digits[i]=[(x,y+(i+.7)*1.4*(j/7)**2,z+17*(j/7)**2,r,h)
                       for j,(x,y,z,r,h) in enumerate(digits[i])]
        name='R\' ''')
s=s.replace('def held_object():','''    fuse_hand(name)

def fuse_hand(side):
    """按绘图格设定采样分辨率，圆滑手掌和指缝接合，不改动长物、袖与腕的相接。"""
    import bpy
    context=bpy.context
    bpy.ops.object.select_all(action='DESELECT')
    prefix='R07_'+side+'_'
    for part in ('palm','thumb','index','middle','ring','little'):
        ob=bpy.data.objects[prefix+part]
        ob.select_set(True)
    context.view_layer.objects.active=target=bpy.data.objects[prefix+'palm']
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.join()
    target.name=prefix+'hand'
    target.data.remesh_voxel_size=.00365
    target.data.remesh_voxel_adaptivity=0
    bpy.ops.object.voxel_remesh()
    smooth=target.modifiers.new('Palm_and_knuckles','SMOOTH')
    smooth.factor=.8
    smooth.iterations=6
    dec=target.modifiers.new('Hand_resolution','DECIMATE')
    dec.ratio=.50
    bpy.ops.object.convert(target='MESH')
    target.data.polygons.foreach_set('use_smooth',[True]*len(target.data.polygons))
    target.select_set(False)

def held_object():''')
(f/'proposal.py').write_text(s)
