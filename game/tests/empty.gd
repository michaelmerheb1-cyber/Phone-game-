extends SceneTree
## How often is the floor in front of him empty? godot --headless --path game -s tests/empty.gd
func _init() -> void:
	var a := {"runs": 8, "hall": 1}
	for s in OS.get_cmdline_user_args(): a[s.get_slice("=", 0)] = int(s.get_slice("=", 1))
	var bins := {}
	var long := 0.0
	for r in a.runs:
		var g := Sim.new(500 + r)
		g.calc()
		g.start_run() if g.has_method("start_run") else null
		var gap := 0.0
		var t := 0.0
		while t < 170.0 and g.phase != "dead":
			if int(t * 60.0) % 5 == 0: Bot.steer(g)
			g.hp = g.S.hp
			g.step(1.0 / 60.0)
			g.events.clear()
			t += 1.0 / 60.0
			var near := 0
			for i in g.n: near += int(g.mz[i] > -22.0 and g.mz[i] < 0.0)
			var gate := false
			for q in g.gates: gate = gate or q.z > -26.0 and q.z < 1.0
			var b := int(t / 15.0)
			if not bins.has(b): bins[b] = [0, 0, 0, 0]
			bins[b][0] += 1
			bins[b][1] += near
			if near == 0:
				bins[b][2] += 1
				gap += 1.0 / 60.0
				long = maxf(long, gap)
			else: gap = 0.0
			if near == 0 and not gate: bins[b][3] += 1
	for b in bins: print("%3d to %3d s: %4.1f near him, empty %2d%% of the time, empty with no banner %2d%%" % [b * 15, b * 15 + 15, bins[b][1] / float(bins[b][0]), 100 * bins[b][2] / bins[b][0], 100 * bins[b][3] / bins[b][0]])
	print("longest empty floor %.1f s" % long)
	quit()
