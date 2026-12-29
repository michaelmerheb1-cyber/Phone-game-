extends SceneTree
## What costs a good player his health in one hall, and what kills him. godot --headless --path game -s tests/who.gd -- hall=2 from=0 runs=8
func _init() -> void:
	var a := {"hall": 2.0, "from": 0.0, "runs": 8.0, "skill": 1.0}
	for s in OS.get_cmdline_user_args(): a[s.split("=")[0]] = float(s.split("=")[1])
	var by := {}
	var when := {}
	var fell := 0
	var reached := 0
	for r in int(a.runs):
		var g := Sim.new(int(a.from) + r + 1)
		var was := false
		var last := []
		for i in 60 * 900:
			if g.phase in ["spare", "keep", "shop", "door"]:
				if g.hall_no == int(a.hall): break
				Bot.between(g); g.events.clear()
				continue
			if i % 5 == 0: Bot.steer(g, a.skill)
			g.step(1.0 / 60.0)
			var here := g.hall_no == int(a.hall)
			if here and not was: was = true; reached += 1
			if here:
				for e in g.events:
					if e[0] == "hurt":
						var why := str(e[4])
						by[why] = by.get(why, 0.0) + e[1] / g.S.hp * 100.0
						var k := int(g.t / 20.0) * 20 if g.boss < 0 else 999
						when[k] = when.get(k, 0.0) + e[1] / g.S.hp * 100.0
						last.append("%s %d%%" % [why, int(e[1] / g.S.hp * 100.0)])
						if last.size() > 6: last.pop_front()
			g.events.clear()
			if g.phase == "dead":
				if here:
					fell += 1
					print("seed ", int(a.from) + r + 1, " falls at ", int(g.t), " s ", g.hall_id, " boss " if g.boss >= 0 else "", ": ", ", ".join(last))
					break
				g.revive()
	for k in by: by[k] = int(by[k] / maxi(1, reached))
	for k in when: when[k] = int(when[k] / maxi(1, reached))
	print("fell ", fell, " of ", reached, "   health lost a run, in % of full, by: ", by, "   by second (999 = boss): ", when)
	quit()
