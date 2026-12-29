"""smoothpatch.py hall_view.gd : feet that stay on the floor, moves that flow into each other, and deaths that start from where the body was."""
import sys; p = sys.argv[1]; s = open(p).read(); bad = 0
def sub(a, b, what, n=1):
    global s, bad
    if s.count(a) != n: print("NOT patched:", what, s.count(a)); bad += 1; return
    s = s.replace(a, b)
if "_stood" in s: sys.exit("already in")
sub("var _dead: Array = []", "var _stood := {}                      ## how each monster stood in the last picture: [kind, x, z, size, move, picture, picture it comes from, when the move changed]\nvar _dead: Array = []", "list")
sub("	_dead.clear()\n", "	_dead.clear()\n	_stood.clear()\n", "clear")
# 1. the step is as long as the body is big
sub('(float(c.model.head.get("stride", STRIDE)) * tall) + sim.mseed[i] * 7.0', '(float(c.model.head.get("run_stride" if id == "run" else "stride", STRIDE)) * tall * _size(i)) + sim.mseed[i] * 7.0', "stride")
# 2. a new move starts from the pose the last one ended in
sub("		var status := 2.0 if sim.mrott[i] > 0.0", """		var key := int(sim.mseed[i] * 4000000.0) * 64 + int(sim.mk[i])
		var w: Array = _stood.get(key, [])
		var now := f0 if t < 0.5 else f1
		if w.is_empty():
			w = [int(sim.mk[i]), px, pz, 1.0, id, now, now, -9.0]
			_stood[key] = w
		elif w[4] != id:
			w[7] = -9.0 if w[4] == "walk" and id == move and w[8] > 0.9 else clock      # walking into the dance has its own blend
			w[6] = w[5]
			w[4] = id
		w[1] = px; w[2] = pz; w[3] = _size(i) * (1.0 - leave)
		if w.size() < 9: w.append(into)
		w[8] = into
		var over: float = (clock - w[7]) / (0.20 if id == move else 0.13)
		if over < 1.0:
			f0 = w[6]; f1 = now
			t = smoothstep(0.0, 1.0, over)
		w[5] = now
		var status := 2.0 if sim.mrott[i] > 0.0""", "blend")
# 3. it falls in its own size, out of the pose it was in
sub("if _dead.size() < 46: _dead.append([e[1], e[2], e[4], 0.0, scroll, randf_range(-0.6, 0.6), 0.42 if small else 0.75])", """if _dead.size() < 46:
					var best := 1.0
					var last := []
					for w in _stood.values():
						if w[0] != int(e[4]): continue
						var far_: float = absf(w[1] - e[1]) + absf(w[2] - e[2])
						if far_ < best: best = far_; last = w
					_dead.append([e[1], e[2], e[4], 0.0, scroll, randf_range(-0.6, 0.6), 0.42 if small else 0.75, last[3] if last else 1.0, last[5] if last else -1])""", "death")
sub("kd[0].add(d[0], 0.0, d[1] + scroll - d[4], 1.0, d[5], cl[0] + int(f), cl[0] + mini(int(f) + 1, cl[1] - 1), f - int(f),", "var g0: int = cl[0] + int(f)\n			var g1: int = cl[0] + mini(int(f) + 1, cl[1] - 1)\n			var gt := f - int(f)\n			var since: float = d[3] * d[6] / 0.10\n			if d[8] >= 0 and since < 1.0:\n				g0 = d[8]\n				gt = smoothstep(0.0, 1.0, since)\n			kd[0].add(d[0], 0.0, d[1] + scroll - d[4], d[7], d[5] * smoothstep(0.0, 0.35, d[3]), g0, g1, gt,", "falling")
# the notes of the ones that are gone
sub("	for c in crowds.values(): c.done()\n", "	if _stood.size() > sim.n + 120:      # the ones that are gone\n		for k in _stood.keys():\n			if absf(_stood[k][2]) < 0.0 or _stood[k].size() > 9 and _stood[k][9] < clock - 1.0: _stood.erase(k)\n	for c in crowds.values(): c.done()\n", "tidy")
s = s.replace("		w[8] = into\n", "		w[8] = into\n		if w.size() < 10: w.append(clock)\n		w[9] = clock\n")
s = s.replace("if absf(_stood[k][2]) < 0.0 or _stood[k].size() > 9 and _stood[k][9] < clock - 1.0: _stood.erase(k)", "if _stood[k][9] < clock - 0.5: _stood.erase(k)")
open(p, "w").write(s); print("patched" if not bad else "CHECK")
