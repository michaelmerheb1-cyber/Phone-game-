extends SceneTree
## Close pictures of the dance, one column for each half beat. -- out=/tmp/dance move=0..3
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var g := Sim.new(3)
	g.plan = []
	g.hall_no = 4
	g.t = 90.0
	var v := HallView.new()
	root.add_child(v)
	v.watch(g)
	v.fit(Vector2(root.size))
	var i := 0
	for id in ["cinderling", "cinderling", "cinderling", "censer", "doorman", "raiser", "ramhorn", "powderback"]:
		g.spawn(DB.kind[id], [-1.6, -0.8, 0.0, 0.9, 1.9, 2.9, -2.6, 0.2][i], [-3.0, -3.0, -3.0, -3.2, -3.2, -3.4, -3.6, -6.0][i])
		i += 1
	var strips: Array = []
	for m in 4:
		for f in 5:
			v.draw(0.016, 8.0 * m + 2.0 + f * 0.5 + (0.9 if m == 2 else 0.25))
			v.health.visible = false
			v.hero_root.visible = false
			v.cam.position = Vector3(0.2, 4.2, 4.6)
			v.cam.look_at(Vector3(0.2, 0.9, -3.0))
			v.cam.fov = 50.0
			await process_frame
			await process_frame
			await RenderingServer.frame_post_draw
			strips.append(root.get_texture().get_image())
	var w: int = strips[0].get_width()
	var h: int = strips[0].get_height()
	var out := Image.create(w * 5, h * 4, false, strips[0].get_format())
	for k in strips.size(): out.blit_rect(strips[k], Rect2i(0, 0, w, h), Vector2i(k % 5 * w, k / 5 * h))
	out.save_png("/tmp/dance.png")
	quit()
