from pathlib import Path
import csv, re, math, statistics as st, xml.etree.ElementTree as et
T=Path('tmp/second')
F=Path('03_图纸')
D=F/'可编辑图稿'
O=Path('04_复核')
B=F/'备选铜身'
B.mkdir(exist_ok=True)
names='正面 背面 左侧 右侧 俯视 仰视 四分之三'.split()
def table(f,rows):
 with f.open('w',newline='',encoding='utf-8-sig') as fp: csv.writer(fp).writerows(rows)
def raw(f):
 with f.open(encoding='utf-8-sig') as fp: return list(csv.reader(fp))
def rect(s,a,b,x):
 u=s.index(a)
 v=s.index(b,u)
 return s[:u]+x(s[u:v])+s[v:]
for name in ['正面','背面']:
 p=D/(name+'.svg')
 s=p.read_text()
 if 'id="right-horn"' not in s:
  import portrait
  upright=portrait.horn
  offset=upright.replace('246 0','246 8').replace('261 26','261 32').replace('271 24','271 29').replace('254 15','254 21')
  rh='<g id="right-horn">'+offset+'</g>'
  if name=='正面': s=s.replace(portrait.pair(upright),rh+'<g transform="translate(800 0) scale(-1 1)">'+upright+'</g>')
  else: s=s.replace(portrait.pair(upright),upright+'<g transform="translate(800 0) scale(-1 1)">'+rh+'</g>')
  s=s.replace('M75 967H725V1000H75Z','M75 967H725V998.3H75Z').replace('246 0C271','246 1.8C271').replace('246 0Q254','246 1.8Q254').replace('246 0Z','246 1.8Z')
  p.write_text(s)
for name in ['左侧','右侧']:
 p=D/(name+'.svg')
 s=p.read_text().replace('M130 830H670V865H130Z','M130 830H670V845Q670 860 649 865H151Q130 859 130 845Z').replace('M130 845H670"','M130 845H670M133 851H667"').replace('M140 980H660"','M140 977H660M143 994H657"')
 p.write_text(s)
s=Path('02_形制/可编辑图稿/未羊_整体读图.svg').read_text().replace('width="940" height="1070" viewBox="23 5 940 1070"','width="1000" height="1085" viewBox="0 0 1000 1085"').replace('第一轮轮廓研究稿','复原设计图 · R2.0 四分之三视图｜依 V02 斜视方向，角度未定').replace('434 254Q462 245','430 250Q459 244').replace('437 244Q439','434 240Q437').replace('579 177Q552','573 176Q551').replace('path,ellipse{vector-effect:non-scaling-stroke}', '').replace('width:2.05','width:3.2').replace('width:1.45','width:2.1').replace('width:.87','width:1.4').replace('width:1.55','width:2.6')
(D/'四分之三.svg').write_text(s)
(O/'斜视轮廓.svg').write_text(s.replace('</style>','g path,g circle{fill:none!important} .ink,.line,.fine{stroke:#007a85}.ink{stroke-width:4}.line{stroke-width:2.5}.gap{stroke:#b13a19;stroke-width:3.7} #common-ledger,.fine{display:none}</style>').replace('复原设计图 ·','复原设计图 · 对位轮廓 ·'))
for name in names:
 s=(D/(name+'.svg')).read_text()
 if name in ('正面','背面'):
  s=s.replace('</style>','#skirt .o,#coat .o,#hands-and-object .o,#rear-coat .o,#rear-drape .o{fill:url(#copper)}#coat .p,#hands-and-object .p,#rear-coat .p{fill:#edd2a7}</style>')
 elif name in ('左侧','右侧'):
  s=s.replace('.s {fill:url(#stone)', '.s {fill:url(#bronze)').replace('#849d96','#96603e').replace('#75918c','#8c5a38')
 elif name=='俯视':
  s=rect(s,'<g id="draped-haunches"','<g id="neck"',lambda t:re.sub('#(dbe0d4|e3e3d6|e4e5d7|e8e9dc|ececde|edf0e2|e6e6da)','#edd2a7',t.replace('#a5bab3','#b38159').replace('url(#stone)','url(#bronze)')))
 elif name=='四分之三':
  s=rect(s,'<g id="robe-legs"','<g id="head"',lambda t:re.sub('#(f2eddf|ece7d9|dce1d6|e0e2d8|e2dfce|e5e3d5|e9e8dc)','#ebc18d',re.sub('#(a3b8b3|b2c2b9|9fb4b0)','#ac744e',t.replace('url(#paper)','url(#bronze)'))))
 s=s.replace('</title>',' · B 铜身对照</title>')
 s=re.sub('<desc>.+?</desc>','<desc>R2.0 低置信材质对照。铜首、铜身、石座。所有轮廓与 A 案一致，虚线为缺证处。仰视仅见小座。</desc>',s)
 (B/(name+'.svg')).write_text(s)
 for f in (D,B):
  u=et.parse(f/(name+'.svg'))
  ids=[x.get('id') for x in u.iter() if x.get('id')];assert len(ids)==len(set(ids))
  if f==D:a=[n.get('d') for n in u.iter() if n.get('d')]
  else: assert a==[n.get('d') for n in u.iter() if n.get('d')]
rows=raw(T/'校点.csv')
new=[['编号','折点或特征','V02_X','V02_Y','首稿_u','首稿_v','首稿距离_px','本稿_u','本稿_v','本稿X','本稿Y','原图减本稿_dx','原图减本稿_dy','本稿距离_px','可读性','估读半径_px','处理']]
for r in rows[1:]:
 i=r[0]; u,v={'K03':(430,250),'K04':(573,176)}.get(i,map(float,r[6:8]))
 x,y=2312+.376*u,2961.504+.376*v
 dx,dy=float(r[4])-x,float(r[5])-y
 new.append([i,r[1],*r[4:8],r[12],u,v,*[round(k,3) for k in (x,y,dx,dy,math.hypot(dx,dy))],*r[13:15],{'K03':'近耳尖微调，连带修顺内线','K04':'远耳尖微调，收短末端'}.get(i,r[-1])])
table(O/'斜视校点.csv',new)
for j in [6,13]:
 ds=[float(r[j]) for r in new[1:]]
 print(j,st.mean(ds),st.median(ds),max(ds),math.sqrt(st.mean([x*x for x in ds])))
table(O/'首稿校点.csv',rows)
(O/'校点方法.md').write_text((T/'校点说明.md').read_text().replace('../../','../').replace('](校点.csv)','](首稿校点.csv)')+'''
## R2.0 复查

[修订前后对照](斜视校点.csv)保留相同的 V02 读数。只调整 K03 与 K04 的弧线末端，另 16 点原样保留。新版 SVG 在同一用户坐标系下改用 0 0 1000 1085 画框，显示时不再加首稿的 (23,5)。复核使用相同观测值，不能当作独立样本。若干点差值大于人工估读半径，表中保留实际差值，不把半径当作通过阈值。
''')

exec((T/'mask.py').read_text())
