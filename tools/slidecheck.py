"""Use --raw for the original poses or --bake after changing the models.
How far does a foot that stands on the floor slide while the body above it dances? On the real corners of each model, 60 pictures a second.
python3 tools/slidecheck.py      (from the repo folder)     percent of the ground covered: walking, dancing at walking speed, dancing in the rush"""
import sys
import json, struct, brotli, numpy as np
# Fit a periodic displacement to the sole samples in support. The velocity
# objective wraps through the last frame. Penalize acceleration and excursion
# to avoid snapping the leg back when it lifts.
def fit(points, stride, height):
    n = len(points)
    y = points[:, :, 1]
    speed = np.roll(points[:, :, 2], -1, 0) - points[:, :, 2]
    contact = np.maximum(y, np.roll(y, -1, 0)) - y.min()
    weight = np.clip(1 - contact / (height * .035), 0, 1) ** 2
    D = np.roll(np.eye(n), -1, axis=0) - np.eye(n)
    L = D.T @ D
    normal = D.T @ (weight.sum(1)[:, None] * D) + .32 * L @ L + .04 * np.eye(n)
    return np.linalg.solve(normal, D.T @ ((-stride / n - speed) * weight).sum(1))


path = "game/data/footwork.json"
bake = "--bake" in sys.argv
data = {} if bake or "--raw" in sys.argv else json.load(open(path))
talls = {m["id"]: m["tall"] for m in json.load(open("game/data/monsters.json"))}
for k in "cinderling drip sprout rime penny hush ramhorn doorman mender smith lancer powderback plater ringer crankman".split():
    tall = talls[k]
    raw = brotli.decompress(open(f"game/models/{k}.bin", "rb").read()); n = struct.unpack_from("<I", raw, 0)[0]; h = json.loads(raw[4:4 + n]); B = h["bones"]; nb = len(B); at = 4 + n
    M = np.frombuffer(raw, "<f4", int(h["frames"]) * nb * 12, at + int(h["anim"])).reshape(-1, nb, 3, 4).copy(); d = h["meshes"]["near"]; v = np.frombuffer(raw, "<f4", int(d[1]) * 10, at + int(d[0])).reshape(-1, 10)
    one = np.round(v[:, 8]).astype(int) % 64; clips = {c[0]: c for c in h["clips"]}; hip = h["pivots"][B.index("leg_l")][1]; feet = []
    for side in "lr":
        for part in (["hoof", "heel"] if "hoof_l" in B else ["foot" if "foot_l" in B else "leg"]):
            b = B.index(part + "_" + side)
            q = np.where((one == b) & (v[:, 9] > .6))[0]
            feet.append((b, q[v[q, 1] < v[q, 1].min() + .05]))
    top = np.array([0, hip, 0, 1.0]); _, w0, wn, _, _ = clips["walk"]; stride = h.get("stride", .86) * tall; out = []
    if bake:
        data[k] = {}
        for b, q in feet:
            points = np.c_[v[q, :3], np.ones(len(q))] @ M[w0:w0+wn, b].transpose(0, 2, 1)
            shift = fit(points, stride, h.get("height", tall))
            data[k][B[b]] = np.clip(shift, -.17 * hip, .17 * hip).round(5).tolist()
    for name, curve in data.get(k, {}).items():
        b = B.index(name)
        M[w0:w0+wn, b, 2, 3] += curve
        # Match the runtime shear at the hip for one-piece legs.
        if name.startswith("leg_"):
            M[w0:w0+wn, b, 2, 1] -= np.array(curve) / hip
    for speed, factor, dance in ((4.9, 1.0, None), (4.9, 1.0, "sway"), (7.1, .72, "sway"), (7.1, .72, "pull")):
        low = min((np.c_[v[q, :3], np.ones(len(q))] @ M[w0 + f, b].T)[:, 1].min() for b, q in feet for f in range(wn))      # the floor
        # Four hooves have a larger vertical range than flat shoes.
        contact = low + (.025 if "hoof_l" in B else .012) * h.get("height", tall)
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
                z = [abs(a[j, 2] - b[j, 2]) for a, b in zip(now, last[0]) for j in range(len(a)) if a[j, 1] < contact and b[j, 1] < contact]
                if z: slid += np.mean(z); ground += speed / 60
            last = (now,)
        assert ground > 0, f"{k} has no measured contacts"
        out.append(f"{100 * slid / max(ground, 1e-6):4.0f}%")
    print(f"{k:11s} walk {out[0]}  dance at a walk {out[1]}  dance in the rush: sway {out[2]} pull {out[3]}")

if bake:
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
