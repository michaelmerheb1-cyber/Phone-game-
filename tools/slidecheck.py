"""How far does a foot that stands on the floor slide while the body above it dances? On the real corners of each model, 60 pictures a second.
python3 tools/slidecheck.py      (from the repo folder)     percent of the ground covered: walking, dancing at walking speed, dancing in the rush"""
import json, struct, brotli, numpy as np
KINDS = {"cinderling": 1.24, "drip": 1.24, "sprout": 1.24, "rime": 1.24, "penny": 1.24, "hush": 1.24, "ramhorn": 1.8, "doorman": 1.8, "mender": 2.4, "smith": 2.1, "lancer": 2.0, "powderback": 3.4}
for k, tall in KINDS.items():
    raw = brotli.decompress(open(f"game/models/{k}.bin", "rb").read()); n = struct.unpack_from("<I", raw, 0)[0]; h = json.loads(raw[4:4 + n]); B = h["bones"]; nb = len(B); at = 4 + n
    M = np.frombuffer(raw, "<f4", int(h["frames"]) * nb * 12, at + int(h["anim"])).reshape(-1, nb, 3, 4); d = h["meshes"]["near"]; v = np.frombuffer(raw, "<f4", int(d[1]) * 10, at + int(d[0])).reshape(-1, 10)
    one = np.round(v[:, 8]).astype(int) % 64; clips = {c[0]: c for c in h["clips"]}; hip = h["pivots"][B.index("leg_l")][1]; feet = []
    for s in "lr":
        b = B.index(next(x for x in (f"foot_{s}", f"leg_{s}") if x in B)); q = np.where((one == b) & (v[:, 9] > .6))[0]; feet.append((b, q[v[q, 1] < v[q, 1].min() + .05]))
    top = np.array([0, hip, 0, 1.0]); _, w0, wn, _, _ = clips["walk"]; stride = h.get("stride", .86) * tall; out = []
    for speed, factor, dance in ((4.9, 1.0, None), (4.9, 1.0, "sway"), (7.1, .72, "sway"), (7.1, .72, "pull")):
        low = min((np.c_[v[q, :3], np.ones(len(q))] @ M[w0 + f, b].T)[:, 1].min() for b, q in feet for f in range(wn))      # the floor
        reach = 1 / factor; last = None; slid = 0.0; ground = 0.0
        for i in range(600):
            t = i / 60; g = (t * speed / stride * factor) % 1.0 * wn; f = w0 + int(g); f2 = w0 + (int(g) + 1) % wn; mix = g - int(g); W = M[f] * (1 - mix) + M[f2] * mix
            now = []
            for b, q in feet:
                P = np.c_[v[q, :3], np.ones(len(q))]
                if dance:
                    _, s0, sn, _, beats = clips[dance]; g = (t * 2 / beats) % 1.0 * sn; a, c, m = s0 + int(g), s0 + (int(g) + 1) % sn, g - int(g)
                    off = (M[a, 1] * (1 - m) + M[c, 1] * m) @ top - W[1] @ top; X = P @ W[b].T; X = X + off * np.clip(X[:, 1:2] / hip, 0, 1); X[:, 2] += (reach - 1) * X[:, 2] * np.clip(1 - X[:, 1] / hip, 0, 1)
                else: X = P @ W[b].T
                X[:, 2] += t * speed; now.append(X)
            if last:
                z = [abs(a[j, 2] - b[j, 2]) for a, b in zip(now, last[0]) for j in range(len(a)) if a[j, 1] < low + .012 * h.get("height", tall) and b[j, 1] < low + .012 * h.get("height", tall)]
                if z: slid += np.mean(z); ground += speed / 60
            last = (now,)
        out.append(f"{100 * slid / max(ground, 1e-6):4.0f}%")
    print(f"{k:11s} walk {out[0]}  dance at a walk {out[1]}  dance in the rush: sway {out[2]} pull {out[3]}")
