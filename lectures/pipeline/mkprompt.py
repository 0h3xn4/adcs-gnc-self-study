import os, sys, re
from pathlib import Path
R = Path("/home/user/adcs-gnc-self-study/lessons")
order = sorted(R.glob("m*/L*.md"))
kind, mm, les = sys.argv[1], sys.argv[2], sys.argv[3]   # writer|verifier, "02", "2"
f = next(p for p in order if p.parent.name == f"m{mm}" and p.name.startswith(f"L{les}_"))
i = order.index(f); prev = order[i - 1] if i else None
title = f.read_text().splitlines()[0].split("—", 1)[1].strip()
SC = os.environ.get("GNCLAB_SC", "/tmp/claude-0/s/726632984937/scratchpad")
t = Path(f"{SC}/{kind.upper()}_PROMPT.md").read_text()
t = t.replace("{MOD}", str(int(mm))).replace("{MM}", mm).replace("{LES}", les).replace("{STEM}", f.stem).replace("{TITLE}", title)
t = t.replace("{PREV}", str(prev) if prev else "none")
env = Path(__file__).with_name("ENV_NOTE.md")
if env.exists():   # current environment note, with this session's scratchpad path
    t += "\n\n" + re.sub(r"/tmp/claude-0/s/[0-9]+/scratchpad", SC, env.read_text())
print(t)
