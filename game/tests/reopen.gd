extends SceneTree
## Run only with an empty, disposable user data directory.

func _init() -> void:
	run.call_deferred()


func run() -> void:
	var m = load("res://main.tscn").instantiate()
	for path in [m.RUN_FILE, m.SAVE]:
		if FileAccess.file_exists(path) or FileAccess.file_exists(path + ".bak"):
			quit(1)
			return
	root.add_child(m)
	for i in 8: await process_frame
	m.set_process(false)
	m._start()
	for i in 600: m.sim.step(1.0 / 60)
	m._on_exile()
	m._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	assert(m._from == "play")
	var old: Sim = m.sim
	var broken := FileAccess.open(m.RUN_FILE, FileAccess.WRITE)
	broken.store_var({"sim": old.checkpoint()})
	broken.close()
	assert(m._recover() and m.sim.dist == old.dist and m.sim.rng.state == old.rng.state)
	for i in 600:
		m.sim.step(1.0 / 60)
		old.step(1.0 / 60)
	assert(m.sim.mx == old.mx and m.sim.hp == old.hp)
	m.sim.phase = "dead"
	m._between()
	assert(not m._recover())
	var paid := int(m.save.embers)
	assert(paid > 0)
	m._picked("revive", "")
	for path in [m.SAVE, m.RUN_FILE]:
		broken = FileAccess.open(path, FileAccess.WRITE)
		broken.store_8(0)
		broken.close()
	m.save.embers = 0
	m._load()
	assert(m.save.embers == paid and m._recover())
	assert(m.sim.revived and m.sim.safe == 3.0)
	m.sim.phase = "dead"
	m._between()
	assert(m.save.embers == paid and not m._recover())
	# Saving the correct simulation is insufficient if the model stays hidden.
	for hall in DB.hall:
		m._start()
		m.sim.start_hall(hall)
		m.sim.plan.clear()
		m.sim._start_boss()
		m.sim.events.clear()
		m._checkpoint()
		assert(m._recover())
		m._picked("resume", "")
		for i in 30: m._process(1.0 / 60)
		assert(m.view.boss.is_visible_in_tree() and m.view.boss.who == DB.hall[hall].boss)
		assert(m.view.boss.frame >= 0 and m.view._cam_mode == 2.0)
		m.sim._boss_down()
		m.sim.events.clear()
		m._checkpoint()
		assert(m._recover())
		m.view.draw(1.0 / 60, 0.0)
		assert(m.view.boss.visible and m.view.boss.clip == "die")
	m.queue_free()
	await create_timer(0.6).timeout
	print("PASS reopen, focus, interrupted writes, revive, single payout and six visible bosses")
	quit()
