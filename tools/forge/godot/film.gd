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
	if a.has("jump"):      # straight to the end of the hall, nobody on the floor
		g.t = g.length - float(a.jump)
		g.dist = g.t * Sim.WALK
	# from=seconds, take=seconds of film at fps
	var t := 0.0
	var from := float(a.get("from", "8"))
	var to := from + float(a.get("take", "2"))
	var fps := int(a.get("fps", "30"))
	var n := 0
	var sweep := a.has("sweep")
	while t < to:
		if steps % 5 == 0 and not a.has("still"): Bot.steer(g)
		if sweep and t > from - 0.2: g.tx = 2.6 * signf(sin((t - from) * PI / 0.9 + 0.001))
		if a.has("kill") and t > float(a.kill) and g.boss >= 0: g.mhp[g.boss] = minf(g.mhp[g.boss], 1.0); g.mstun[g.boss] = 0.0
		if a.has("winat") and t > float(a.winat) and g.phase != "won": g.phase = "won"; g.boss = -1; g.won_t = 0.5
		if a.has("dieat") and t > float(a.dieat) and g.phase != "dead": g.hp = 0.0; g.phase = "dead"; main.view._ring_t = 0.0
		for k in ["hitat", "ringat", "boostat"]:
			if a.has(k) and t > float(a[k]):
				a.erase(k)
				if k == "hitat": g.safe = 0.0; g.hurt(12.0)
				elif k == "boostat": main.view.hero.boost()
				else: g.bell = 1.0; g.ring(true)
		if g.phase in ["spare", "keep", "shop", "door"]: break
		if g.hp < g.S.hp * 0.4 or a.has("jump"): g.hp = g.S.hp
		if g.phase != "dead": g.step(1.0 / 60.0)
		steps += 1
		t += 1.0 / 60.0
		main.audio.tick(1.0 / 60.0, 0, true)
		if t > from - 1.5 or steps % 30 == 0 or g.events.any(func(e): return e[0] in ["boss", "won"]): main.view.draw(1.0 / 60.0, main.audio.beat)
		else: main.view.clock += 1.0 / 60.0
		main.hud.beat = main.audio.beat; main.hud.hero_px = main.view.cam.unproject_position(Vector3(g.x, 2.7, 0)); main.hud.tick(1.0 / 60.0)
		g.events.clear()
		if a.has("trace") and main.view.trace != null: main.view.trace.append(["frame", t, g.phase, main.audio.beat, main.view.sim.hot])
		if a.has("trace") and t >= from and main.view.trace == null: main.view.trace = []
		if a.has("nopic"): continue
		if t >= from and steps % (60 / fps) == 0:
			main.hud.visible = not a.has("nohud")
			await process_frame
			root.get_texture().get_image().save_png("%s%04d.png" % [a.out, n])
			n += 1
	if a.has("trace"): FileAccess.open(a.trace, FileAccess.WRITE).store_string(JSON.stringify(main.view.trace))
	quit()
