"""Finds picks that promise something the rules never read. python3 tools/check_data.py     ends with 1 if there are any"""
import json, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent / "game"
code = "".join(f.read_text() for d in (".", "sim", "view", "ui") for f in (root / d).glob("*.gd"))
seen = {}
def walk(o, where):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("mods", "gem_mods") and isinstance(v, dict):
                for q in v: seen.setdefault(q, set()).add(f"{where}: {o.get('name', o.get('id'))}")
            walk(v, where)
    elif isinstance(o, list):
        for x in o: walk(x, where)
for f in sorted((root / "data").glob("*.json")): walk(json.loads(f.read_text()), f.stem)
bad = {k: sorted(v) for k, v in seen.items() if f'"{k}"' not in code and f"S.{k}" not in code}
print(len(seen), "effects, never read by the rules:", len(bad))
for k, v in bad.items(): print("  ", k, v)
sys.exit(1 if bad else 0)
