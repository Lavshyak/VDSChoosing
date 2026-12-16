import sys
import pymupdf

src = sys.argv[1]
doc = pymupdf.open(src)
out = ["PAGES %d" % doc.page_count]
for i, page in enumerate(doc):
    out.append("==== PAGE %d ====" % (i + 1))
    out.append(page.get_text())
print("\n".join(out))
