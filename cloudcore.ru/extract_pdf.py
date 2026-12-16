import sys
import pypdf

src = sys.argv[1]
reader = pypdf.PdfReader(src)
out = []
out.append("PAGES %d" % len(reader.pages))
for i, page in enumerate(reader.pages):
    out.append("==== PAGE %d ====" % (i + 1))
    out.append(page.extract_text() or "")
print("\n".join(out))
