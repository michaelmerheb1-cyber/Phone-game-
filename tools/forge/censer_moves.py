from crowdmoves import *
def clips(rig):
    sp = [dict(bone="lamp", tip=(0, 0, -230), k=8, c=2.4, g=900, max=75, hang=True, floor=66), dict(bone="tassel", tip=(0, 0, -80), k=20, c=4, g=700, wind=.4, max=60, hang=True, stop=(0, -1, 0)),
          dict(bone="hem_l", tip=(20, 0, -330), k=70, c=8, g=300, wind=.55, max=20), dict(bone="hem_r", tip=(-20, 0, -330), k=70, c=8, g=300, wind=.55, max=20)]
    def carry(up, fo):      # the lamp hand stays out in front, and only lifts in the dances
        h = max(0, up[2]); return (.60 + .5 * h, .75 - .25 * h, -.25 + .75 * h), (.50 + .7 * h, .85 - .25 * h, .7 * h)
    def push(p, n, t):      # knees carry the front of the robe along
        if n in ("walk", "sway", "stomp", "bang", "pull"):
            G, T, _, _ = rig.solve(p)
            for sd in "lr": f = G[rig.i["leg_" + sd]] @ np.array([0, 0, -1.]); a = math.degrees(math.atan2(-f[1], -f[2])); p["hem_" + sd] = R(-a * .30)
    m = Two(rig, 857, stride=.50, foot=(62, 0, 0), hand=(.35, -.12, -.95), springs=sp, lift=.03, lean=7, hold={"r": carry}, extra=push, swing=.6, squash=.5, slide=.35, wide=.7, aw=.45); m.thick = .13
    return m.all(1.6 / 2.4 * 857)
