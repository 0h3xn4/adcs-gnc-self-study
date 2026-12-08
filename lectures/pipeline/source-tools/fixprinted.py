"""Re-derive printed page numbers: pick, per page, the candidate consistent with its neighbours."""
# Run after index.py: index.py finds chapter numbers in running heads on some pages; this picks the number consistent with the neighbouring pages.
import json, re
from pathlib import Path
S = Path(__file__).parent
for book in ["mc", "vallado"]:
    pages = (S / book / "full.txt").read_text().split("\f")
    cands = []
    for p in pages:
        lines = [l.strip() for l in p.splitlines() if l.strip()]
        c = set()
        for l in lines[:3] + lines[-3:]:
            for m in (re.match(r"^(\d{1,4})\b", l), re.search(r"\b(\d{1,4})$", l)):
                if m and 1 <= int(m.group(1)) <= 1300: c.add(int(m.group(1)))
        cands.append(c)
    n = len(pages); pr = [None] * n
    for _ in range(3):
        for i in range(n):
            for d in (1, 2):
                if i - d >= 0 and pr[i - d] and pr[i - d] + d in cands[i]: pr[i] = pr[i - d] + d; break
                if i + d < n and (pr[i + d] and pr[i + d] - d in cands[i]): pr[i] = pr[i + d] - d; break
                if i - d >= 0 and i + d < n and any(x + d in cands[i] and x + 2 * d in cands[i + d] for x in cands[i - d]):
                    pr[i] = next(x + d for x in cands[i - d] if x + d in cands[i] and x + 2 * d in cands[i + d]); break
    # fill gaps by linear continuation
    for i in range(1, n):
        if pr[i] is None and pr[i - 1]: pr[i] = pr[i - 1] + 1
    m = json.load(open(S / book / "map.json")); m["printed"] = pr
    json.dump(m, open(S / book / "map.json", "w"))
    print(book, sum(x is not None for x in pr), "of", n, [(i + 1, pr[i]) for i in range(0, n, 60)])
