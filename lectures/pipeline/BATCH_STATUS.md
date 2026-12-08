# Batch status (lectures). Pipeline per lecture: writer -> verifier -> writer applies fixes (SendMessage) -> I check render summary + audit -> commit + ff main -> copy to media/.
# Two writers in flight (+ verifiers). Prompts: WRITER_PROMPT.md, VERIFIER_PROMPT.md (fill {MOD} {MM} {LES} {STEM} {TITLE} {PREV}).
m01/L4_kinematics: verified; writer a7e937808b1dd103e applying fixes (lesson cite fixed 93151ae)
m02/L1_inertia: DONE, merged (main 582eb62), media/M02_L1_Inertia.mp4
m02/L2_euler_equations: writer a53bc1098a16d041b running
Fixed: per-lecture render work folder (55b2feb).
Notes: video copies go to media/MNN_LN_<Title>.mp4 (git-ignored). Send all videos to the user at the end (user reviews them then).
m02/L3_axisymmetric: writer a3c28e769fa560af3 running
