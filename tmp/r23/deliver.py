from pathlib import Path
from hashlib import sha256
import csv,json,zipfile,struct
R=Path('10_材质R2.3')
p=Path('未羊坐像_R2.3_材质考证与贴图.zip')
assert not p.exists()
def digest(path):return sha256(path.read_bytes()).hexdigest()
orig=Path('09_精修R2.2')
for row in (orig/'文件校验.sha256').read_text().splitlines():
    key,rel=row.split(maxsplit=1);assert digest(orig/rel)==key,rel
log=json.loads((R/'05_建模/复核/导出检查.json').read_text())
check=json.loads((R/'06_网页/材质检查结果.json').read_text())
assert check['ok'] and check['sha256']==[log['variants'][a]['sha256'] for a in 'AB']
assert digest(R/'06_网页/assets/未羊坐像_A.glb')==log['variants']['A']['sha256']
assert len(list((R/'对照图').glob('*.png')))==16
assert len(list((R/'05_建模/textures').glob('*.png')))==12
for f in sorted((R/'同机位/精修前').glob('*.png'))[:12]:assert digest(f)==digest(orig/'同机位/精修后'/f.name)
with (R/'01_考证/参考文献.csv').open(encoding='utf-8-sig') as f:assert len(list(csv.DictReader(f)))==14
manifest=R/'文件校验.sha256'
files=sorted(f for f in R.rglob('*') if f.is_file() and f!=manifest and '__pycache__' not in f.parts and not f.name.startswith('.') and f.suffix not in ['.blend1','.pyc'])
manifest.write_text(''.join(f'{digest(f)}  {f.relative_to(R)}\n' for f in files))
with zipfile.ZipFile(p,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
    for f in files+[manifest]:z.write(f)
with zipfile.ZipFile(p,'r') as z:
    assert z.testzip() is None
    for f in files+[manifest]:assert sha256(z.read(str(f))).hexdigest()==digest(f)
print('Passed',len(files)+1,'files',p.stat().st_size,digest(p))
