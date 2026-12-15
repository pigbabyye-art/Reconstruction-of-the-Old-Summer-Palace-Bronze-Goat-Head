from pathlib import Path
import sys,json,struct,shutil,zlib
from binascii import crc32
import numpy as np
temp=Path(__file__).resolve().parent
root=temp.parents[1]
sys.path.insert(0,str(root/'10_材质R2.3'/'05_建模'/'geometry'))
from mesh_io import read,source,get,old
for d in ('05_建模/渲染','05_建模/复核','05_建模/process','06_网页','07_交付/验证'):(temp/d).mkdir(exist_ok=True,parents=True)
shutil.copyfile(old/'渲染'/'主案.png',temp/'05_建模/渲染/主案.png')
shutil.copyfile(old/'process'/'horns.json',temp/'05_建模/process/horns.json')
shutil.copyfile(old/'复核'/'导出检查.json',temp/'05_建模/复核/导出检查.json')
shutil.copyfile(root/'10_材质R2.3'/'07_交付/验证/check.cjs',temp/'07_交付/验证/check.cjs')
def png(rgb):
 def chunk(k,s):return struct.pack('>I',len(s))+k+s+struct.pack('>I',crc32(k+s))
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',2,2,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+bytes(rgb)*2)*2))+chunk(b'IEND',b'')
for label in 'AB':
 d,_=read(old/'未羊坐像_A.glb')
 buf=bytearray();d.update(bufferViews=[],accessors=[],textures=[],images=[])
 def view(b):
  i=len(d['bufferViews'])
  d['bufferViews'].append({'buffer':0,'byteOffset':len(buf),'byteLength':len(b)})
  buf.extend(b);buf.extend(b'\0'*(-len(buf)%4));return i
 def attr(a,shape,typ):
  i=len(d['accessors'])
  d['accessors'].append({'componentType':typ,'count':a.size if shape=='SCALAR' else len(a),'type':shape,'bufferView':view(a.tobytes())})
  return i
 for layer in ('Head','Robe' if label=='A' else 'RobeCu','Plinth'):
  for channel in ('BaseColor','ORM','Normal'):
   v=(root/'10_材质R2.3'/'05_建模'/'textures'/f'{layer}_{channel}.png').read_bytes()
   d['textures'].append({'source':len(d['images'])})
   d['images'].append({'mimeType':'image/png','bufferView':view(v)})
 for node,(name,g,mid,P,N,I) in zip(d['nodes'],source()):
  data=get(name);idx=data['idx'];t=data['tan'][:,[0,2,1,3]].copy();t[:,2:]*=-1.
  uv=data['uv'];uv[:,1]=1-uv[:,1]
  p=d['meshes'][node['mesh']]['primitives'][0]
  p['attributes']={k:attr(a.astype('<f4'),'VEC'+str(a.shape[-1]),5126) for k,a in [('POSITION',P[idx]),('NORMAL',N[idx]),('TEXCOORD_0',uv),('TANGENT',t)]}
  p['indices']=attr(data['tri'].astype('<u4'),'SCALAR',5125)

  m=d['materials'][p['material']];m.update(normalTexture={'index':g*3+2},occlusionTexture={'index':g*3+1})
  m['pbrMetallicRoughness']={'baseColorTexture':{'index':g*3},'metallicRoughnessTexture':{'index':g*3+1}}
 d['buffers']=[{'byteLength':len(buf)}]
 j=json.dumps(d).encode();j+=b' '*(-len(j)%4)
 out=struct.pack('<4sIII4s',b'glTF',2,len(j)+len(buf)+28,len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
 (temp/f'05_建模/未羊坐像_{label}.glb').write_bytes(out)
