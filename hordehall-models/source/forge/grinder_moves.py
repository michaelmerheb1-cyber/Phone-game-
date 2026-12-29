"""The Grinder moves with the Bellkeeper's bones and moves: the stone swings where the bell did, the crank where the clapper did.
Only his coat is longer behind, so the tails look further down the leg for what to get out of the way of."""
import math
import numpy as np
import bellkeeper_moves as B
from rig import R
FRONT = [("shin_", (0, -34, -6)), ("shin_", (0, -34, -40)), ("shin_", (0, -30, 24)), ("foot_", (0, -40, 0))]
BACK = [("shin_", (0, 36, -8)), ("shin_", (0, 40, -52)), ("foot_", (0, 40, 14)), ("foot_", (0, 40, -14)), ("foot_", (0, 38, -42)), ("foot_", (0, 0, -46)), ("foot_", (0, -46, -46)), ("foot_", (0, -84, -40))]
SIDE = [("shin_", (0, 0, -14), 50), ("shin_", (0, 0, -40), 48), ("foot_", (0, 0, 0), 54), ("foot_", (0, -40, -30), 50)]
def skirts(rig, pose):
    G, T, _, _ = rig.solve(pose); h = rig.i["hips"]; inv = G[h].T
    if "clap" in pose:      # the bell's tongue swings back and forth; his crank goes round the hub instead
        from scipy.spatial.transform import Rotation as Ro
        w = Ro.from_matrix(np.asarray(pose["clap"])).as_rotvec()[0]; pose["clap"] = Ro.from_rotvec(np.array([0, .955, .295]) * w * 4.5).as_matrix()
    def at(bone, off, piv): k = rig.i[bone]; return inv @ (T[k] + G[k] @ np.array(off, float) - T[h]) - piv
    for n, m in (("l", 1), ("r", -1)):
        d = pose["thigh_" + n] @ np.array([0, 0, -1.]); a = math.degrees(math.atan2(-d[1], max(-d[2], .12))); pf = max(a - 6, -4) * .80; pb = max(-a - 10, -3) * .55; ps = 0.
        piv = rig.at[rig.i["sk_f" + n]] - rig.at[h]
        for b, o in FRONT:
            p = at(b + n, o, piv)
            if 12 < -p[2] < 112: pf = max(pf, min(math.degrees(math.atan2(-p[1] + 22, -p[2])) + 3, 86))
        piv = rig.at[rig.i["sk_b" + n]] - rig.at[h]
        for b, o in BACK:
            p = at(b + n, o, piv); low = -p[2]
            if low < 178 and p[1] > -20: pb = max(pb, min(math.degrees(math.atan2(p[1] + 38, max(low, 24))) + 6, 102) * (1 if low < 150 else (178 - low) / 28))
        piv = rig.at[rig.i["sk_" + n]] - rig.at[h]
        for b, o, r in SIDE:
            p = at(b + n, o, piv); low = -p[2]
            if 14 < low < 128: ps = max(ps, min(60, math.degrees(math.atan2(m * p[0] + r, low)) - 13))
        pose["sk_f" + n] = R(-pf, -m * ps * .5); pose["sk_b" + n] = R(pb, -m * ps * .5); pose["sk_" + n] = R(pb * .92 if pb > 12 else (pb - pf) * .35, -m * ps)
def clips(bones):
    o, q = B.skirts, B.SPR; B.skirts = skirts; B.SPR = [{**x, "k": 260., "c": 19.} if x["bone"].startswith("sk_") else ({**x, "k": 190., "c": 8., "max": 11} if x["bone"] == "clap" else x) for x in q]
    try: return B.clips(bones)
    finally: B.skirts, B.SPR = o, q
