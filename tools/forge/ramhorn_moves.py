from crowdmoves import *
def clips(rig):
    f = {"leg_l": (128, -160, 0), "leg_r": (-128, -160, 0), "back_l": (112, 168, 0), "back_r": (-112, 168, 0)}; m = Four(rig, 460, .72, f, heavy=.8, lift=.09); m.half = .40; return m.all(1.9 / 1.8 * 460)
