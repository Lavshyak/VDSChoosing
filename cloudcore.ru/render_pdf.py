import sys, os
import pymupdf

src = sys.argv[1]
outdir = sys.argv[2] if len(sys.argv) > 2 else "render"
os.makedirs(outdir, exist_ok=True)
doc = pymupdf.open(src)
zoom = 2.0
mat = pymupdf.Matrix(zoom, zoom)
for i, page in enumerate(doc):
    pix = page.get_pixmap(matrix=mat)
    p = os.path.join(outdir, "page_%02d.png" % (i + 1))
    pix.save(p)
    print(p, pix.width, pix.height)
