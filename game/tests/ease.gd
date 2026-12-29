extends SceneTree
## Pretends that the phone is far too slow and shows what is left out, step by step. Banners, monsters, marks on the floor and numbers must stay.
## xvfb-run godot --path game --rendering-driver opengl3 -s tests/ease.gd -- out=/tmp/ease
func _init() -> void: _go.call_deferred()


func _go() -> void:
	var out := "/tmp/ease"
	for q in OS.get_cmdline_user_args(): if q.begins_with("out="): out = q.substr(4)
	var main = load("res://main.tscn").instantiate()
	root.add_child(main)
	for i in 8: await process_frame
	main.set_process(false)
	main.save.runs = 9
	main._start()
	var g: Sim = main.sim
	g.rng.seed = 6
	var v: HallView = main.view
	var t := 0.0
	while t < 101.0:
		if int(t * 60.0) % 5 == 0: Bot.steer(g)
		g.hp = g.S.hp
		g.step(1.0 / 60.0)
		t += 1.0 / 60.0
		v.draw(1.0 / 60.0, t * 2.0)
		g.events.clear()
	for n in 6:
		await process_frame
		await process_frame
		RenderingServer.force_draw()
		root.get_texture().get_image().save_png("%s_%d.png" % [out, n])
		print("step %d: %s, rubble %d + %d, shadows %d, triangles %d" % [n, main._eased, v.litter.multimesh.visible_instance_count, v.crumbs.multimesh.visible_instance_count if v.crumbs.visible else 0, v.shade.multimesh.visible_instance_count, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		for i in 130: main._watch_speed(0.017)      # a little over 60 pictures a second is fine
		for i in 70: main._watch_speed(0.030)
		main._slow = 0.0
		main._frames = 0
		v.draw(0.0001, t * 2.0)
	quit()
