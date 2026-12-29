extends SceneTree
## The hero alone, frame by frame at 30 a second, from behind and from the side: run, swerve, hit, bell, death.
## godot --path game -s tests/hero.gd -- who=bellkeeper gun=gun_chain do=run out=/tmp/he
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := {"who": "bellkeeper", "gun": "gun_chain", "do": "run", "out": "/tmp/he", "side": "0"}
	for s in OS.get_cmdline_user_args():
		var q := s.split("=")
		a[q[0]] = q[1]
	var g := RenderingServer
	for q in [["clock", 0.0], ["scroll", 0.0], ["beat", 0.0], ["dance", 0.0], ["lit", 0.8], ["party", 0.0], ["bend", Vector4.ZERO], ["lamp_a", Vector4(2, 3, 2, 2.0)], ["lamp_b", Vector4.ZERO], ["lamp_c", Vector4.ZERO], ["hero_at", Vector4(0, 0, 1.0, 1.2)], ["hall_light", Color("#ffb070")], ["hall_night", Color("#4a4a80")]]: g.global_shader_parameter_set(q[0], q[1])
	var k := Keeper.new()
	root.add_child(k)
	k.setup(a.who, a.gun)
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.fov = 38.0
	cam.current = true
	cam.position = Vector3(0, 2.6, 5.4) if a.side == "0" else Vector3(-5.4, 1.4, 0.2)
	cam.look_at(Vector3(0, 0.95, 0))
	var x := 0.0
	for i in 40:      # it settles into the run first
		k.transform = Transform3D(Basis(Vector3.UP, PI), Vector3(x, 0, 0))
		k.firing = 6.0
		k.tick(1.0 / 60.0, 3.6, 0.0)
	for f in 24:
		if f == 2:
			if a.do == "hurt": k.hurt()
			if a.do == "ring": k.ring()
			if a.do == "fall": k.firing = 0.0; k.fall()
		for h in (1 if a.do in ["run", "swerve", "hurt"] else 3) * 2:
			var st := 0.0
			if a.do == "swerve":
				st = 1.0 if f < 10 else (-1.0 if f < 20 else 0.0)
				x += st * 4.0 / 60.0
			k.transform = Transform3D(Basis(Vector3.UP, PI), Vector3(x, 0, 0))
			cam.position.x = x + (0.0 if a.side == "0" else -5.4)
			k.tick(1.0 / 60.0, 3.6 if a.do != "fall" else 0.0, st)
		await process_frame
		await process_frame
		root.get_texture().get_image().save_png("%s_%02d.png" % [a.out, f])
	quit()
