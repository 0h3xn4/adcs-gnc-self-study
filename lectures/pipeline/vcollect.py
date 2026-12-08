"""Fast visual check without writing video: python vcollect.py <lecture.py> <out.json> [mediadir]
Runs the scene with animations skipped (end states only), prints the visual audit findings."""
import importlib.util, json, sys, shutil
from pathlib import Path
sys.path.insert(0, "/home/user/adcs-gnc-self-study")
from manim import config
from gnclab.lecture_anim import BG
src, out = Path(sys.argv[1]), Path(sys.argv[2])
media = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("/tmp/claude-0/s/726632984937/scratchpad/vmedia") / src.stem
spec = importlib.util.spec_from_file_location(f"lecture_{src.stem}", src)
mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] = mod; spec.loader.exec_module(mod)
config.pixel_height, config.pixel_width, config.frame_rate = 1080, 1920, 30
config.media_dir = str(media); config.disable_caching = True; config.background_color = BG
config.write_to_movie = False; config.skip_animations = True
scene = mod.Lecture(); scene.render()
words = sum(len(n["text"].split()) for n in scene.narration)
meta = {"duration_est": round(scene.renderer.time, 1), "words": words, "visual_findings": scene.visual_findings,
        "style_warnings": scene.style_warnings, "take_warnings": scene.take_warnings, "narration": scene.narration}
out.write_text(json.dumps(meta, indent=1, ensure_ascii=False))
shutil.rmtree(media, ignore_errors=True)
for vf in scene.visual_findings: print(f"VISUAL {vf['time']//60:.0f}:{vf['time']%60:04.1f} {vf['problem']}")
for w in scene.style_warnings: print("style:", w)
for tw in scene.take_warnings: print("AUDIO", tw)
print(f"{len(scene.visual_findings)} visual findings; ~{meta['duration_est']/60:.1f} min; {words} words")
