extends SceneTree
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var k := Keeper.new()
	root.add_child(k)
	var t0 := Time.get_ticks_usec()
	k.setup("bellkeeper", "gun_chain")
	print("setup ms ", (Time.get_ticks_usec() - t0) / 1000.0)
	k.firing = 8.0
	var n := 3000
	t0 = Time.get_ticks_usec()
	var worst := 0.0
	var last := PackedVector3Array()
	var h := k.skel.find_bone("head")
	var v := Vector3.ZERO
	var p0 := Vector3.ZERO
	var jerk := 0.0
	for i in n:
		if i % 7 == 0: k.shot()
		if i % 700 == 300: k.ring()
		if i % 900 == 500: k.hurt()
		k.tick(1.0 / 60.0, 4.2 if i % 1000 < 700 else 0.0, signf(sin(i * 0.05)) if i % 400 > 200 else 0.0)
		var p := k.skel.get_bone_global_pose(h).origin
		var j := ((p - p0) - v).length()
		if i > 2 and j > 0.03: print(i, " jolt ", snappedf(j, 0.001), " over ", k._over, " steer ", snappedf(k._steer, 0.01), " go ", snappedf(k._go, 0.01), " kick ", k._kick)
		if i > 2: jerk = maxf(jerk, j)
		v = p - p0
		p0 = p
	print("tick us ", (Time.get_ticks_usec() - t0) / float(n), "  biggest head jolt between two pictures (m) ", jerk)
	quit()
