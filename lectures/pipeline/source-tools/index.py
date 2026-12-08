"""Split book text into pages, find printed page numbers, build a section map."""
import json, re, sys
from pathlib import Path
S = Path(__file__).parent
for book in ["mc", "vallado"]:
    pages = (S / book / "full.txt").read_text().split("\f")
    (S / book / "pages").mkdir(exist_ok=True)
    printed = []
    for i, p in enumerate(pages, 1):
        (S / book / "pages" / f"{i:04d}.txt").write_text(p)
        lines = [l.strip() for l in p.splitlines() if l.strip()]
        cand = None
        for l in lines[:3] + lines[-3:]:
            m = re.match(r"^(\d{1,4})\b", l) or re.search(r"\b(\d{1,4})$", l)
            if m and 1 <= int(m.group(1)) <= 1200:
                cand = int(m.group(1)); break
        printed.append(cand)
    # offset = most common (pdf_page - printed_page)
    from collections import Counter
    offs = Counter(i + 1 - n for i, n in enumerate(printed) if n)
    off = offs.most_common(1)[0][0]
    # section headings like "2.9.3 Quaternion Representation" at line start
    sec = []
    cur = None
    for i, p in enumerate(pages, 1):
        for l in p.splitlines():
            m = re.match(r"^\s{0,6}(\d{1,2}\.\d{1,2}(?:\.\d{1,2})?)\s{1,4}([A-Z][A-Za-z ,'’\-/()]{3,70})$", l)
            if m and "." not in m.group(2)[-3:]:
                cur = f"{m.group(1)} {m.group(2).strip()}"
        sec.append(cur)
    json.dump({"offset": off, "sections": sec, "printed": printed}, open(S / book / "map.json", "w"))
    print(book, "pages", len(pages), "printed = pdf -", off, " top offsets", offs.most_common(3))
