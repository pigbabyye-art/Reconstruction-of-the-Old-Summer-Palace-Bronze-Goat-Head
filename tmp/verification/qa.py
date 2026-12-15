import pymupdf
from pathlib import Path
p=Path('02_形制/专项考证')
d=pymupdf.open(next(p.glob('*.pdf')))
for i,x in enumerate(d):
 print(i+1,len(x.get_text()),len(x.get_links()),x.get_text()[-60:])
 z=535/x.rect.width
 x.get_pixmap(matrix=pymupdf.Matrix(z,z)).save(f'tmp/verification/test{i+1}.png')
z=1090/d[0].rect.width
d[0].get_pixmap(matrix=pymupdf.Matrix(z,z)).save(p/'七首对照预览.png')
