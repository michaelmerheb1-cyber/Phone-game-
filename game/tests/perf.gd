extends SceneTree
## Script cost of one frame, without a screen: godot --headless --path game -s tests/perf.gd
func _init() -> void: _go.call_deferred()
func _go() -> void:
	for c in [["300 monsters, plain gun", {}], ["300 monsters, huge spread", {"side": 6, "crank": 8, "wild": 4, "triple": 2, "arc": 3, "drill": 1}]]:
		var g := Sim.new(7)
		g.plan = []
		g.hall_no = 3
		g.t = 60.0
		g.runes = c[1]
		g.calc()
		var v := HallView.new()
		root.add_child(v)
		v.watch(g)
		v.fit(Vector2(390, 844))
		var a := 0
		var b := 0
		var worst := 0
		var most := 0
		for f in 600:
			g.hp = g.S.hp
			g.phase = "walk"
			g.t = 60.0
			while g.n < 300:
				if g.spawn(0, randf_range(-3.5, 3.5), randf_range(-50.0, -4.0)) < 0: break
			for i in g.n:
				g.mhp[i] = maxf(g.mhp[i], 60.0) if c[1].is_empty() else g.mhp[i]
				if g.mz[i] > -1.4: g.mz[i] -= 44.0
			var t0 := Time.get_ticks_usec()
			g.step(1.0 / 60.0)
			var t1 := Time.get_ticks_usec()
			v.draw(1.0 / 60.0, f / 28.0)
			g.events.clear()
			var t2 := Time.get_ticks_usec()
			a += t1 - t0
			b += t2 - t1
			worst = maxi(worst, t2 - t0)
			most = maxi(most, g.sn)
		print("%s: rules %.2f ms, drawing script %.2f ms, worst frame %.2f ms, most shots %d, kills %d" % [c[0], a / 600000.0, b / 600000.0, worst / 1000.0, most, g.kills])
		v.queue_free()
	quit()
