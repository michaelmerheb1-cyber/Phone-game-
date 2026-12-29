extends SceneTree
## Measures how clean the hero moves: feet that slide while they are down, and jumps between moves. No picture needed.
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := {"who": "bellkeeper", "gun": "gun_chain", "walk": "4.2"}
	for s in OS.get_cmdline_user_args():
		var q := s.split("=", true, 1); a[q[0]] = q[1]
	var W := float(a.walk)
	var plan := [["stand", 0.0, 0.0, 1.5, ""], ["start", W * 0.4, 0.0, 1.0, ""], ["go", W, 0.0, 2.0, ""], ["left", W, -1.0, 0.8, ""], ["right", W, 1.0, 0.8, ""], ["left again", W, -1.0, 0.25, ""], ["straight", W, 0.0, 0.8, ""], ["hit", W, 0.0, 0.8, "hurt"], ["ring", W, 0.0, 1.1, "ring"], ["shots", W, 0.0, 1.0, "shots"], ["stop", 0.0, 0.0, 1.0, ""], ["boss left", 0.0, -1.0, 1.0, ""], ["boss right", 0.0, 1.0, 1.0, ""], ["boss still", 0.0, 0.0, 0.8, ""], ["boss hit", 0.0, 0.0, 0.8, "hurt"], ["boss ring", 0.0, 0.0, 1.0, "ring"], ["die", 0.0, 0.0, 2.4, "die"]]
	var k := Keeper.new()
	root.add_child(k)
	k.setup(a.who, a.gun)
	await process_frame
	var dt := 1.0 / 60.0
	var x := 0.0
	var ids := ["hips", "chest", "head", "farm_l", "hand_l", "gun", "bell", "foot_l", "foot_r", "toe_l", "toe_r", "shin_l", "shin_r"]
	var was := {}; var was2 := {}
	var vx := 0.0
	var spd := 0.0
	for p in plan:
		if p[4] == "hurt": k.hurt()
		if p[4] == "ring": k.ring()
		if p[4] == "die": k.fall()
		var slip := 0.0; var slip_n := 0; var worst := 0.0; var pop := {}; var low := 9.0
		for i in int(p[3] / dt):
			spd = lerpf(spd, p[1], minf(1.0, dt * 9.0))
			var steer: float = p[2]
			vx = steer * float(a.get("side", "6.5"))
			x += vx * dt
			if p[4] == "shots" and i % 6 == 0: k.shot()
			k.position.x = -x       # he faces +z here, so his left is +x
			k.tick(dt, spd, steer)
			for id in ids:
				var b: int = k.skel.find_bone(id)
				if b < 0: continue
				var g: Vector3 = k.skel.global_transform * k.skel.get_bone_global_pose(b).origin
				g.z += 0.0
				if was.has(id):
					var v: Vector3 = (g - was[id]) / dt
					if was2.has(id):
						var acc: float = (v - was2[id]).length() / dt
						if acc > pop.get(id, [0.0])[0]: pop[id] = [acc, i]
					was2[id] = v
					if id.begins_with("toe") and g.y < 0.075 and p[4] != "die":
						var s := Vector2(v.x, v.z + spd).length()
						slip += s; slip_n += 1; worst = maxf(worst, s)
					if id.begins_with("toe"): low = minf(low, g.y)
				was[id] = g
		var t := []
		for id in pop: t.append([pop[id][0], id, pop[id][1]])
		t.sort_custom(func(m, n): return m[0] > n[0])
		print("%-11s slip avg %.2f max %.2f m/s (%d)  low %.3f  sharpest: %s" % [p[0], slip / maxi(1, slip_n), worst, slip_n, low, ", ".join(t.slice(0, 5).map(func(q): return "%s %.0f@%d" % [q[1], q[0], q[2]]))])
	quit()
