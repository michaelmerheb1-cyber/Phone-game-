extends SceneTree
## How close the crowd gets, every 10 s of every hall. godot --headless --path game -s tests/front.gd -- from=0 runs=2 halls=5 match=1
func _init() -> void:
	var a := {"from": 0.0, "runs": 2.0, "halls": 5.0, "walk": -1.0, "skill": 1.0, "glow": 0.0, "storm": 0.0}
	for s in OS.get_cmdline_user_args():
		var q := s.split("=")
		a[q[0]] = float(q[1])
	if a.walk >= 0.0: Sim.WALK_MATCH = a.walk
	if a.glow > 0.0: Sim.GLOW = a.glow
	if a.storm > 0.0: Sim.STORM = a.storm
	var sum := {}
	var big := [0.0, 0.0, 0]
	var after := [0.0, 0.0, 0]
	var last_ := -99.0
	var fell := {}
	for r in int(a.runs):
		var g := Sim.new(int(a.from) + r + 1)
		var i := 0
		while g.hall_no <= int(a.halls) and i < 60 * 1500:
			i += 1
			if g.phase in ["spare", "keep", "shop", "door"]:
				Bot.between(g)
				g.events.clear()
				continue
			if i % 5 == 0: Bot.steer(g, a.skill)
			g.step(1.0 / 60.0); g.events.clear()
			if g.phase == "dead":
				g.revive()
				fell[g.hall_no] = fell.get(g.hall_no, 0) + 1
			if i % 15 or g.boss >= 0: continue
			var key := g.hall_no * 100 + int(g.t / 10.0)
			var f := -30.0
			var c := 0
			for j in g.n:
				if g.mz[j] < 1.0:
					f = maxf(f, g.mz[j])
					if g.mz[j] > -12.0: c += 1
			if g.surge_t > 0.0 and g.dist > Sim.STRETCH: last_ = g.time
			if g.hall_no > 1 and g.dist > Sim.STRETCH and g.time - last_ < 3.0:
				var u_: Array = big if g.time == last_ else after
				u_[0] += f; u_[1] += c; u_[2] += 1
			var s: Array = sum.get_or_add(key, [0.0, 0.0, 0, 0.0, 0.0, 0.0])
			s[0] += f; s[1] += c; s[2] += 1; s[3] += g.light * 100.0; s[4] += 100.0 if g.flare_on > 0.0 else 0.0; s[5] += g.hp / g.S.hp * 100.0
	for h in range(1, int(a.halls) + 1):
		var x := "H%d nearest" % h
		var y := "H%d close  " % h
		var z := "H%d light  " % h
		var w := "H%d ablaze " % h
		var u := "H%d health " % h
		for q in 20:
			var s: Array = sum.get(h * 100 + q, [0.0, 0.0, 1, 0.0, 0.0, 0.0])
			z += "%4d" % roundi(s[3] / s[2])
			w += "%4d" % roundi(s[4] / s[2])
			u += "%4d" % roundi(s[5] / s[2])
			x += "%4d" % roundi(s[0] / s[2])
			y += "%4d" % roundi(s[1] / s[2])
		print(x, "\n", z, "\n", w, "\n", u, "\n", y, "   fell ", fell.get(h, 0))
	print("STORM nearest %.1f close %.1f, after it nearest %.1f close %.1f" % [big[0] / maxi(1, big[2]), big[1] / maxi(1, big[2]), after[0] / maxi(1, after[2]), after[1] / maxi(1, after[2])])
	quit()
