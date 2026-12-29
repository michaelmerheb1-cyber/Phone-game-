extends SceneTree
## Where the first hall gets dull: every stretch longer than 8 s with nothing new. godot --headless --path game -s tests/pace.gd
const NEW := ["gate", "boon", "gift", "captain", "captain_down", "gust", "relight", "surge", "evolve", "boss", "gem", "met", "won", "roar"]
func _init() -> void:
	var gaps := {}
	var show_ := 0
	var no := 1
	for q in OS.get_cmdline_user_args():
		if q.begins_with("no="): no = int(q.substr(3))
	for sd in 10:
		var g := Sim.new(sd + 1)
		if no > 1:
			g.hall_no = no
			g.start_hall(["crypt", "choir", "orangery", "vault", "treasury", "belfry"][no - 1])
			for r in ["heavy", "crank"]: g.add_rune(r, no)
			g.calc()
		var last := 0.0
		var walls: Array = g._walls.duplicate()
		var line := ""
		var seen := {}
		var phase := "walk"
		for i in 60 * 260:
			if i % 5 == 0: Bot.steer(g, 0.5)
			g.step(1.0 / 60.0)
			var now := []
			for e in g.events:
				if e[0] in NEW: now.append(e[0])
				if e[0] == "die" and DB.monsters[e[4]].tall > 1.6: now.append("big one down")
			g.events.clear()
			if g.phase == "dead": g.revive(); now.append("fell")
			if g.phase in ["spare", "keep", "shop", "door"]: break
			if g.phase != phase: phase = g.phase; now.append(phase)
			if not walls.is_empty() and g.dist > walls[0] - 8.0: walls.pop_front(); now.append("wall")
			for j in g.n:
				if g.mz[j] > -24.0 and not seen.has(g.mk[j]):
					seen[g.mk[j]] = true
					now.append("first " + DB.monsters[g.mk[j]].id)
			if now.size() > 0:
				if g.t - last > 8.0 and g.boss < 0:
					line += "  %d-%d s" % [int(last), int(g.t)]
					for q in range(int(last), int(g.t)): gaps[q / 5 * 5] = gaps.get(q / 5 * 5, 0) + 1
				last = g.t
				if sd == 0 and no == 1: print("%5.1f  %s" % [g.t, ", ".join(now)])
		print("seed ", sd + 1, " dull:", line if line != "" else " none")
	print("dull seconds by time: ", gaps)
	quit()
