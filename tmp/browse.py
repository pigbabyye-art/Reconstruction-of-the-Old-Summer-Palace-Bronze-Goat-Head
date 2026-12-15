import fitz,sys
f=fitz.open(sys.argv[1])
if not f.is_pdf: f=fitz.open("pdf",f.convert_to_pdf())
pg=f[0];w,h=pg.rect.width,pg.rect.height
x,y,r,b,k=[float(t) for t in sys.argv[2:]] if len(sys.argv)>2 else (0,0,1,1,1300)
print(w,h)
pg.get_pixmap(clip=fitz.Rect(w*x,h*y,w*r,h*b),matrix=fitz.Matrix(k/((r-x)*w),k/((r-x)*w))).save("tmp/pdfs/reading.png")
