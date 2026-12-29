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
# only in my test copy: writes down the pose of every monster in every picture (motion.py reads it)
s=open(p).read()
if "var trace" not in s:
    s=s.replace("const STRIDE :=","var trace = null\nconst STRIDE :=",1)
    s=s.replace("		c.add(px, up, pz, _size(i) * (1.0 - leave)","		if trace != null: trace.append([kd[3], snappedf(sim.mseed[i], 0.00001), id, f0, f1, t, _size(i) * (1.0 - leave), px, pz, sim.dist])\n		c.add(px, up, pz, _size(i) * (1.0 - leave)",1)
    s=s.replace("			kd[0].add(d[0], 0.0, d[1] + scroll - d[4], 1.0,","			if trace != null: trace.append([kd[3], d[7] if d.size() > 7 else -1.0, \"die\", cl[0] + int(f), cl[0] + mini(int(f) + 1, cl[1] - 1), f - int(f), d[8] if d.size() > 8 else 1.0, d[0], d[1] + scroll - d[4], sim.dist])\n			kd[0].add(d[0], 0.0, d[1] + scroll - d[4], 1.0,",1)
    s=s.replace("			kd[0].add(d[0], 0.0, d[1] + scroll - d[4], d[7],","			if trace != null: trace.append([kd[3], d[9] if d.size() > 9 else -1.0, \"die\", g0, g1, gt, d[7], d[0], d[1] + scroll - d[4], sim.dist])\n			kd[0].add(d[0], 0.0, d[1] + scroll - d[4], d[7],",1)
    open(p,'w').write(s)
