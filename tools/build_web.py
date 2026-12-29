"""Exports the game for a phone browser into build/web/page. python3 tools/build_web.py [pack extension]"""
import json, pathlib, re, shutil, subprocess, sys
root = pathlib.Path(__file__).resolve().parent.parent
out, ext = root / "build/web", (sys.argv[1] if len(sys.argv) > 1 else "bin")
shutil.rmtree(out, ignore_errors=True)
page = out / "page"
(page / "sounds").mkdir(parents=True)
r = subprocess.run(["godot4", "--headless", "--path", str(root / "game"), "--export-release", "Web", str(out / "engine.html")], capture_output=True, text=True)
bad = [l for l in (r.stdout + r.stderr).splitlines() if "ERROR" in l]
print("\n".join(bad) or "exported")
shutil.copy(out / "engine.wasm", page / "engine.wasm")
shutil.copy(out / "engine.pck", page / f"game.{ext}")
sounds = json.loads((root / "game/data/sounds.json").read_text())
music = [l["file"] for l in json.loads((root / "game/data/music.json").read_text())["layers"]]
for n in [*sounds, *music]: shutil.copy(root / f"game/sounds/{n}.wav", page / "sounds")
js = (out / "engine.js").read_text().replace("</script", "<\\/script")
sizes = {f.name: f.stat().st_size for f in page.glob("*.*")}
h = (root / "web/page.html").read_text()
for k, v in {"/*SOUNDS*/[]": json.dumps(list(sounds)), "/*LAYERS*/[]": json.dumps(music), "/*SIZES*/{}": json.dumps(sizes), "game.PACK": f"game.{ext}", "/*ENGINE*/": js}.items(): h = h.replace(k, v)
(page / "index.html").write_text(h)
for f in sorted(page.rglob("*")):
    if f.is_file() and f.parent == page: print(f.name, f.stat().st_size)
