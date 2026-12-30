extends SceneTree
## Does the crowd lean on the beat, all to one side, and stay on its line? Measured on what is really drawn, 60 pictures a second:
## godot --headless --path game -s tests/dance.gd -- hall=orangery no=3
func _init() -> void: _go.call_deferred()


func _go() -> void:
	var a := {"hall": "orangery", "no": "3", "seed": "4"}
	for q in OS.get_cmdline_user_args(): a[q.get_slice("=", 0)] = q.get_slice("=", 1)
	var main = load("res://main.tscn").instantiate()
	root.add_child(main)
	for i in 8: await process_frame
	main.set_process(false)
	main.save.runs = 9
	main._start()
	# Seed the opening rows too. They affect the later wave queue.
	var g := Sim.new(int(a.seed))
	main.sim = g
	g.hall_no = int(a.no)
	g.start_hall(a.hall)
	main._attach()
	var v: HallView = main.view
	var t := 0.0
	var line := {}      # monster -> [where it came in, how far it ever got off that]
	var lean := {}      # move -> kind -> beat of the bar in sixteenths of a beat -> [sum, count]
	while t < 125.0:
		if int(t * 60.0) % 5 == 0: Bot.steer(g)
		g.hp = g.S.hp
		if g.phase in ["spare", "keep", "shop", "door"]: break
		var was := {}
		for i in g.n: was[g.mid[i]] = [g.mx[i], g.mstun[i]]
		g.step(1.0 / 60.0)
		t += 1.0 / 60.0
		var beat := t * 2.0
		v.draw(1.0 / 60.0, beat)
		g.events.clear()  # match the game loop and consume each event once
		if g.dance() < 0.95: continue
		for i in g.n:
			if not was.has(g.mid[i]) or i == g.boss: continue
			var w: Array = line.get(g.mid[i], [g.mx[i], 0.0, g.mk[i]])
			w[1] = maxf(w[1], absf(g.mx[i] - w[0]))
			line[g.mid[i]] = w
		for k in v.crowds:
			var c = v.crowds[k]
			for part in [[c.near, c.nb], [c.far, c.fb]]:
				if not part[0].visible: continue
				for j in part[0].multimesh.visible_instance_count:
					var o: int = j * 20
					var f0 := int(part[1][o + 16])
					var add: float = v.leaning * g.dance() * (0.16 if c.tall < 1.7 else 0.10) * 0.95      # what the picture adds on top of the pose
					for id in ["sway", "star", "pull", "bang", "stomp"]:
						var cl: Array = c.model.clip[id]
						if f0 < cl[0] or f0 >= cl[0] + cl[1]: continue
						var x := lerpf(_x(c.model, f0), _x(c.model, int(part[1][o + 17])), part[1][o + 19]) + add
						var bin := int(fposmod(beat, 4.0) * 16.0)
						if not lean.has(id): lean[id] = {}
						if not lean[id].has(k): lean[id][k] = {}
						var q: Array = lean[id][k].get(bin, [0.0, 0])
						q[0] += x; q[1] += 1
						lean[id][k][bin] = q
	var far := 0.0
	var off := {}
	for w in line.values():
		far = maxf(far, w[1])
		if w[1] > 0.02: off[w[2]] = off.get(w[2], 0) + 1
	print("lines: ", line.size(), " monsters, farthest anyone got from its own line: ", snappedf(far * 100.0, 0.1), " cm; more than 2 cm: ", off)
	assert(not lean.is_empty() and far <= 0.02)
	for id in lean:
		print("--- ", id)
		for k in lean[id]:
			var most := -9.0; var least := 9.0; var at := 0.0; var at2 := 0.0
			for bin in lean[id][k]:
				var x: float = lean[id][k][bin][0] / lean[id][k][bin][1]
				if x > most: most = x; at = bin / 16.0
				if x < least: least = x; at2 = bin / 16.0
			print("  %-11s right %5.1f cm at beat %.2f, left %5.1f cm at beat %.2f" % [k, most * 100.0, at, least * 100.0, at2])
	quit()


func _x(m, f: int) -> float: return (m.bone_at(f, "body") * Vector3(0, 0.95, 0)).x
