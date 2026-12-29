extends SceneTree
## godot --headless --path game -s tests/balance.gd -- runs=20 skill=1 halls=6
func _init() -> void:
	var a := {"runs": 12, "skill": 1.0, "halls": 6}
	for s in OS.get_cmdline_user_args():
		var q := s.split("=")
		a[q[0]] = float(q[1])
	var tune := {}
	for k in a:
		if k.to_upper() in ["RAMP", "TOUGHEN", "BOSS", "BOSS2", "FIRST", "HURT", "MEAN", "FULL", "MOST", "BASE_RATE", "BASE_DMG", "REACH", "RUNNERS", "GLOW", "DIM", "STAMPEDE", "STAND", "HASTE", "HASTY"]: tune[k.to_upper()] = float(a[k])
	Bot.RANDOM = a.get("random", 0.0) > 0.0
	if tune.has("RAMP"): Sim.RAMP = tune.RAMP
	if tune.has("TOUGHEN"): Sim.TOUGHEN = tune.TOUGHEN
	if tune.has("BOSS"): Sim.BOSS = tune.BOSS
	if tune.has("BOSS2"): Sim.BOSS2 = tune.BOSS2
	if tune.has("FIRST"): Sim.FIRST = tune.FIRST
	if tune.has("HURT"): Sim.HURT = tune.HURT
	if tune.has("MEAN"): Sim.MEAN = tune.MEAN
	if tune.has("FULL"): Sim.FULL = tune.FULL
	if tune.has("MOST"): Sim.MOST = tune.MOST
	if tune.has("BASE_RATE"): Sim.BASE_RATE = tune.BASE_RATE
	if tune.has("BASE_DMG"): Sim.BASE_DMG = tune.BASE_DMG
	if tune.has("STAMPEDE"): Sim.STAMPEDE = tune.STAMPEDE
	if tune.has("STAND"): Sim.STAND = tune.STAND
	if tune.has("HASTE"): Sim.HASTE = tune.HASTE
	if tune.has("HASTY"): Sim.HASTY = tune.HASTY
	var fell := {}
	var secs := 0.0
	var by := {}
	var steps := 0
	var t0 := Time.get_ticks_usec()
	for r in int(a.runs):
		var run_steps := 0
		var boss_at := 0.0
		var g := Sim.new(1000 + r + int(a.get("from", 0.0)))
		g.auto_bell = false
		var near := 0.0
		var close := 0
		var shots := 0
		var pw := ""
		var gifts := 0
		var had := {}
		var pt := 0
		var looks := 0
		var lo := 1.0
		var ablaze := 0
		var log_line := ""
		var last := 0
		while g.phase != "dead" and g.hall_no <= int(a.halls) and g.time < 400.0 * int(a.halls):
			if g.phase in ["spare", "keep", "shop", "door"]:
				if g.phase == "spare": log_line += " H%d:%s hp%d%% g%d k%d %ds dps%d |" % [g.hall_no, g.hall_id.left(4), int(g.hp / g.S.hp * 100), int(g.gold), g.kills - last, int(g.time), int(g.S.damage * g.S.firerate)]
				if g.phase == "spare": last = g.kills
				Bot.between(g)
				continue
			if run_steps % 6 == 0: Bot.steer(g, a.skill)
			g.step(1.0 / 60.0)
			if g.phase != "won": had = g.runes
			if int(g.t / 25.0) > pt:
				pt += 1
				pw += "%d/%dn%d%%," % [int(g.power()), g.n, int(g.hp / g.S.hp * 100)]
			lo = minf(lo, g.light)
			if run_steps % 30 == 0 and g.phase in ["walk", "rush"]:
				var c := -52.0
				for i in g.n:
					c = maxf(c, g.mz[i])
					if g.mz[i] > -10.0: close += 1
				shots += g.sn
				near += c; looks += 1
			for e in g.events:
				if e[0] == "flare": ablaze += 1
				if e[0] == "boss": boss_at = g.time
				if e[0] == "won": log_line += " boss %ds" % int(g.time - boss_at)
				if e[0] == "hurt": by[e[4]] = by.get(e[4], 0) + int(e[1])
			g.events.clear()
			steps += 1
			run_steps += 1
		fell[g.hall_no] = fell.get(g.hall_no, 0) + 1
		secs += g.time
		if r < int(a.get("show", 6)): print(log_line, " end H%d %s hpend=%d close=%d shots=%d t=%d kills=%d nearest=%.1f dark=%.2f ablaze=%d pw=%s runes=%s %s" % [g.hall_no, g.phase, int(g.hp / g.S.hp * 100), close / maxi(1, looks), shots / maxi(1, looks), int(g.t), g.kills, near / maxf(1, looks), lo, ablaze, pw, str(had), str(g.evolved.keys())])
	print("cleared hall 1: ", int(a.runs) - fell.get(1, 0), " of ", int(a.runs))
	print("ended in hall ", fell, "  avg run ", int(secs / a.runs), "s   step ", snappedf((Time.get_ticks_usec() - t0) / 1000.0 / steps, 0.001), " ms")
	if OS.get_cmdline_user_args().has("why=1"): print("hurt by ", by)
	quit()
