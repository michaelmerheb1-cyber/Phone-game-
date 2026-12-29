"""restride.py names... : measures the ground each walk and run really covers and writes it in the file's own notes (stride, run_stride: parts of the game's tall)."""
import gzip, json, struct, sys, numpy as np
from slide import load, skin
G = json.load(open("/mnt/project-files/hordehall-game/game/data/monsters.json")); G = {m["id"]: m.get("tall", 1.24) for m in (G if isinstance(G, list) else sum((v for v in G.values() if isinstance(v, list)), []))}
def cover(n, clip):
    h, A, M = load(f"/root/w/forge/out/{n}.bin"); c = {x[0]: x for x in h["clips"]}.get(clip)
    if not c: return None
    F0, F = c[1], c[2]; b0 = np.round(A[:, 8]).astype(int) % 64; H = h["height"]; feet = []
    for i, nm in enumerate(h["bones"]):
        if not nm.startswith(("foot", "hoof", "leg_", "paw")) or nm.startswith("leg_") and any(b.startswith("foot") for b in h["bones"]): continue
        q = np.where((b0 == i) & (A[:, 9] > .6))[0]
        if len(q): q = q[A[q, 1] < A[q, 1].min() + .04 * H]; feet.append(np.array([skin(A, M, F0 + f, q) for f in range(F)]))
    if len(feet) < 2: return None
    lo = np.array([min(f[k, :, 1].min() for f in feet) for k in range(F)]); st = []
    for k in range(F):
        j = (k + 1) % F; fl = min(lo[k], lo[j])
        for f in feet:
            t = (f[k, :, 1] < fl + .012 * H) & (f[j, :, 1] < fl + .012 * H)
            if t.any(): st.append(f[k, t, 2].mean() - f[j, t, 2].mean())
    st = np.array(st); s = np.median(st) * F; return float(s), float(np.abs(st - s / F).mean() / abs(s / F) * 100) if len(st) else 0
def put(n, new):
    p = f"/root/w/forge/out/{n}.bin"; b = gzip.decompress(open(p, "rb").read()); k, = struct.unpack("<I", b[:4]); h = json.loads(b[4:4 + k]); h.update(new); j = json.dumps(h, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    open(p, "wb").write(gzip.compress(struct.pack("<I", len(j)) + j + b[4 + k:], 9, mtime=0))
def main(names):
    for n in names:
        if load(f"/root/w/forge/out/{n}.bin")[0].get("boss") or n not in G: continue
        t = G.get(n) or 1.24; new = {}; was = load(f"out/{n}.bin")[0].get("stride")
        for c, k in (("walk", "stride"), ("run", "run_stride")):
            r = cover(n, c)
            if r and r[0] > .1: new[k] = round(r[0] / t, 4); print(f"{n:11s}{c:5s} covers {r[0]:.2f} m, left over {r[1]:.0f}%, {k} {was} -> {new[k]}")
        if new: put(n, new)
if __name__ == "__main__": main(sys.argv[1:])
