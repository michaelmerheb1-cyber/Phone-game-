"""slide.py names... : how far a foot slides on the floor while it carries weight, walking at the speed the game thinks the model has.
Prints: slide as percent of the ground covered per step; how level the foot stays; for each model."""
import gzip, json, struct, sys, numpy as np
def load(p):
    b = gzip.decompress(open(p, "rb").read()); n, = struct.unpack("<I", b[:4]); h = json.loads(b[4:4 + n]); o = 4 + n; v0, nv, i0, ni = h["meshes"]["near"]; A = np.frombuffer(b, "<f4", nv * 10, o + v0).reshape(nv, 10); nb = len(h["bones"]); M = np.frombuffer(b, "<f4", h["frames"] * nb * 12, o + h["anim"]).reshape(h["frames"], nb, 3, 4); return h, A, M
def skin(A, M, f, ix):
    b0 = np.round(A[ix, 8]).astype(int); b1 = b0 // 64; b0 = b0 % 64; w = A[ix, 9:10]; V = np.c_[A[ix, :3], np.ones(len(ix))]
    return np.einsum("nij,nj->ni", M[f][b0], V) * w + np.einsum("nij,nj->ni", M[f][b1], V) * (1 - w)
if __name__ == "__main__":
    for m in sys.argv[1:]:
        h, A, M = load(f"/root/w/forge/out/{m}.bin"); c = {x[0]: x for x in h["clips"]}["walk"]; F0, F = c[1], c[2]; D = h.get("stride", 0) ; feet = {}
        for sd in "lr":
            nm = next((b for b in (f"foot_{sd}", f"leg_{sd}") if b in h["bones"]), None)
            if nm is None: continue
            k = h["bones"].index(nm); b0 = np.round(A[:, 8]).astype(int); ix = np.where((b0 % 64 == k) & (A[:, 9] > .6))[0]; ix = ix[A[ix, 1] < A[ix, 1].min() + .05 * h["height"]]; P = np.array([skin(A, M, F0 + f, ix).mean(0) for f in range(F)]); feet[sd] = P
        if not feet: print(m, "no feet"); continue
        out = []
        for sd, P in feet.items():
            lo = P[:, 1] < P[:, 1].min() + .012 * h["height"]; z = P[:, 2]; dz = (np.roll(z, -1) - z); down = lo & np.roll(lo, -1); go = -dz[down] * F      # ground per cycle this foot pushes back
            out.append((round(float(np.median(go) / h["height"]), 3), round(float(go.std() / max(1e-6, abs(np.median(go)))), 2), int(down.sum()), F))
        print(m, "height", round(h["height"], 2), "stride header", D, "ground per cycle / height, spread, frames down:", out)
