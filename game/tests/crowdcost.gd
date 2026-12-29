extends SceneTree
## What drawing the crowd costs in script: godot --headless --path game -s tests/crowdcost.gd
func _init() -> void: _go.call_deferred()


func _go() -> void:
	var main = load("res://main.tscn").instantiate()
	root.add_child(main)
	for i in 8: await process_frame
	main.set_process(false)
	main.save.runs = 9
	main._start()
	var g: Sim = main.sim
	g.rng.seed = 4
	g.hall_no = 4
	g.start_hall("vault")
	main.view.enter_hall()
	var v: HallView = main.view
	var t := 0.0
	var all := []
	var many := 0
	while t < 125.0:
		if int(t * 60.0) % 5 == 0: Bot.steer(g)
		g.hp = g.S.hp
		if g.phase in ["spare", "keep", "shop", "door"]: break
		g.step(1.0 / 60.0)
		t += 1.0 / 60.0
		v.draw(1.0 / 60.0, t * 2.0)
		if g.n >= 60:
			var a := Time.get_ticks_usec()
			v._draw_crowd(0.0)
			all.append(Time.get_ticks_usec() - a)
			many += g.n
	all.sort()
	print("pictures ", all.size(), " monsters ", many / maxi(1, all.size()), " middle ", all[all.size() / 2], " us, each ", snappedf(all[all.size() / 2] / float(many / all.size()), 0.01), ", slowest twentieth ", all[all.size() * 19 / 20], " us")
	quit()
