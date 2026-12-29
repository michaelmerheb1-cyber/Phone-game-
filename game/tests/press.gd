extends SceneTree
## Does the last stretch press him, whatever the gun? One line per run. godot --headless --path game -s tests/press.gd -- from=0 runs=8 match=1
func _init() -> void:
	var a := {"from": 0.0, "runs": 8.0, "match": 0.0, "stand": 0.0}
	for s in OS.get_cmdline_user_args():
		var q := s.split("=")
		a[q[0]] = float(q[1])
	if a.match > 0.0: Sim.MATCH = a.match
	if a.stand > 0.0: Sim.STAND = a.stand
	for r in int(a.runs):
		var g := Sim.new(int(a.from) + r + 1)
		var near := {"rush": 0.0, "end": 0.0}
		var front := {"rush": 0.0, "end": 0.0}
		var k := {"rush": 0, "end": 0}
		var hp0 := 0.0
		var lost := 0.0
		var fell := 0
		for i in 199 * 60:
			if i % 6 == 0: Bot.steer(g)
			g.step(1.0 / 60.0); g.events.clear()
			if g.phase == "dead": g.revive(); fell += 1
			var w := "rush" if g.t > 89.0 and g.t < 103.0 else ("end" if g.t > 173.0 else "")
			if w == "end":
				if g.hp < hp0: lost += hp0 - g.hp
			hp0 = g.hp
			if w == "" or i % 15: continue
			var f := -45.0
			for j in g.n:
				if g.mz[j] < 1.0:
					f = maxf(f, g.mz[j])
					if g.mz[j] > -12.0: near[w] += 1.0
			front[w] += f; k[w] += 1
		print("run %3d  dmg %4d  shots %4.1f  power %6d | rush: nearest %5.1f close %4.1f | end: nearest %5.1f close %4.1f lost %4d of %4d fell %d" % [int(a.from) + r + 1, g.S.damage, g.S.firerate, g.power(), front.rush / k.rush, near.rush / k.rush, front.end / k.end, near.end / k.end, lost, g.S.hp, fell])
	quit()
