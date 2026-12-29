"""deliver.py batch files...   copies finished models out, pictures shrunk to what a phone needs"""
import sys, os, shutil, json, struct
from PIL import Image
OUT = "/root/w/forge/out"; D = "/mnt/project-files/hordehall-models"; os.makedirs(D + "/models", exist_ok=True); os.makedirs(D + "/godot", exist_ok=True)
def info(p):
    b = open(p, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20 + n]); a = g["accessors"]; pr = g["meshes"][0]["primitives"][0]
    return dict(tris=a[pr["indices"]]["count"] // 3, corners=a[pr["attributes"]["POSITION"]]["count"], bones=[g["nodes"][i]["name"] for i in g["skins"][0]["joints"]], size=[round(x, 2) for x in a[pr["attributes"]["POSITION"]]["max"]], low=[round(x, 2) for x in a[pr["attributes"]["POSITION"]]["min"]],
        clips=[(c["name"], round(max([a[s["input"]]["max"][0] for s in c["samplers"]] + [0]), 3), c["extras"].get("loop"), c["extras"].get("meters")) for c in g.get("animations", [])])
if __name__ == "__main__":
    for q in sys.argv[1:]:
        m, *z = q.split(":"); sk = int(z[0]) if z else 1024; nm = int(z[1]) if len(z) > 1 else 1024
        shutil.copy(f"{OUT}/{m}.glb", f"{D}/models/{m}.glb")
        for sfx, s in (("", sk), ("_n", nm)):
            if os.path.exists(f"{OUT}/{m}{sfx}.png"):
                i = Image.open(f"{OUT}/{m}{sfx}.png")
                if i.size[0] > s: i = Image.merge(i.mode, [c.resize((s, s), Image.LANCZOS) for c in i.split()])
                i.save(f"{D}/models/{m}{sfx}.png", optimize=True)
        print(m, info(f"{D}/models/{m}.glb"))
