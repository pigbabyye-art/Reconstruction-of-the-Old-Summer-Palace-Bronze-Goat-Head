from pathlib import Path
import pymupdf
for dr in ['03_图纸','04_复核']:
 for f in Path(dr).glob('*.pdf'):
  d=pymupdf.open(f)
  print(f,len(d),sum(len(p.get_links()) for p in d))
  for i,p in enumerate(d):
   z=575/p.rect.width
   p.get_pixmap(matrix=pymupdf.Matrix(z,z)).save('tmp/second/'+f.stem[0]+str(i+1)+'.png')
   assert len(p.get_text())>115

