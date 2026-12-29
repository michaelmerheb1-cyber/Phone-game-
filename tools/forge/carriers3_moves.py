"""Moves the smith, the crankman and the plater share: porter's feet, the crowd's dances, and two hands that find their grip."""
from crowdmoves import *
from porter_moves import Porter, beats, Ro_
H = 700.
class Worker(Porter):
    sway = Two.sway
    def reach(s, p, sd, target, hint=None, turn=None):
        """Puts a hand on a place in the world. The elbow goes out and down."""
        g = 1 if sd == "l" else -1; G, T, _, _ = s.rig.solve({q: v for q, v in p.items() if q in ("root", "body")}); a = s.at[s.i["arm_" + sd]]; A = T[1] + G[1] @ (a - s.at[1]); v = np.asarray(target, float) - A; L = np.linalg.norm(v); full = np.linalg.norm(s.at[s.i["fore_" + sd]] - a) + np.linalg.norm(s.at[s.i["hand_" + sd]] - s.at[s.i["fore_" + sd]])
        if L > full * .99: p["arm_" + sd] = (np.eye(3), G[1].T @ (v / L * (L - full * .99)))      # the shoulder gives the last bit
        else: p["arm_" + sd] = (np.eye(3), np.zeros(3))
        sh = p["arm_" + sd][1]; q = {k: v_ for k, v_ in p.items() if k in ("root", "body")}; q["arm_" + sd] = (np.eye(3), sh); s.rig.ik(q, "arm_" + sd, "fore_" + sd, "hand_" + sd, target, G[1] @ np.array(hint or (g * 1., .25, -.7), float), turn); p["arm_" + sd] = (q["arm_" + sd], sh); p["fore_" + sd] = q["fore_" + sd]
        if turn is not None: p["hand_" + sd] = q["hand_" + sd]
def elbows(rig):
    rig.hint0 = {}
    for sd in "lr":
        if "fore_" + sd in rig.i: a, b, c = (rig.at[rig.i[n + sd]] for n in ("arm_", "fore_", "hand_")); u = unit(c - a); h = (b - a) - u * ((b - a) @ u); rig.hint0["arm_" + sd] = unit(h)
def place(rig, p, bone, at0, at, W, st=None):
    """Bone (a child of the root) so that the point at0 of the rest pose lands at `at`, turned by W."""
    g0, r0 = p["root"]; k = rig.i[bone]; piv = rig.at[k]; s_ = np.ones(3) if st is None else np.asarray(st, float); off = np.asarray(at, float) - W @ ((np.asarray(at0, float) - piv) * s_); p[bone] = (g0.T @ W, g0.T @ (off - rig.at[0] - r0) - (piv - rig.at[0]) + 0) if st is None else (g0.T @ W, g0.T @ (off - rig.at[0] - r0) - (piv - rig.at[0]), tuple(s_))
