"""beststep.py : for each model the ground one walk cycle really covers (metres at size 1), how much the feet still slide then, and what the game uses."""
import json, sys, numpy as np
from slide import load, skin
D = {m["id"]: m.get("tall") for m in json.load(open("/mnt/project-files/hordehall-game/game/data/monsters.json"))["monsters"] if isinstance(m, dict)} if isinstance(json.load(open("/mnt/project-files/hordehall-game/game/data/monsters.json")), dict) else {m["id"]: m.get("tall") for m in json.load(open("/mnt/project-files/hordehall-game/game/data/monsters.json"))}
def best(n):
    h, A, M = load(f"/root/w/forge/out/{n}.bin"); c = {x[0]: x for x in h["clips"]}["walk"]; F0, F = c[1], c[2]; b0 = np.round(A[:, 8]).astype(int) % 64; H = h["height"]; feet = []
    for sd in "lr":
        nm = next((b for b in (f"foot_{sd}", f"leg_{sd}") if b in h["bones"]), None)
        if nm: q = np.where((b0 == h["bones"].index(nm)) & (A[:, 9] > .6))[0]; q = q[A[q, 1] < A[q, 1].min() + .04 * H]; feet.append(np.array([skin(A, M, F0 + f, q) for f in range(F)]))
    if len(feet) < 2: return None
    lo = np.array([[f[k, :, 1].min() for f in feet] for k in range(F)]); step = []; w = []
    for k in range(F):      # the corners that touch the floor in both pictures
        for i, f in enumerate(feet):
            j = (k + 1) % F; fl = min(lo[k].min(), lo[j].min()); t = np.where((f[k, :, 1] < fl + .012 * H) & (f[j, :, 1] < fl + .012 * H))[0]
            if len(t): step.append(f[j, t, 2].mean() - f[k, t, 2].mean()); w.append(k)
    step = np.abs(np.array(step)) ; s = np.median(step) * F; res = np.abs(step - s / F).sum() / (s / F * len(step)) * 100; air = 1 - len(set(w)) / F
    return s, res, air, H, h.get("stride")
if __name__ == "__main__":
    for n in sys.argv[1:]:
        r = best(n); t = D.get(n) or D.get(n.rstrip("s"))
        if r: print(f"{n:12s} right {r[0]:.2f} m  slide left {r[1]:3.0f}%  no foot down {r[2]*100:3.0f}%  height {r[3]:.2f} game tall {t} header {r[4]}  game uses {(r[4] or .86) * (t or 0):.2f} m  -> header should be {r[0] / (t or r[3]):.3f}")
        else: print(n, "no feet")
