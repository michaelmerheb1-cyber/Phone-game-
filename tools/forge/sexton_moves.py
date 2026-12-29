"""The Sexton moves with the Bellkeeper's bones and moves, his coat gets out of the way of his legs as the Grinder's does.
The headstone swings where the bell did, heavily; the keys swing from side to side across the stone."""
import math
import numpy as np
from scipy.spatial.transform import Rotation as Ro
import bellkeeper_moves as B, grinder_moves as GM
def skirts(rig, pose):
    w = 0.
    if "clap" in pose: w = Ro.from_matrix(np.asarray(pose["clap"])).as_rotvec()[0]
    GM.skirts(rig, pose)
    if "clap" in pose: pose["clap"] = Ro.from_rotvec(np.array([0, .972, .235]) * w * 1.1).as_matrix()
def clips(bones):
    o, q = B.skirts, B.SPR; B.skirts = skirts; B.SPR = [{**x, "k": 230., "c": 20.} if x["bone"].startswith("sk_") else ({**x, "max": min(5, x.get("max", 9))} if x["bone"] in ("bell", "clap") else x) for x in q]
    try: return B.clips(bones)
    finally: B.skirts, B.SPR = o, q
