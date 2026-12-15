from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import unquote
from xml.etree import ElementTree as ET
import csv,hashlib,zipfile,pymupdf,re
roots=[Path(s) for s in ['01_史料','02_形制','03_图纸','04_复核']]
def rows(f):
 with open(f,encoding='utf-8-sig') as fo: return list(csv.reader(fo))
fs=[Path(s) for s in ['第一次审核.html','第二次审核.html']]+[p for r in roots for p in sorted(r.rglob('*')) if p.is_file() and not any(t.startswith('.') for t in p.parts)]
extras=[]
for f in fs:
 if f.suffix=='.html':
  for tag in BeautifulSoup(f.read_text(),'html.parser').find_all(['img','a']):
   href=tag.get('src') or tag.get('href')
   if not href or href.startswith(('#','http:','https:','data:')):continue
   dest=f.parent/unquote(href.split('#')[0])
   if not dest.is_file(): extras.append((str(f),str(dest)))
 if str(f).startswith(('03','04')):
  if f.suffix=='.md':
   for h in re.findall(r'\]\(([^)]+)\)',f.read_text()):
    if not h.startswith(('https','http')) and not (f.parent/h).is_file():extras.append((str(f),h))
  if f.suffix=='.svg':
   u=ET.parse(f)
   ids=[x.get('id') for x in u.iter() if x.get('id')]
   assert len(ids)==len(set(ids)),f
   assert set(re.findall(r'url\(#([^)]+)\)',f.read_text()))<=set(ids),f
   assert '复原设计图' in f.read_text(),f
  if f.suffix=='.csv':
   vs=rows(f)
   assert all(len(r)==len(vs[0]) for r in vs),f
   print(f,len(vs)-1)
  if f.suffix=='.pdf':
   doc=pymupdf.open(f)
   assert len(doc)=={'多视图':5,'局部详图':6,'史料与图纸对照册':7}[f.stem]
   for p in doc:
    assert 'R2.0' in p.get_text() and '�' not in p.get_text(),(f,p.number)
    assert all(l.get('uri','').startswith(('http://','https://')) for l in p.get_links())
print('missing',extras)
assert not extras
for r in rows('01_史料/影像辨识表.csv')[1:]:assert hashlib.sha256(Path(r[13]).read_bytes()).hexdigest()==r[14],r[0]
assert len(list(roots[2].rglob('*.svg')))==20
zipf=Path('未羊坐像_第二次审核_R2.0.zip')
with zipfile.ZipFile(zipf,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 for f in fs:z.write(f,str(f))
 z.writestr('请先阅读.txt','请先解压整个目录，再用本机浏览器打开「第二次审核.html」。若只阅读 PDF，先查 04_复核 下的对照册，再查 03_图纸 下的多视图与局部详图。01 与 02 保留前一轮研究及来源。审核状态以 04_复核/第二次审核记录.md 为准。本包用于课程内部审核，未公开发布。')
 z.writestr('校验值.sha256',''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f)+'\n' for f in fs))
with zipfile.ZipFile(zipf) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(fs)+2
 print(len(z.namelist()),zipf.stat().st_size)

