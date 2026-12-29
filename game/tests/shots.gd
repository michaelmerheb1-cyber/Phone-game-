extends SceneTree
## Saves pictures of the real game. xvfb-run godot --path game -s tests/shots.gd -- out=/tmp/s plan=walk:8,walk:20,rush:92,boss:112 seed=3
var a := {"out": "/tmp/s", "plan": "8,20,34,60,92,112", "seed": "3", "size": "390x844", "runes": "", "hall": "crypt", "no": "1", "screen": ""}
var main: Node
var marks: Array = []
var steps := 0
func _init() -> void:
	for s in OS.get_cmdline_user_args():
		var q := s.split("=", true, 1)
		a[q[0]] = q[1]
	var z: PackedStringArray = a.size.split("x")
	DisplayServer.window_set_size(Vector2i(int(z[0]), int(z[1])))
	marks = Array(a.plan.split(",", false)).map(func(q): return float(q))
	_go.call_deferred()


func _go() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	if a.has("safe"): main._pretend_safe = Vector2(float(a.safe.split(",")[0]), float(a.safe.split(",")[1]))
	for i in 8: await process_frame
	main._fit()
	main.set_process(false)
	main.save.keeper = a.get("keeper", "bell")
	main.save.merge({"found": ["grinder", "needle"], "marks": {"kills": 312, "toll": 2, "blaze": 1}, "floors": int(a.get("floors", "4")), "embers": 30, "deeds": ["ring3"]}, true)
	main.save.runs = int(a.get("lesson", "0"))
	main._start()
	var g: Sim = main.sim
	g.rng.seed = int(a.seed)
	if a.hall != "crypt" or a.no != "1":
		g.hall_no = int(a.no)
		g.start_hall(a.hall)
		main.view.enter_hall()
	for r in a.runes.split(",", false):
		var q: PackedStringArray = r.split(":")
		g.add_rune(q[0], int(q[1]) if q.size() > 1 else 1)
	for e in a.get("evolved", "").split(",", false): g.evolved[e] = true
	g.calc()
	main.view.look_at_build()
	var t := 0.0
	for m in marks:
		while t < m:
			if steps % 5 == 0: Bot.steer(g)
			if g.phase in ["spare", "keep", "shop", "door"]:
				if not a.has("run"): break
				Bot.between(g)      # run=1: a whole run through every hall, marks are seconds of the run
				main.view.draw(1.0 / 60.0, main.audio.beat)
				g.events.clear()
				continue
			if not a.has("run") and g.hp < g.S.hp * 0.4: g.hp = g.S.hp
			g.step(1.0 / 60.0)
			if a.has("log") and g.events.any(func(e): return e[0] in ["gust", "relight"]): print("GUST ", g.t)
			if a.has("nobell"): g.bell = 0.0
			if a.has("blows"):      # when each blow of the boss lands, and when whoever walks into him gets there
				for e in g.events: if e[0] in ["slam", "hurt"] and t > float(a.blows): print("BLOW %.3f %s %s" % [t, e, g.boss_move])
			if g.phase == "dead": g.revive()
			if a.has("jump") and steps == 0: g.t = g.length - float(a.jump); g.dist = g.t * Sim.WALK
			if a.has("kill") and g.boss >= 0 and t > float(a.kill): g.mhp[g.boss] = 1.0; g.mstun[g.boss] = 0.0
			if a.has("side") and steps >= int((marks[0]) * 60.0) - 6: g.tx = 2.4 if int((steps - marks[0] * 60.0 + 6.0) / 36.0) % 2 == 0 else -2.4      # from wall to wall
			if a.has("known") and steps == 0: for r in DB.runes: main.save.known[r.id] = true      # he has picked everything before
			if a.has("known") and steps == 0: for r in DB.gem: main.save.known[r] = true
			if a.has("boost") and steps == int(marks[0] * 60.0) - 3: main.view.hero.boost()
			if a.has("meet"):      # one of these walks right into him, and he does not shoot
				g.tx = 0.0; g.sn = 0
				if steps == int((marks[0] - 0.5) * 60.0):
					g.spawn(DB.kind[a["meet"]], 0.0, -5.5)
					g.mx[g.n - 1] = g.x; g.mhp[g.n - 1] = 200.0
				for e in g.events: if e[0] == "hurt": print("TOUCH %.3f" % t)
			if a.has("pass"):      # one of these walks by right beside him, nothing else in the way
				g.tx = 0.0
				if steps == int((marks[0] - 0.8) * 60.0):
					g.spawn(DB.kind[a["pass"]], 0.0, -4.0)
					g.mx[g.n - 1] = g.x + g.mr[g.n - 1] + 0.62; g.mhp[g.n - 1] = 999999.0
			if a.has("put") and steps == int((marks[0] - 0.6) * 60.0): g.spawn(DB.kind[a.put], 0.0, -20.0)      # one of these walks up in front of the camera
			steps += 1
			t += 1.0 / 60.0
			main.audio.tick(1.0 / 60.0, 0, true)
			if m - t < float(a.get("tail", "1.5")) or steps % 30 == 0 or g.events.any(func(e): return e[0] in ["boss", "won"]): main.view.draw(1.0 / 60.0, main.audio.beat)
			else: main.view.clock += 1.0 / 60.0; pass
			main.hud.beat = main.audio.beat; main.hud.hero_px = main.view.cam.unproject_position(Vector3(g.x, 2.7, 0)); main.hud.tick(1.0 / 60.0)
			g.events.clear()
		main.die_b.text = "Reroll (%d)" % g.dice
		main.die_b.visible = g.dice > 0 and g.gates.any(func(q): return not q.used and q.kind != "surge" and q.z > -36.0 and q.z < -3.0)
		main.exile_b.text = "Exile (%d)" % g.exiles
		main.exile_b.visible = g.exiles > 0 and g.gates.any(func(q): return not q.used and q.kind == "rune" and q.z > -44.0 and q.z < -3.0)
		await _snap(str(snappedf(m, 0.01)).replace(".", "_"))
	main.die_b.visible = false; main.exile_b.visible = false
	for s in a.screen.split(",", false):
		main.hud.visible = false; main.bell_b.visible = false; main.pause_b.visible = false
		g.gold = 2400
		if s == "shop": g.stock()
		if s == "door": g.doors = ["choir", "orangery"]
		if s == "spare": g.boss_def = DB.bosses[0]
		main.screens.sim = g
		match s:
			"title":
				main.save.merge({"floors": int(a.get("floors", "3")), "embers": 30, "deeds": ["ring3"], "best": 1}, true)
				main._demo()
				for q in 90: main.audio.tick(1.0 / 30.0, 0, true); main.view.draw(1.0 / 30.0, main.audio.beat)
				if a.has("wait"): await create_timer(0.1).timeout
			"runes":
				g.exile(g.deck[2]); g.favor(g.deck[4])
				main.screens.runes("play", "Something is gone. The banner shows another one now")
			"ending", "quiet":
				g.wicks = 5 if s == "quiet" else 2
				main.screens.ending()
				await create_timer(1.5).timeout
			"pause": main.screens.pause(true, true, false)
			"deeds": main.screens.deeds(main.save)
			"keepers": main.screens.keepers(main.save, main.opened("keeper", int(a.get("floors", "4"))))
			"book": main.screens.book(main.save)
			"vows": main.screens.vows(main.save)
			"dead": main.screens.dead(true, 14, [DB.deeds[0]], main.save)
			_: main.screens.call(s)
		await _snap(s)
	quit()


func _snap(n: String) -> void:
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s_%s.png" % [a.out, n])
	print("saved ", n, " ", main.sim.phase, " t ", int(main.sim.t), " monsters ", main.sim.n, " shots ", main.sim.sn, " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " hp ", int(main.sim.hp))
