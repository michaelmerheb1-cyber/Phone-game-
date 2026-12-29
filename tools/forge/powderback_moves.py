from crowdmoves import *
def clips(rig):
    sp = [dict(bone="flame", tip=(0, 0, 34), k=220, c=12, g=0, wind=1.0, max=45), dict(bone="skirt", tip=(0, 0, -110), k=90, c=9, g=200, wind=.35, max=14)]
    m = Two(rig, 722, stride=.52, foot=(100, 0, 0), hand=(.03, -.08, -1), springs=sp, lift=.04, lean=6, heavy=.9, swing=.75, aw=.55, wide=1.1); m.thick = .22; return m.all(1.2 / 3.4 * 722)
