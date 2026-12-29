extends SceneTree
## How smooth it moves: follows the camera, the hero, his hands and feet, the crowd and its dance picture by picture, and names every jump.
## xvfb-run godot --path game -s tests/motion.gd -- from=100 secs=10 [hall= no= seed= jump=]
var a := {"from": "30", "secs": "10", "seed": "31", "hall": "crypt", "no": "1", "runes": ""}
func _init() -> void:
	for s in OS.get_cmdline_user_args():
		var q := s.split("=", true, 1)
		a[q[0]] = q[1]
	_go.call_deferred()


func _go() -> void:
	var main = load("res://main.tscn").instantiate()
	root.add_child(main)
	for i in 8: await process_frame
	main.set_process(false)
	main.save.runs = 9
	main._start()
	var g: Sim = main.sim
	g.rng.seed = int(a.seed)
	if a.no != "1":
		g.hall_no = int(a.no)
		g.start_hall(a.hall)
		main.view.enter_hall()
	for r in a.runes.split(",", false): g.add_rune(r.split(":")[0], int(r.split(":")[1]))
	g.calc()
	var v: HallView = main.view
	var t := 0.0
	var was := {}
	var speed := {}
	var out := {}
	var stop := float(a.from) + float(a.secs)
	while t < stop:
		if int(t * 60.0) % 5 == 0: Bot.steer(g)
		if g.hp < g.S.hp * 0.4: g.hp = g.S.hp
		if g.phase in ["spare", "keep", "shop", "door"]: break
		g.step(1.0 / 60.0)
		t += 1.0 / 60.0
		main.audio.tick(1.0 / 60.0, 0, true)
		v.draw(1.0 / 60.0, main.audio.beat)
		if t > float(a.from):
			var now := {"camera": v.cam.global_position, "camera turn": v.cam.global_rotation * 10.0, "hero": v.hero.global_position, "hero turn": v.hero.global_rotation}
			for b in ["hips", "head", "hand_l", "hand_r", "foot_l", "foot_r", "spine", "chest"]:
				var k: int = v.hero.skel.find_bone(b)
				if k >= 0: now["hero " + b] = (v.hero.skel.global_transform * v.hero.skel.get_bone_global_pose(k)).origin - v.hero.global_position
			for i in mini(g.n, 400):
				if g.mz[i] > -22.0 and g.mz[i] < -1.0 and i != g.boss: now["crowd %d" % g.mid[i]] = Vector3(g.mx[i], 0, g.mz[i])
			if g.boss >= 0: now["boss"] = Vector3(g.mx[g.boss], 0, g.mz[g.boss])
			for k in now:
				if was.has(k):
					var s: Vector3 = (now[k] - was[k]) * 60.0
					if speed.has(k):
						var name: String = k.split(" ")[0] if k.begins_with("crowd") else k
						if not out.has(name): out[name] = [0, 0.0, 0.0, 0.0, 0.0]
						var o: Array = out[name]
						var jump: float = (s - speed[k]).length()
						o[0] += 1; o[1] += s.length(); o[2] += jump
						if jump > o[3]: o[3] = jump; o[4] = t
					speed[k] = s
			for k in was.keys():
				if not now.has(k): speed.erase(k)
			was = now
		g.events.clear()
	print("what            mean speed   mean change   biggest change (m/s from one picture to the next)")
	for k in out: print("%-15s %8.2f %10.3f %12.2f  at %.2f s" % [k, out[k][1] / out[k][0], out[k][2] / out[k][0], out[k][3], out[k][4]])
	quit()
