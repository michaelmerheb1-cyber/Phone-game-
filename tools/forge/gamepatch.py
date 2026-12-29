"""Small changes my test copy of the game needs for the new models. The same ones are written out in MANIFEST.md for the game's own thread."""
import sys; p=sys.argv[1]; s=open(p).read()
def sub(a,b,what):
    global s
    if b in s: return
    if a not in s: print("not patched:",what); return
    s=s.replace(a,b)
sub('Transform3D(Basis(Vector3.RIGHT, 0.10 * sink) * Basis.from_scale(Vector3(1.0 + 0.10 * sink, 1.0 - 0.16 * sink, 1.0 + 0.10 * sink) * BIG), Vector3(_boss_x + 0.06 * sin(clock * 60.0) * minf(1.0, sink), -0.35 * minf(1.0, _boss_t * 2.0) - sink * sink * 1.1 - maxf(0.0, _boss_t - 1.7) * 7.0, -15.0))','Transform3D(Basis.from_scale(Vector3.ONE * BIG), Vector3(_boss_x, -maxf(0.0, _boss_t - 1.9) * 4.0, -15.0))',"death place")
sub('		boss.pose("die", minf(1.0, _boss_t / 1.6)','		boss._mix = minf(1.0, boss._mix + dt * 6.0)      # without this the death never plays: it stays on the last frame of the move before\n		boss.pose("die", minf(1.0, _boss_t / 2.2)',"death")
sub('		mat.set_shader_parameter("tall", tall)\n','		mat.set_shader_parameter("tall", tall)\n		mat.set_shader_parameter("dye", float(model.head.get("dye", 0.0)))\n',"dye")
sub('Crowd.new(name, Sim.MAX_M + 170 if name == "cinderling" else 40, d.tall)','Crowd.new(name, Sim.MAX_M + 170 if d.get("part", "") in ["crowd", "helper"] or name == "cinderling" else 40, d.tall)',"room for every crowd")
sub('if name != "cinderling": c.split = -22.0','if not (d.get("part", "") in ["crowd", "helper"] or name == "cinderling"): c.split = -22.0',"split")
open(p,'w').write(s)
