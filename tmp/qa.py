from pathlib import Path
import pymupdf as fitz
for fn in Path('02_形制').glob('*.pdf'):
 d=fitz.open(fn)
 print(fn,len(d),len([url for pg in d for url in pg.get_links()]))
 for i,p in enumerate(d):
  print(i+1,len(p.get_text()),p.get_text()[-52:].replace('\n',' '),end=' | ')
  zoom=(528 if p.rect.width<p.rect.height else 740)/p.rect.width
  p.get_pixmap(matrix=fitz.Matrix(zoom,zoom)).save('tmp/pdfs/'+fn.stem[0]+str(i+1)+'.png')
 print()
