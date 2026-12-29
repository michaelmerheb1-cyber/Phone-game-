from crowdmoves import *
def clips(rig):
    fire = [dict(bone="flame", tip=(0, 0, 90), k=210, c=13, g=0, wind=.9, max=26), dict(bone="tip", tip=(0, 0, 80), k=150, c=10, g=0, wind=1.4, max=40)]
    m = Two(rig, 716, stride=.66, foot=(72, 0, 0), hand=(.45, -.10, -.75), springs=fire, lift=.045, lean=6, aw=1.0); m.thick = .15
    return m.all()
