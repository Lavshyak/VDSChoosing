#!/usr/bin/env python3
"""Extract text from a PDF and search for keywords (for provider ToS analysis).

Usage:
    python tools/pdf_search.py <pdf_path> [out_txt] [kw1 kw2 ...]

Prints page count, char count, and matching lines for each keyword.
If out_txt is given, writes the full extracted text there.
"""
import sys
import fitz  # PyMuPDF

DEFAULT_KWS = [
    "Java", "java", "ресурсо", "ресурсоёмк", "ресурсоемк",
    "майнинг", "запрещ", "не допуска", "стриминг", "торрент",
    "бэкап", "резервн", "нагрузк", "прокси", "VPN", "мессенджер",
    "игров", "файлообмен", "P2P", "IP-адрес", "идентификац",
]


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    pdf_path = sys.argv[1]
    # Treat missing/empty/whitespace out_txt as "do not write a file" so that an
    # accidental empty argument (e.g. PowerShell dropping $null) cannot create a
    # stray file named after the first keyword.
    out_txt = sys.argv[2].strip() if len(sys.argv) > 2 and sys.argv[2].strip() else None
    kws = sys.argv[3:] if len(sys.argv) > 3 else DEFAULT_KWS

    doc = fitz.open(pdf_path)
    text = "\n".join(page.get_text() for page in doc)
    if out_txt:
        with open(out_txt, "w", encoding="utf-8") as fh:
            fh.write(text)
    print(f"pages={doc.page_count} chars={len(text)}")
    lines = text.split("\n")
    for kw in kws:
        hits = [ln.strip() for ln in lines if kw.lower() in ln.lower()]
        print(f"\n=== {kw} ({len(hits)}) ===")
        for ln in hits[:10]:
            print("  " + ln[:300])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
