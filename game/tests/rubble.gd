extends SceneTree
## What the rubble on the floor costs: the same pictures drawn with and without it, one after the other.
## xvfb-run godot --path game --rendering-driver opengl3 -s tests/rubble.gd
func _init() -> void: _go.call_deferred()


func _go() -> void:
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
	var with := []
	var without := []
	var script_ := []
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	while t < 104.0:
		if int(t * 60.0) % 5 == 0: Bot.steer(g)
		g.hp = g.S.hp
		g.step(1.0 / 60.0)
		t += 1.0 / 60.0
		var a := Time.get_ticks_usec()
		v.draw(1.0 / 60.0, t * 2.0)
		script_.append((Time.get_ticks_usec() - a) / 1000.0)
		g.events.clear()
		if t > 96.0 and int(t * 60.0) % 8 == 0:
			for on in [true, false]:
				v.litter.visible = on; v.crumbs.visible = on
				RenderingServer.force_draw(false)
				var b := Time.get_ticks_usec()
				RenderingServer.force_draw(false)
				RenderingServer.force_sync()
				root.get_texture().get_image()
				(with if on else without).append((Time.get_ticks_usec() - b) / 1000.0)
			v.litter.visible = true
	with.sort(); without.sort(); script_.sort()
	print("picture with rubble %.1f ms, without %.1f ms (middle of %d, on a computer with no graphics chip)" % [with[with.size() / 2], without[without.size() / 2], with.size()])
	print("drawing script: middle %.2f ms, worst of 1000 %.2f ms, worst %.2f ms" % [script_[script_.size() / 2], script_[script_.size() * 999 / 1000], script_[-1]])
	quit()
