"""Exports the game for a phone browser into build/web/page. python3 tools/build_web.py [pack extension]"""
import gzip, json, pathlib, re, shutil, subprocess, sys
root = pathlib.Path(__file__).resolve().parent.parent
out, ext = root / "build/web", (sys.argv[1] if len(sys.argv) > 1 else "bin")
shutil.rmtree(out, ignore_errors=True)
page = out / "page"
(page / "sounds").mkdir(parents=True)
r = subprocess.run(["godot4", "--headless", "--path", str(root / "game"), "--export-release", "Web", str(out / "engine.html")], capture_output=True, text=True)
bad = [l for l in (r.stdout + r.stderr).splitlines() if "ERROR" in l]
print("\n".join(bad) or "exported")
shutil.copy(out / "engine.wasm", page / "engine.wasm")
(page / f"engine.{ext}").write_bytes(gzip.compress((out / "engine.wasm").read_bytes(), 9, mtime=0))
shutil.copy(out / "engine.pck", page / f"game.{ext}")
sounds = json.loads((root / "game/data/sounds.json").read_text())
music = json.loads((root / "game/data/music.json").read_text())
for n in sounds: shutil.copy(root / f"game/sounds/{n}.wav", page / "sounds")
for c in music["cues"].values():
    for l in c["layers"]: shutil.copy(root / f"game/sounds/{l['file']}.mp3", page / "sounds")
js = (out / "engine.js").read_text().replace("</script", "<\\/script")
sizes = {f.name: f.stat().st_size for f in page.glob("*.*")}
h = (root / "web/page.html").read_text()
for k, v in {"/*SOUNDS*/{}": json.dumps({k: {"db": v["db"]} for k, v in sounds.items()}), "/*MUSIC*/{ cues: {}, pre: 1, beats: 64, bpm: 120 }": json.dumps(music), "/*SIZES*/{}": json.dumps(sizes), "game.PACK": f"game.{ext}", "engine.PACK": f"engine.{ext}", "/*ENGINE*/": js}.items(): h = h.replace(k, v)
(page / "index.html").write_text(h)
for f in sorted(page.rglob("*")):
    if f.is_file() and f.parent == page: print(f.name, f.stat().st_size)
