extends SceneTree
## Pictures of models from the front, side, back and the game's own angle. -- out=/tmp/look models=04-cinderling,02-bellkeeper
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := {"out": "/tmp/look", "models": "04-cinderling"}
	for s in OS.get_cmdline_user_args(): a[s.get_slice("=", 0)] = s.get_slice("=", 1)
	RenderingServer.set_default_clear_color(Color(0.38, 0.38, 0.38))
	RenderingServer.global_shader_parameter_set("hall_light", Color("#ff8a3a"))
	var cam := Camera3D.new()
	root.add_child(cam)
	for name in a.models.split(","):
		var holder := Node3D.new()
		root.add_child(holder)
		var mat := ShaderMaterial.new()
		mat.shader = load("res://view/hero.gdshader")
		mat.set_shader_parameter("fog_from", 51.0)
		var t := "res://textures/%s.png" % name
		if ResourceLoader.exists(t): mat.set_shader_parameter("skin", load(t))
		var box := AABB()
		var angles := [0.0, PI * 0.5, PI, 0.6, PI + 0.4]
		var p := HallView.parts("res://models/%s.glb" % name)
		for k in p: box = box.merge(p[k][1] * p[k][0].get_aabb())
		var w: float = maxf(box.size.x, box.size.z) * 1.15
		for i in angles.size():
			var n := Node3D.new()
			for k in p:
				var m := MeshInstance3D.new()
				m.mesh = p[k][0]; m.transform = p[k][1]; m.material_override = mat
				n.add_child(m)
			holder.add_child(n)
			n.position.x = (i - 2) * w
			n.rotation.y = -angles[i]
			if i > 2: n.rotation = Vector3(0.6, angles[i], 0)
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		cam.position = Vector3(0, box.get_center().y, 40)
		cam.size = maxf(box.size.y * 1.25, w * 5.0 * root.size.y / root.size.x)
		cam.far = 100
		for i in 3: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s_%s.png" % [a.out, name])
		holder.queue_free()
		await process_frame
	quit()
