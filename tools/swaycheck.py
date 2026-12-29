"""Does every kind lean to the same side at the same time in each dance? Skins the real mesh and follows its upper half.
python3 tools/swaycheck.py      (from the repo folder)"""
import json, struct, brotli, numpy as np
KINDS = "cinderling singer drip briar sprout lancer rime mimic hush shade raiser ramhorn mender plater smith crankman ringer censer doorman penny powderback".split()
ref = {}
for k in KINDS:
    raw = brotli.decompress(open(f"game/models/{k}.bin", "rb").read()); n = struct.unpack_from("<I", raw, 0)[0]; h = json.loads(raw[4:4 + n])
    b = len(h["bones"]); at = 4 + n; m = np.frombuffer(raw, "<f4", int(h["frames"]) * b * 12, at + int(h["anim"])).reshape(-1, b, 3, 4)
    d = h["meshes"]["near"]; v = np.frombuffer(raw, "<f4", int(d[1]) * 10, at + int(d[0])).reshape(-1, 10)
    code = np.round(v[:, 8]).astype(int); one, two, w = code % 64, code // 64, v[:, 9:10, None]
    P = np.c_[v[:, :3], np.ones(len(v))]; top = v[:, 1] > np.median(v[:, 1])
    out = []
    for name, s, nf, _, beats in h["clips"]:
        if name not in ("sway", "pull", "bang", "stomp", "star"): continue
        xs = []
        for f in range(s, s + nf): xs.append(np.einsum("nij,nj->ni", m[f][one] * w + m[f][two] * (1 - w), P)[top, 0].mean())
        xs = np.array(xs); xs = np.interp(np.arange(64) / 64, np.arange(nf + 1) / nf, np.r_[xs, xs[0]]); xs -= xs.mean(); ref.setdefault(name, xs)
        out.append(f"{name} {xs.max() * 100:4.1f} cm at {xs.argmax() * beats / 64:.2f} {np.corrcoef(xs, ref[name])[0, 1]:5.2f}")
    print(f"{k:11s}", " | ".join(out))
