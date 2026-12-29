extends SceneTree
## Does the end of a hall still press a gun that is far too strong for it? godot --headless --path game -s tests/strong.gd -- no=4 hall=vault
func _init() -> void:
	var a := {"no": "4", "hall": "vault", "runes": "heavy:5,crank:5,side:2"}
	for s in OS.get_cmdline_user_args(): a[s.split("=")[0]] = s.split("=", true, 1)[1]
	print("hall ", a.no, "   seconds:   ", "  ".join(range(172, 202, 2)))
	for sd in 6:
		var g := Sim.new(sd + 1)
		g.hall_no = int(a.no)
		g.start_hall(a.hall)
		for r in a.runes.split(","): g.add_rune(r.split(":")[0], int(r.split(":")[1]))
		g.calc()
		var near := ""
		var close := ""
		for i in 201 * 60:
			if i % 5 == 0: Bot.steer(g)
			g.step(1.0 / 60.0); g.events.clear()
			if g.phase == "dead": g.revive()
			if g.phase in ["spare", "keep", "shop", "door"]: break
			if i >= 172 * 60 and i % 120 == 0:
				var f := -60.0
				var c := 0
				for j in g.n:
					if g.mz[j] < 1.0 and j != g.boss:
						f = maxf(f, g.mz[j])
						if g.mz[j] > -12.0: c += 1
				near += "%4d" % roundi(f)
				close += "%4d" % c
		print("seed ", sd + 1, "  nearest ", near, "\n        close   ", close)
	quit()
