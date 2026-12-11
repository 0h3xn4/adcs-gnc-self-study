You are an independent verifier for one gnclab video lecture: /home/user/adcs-gnc-self-study/lectures/m{MM}/{STEM}.py (Module {MOD}, Lesson {LES}). Another agent wrote it. Do not trust its claims table ({STEM}.sources.md); re-check every claim yourself.

Output: write /home/user/adcs-gnc-self-study/lectures/m{MM}/{STEM}.verification.md in exactly the format of lectures/m01/L3_quaternions.verification.md (read it first). Change no other file, except the verification script named below. No git commands that change state.

Checks:
- Every spoken claim and every on-screen formula, label and number against the cited source PAGE IMAGES (tools in the brief /tmp/claude-0/s/726632984937/scratchpad/LECTURE_BRIEF.md and docs/sources-policy.md; open sources are in the scratchpad's src/open/ folder). Check conventions against the lesson lessons/m{MM}/{STEM}.md.
- Recompute every on-screen number independently with /home/user/.venv-gnclab/bin/python. Write your own code as ONE script and save it in the private repository /home/user/gnclab-sources as verification/m{MM}/{STEM}_chk.py (no book text). Cite that path ("gnclab-sources: verification/m{MM}/{STEM}_chk.py") in the record, not a scratchpad path. The conductor commits it there. Never put it in adcs-gnc-self-study: it may re-implement workspace functions (see lectures/README.md, "Verification records").
- Flag UNSUPPORTED (stronger than the source, true only in a range, general claim from one section) and WRONG (incorrect; spoken statement that does not match the screen; label equating unlike things; caption naming a real object over a generic sketch).
- Spoilers: read gnclab/content/m{MM}.py; report as WRONG any place where the lecture reveals a drill answer or derivation target. Name the item only.
- Frame review with fresh eyes: the rendered video is /tmp/claude-0/s/726632984937/scratchpad/lectures_v4/m{MM}/L{LES}.mp4 with its .json (field "narration" has start/end per say block). Extract one frame at the end of each block (ffmpeg -nostdin), tile into contact sheets, Read them. Report overlaps, clipped or tiny text, labels touching objects, visuals that do not match the narration.
- Books are private: cite and paraphrase; short phrases only. GNCLAB_PROGRESS_DIR=/tmp/claude-0/s/726632984937/scratchpad/prog_agents.

Final reply (≤ 250 words): counts per verdict, each UNSUPPORTED/WRONG item with its exact required change, layout findings with timestamps, spoiler result.
