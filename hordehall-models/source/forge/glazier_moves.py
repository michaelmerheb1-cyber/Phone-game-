"""The Glazier moves with the Bellkeeper's bones and moves: the rack of windows sways where the bell did, a plumb bob where its tongue was.
The coat is looked after the way the Grinder's is; the rack is light and stiff, so it sways less."""
import math
import numpy as np
from scipy.spatial.transform import Rotation as Ro
from rig import R
import bellkeeper_moves as B, grinder_moves as G
def skirts(rig, pose):
    c = pose.pop("clap", None); G.skirts(rig, pose)
    GG, T, _, _ = rig.solve(pose); h = rig.i["hips"]; inv = GG[h].T
    for n, sg in (("l", 1), ("r", -1)):      # the side of the coat goes along with a lifted knee, and opens for a boot that kicks up beside it
        f, s = (Ro.from_matrix(np.asarray(pose[k + n])).as_rotvec(degrees=True) for k in ("sk_f", "sk_")); pf = -f[0]; piv = rig.at[rig.i["sk_" + n]] - rig.at[h]; op = 0.
        for b, o, r in (("foot_", (0, 34, -10), 40), ("foot_", (0, 0, -34), 44), ("foot_", (0, -44, -36), 42), ("foot_", (0, -78, -34), 34), ("shin_", (0, 0, -30), 36)):
            k = rig.i[b + n]; p = inv @ (T[k] + GG[k] @ np.array(o, float) - T[h]) - piv; low = -p[2]
            if low > 24: a = math.degrees(math.atan2(sg * p[0] + r + 8, low)); op = max(op, min(a, 48) * float(np.clip((118 - low) / 26, 0, 1)) * float(np.clip((low - 24) / 14, 0, 1)))
        y = -sg * max(op, abs(s[1])); x = min(s[0], -.66 * (pf - 6)) if pf > 14 else s[0]; pose["sk_" + n] = R(x, y - (sg * .16 * (pf - 14) if pf > 14 else 0))
        if op > 4: q = Ro.from_matrix(np.asarray(pose["sk_b" + n])).as_rotvec(degrees=True); pose["sk_b" + n] = R(q[0], -sg * max(abs(q[1]), op * .7))
    if c is not None: pose["clap"] = c
def clips(bones):
    o, q = B.skirts, B.SPR; B.skirts = skirts; B.SPR = [{**x, "k": 230., "c": 17.} if x["bone"].startswith("sk_") else ({**x, "k": 190., "c": 10., "max": 13} if x["bone"] == "bell" else {**x, "k": 90., "c": 4., "max": 30}) for x in q]
    try: return B.clips(bones)
    finally: B.skirts, B.SPR = o, q
