extends SceneTree
## godot --headless --path game -s tests/balance.gd -- runs=20 skill=1 halls=6
func _init() -> void:
	var a := {"runs": 12, "skill": 1.0, "halls": 6}
	for s in OS.get_cmdline_user_args():
		var q := s.split("=")
		a[q[0]] = float(q[1])
	Sim.RAMP = a.get("ramp", Sim.RAMP); Sim.FILL = a.get("fill", Sim.FILL); Sim.BOSS = a.get("boss", Sim.BOSS); Sim.FIRST = a.get("first", Sim.FIRST)
	var fell := {}
	var secs := 0.0
	var by := {}
	var steps := 0
	var t0 := Time.get_ticks_usec()
	for r in int(a.runs):
		var g := Sim.new(1000 + r)
		var log_line := ""
		var last := 0
		while g.phase != "dead" and g.hall_no <= int(a.halls) and g.time < 1500.0:
			if g.phase in ["spare", "keep", "shop", "door"]:
				if g.phase == "spare": log_line += " H%d:%s hp%d%% g%d k%d %ds dps%d |" % [g.hall_no, g.hall_id.left(4), int(g.hp / g.S.hp * 100), int(g.gold), g.kills - last, int(g.time), int(g.S.damage * g.S.firerate)]
				if g.phase == "spare": last = g.kills
				Bot.between(g)
				continue
			if steps % 6 == 0: Bot.steer(g, a.skill)
			g.step(1.0 / 60.0)
			for e in g.events:
				if e[0] == "hurt": by[e[4]] = by.get(e[4], 0) + int(e[1])
			g.events.clear()
			steps += 1
		fell[g.hall_no] = fell.get(g.hall_no, 0) + 1
		secs += g.time
		if r < int(a.get("show", 6)): print(log_line, " end H%d %s t=%d runes=%s" % [g.hall_no, g.phase, int(g.t), str(g.runes)])
	print("ended in hall ", fell, "  avg run ", int(secs / a.runs), "s   step ", snappedf((Time.get_ticks_usec() - t0) / 1000.0 / steps, 0.001), " ms")
	if OS.get_cmdline_user_args().has("why=1"): print("hurt by ", by)
	quit()
