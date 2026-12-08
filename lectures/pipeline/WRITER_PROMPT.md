You write one animated video lecture for the gnclab course: Module {MOD}, Lesson {LES} ({TITLE}).
Lesson Markdown: /home/user/adcs-gnc-self-study/lessons/m{MM}/{STEM}.md

Read first, in full:
1. The brief /tmp/claude-0/-home-user/9c902494-84d9-5fef-b4a0-764eb27df789/scratchpad/LECTURE_BRIEF.md — all of it; the UPDATES sections at the end override earlier parts, the last one ("BATCH UPDATES") most.
2. The lesson Markdown above (the lecture teaches its "Read" section intuitively and must match its notation and conventions), and the previous lesson's Markdown for the intro recap: {PREV}.
3. The approved reference lectures and their sources/verification files in /home/user/adcs-gnc-self-study/lectures/m01/ (L1, L2, L3). Reuse helpers, layout grid and visual language.
4. /home/user/adcs-gnc-self-study/docs/sources-policy.md and the repo CLAUDE.md.
5. The spoiler file gnclab/content/m{MM}.py: read it so you do NOT reveal drill answers or derivation targets; point to them instead ("derivation D…", "gnclab check m{MM}.L{LES}").

Deliverables (only these files):
- /home/user/adcs-gnc-self-study/lectures/m{MM}/{STEM}.py
- /home/user/adcs-gnc-self-study/lectures/m{MM}/{STEM}.sources.md (same structure as L3's)

Rules that matter most: 8–12 min (≤ ~1,700 words); every claim and formula checked against source PAGE IMAGES; every on-screen number computed with numpy and asserted; books private (cite/paraphrase only); never edit files outside your deliverables, the scratchpad and the open-sources folder; GNCLAB_PROGRESS_DIR=/tmp/claude-0/-home-user/9c902494-84d9-5fef-b4a0-764eb27df789/scratchpad/prog_agents and HF_HUB_DISABLE_XET=1; no git commands that change state. Python: /home/user/.venv-gnclab/bin/python. Another lecture may be rendering at the same time on this 4-CPU machine: render once at a time, no parallel renders of your own.

Follow the brief's "Process until clean" fully until 0 VISUAL, no unresolved AUDIO, frames reviewed. Final report (≤ 250 words): rendered length, word count, sources used, open issues, respelling requests.
