from pathlib import Path
import zipfile,sys,hashlib
out=Path('07_交付')
def pack(p,files):
    fs=[f for f in sorted(files) if f.is_file() and not any(k.startswith('.') or k=='__pycache__' for k in f.parts)]
    with zipfile.ZipFile(out/p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for f in fs:z.write(f,str(f))
        z.writestr('SHA256SUMS.txt',''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f)+'\n' for f in fs))
    with zipfile.ZipFile(out/p) as z:
        assert z.testzip() is None
        print(p,len(fs),(out/p).stat().st_size)
        if 'extract' in sys.argv and p=='源码.zip':z.extractall('tmp/model3/clean')
fs=[]
for dr in ('03_图纸/可编辑图稿','03_图纸/备选铜身','03_图纸/局部图稿','05_建模/geometry','05_建模/process','05_建模/textures','05_建模/复核','06_网页','07_交付/验证'):
    fs.extend(Path(dr).rglob('*'))
fs.extend(Path('05_建模').glob('*.glb'));fs.extend(Path('05_建模').glob('*.json'));fs.extend(Path('05_建模').glob('*.md'));fs.extend(Path('05_建模').glob('*.csv'))
fs.extend(Path('07_交付').glob('*.md'));fs.extend(Path('04_复核').glob('*.csv'));fs.extend(Path('03_图纸').glob('*.csv'))
pack('源码.zip',fs)
if 'all' in sys.argv:
    fs2=[f for n in ['01_史料','02_形制','03_图纸','04_复核','05_建模','06_网页','07_交付'] for f in Path(n).rglob('*') if f.suffix!='.zip']
    fs2.extend(Path('.').glob('*次审核.html'))
    pack('未羊坐像_建模与史料全包.zip',fs2)

