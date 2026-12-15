from pathlib import Path
import csv,zipfile,hashlib
from bs4 import BeautifulSoup
from urllib.parse import unquote
import pymupdf
root=Path.cwd()
def rows(file):return list(csv.reader(open(file,encoding='utf-8-sig')))[1:]
src=rows('01_史料/来源索引.csv');images=rows('01_史料/影像辨识表.csv');parts=rows('02_形制/部位证据表.csv')
ids=set(r[0] for r in src)
assert len(src)==len(ids)==45 and len(images)==11 and len(parts)==19
for r in parts:assert set((r[4]+' '+r[8]).split())<=ids
for r in images:
 assert r[0] in ids and Path(r[13]).is_file() and hashlib.sha256(Path(r[13]).read_bytes()).hexdigest()==r[14]
for file in [Path('第一次审核.html'),*Path('02_形制').glob('*.html')]:
 for e in BeautifulSoup(file.read_text(),'html.parser').find_all(['a','img']):
  k=e.get('href') or e.get('src')
  if k and not k.startswith('https://') and not k.startswith('http://'):assert (file.parent/unquote(k)).is_file(),k
for file,n in [('形制考证报告',8),('整体草图与争议对照',3)]:
 doc=pymupdf.open('02_形制/'+file+'.pdf')
 assert len(doc)==n
 for p in doc:
  assert '未羊坐像' in p.get_text() and '�' not in p.get_text()
  assert all(l.get('uri','').startswith(('http://','https://')) for l in p.get_links())
  if file=='整体草图与争议对照' and p.number!=1: assert len(p.get_images())>=1
import re
spec=Path("02_形制/专项考证")
q=rows("01_史料/同组兽首/专项图像索引.csv")
for row in q:
 assert hashlib.sha256(Path(row[5]).read_bytes()).hexdigest()==row[8]
for f in Path(".").glob("02_形制/**/*.md"):
 for k in re.findall(r'\]\(([^)]+)\)',f.read_text()):
  if '://' not in k and not k.startswith('#'):assert (f.parent/unquote(k)).is_file(),k
for f in spec.glob("*.html"):
 for el in BeautifulSoup(f.read_text(),'html.parser').find_all(['a','img']):
  k=el.get('href') or el.get('src')
  if k and '://' not in k and not k.startswith('#'):assert (f.parent/unquote(k)).is_file(),k
d=pymupdf.open(next(spec.glob("*.pdf")))
assert len(d)==7 and all(not '�' in p.get_text() and len(p.get_images())>=1 for p in d)
assert all(l.get('uri','').startswith('https://') for p in d for l in p.get_links())
for f in spec.glob("*.csv"):print(f.name,len(rows(f)))
print('CHECKED',len(q),'files,',sum(len(p.get_links()) for p in d),'PDF references.')

fn='未羊坐像_第一次审核_v1.1.zip'
with zipfile.ZipFile(fn,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 for p in [Path('第一次审核.html'),*sorted(Path('01_史料').rglob('*')),*sorted(Path('02_形制').rglob('*'))]:
  if p.is_file() and not p.name.startswith('.'):z.write(p,str(p))
with zipfile.ZipFile(fn) as z:
 assert z.testzip()==None
 print(len(z.namelist()),'archive members',Path(fn).stat().st_size)
