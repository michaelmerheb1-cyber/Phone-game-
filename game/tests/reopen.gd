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
	# A malformed recovery copy must never replace both good profile files.
	assert(m._valid_profile({"keeper": "bell"}))
	for bad in [{"floors": -1}, {"floors": DB.tower.size() + 1}, {"embers": 0.5}, {"ranks": {"bell": "bad"}},
			{"music_level": 200}, {"effects_level": 300}, {"vows": ["dark", "dark"]},
			{"vows": ["missing"]}, {"marks": {"toll": []}}]:
		var profile: Dictionary = m.save.duplicate(true)
		profile.merge(bad, true)
		assert(not m._valid_profile(profile))
	assert(not m._valid_run({"sim": {}, "deeds": []}))
	var example := Sim.new(56)
	for bad in [{"keeper": "missing"}, {"S": {}}, {"hall_no": 0}, {"hp": NAN},
			{"runes": {"missing": 1}}, {"gates": [{}]}, {"phase": "door", "doors": []},
			{"phase": "shop", "offers": [{}]}, {"t": INF}, {"perks": {"keeper": "invalid"}}]:
		var record := example.checkpoint()
		record.merge(bad, true)
		assert(not Sim.new().restore(record))
	assert(m.tower.visible and not m.view.hero.visible)
	m.view.ease_off()
	m.view.ease_off()
	m.view.home(null)
	assert(not m.tower.visible and m.view.hero.visible)
	assert(not m.view.crumbs.visible and not m.view._moth.visible)
	for crowd in m.view.crowds.values():
		assert(not crowd.near.visible and not crowd.far.visible and not crowd.ghost.visible)
	for batch in [m.view.halo, m.view.shade, m.view.flash, m.view.bits, m.view.litter]:
		assert(batch.visible)
	m.view.home(m.tower)
	m.view.restore_detail()
	assert(not m.view.crumbs.visible)
	comfort(m)
	insets(m)
	inspect_stats(m)
	market(m)
	carrier_labels(m)
	boss_count_in(m)
	burst_reports(m)
	burst_visibility(m)
	shot_density(m)
	m._start()
	var ports: Array = []
	var capture := func(key, amount):
		if key == "spread": ports.append(amount)
	m.view.heard.connect(capture)
	m.sim._volley(1, 1, 0)
	m.view._events()
	assert(ports.is_empty())
	m.sim._volley(1, 1, 4)
	m.sim._volley(1, 1, 2, false)
	m.view._events()
	m.view._events()
	assert(ports == [4.0] and m.sim.fired_pairs == 0)
	m.view.heard.disconnect(capture)
	shot_launch(m)
	boss_aim(m)
	late_floor(m)
	lessons_and_lanes(m)
	compare_banners(m)
	spread_marks(m)
	offer_feedback(m)
	full_crowd(m)
	crowd_order(m)
	interrupted_steering(m)
	crossing_recovery(m)
	m._start()
	banner_layout(m)
	m._process(1.0 / 60.0)
	var first: Dictionary = m.sim.gates[0]
	assert(first.z < -38 and Sim.offer_alpha(first) == 1.0)
	assert(m.die_b.visible and not m.exile_b.visible)
	var dice: int = m.sim.dice
	m.sim.bell = 1.0
	for pressed in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = m.die_b.get_global_rect().get_center()
		e.pressed = pressed
		root.push_input(e, true)
	assert(m.sim.dice == dice - 1 and m.sim.bell == 1.0 and m.drag == -1)
	tap_precision(m)
	bell_input(m)
	count_in(m)
	m.view.ease_off()
	for pool in [m.view.litter, m.view.crumbs]:
		assert(pool._size > 0 and pool._size == pool.multimesh.instance_count)
		pool.clear()
		pool.add(Vector3.RIGHT, Vector3.UP, Vector3.BACK, Vector3.ZERO)
		assert(pool.multimesh.visible_instance_count == 1)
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
	assert(m.sim.compact_checkpoint() == old.compact_checkpoint())
	m._checkpoint()
	var stale := FileAccess.get_file_as_bytes(m.RUN_FILE)
	m.sim.phase = "dead"
	m._between()
	assert(not m._recover())
	# A crash between profile commit and checkpoint cleanup can leave
	# either copy on disk. A subsequent revive still has to work.
	assert(m._replace_file(m.RUN_FILE + ".bak", stale))
	m._load()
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
	stale = FileAccess.get_file_as_bytes(m.RUN_FILE + ".bak")
	m.sim.phase = "dead"
	m._between()
	assert(m.save.embers == paid and not m._recover())
	assert(m._replace_file(m.RUN_FILE, stale))
	m._load()
	assert(not m._recover())
	# Saving the correct simulation is insufficient if the model stays hidden.
	for hall in DB.hall:
		m._start()
		m.sim.start_hall(hall)
		m.sim.plan.clear()
		m.sim._start_boss()
		m.sim.hp = 237.0
		m.sim.gold = 987.0
		m.sim.events.clear()
		m._checkpoint()
		assert(m._recover())
		assert(m.hud._hp == 237.0 / m.sim.S.hp and m.hud._gold == 987.0)
		m._picked("resume", "")
		var fight: float = m.sim.fight
		for i in 30: m._process(1.0 / 60)
		assert(m.sim.fight == fight and m.hud.count_in > 0.0)
		assert(m.view.boss.is_visible_in_tree() and m.view.boss.who == DB.hall[hall].boss)
		assert(m.view.boss.frame >= 0 and m.view._cam_mode == 2.0)
		m.sim._boss_down()
		m.sim.events.clear()
		m._checkpoint()
		assert(m._recover())
		m.view.draw(1.0 / 60, 0.0)
		assert(m.view.boss.visible and m.view.boss.clip == "die")
	m._start()
	m._on_pause()
	for q in DB.items: m.sim.items[q.id] = 1
	for q in DB.runes: m.sim.runes[q.id] = 2
	for q in DB.evolves: m.sim.evolved[q.id] = true
	for q in DB.gems: m.sim.gems[q.id] = 1
	m.sim.rune_gems["drill"] = true
	m.sim.runes.erase("drill")
	m.sim.calc()
	m._picked("inventory", "")
	assert(m.screens._name == "What I carry" and m.state == "pause")
	var back: Button = m.screens.get_child(-1)
	assert(back.text == "Back" and back.get_parent() == m.screens)
	back.pressed.emit()
	assert(m.screens._name == "pause")
	m._start()
	m._on_pause()
	var balance := int(m.save.embers)
	m._picked("quit", "")
	assert(m.sim.hp > 0 and not m.sim.revived)
	m._picked("ask_quit", "")
	assert(m.state == "pause" and m.screens._name == "confirm_quit")
	m._picked("cancel_quit", "")
	assert(m.screens._name == "pause" and m.save.embers == balance)
	m._picked("ask_quit", "")
	assert(m._recover() and m.screens._name == "pause" and not m.sim.revived)
	m._picked("ask_quit", "")
	m._picked("quit", "")
	assert(m.sim.phase == "dead" and m.sim.revived and not m._recover())
	assert(m.screens._name == "dead" and m.gain == 0)
	m._picked("quit", "")
	assert(m.save.embers == balance)
	m._picked("play", "")
	m.sim.t = m.sim.length / 4.0
	m._on_pause()
	m._picked("ask_quit", "")
	m._picked("quit", "")
	assert(m.gain == 7)
	# A revived legacy run already received three embers at the door.
	m._start()
	m.sim.revived = true
	m._run_of = m.sim
	m._banked = 3
	m._checkpoint()
	assert(m._recover())
	m._picked("ask_quit", "")
	m._picked("quit", "")
	assert(m.gain == 3 and m.save.embers == balance + 7)
	m._picked("quit", "")
	assert(m.save.embers == balance + 7)
	tower_spending(m)
	await fall_and_revive(m)
	deed_rewards(m)
	picture_reset(m)
	m.queue_free()
	await create_timer(0.6).timeout
	print("PASS reopen, focus, interrupted writes, revive, single payout and six visible bosses")
	quit()


func inspect_stats(m: Node) -> void:
	m._start()
	m.sim.gates.clear()
	m.sim._gate("gem", 12.0)
	var pair: Dictionary = m.sim.gates.back()
	pair.l = "armor"
	pair.r = "spread"
	var grid: GridContainer = m.screens._gun_table(m.sim.volley_stats(), 1, m.screens._visible_gem())
	assert(grid.get_child(8).text == "Left" and grid.get_child(12).text == "Right")
	assert(grid.get_child(11).text == "42.4" and grid.get_child(15).text == "84.8")
	grid.free()
	pair.used = true
	assert(m.screens._visible_gem().is_empty())
	m.sim.gates.clear()
	var stacked := Sim.new(17)
	stacked.gems.spread = 4
	stacked.add_rune("fbarrels")
	stacked.add_rune("crank", 10)
	stacked.add_rune("triple", 2)
	stacked.flare_on = 5.0
	stacked.x = 2.65
	stacked._gate("gem", 12.0)
	var fan: Dictionary = stacked.gates.back()
	fan.l = "armor"
	fan.r = "spread"
	m.screens.sim = stacked
	var panel := VBoxContainer.new()
	m.screens._spread_panel(panel, stacked.side_pairs(), stacked.volley_stats())
	var projected: String = panel.get_child(0).get_child(10).text
	assert(projected != "%.1f" % stacked.volley_stats(1).side)
	assert(panel.get_child(1).text.begins_with("Right lane"))
	assert(panel.get_child(2).text.contains("8 to 10"))
	assert(panel.get_child(3).get_child_count() == 2)
	stacked._take(fan)
	stacked._gun(0.0)
	assert(stacked.side_shots() == 12 and projected == "%.1f" % stacked.sd[stacked.sn - 1])
	stacked.flare_on = 0.0
	assert(stacked.side_shots() == 10)
	panel.free()
	var sample := Sim.new(18)
	m.screens.sim = sample
	for id in DB.rune:
		sample.runes.clear()
		sample.add_rune(id, 3)
		var detail: String = m.screens._rune_detail(id)
		assert(not detail.is_empty() and detail != DB.rune[id].text)
		match id:
			"triple": assert(detail.begins_with("6 extra volleys"))
			"hot": assert(detail.begins_with("×5.8"))
			"side": assert(detail.begins_with("6 side shots"))
			"shadow": assert(detail.contains("99%"))
			"doors": assert(detail.contains("66%"))
	m.screens.sim = m.sim
	m.sim.add_gem("spread")
	m.sim.add_gem("spread")
	m.sim.bell = 1.0
	m._fit()
	var strip: Rect2 = m.hud.stats_rect()
	assert(m.hud._stat_plate.visible and m.hud._stat_plate.position == strip.position)
	m.hud.low += 20.0
	assert(m.hud._stat_plate.position == strip.position + Vector2.UP * 20)
	m.hud.low -= 20.0
	var names := ["Base damage", "Fire rate", "Armor", "Side shots", "Health"]
	assert(m.hud.stat_at(m.hud.health_center() + Vector2.RIGHT * 39) == -1)
	for i in names.size():
		var touch := InputEventScreenTouch.new()
		touch.position = m.hud.health_center() if i == Hud.HEALTH_STAT else strip.position + Vector2(15, 16 + i * 26)
		assert(m.hud.stat_at(touch.position) == i)
		for pressed in [true, false]:
			touch.pressed = pressed
			root.push_input(touch, true)
		assert(m.state == "pause" and m.sim.bell == 1.0)
		var row: Node = m.screens._col.get_child(2)
		assert(row.get_child(0).get_child(0).get_child(0).text == names[i])
		if i == 2:
			assert(row.get_child(0).get_child(1).text.contains("100 taken now   •   85 after pickup"))
		if i == Hud.HEALTH_STAT:
			assert(row.get_child(0).get_child(1).text.contains("adds 25 to current and max HP"))
			var trial := Sim.new(42)
			trial.hp = 450
			trial.add_gem("healing")
			trial.add_rune("glass")
			trial.phase = "boss"
			m.screens.sim = trial
			m.screens.inventory(true, "", Hud.HEALTH_STAT)
			var preview: String = m.screens._col.get_child(2).get_child(0).get_child(1).text
			trial.add_gem("healing")
			assert(preview.contains("%d / %d HP" % [trial.hp, trial.S.hp]) and preview.contains("1.05 HP/s"))
			trial.items = {"trade_skin": 1, "quiet": 1, "ash": 1}
			trial.calc()
			trial.bell = 0.5
			trial.flare_on = 3.0
			m.screens.inventory(true, "", 2)
			var armor_text: String = m.screens._col.get_child(2).get_child(0).get_child(1).text
			assert(armor_text.contains("+7.5 armor +7.5 damage") and armor_text.contains("+40 while") and armor_text.contains("+50 from"))
			assert(armor_text.contains("10 taken now   •   10 after pickup"))
			assert(m.screens._live_stats().ends_with("volleys/s"))
			trial.add_rune("triple")
			assert(m.screens._live_stats().ends_with("triggers/s"))
			m.screens.sim = m.sim
		if i == 1:
			assert(row.get_child(0).get_child(1).text.contains("6% of base speed"))
			m.sim.banners = 12
			for id in ["rate", "wild_rate", "g_rate"]: m.sim.add_gem(id)
			m.screens.inventory(true, "", 1)
			var details: String = m.screens._col.get_child(2).get_child(0).get_child(1).text
			assert(details.contains("2% of base speed") and details.contains("72% from crossing 12 banners") and details.contains("+45% from rate gems"))
		m.screens._footer.pressed.emit()
	var start := InputEventScreenTouch.new()
	start.position = strip.get_center()
	start.pressed = true
	root.push_input(start, true)
	var steer := InputEventScreenDrag.new()
	steer.relative = Vector2(-23, 0)
	steer.position = start.position + steer.relative
	m.sim.tx = 0
	root.push_input(steer, true)
	start.pressed = false
	start.position = steer.position
	root.push_input(start, true)
	assert(m.state == "play" and m.sim.tx < 0 and m.drag == -1 and m.sim.bell == 1.0)
	assert(m.hud.count_in == 0.0)
	for pressed in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = strip.get_center()
		e.pressed = pressed
		root.push_input(e, true)
	assert(m.state == "pause" and m.screens._name == "Run stats")
	assert(m.sim.bell == 1.0 and m.drag == -1 and m.sim.side_pairs() == 2)
	assert(m.sim.side_shots() == 4)
	assert(HallView.gate_info("gem", "spread", m.sim.spread_full()).sign[0] == "+2")
	for i in 7: m.sim.add_gem("spread")
	assert(m.sim.side_pairs() == 9 and m.sim.side_shots() == 12)
	assert(HallView.gate_info("gem", "spread", m.sim.spread_full()).sign[1] == "spread rank")
	m.screens._footer.pressed.emit()
	assert(m.state == "play" and m.hud.count_in == 1.5)
	m.sim.add_rune("crank", 2)
	var icon := InputEventScreenTouch.new()
	icon.position = Vector2(m.hud.size.x - 25, m.hud.top + 86)
	assert(m.hud.rune_at(icon.position) == "crank")
	var slide := InputEventScreenDrag.new()
	slide.relative = Vector2(-24, 0)
	slide.position = icon.position + slide.relative
	m.sim.tx = 0.0
	icon.pressed = true
	m._input(icon)
	m._input(slide)
	icon.pressed = false
	m._input(icon)
	assert(m.state == "play" and m.sim.tx < 0 and m.sim.bell == 1.0)
	for pressed in [true, false]:
		icon.pressed = pressed
		m._input(icon)
	assert(m.state == "pause" and m.screens._name == "Run stats")
	assert(m.sim.bell == 1.0 and m.drag == -1)
	m.screens._footer.pressed.emit()
	assert(m.state == "play")
	for id in DB.rune.keys().slice(0, 12): m.sim.add_rune(id, 2)
	m.hud.tick(0.01)
	assert(m.hud._badges.visible and m.hud._pulse_until > m.hud.clock)
	m.hud.tick(0.8)
	assert(m.hud._pulse_until < 0)
	var count: int = m.hud.visible_runes()
	assert(count > 0 and count <= 9)
	icon.position.y += count * m.hud._rank_stride()
	assert(m.hud.rune_at(icon.position) == "" and m.hud.more_runes_at(icon.position))
	slide.position = icon.position + slide.relative
	m.sim.tx = 0.0
	icon.pressed = true
	m._input(icon)
	m._input(slide)
	icon.pressed = false
	m._input(icon)
	assert(m.state == "play" and m.sim.tx < 0 and m.sim.bell == 1.0)
	for pressed in [true, false]:
		icon.pressed = pressed
		m._input(icon)
	assert(m.state == "pause" and m.screens._name == "More runes")
	assert(m.sim.bell == 1.0 and m.drag == -1)
	var hidden: Array = m.sim.runes.keys().slice(count)
	assert(m.screens._col.get_child_count() == hidden.size() + 2)
	for i in hidden.size():
		var line: Node = m.screens._col.get_child(i + 2)
		assert(line.get_child(0).info == DB.rune[hidden[i]])
		var card: Node = line.get_child(1)
		assert(card.get_child(0).get_child(0).get_child(0).text == DB.rune[hidden[i]].name)
	m.screens._footer.pressed.emit()
	assert(m.state == "play" and m.hud.count_in > 0.0)
	m.sim.phase = "boss"
	m.hud.tick(0.0)
	assert(not m.hud._badges.visible and not m.hud.more_runes_at(icon.position))


func market(m: Node) -> void:
	m._start()
	m.sim._start_boss()
	m.sim._boss_down()
	m.sim.events.clear()
	m.sim.phase = "spare"
	m.sim.add_rune("drill")
	m.sim.gold = 5000
	m._between()
	for i in 2: m._picked("spare", "1")
	assert(m.state == "menu" and not m.bell_b.visible)
	assert(m.sim.wicks == 1 and m._recover() and m.screens._name == "keep")
	m._picked("keep", "drill")
	assert(m.state == "menu" and not m.bell_b.visible)
	var rng_state: int = m.sim.rng.state
	m._picked("keep", "drill")
	assert(m.sim.rng.state == rng_state)
	m._process(1.0 / 60)
	assert(m.screens._name == "runes")
	var star: String = m.sim.deck[0]
	m._picked("favor", star)
	assert(m._recover() and m.screens._name == "runes" and m.sim.favorite == star)
	m._picked("runes_done", "shop")
	assert(m._recover() and m.screens._name == "shop")
	# Fractional gold must never round up to the price of a disabled gem.
	var gem: Dictionary = m.sim.offers.back()
	assert(gem.kind == "gem" and gem.price >= 1000)
	m.sim.gold = gem.price - 0.1
	m.screens.shop()
	var column: VBoxContainer = m.screens._col
	var card: Button = column.get_child(3 + m.sim.offers.size() - 1)
	assert(column.get_child(1).text.begins_with("%d gold" % (gem.price - 1)))
	assert(card.disabled and card.get_child(0).get_child(-1).text == str(gem.price))
	m.sim.gold = gem.price
	m.screens.shop()
	assert(not m.screens._col.get_child(3 + m.sim.offers.size() - 1).disabled)
	m.sim.gold = 5000
	m._picked("buy", "-1")
	m._picked("buy", "0")
	var balance: float = m.sim.gold
	m._picked("buy", "0")
	assert(m._recover() and m.sim.gold == balance and m.sim.offers[0].sold)
	var dice: int = m.sim.dice
	m._picked("restock", "")
	var stock: Array = m.sim.offers.duplicate(true)
	assert(m._recover() and m.sim.dice == dice - 1 and m.sim.offers == stock)
	m._picked("leave", "")
	assert(m.state == "menu" and not m.bell_b.visible)
	assert(m._recover() and m.screens._name == "door")
	m._picked("door", "belfry")
	assert(m.sim.hall_no == 1)
	var door: String = m.sim.doors[0]
	m.sim.ev("won")
	m.hud.tell("Left over")
	for i in 2: m._picked("door", door)
	m.sim.bell = 1.0
	m._ring(0.0)
	m._process(1.0 / 60)
	assert(m.view._wave.y > 0.0 and m.view._boss_t < 0.0)
	assert(m.hud.toast_t <= 0.0 and m.hud.note == "Hall 2")
	assert(m._recover() and m.sim.hall_no == 2 and m.sim.hall_id == door)

	# The story has ended. Even a repeat Belfry now offers a real choice.
	for spare in ["0", "1"]:
		m._start()
		var run: Sim = m.sim
		run.endless = true
		run.hall_no = 7
		run.wins = 6
		run.wicks = 5
		run.vows = ["full", "dark"]
		run.start_hall("belfry")
		run._start_boss()
		run._boss_down()
		run.won_t = 3.3
		run.step(1.0 / 60)
		m._between()
		assert(m.screens._name == "spare")
		var before := run.earned()
		var money := run.gold
		var details: String = m.screens._col.get_child(3).text
		assert("9 extra embers" in details and "1750 gold" in m.screens._col.get_child(5).text)
		for i in 2: m._picked("spare", spare)
		assert(m._recover() and m.screens._name == "keep" and m.sim.wicks == 5)
		assert(m.sim.earned() == before + (9 if spare == "1" else 0))
		assert(m.sim.gold == money + (1750 if spare == "0" else 0))


func carrier_labels(m: Node) -> void:
	m._start()
	var sim: Sim = m.sim
	sim.gates.clear()
	sim.plan.clear()
	m.hud.say("", "Drag to steer", 8.0)
	for kind in [DB.kind.mender, DB.kind.plater, DB.kind.smith, DB.kind.crankman, DB.kind.ringer]:
		sim.n = 0
		sim.spawn(kind, -1.6, -15.0)
		m._process(1.0 / 60)
		var icon: Sprite3D = m.view._box[0]
		var gift: String = DB.monsters[kind].gift
		assert(icon.visible and icon.frame == HallView.SIGNS[gift])
		assert(icon.get_child(0).visible and icon.get_child(0).text == DB.gem[gift].name)
	for side in [-1.0, 1.0]:
		sim.n = 0
		sim.spawn(DB.kind.crankman, -1.6 * side, -20.0)
		sim.spawn(DB.kind.ringer, 0.8 * side, -20.1)
		m._process(1.0 / 60)
		var rects: Array[Rect2] = []
		for i in 2:
			var icon: Sprite3D = m.view._box[i]
			var label: Label3D = icon.get_child(0)
			assert(icon.visible and label.visible)
			var center: Vector2 = m.view.cam.unproject_position(label.global_position)
			var unit: float = m.view.cam.unproject_position(label.global_position + Vector3.RIGHT).x - center.x
			var width: float = label.get_meta("width") * label.pixel_size * icon.scale.x * unit
			rects.append(Rect2(center.x - width / 2, 0, width, 1))
		assert(not rects[0].intersects(rects[1]))
	sim.n = 0
	m.hud.floats.clear()
	sim.items = {"glass_bones": 1, "trade_skin": 1}
	sim.calc()
	sim._gift("g_health", 0, -5)
	sim._gift("g_health", 0, -6)
	sim._gift("g_armor", 0, -7)
	m._process(1.0 / 60)
	var labels := {}
	for q in m.hud.floats: labels[q[0]] = true
	assert(labels.has("+13 health  x2") and labels.has("+5 armor") and labels.has("+7.25 damage"))
	assert(m.hud.floats.size() == 3)


# Check the actual sampled poses sent to the near and far meshes. The
# simulation can swap an enemy to any slot when its neighbour dies.
func crowd_order(m: Node) -> void:
	for reverse in [false, true]:
		m._start()
		var sim: Sim = m.sim
		var view: HallView = m.view
		sim.phase = "rush"
		sim.hot = 1.0
		sim.n = 0
		for k in 4:
			var rank := 3 - k if reverse else k
			var i := sim.spawn(DB.kind.cinderling, rank - 1.0, -20.0 if rank == 3 else -8.0)
			if rank == 1: sim.mstun[i] = 1.0
			if rank == 2: sim.mage[i] = 0.1
		view._show = 1.6
		view.draw(1.0 / 60, 32.5)
		var crowd: HallView.Crowd = view.kinds[DB.kind.cinderling][0]
		var seen := {}
		for batch in [[crowd.near, crowd.nb], [crowd.far, crowd.fb]]:
			assert(batch[0].visible)
			for j in batch[0].multimesh.visible_instance_count:
				var offset: int = j * 20
				var rank := roundi(batch[1][offset + 3]) + 1
				var action: String = ["star", "stun", "rise", "sway"][rank]
				var clip: Array = crowd.model.clip[action]
				for frame in [batch[1][offset + 16], batch[1][offset + 17]]:
					assert(frame >= clip[0] and frame < clip[0] + clip[1])
				assert((batch[1][offset + 4] > 0) == (rank == 0 or rank == 3))
				seen[rank] = true
		assert(seen.size() == 4)
		# Once the translucent pool fills, the next overlapping body uses
		# the opaque mesh with exactly the same pose, tint and transform.
		for i in HallView.Crowd.GHOSTS + 1:
			crowd.add(HallView.Crowd.hero_x, 0.7, 0.1, 1.12, 0.32, 7, 8, 0.34, 0.33, Color(0.1, 0.6, 0.8), 1.4)
		assert(crowd.nn == 1 and crowd.gn == HallView.Crowd.GHOSTS)
		for i in crowd.gn:
			assert(crowd.gb.slice(i * 20, i * 20 + 20) == crowd.nb.slice(0, 20))
		crowd.done()
		assert(crowd.ghost.visible and crowd.near.visible)
		crowd.done()
		assert(not crowd.ghost.visible and not crowd.near.visible)


func full_crowd(m: Node) -> void:
	m._start()
	var sim: Sim = m.sim
	sim.n = 0
	for i in Sim.MAX_M:
		assert(sim.spawn(DB.kind.cinderling, (i % 9 - 4) * 0.8, -2.0 - floorf(i / 9.0) * 1.1) == i)
	for i in Sim.MAX_S:
		sim._shot((i % 9 - 4) * 0.7, 0.0, 10.0, 0.2, 0, Sim.HIT_SHOT, 1.0, 0.0, 0.0, -2.0 - floorf(i / 9.0) * 0.4)
	m.view.draw(1.0 / 60, 1.0)
	assert(m.view.shade.multimesh.visible_instance_count == Sim.MAX_M + 3)
	assert(m.view.shots.multimesh.visible_instance_count == Sim.MAX_S)
	sim.n = 0
	sim.sn = 0
	m.view.draw(1.0 / 60, 1.0)
	assert(m.view.shade.multimesh.visible_instance_count == 3 and not m.view.shots.visible)


func touch(m: Node, index: int, pressed: bool, canceled := false) -> void:
	var e := InputEventScreenTouch.new()
	e.index = index
	e.position = Vector2(150, 400)
	e.pressed = pressed
	e.canceled = canceled
	m._input(e)


func interrupted_steering(m: Node) -> void:
	for mode in ["focus", "hide", "restore", "cancel", "release", "second"]:
		m._start()
		var s: Sim = m.sim
		s.plan.clear()
		s.n = 0
		s.gates.clear()
		s._gate("gem", s.dist + 1.15)
		s.gates[0].l = "armor"
		s.gates[0].r = "damage"
		s.x = -1.6
		s.tx = s.x
		touch(m, 1, true)
		var move := InputEventScreenDrag.new()
		move.index = 1
		move.relative = Vector2(190, 0)
		move.position = Vector2(340, 400)
		m._input(move)
		for i in 4: m._process(1.0 / 60)
		var held := s.x
		assert(s.side() == 0 and s.tx > 0 and s._vx > 0)
		match mode:
			"focus": m._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
			"hide": m._web_hidden([])
			"restore":
				m._checkpoint()
				assert(m._recover())
				s = m.sim
			"second":
				touch(m, 2, true)
				touch(m, 2, false, true)
				assert(m.drag == 1)
				touch(m, 1, false)
			_: touch(m, 1, false, mode == "cancel")
		if mode in ["focus", "hide", "restore"]:
			assert(m.state == "pause" and m.drag == -1)
			m._picked("resume", "")
			for i in 90: m._process(1.0 / 60)
		for i in 15: m._process(1.0 / 60)
		if mode in ["second", "release"]:
			assert(s.side() == 1 and s.gems.has("damage"))
		else:
			assert(s.x == held and s.tx == held and s.gems.has("armor"))


func tap_precision(m: Node) -> void:
	# A slight wobble on a bell tap must not walk into the other banner.
	var sim: Sim = m.sim
	var start := sim.tx
	sim.tx = -Sim.BODY - 0.01
	sim.bell = 1.0
	m.hud.count_in = 1.5
	touch(m, 1, true)
	var move := InputEventScreenDrag.new()
	move.index = 1
	move.relative = Vector2(4, 0)
	move.position = Vector2(154, 400)
	m._input(move)
	assert(sim.tx == -Sim.BODY - 0.01 and m.hud.count_in == 1.5)
	touch(m, 1, false)
	assert(sim.bell == 0.0 and m.hud.count_in == 0)
	# The first committed drag includes the pixels held during the tap.
	sim.tx = 0.0
	sim.bell = 1.0
	touch(m, 1, true)
	m._input(move)
	move.position.x += 4
	m._input(move)
	var w := minf(root.get_visible_rect().size.x, 460)
	assert(is_equal_approx(sim.tx, 8 * Sim.HALF * 2 / (w * 0.62)))
	touch(m, 1, false)
	assert(sim.bell == 1.0 and m.drag == -1)
	sim.bell = 0.0
	sim.tx = 0.0
	touch(m, 1, true)
	move.relative = Vector2(1, 0)
	move.position = Vector2(151, 400)
	m._input(move)
	assert(sim.tx > 0)
	touch(m, 1, false)
	sim.tx = start


func bell_input(m: Node) -> void:
	for fps in [120, 60, 30, 20]:
		for i in fps:
			m._process(1.0 / fps)
			assert(m.hud.beat == m.sim.beat_now)
	m.sim.bell = 1.0
	touch(m, 1, true)
	for dx in [50, -50]:
		var move := InputEventScreenDrag.new()
		move.index = 1
		move.relative = Vector2(dx, 0)
		move.position = Vector2(200 if dx > 0 else 150, 400)
		m._input(move)
	touch(m, 1, false)
	assert(m.sim.bell == 1.0 and m.drag == -1)
	touch(m, 1, true)
	touch(m, 1, false, true)
	assert(m.sim.bell == 1.0 and m._down.is_empty())
	# These presses set the visual clock explicitly. Freeze the live
	# mixer so a real callback cannot override the synthetic beat.
	var track: AudioStreamPlayer = m.audio._songs.get(m.audio._cue)
	var resume := track != null and track.playing
	var position := track.get_playback_position() if resume else 0.0
	if resume: track.stop()
	# A second finger taps on the beat while the first keeps steering.
	touch(m, 1, true)
	m.audio.beat = 10.0
	touch(m, 2, true)
	m.audio.beat = 10.34
	touch(m, 2, false)
	assert(m.sim.rung == "perfect" and m.sim.bell == 0.0 and m.drag == 1)
	assert(m.sim.beat_now == m.audio.beat)
	touch(m, 1, false, true)
	m.sim.bell = 1.0
	touch(m, 1, true)
	m.audio.beat = 11.0
	touch(m, 1, false)
	assert(m.sim.rung == "weak")
	m.sim.bell = 1.0
	touch(m, 1, true)
	m._on_pause()
	assert(m._down.is_empty() and m.drag == -1)
	if resume: track.play(position)


func boss_count_in(m: Node) -> void:
	m._start()
	var s: Sim = m.sim
	s.plan.clear()
	s._start_boss()
	s.boss_t = 0
	s.boss_crowd = 10
	s.beat_now = 8.25
	s.step(1.0 / 60)
	s.events.clear()
	assert(s.boss_wind > 0 and not s.zones.is_empty())
	var warning: float = s.zones[0].t
	m._on_pause()
	assert(m._recover())
	s = m.sim
	assert(m._warning_phase == 0.25)
	m.audio.begin()
	m.audio.cue("boss")
	m.audio._songs.boss.stop()
	m.audio.beat = 10.62
	m._resume()
	m._process(0.03)
	m._on_pause()
	assert(m._warning_phase == 0.25)
	m._resume()
	var elapsed := 0.0
	for frame in 120:
		var dt: float = [0.017, 0.021, 0.043, 0.033][frame % 4]
		var prior: float = m.hud.count_in
		m._process(dt)
		elapsed += dt
		assert(m.hud.count_in <= prior and s.zones[0].t == warning)
		if m.hud.count_in == 0: break
	assert(m.hud.count_in == 0 and elapsed >= 1.2 and elapsed < 1.82)
	assert(absf(wrapf(m.audio.beat - 0.25, -0.5, 0.5)) < 0.09)
	m._process(0.02)
	assert(m._warning_phase < 0 and s.zones[0].t < warning)
	m._on_pause()
	m._resume()
	s.bell = 1
	m._ring(12.0)
	assert(m.hud.count_in == 0 and s.rung == "perfect" and s.zones.is_empty())
	m._discard_run()


func count_in(m: Node) -> void:
	m.hud.lesson = 1
	m.hud.say("", Hud.HINTS[0], 2.0)
	m._checkpoint()
	m.hud.note_t = 0
	assert(m._recover() and m.hud.lesson == 1 and m.hud.note_small == Hud.HINTS[0])
	var original = m.sim
	m._start_test()
	assert(m.pause_b.visible and m.pause_b.text == "×")
	m.pause_b.button_down.emit()
	assert(m.sim == original and m.state == "pause" and m.pause_b.text == "II")
	assert(m.hud.lesson == 1 and m.hud.note_small == Hud.HINTS[0])
	m._process(0.1)
	assert(m.hud.note_t == 2.0 and m._hall_ready)
	var pose: float = m.view.beat
	var camera: Transform3D = m.view.cam.transform
	m._process(0.1)
	assert(m.view.beat == pose and m.view.cam.transform == camera)
	m._fit()
	assert(not m._hall_ready)
	m._process(0.1)
	assert(m._hall_ready and m.view.beat == pose)
	m._picked("resume", "")
	var start: float = m.sim.time
	var frames: int = m._frames
	for i in 90:
		m._process(1.0 / 60.0)
		assert(m.view.beat == pose and m._frames == frames)
		assert(m.hud.beat == m.audio.beat and m.sim.beat_now == m.audio.beat)
	assert(m.hud.count_in == 0.0 and m.hud.note_t == 2.0 and m.sim.time == start)
	m._process(1.0 / 60.0)
	assert(m.sim.time > start and m.hud.note_t < 2.0 and m.view.beat == m.audio.beat)
	m.sim.bell = 1.0
	m._on_exile()
	m._picked("runes_done", "play")
	assert(m.hud.count_in > 0 and m.state == "play")
	touch(m, 1, true)
	var move := InputEventScreenDrag.new()
	move.index = 1
	move.position = Vector2(240, 400)
	move.relative = Vector2(90, 0)
	m._input(move)
	touch(m, 1, false)
	assert(m.hud.count_in == 0 and m.sim.tx > m.sim.x and m.sim.bell == 1)
	m._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	m._picked("resume", "")
	m._process(0.1)
	m._notification(Node.NOTIFICATION_APPLICATION_PAUSED)
	assert(m.state == "pause")
	m._picked("resume", "")
	assert(m.hud.count_in == 1.5)
	m._ring(0.0)
	assert(m.hud.count_in == 0 and m.sim.rung == "perfect" and m.sim.bell == 0)


func banner_layout(m) -> void:
	var w := Hud.card_width(390)
	for rune in DB.runes:
		var title: String = rune.name + " ×12"
		var fs: int = m.hud._card_size(Kit.TITLE, title, w - 10, 18)
		assert(fs >= 14 and Kit.TITLE.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x <= w - 10)
		assert(m.hud._wrap(rune.text, 15, w - 10).size() <= 3)
	for evolution in DB.evolves:
		assert(m.hud._card_size(Kit.TEXT, evolution.name, w - 22, 15) >= 14)
	var first: Rect2 = m.die_b.get_global_rect()
	var second: Rect2 = m.exile_b.get_global_rect()
	assert(first.size.x == Hud.card_width(m.hud.size.x) and first.size == second.size)
	assert(first.end.x + Hud.CARD_GAP == second.position.x)
	assert(second.end.x < m.bell_b.position.x)
	m.die_b.visible = true
	m.exile_b.visible = true
	for button in [first, second]:
		for point in [button.position + Vector2.ONE, button.end - Vector2.ONE]:
			assert(m._on_button(point))
			var event := InputEventScreenTouch.new()
			event.position = point
			event.pressed = true
			m._input(event)
			assert(m.drag == -1 and m._down.is_empty())
	m.die_b.visible = false
	m.exile_b.visible = false


func comfort(m: Node) -> void:
	assert(not m.view.calm and not m.view.hide_damage)
	m._picked("sound", "")
	m._picked("mix", "calm")
	assert(m.view.calm and not m.view.hide_damage)
	m._picked("mix", "hide_damage")
	m._picked("mix_done", "")
	m.save.calm = false
	m.save.hide_damage = false
	m._load()
	m._apply_settings()
	assert(m.view.calm and not m.view.pops.visible)
	m.tower._new = 0.6
	m.view.draw(1.0 / 60, 0.5)
	assert(is_zero_approx(m.view.cam.position.x) and is_equal_approx(m.view.cam.position.y, 2.7))
	m._start()
	assert(not m.view.pops.visible)
	m._checkpoint()
	assert(m._recover() and not m.view.pops.visible)
	m._picked("resume", "")
	m.view._camera(0.0)
	var still: Transform3D = m.view.cam.transform
	var fov: float = m.view.cam.fov
	m.view._jolt = 0.1
	m.view.shake = 1.0
	m.view._lean = 1.0
	m.view.party = 1.0
	m.view.beat = 1.5
	m.view._camera(0.0)
	assert(m.view.cam.transform.is_equal_approx(still) and m.view.cam.fov == fov)
	m._on_pause()
	m._picked("sound", "")
	m._picked("mix", "calm")
	assert(not m.view.calm and not m.view.pops.visible)
	m._picked("mix", "hide_damage")
	m._picked("mix_done", "")
	assert(m.state == "pause" and m.view.pops.visible)
	m.view._camera(0.0)
	assert(not m.view.cam.transform.is_equal_approx(still) and m.view.cam.fov > fov)


func insets(m: Node) -> void:
	m._demo()
	var title_button: Button = m.screens.get_child(-1)
	var margin := Vector2(47, 33)
	m._pretend_safe = margin
	m._fit()
	assert(title_button.position.y == 51 and m.screens._scroll.offset_bottom == -33)
	m._start()
	m._on_pause()
	m._picked("runes", "pause")
	var exit_button: Button = m.screens.get_child(-1)
	var sheet: ScrollContainer = m.screens._scroll
	for safe in [Vector2(56, 40), Vector2(6, 0), margin]:
		m._pretend_safe = safe
		m._fit()
		assert(sheet == m.screens._scroll and sheet.offset_top == safe.x + 4)
		assert(exit_button.offset_bottom == -maxf(14, safe.y))
		assert(sheet.offset_bottom == exit_button.offset_top - 16)
	m._pretend_safe = Vector2.ZERO
	m._fit()


func tower_spending(m: Node) -> void:
	m._demo()
	m.save.embers = 2000
	m.screens.title(m.save)
	var balance := 2000
	for floor_no in DB.tower.size():
		var build: Button = m.screens._col.get_child(0)
		for i in 2: build.pressed.emit()
		balance -= int(DB.tower[floor_no].cost)
		m._load()
		assert(m.save.floors == floor_no + 1 and m.save.embers == balance)
		if floor_no == 0:
			m._picked("keepers", "")
			m._picked("wear", "glazier")
			m._picked("rank", "glazier")
			assert(m.save.keeper == "bell" and m.save.embers == balance)
			m._picked("home", "")
	m._picked("build", "")
	m._picked("keepers", "")
	for n in DB.keepers.size():
		var id: String = DB.keepers[n].id
		for rank in 3:
			var card: Control = m.screens._col.get_child(2 + n)
			var learn: Button = card.get_child(0).get_child(-1).get_child(-1)
			for i in 2: learn.pressed.emit()
			balance -= m.RANK_COST[rank]
			m._load()
			assert(m.save.ranks[id] == rank + 1 and m.save.embers == balance)
			var updated: Control = m.screens._col.get_child(2 + n).get_child(0)
			var learned := 0
			for line in updated.get_children():
				if line is Label and line.text.begins_with("Learned: "): learned += 1
			assert(learned == rank + 1)
			if rank == 2: assert(updated.get_child(-1).get_child(-1) is Label)


func fall_and_revive(m: Node) -> void:
	m._start()
	m.sim.x = 2.9
	m.sim.tx = m.sim.x
	m._process(1.0 / 60)
	m.sim.bell = 1.0
	m._ring(0.0)
	m.sim.hp = 1
	m.sim.hurt(500.0)
	m._process(1.0 / 60)
	assert(m.view._hurt > 0.0 and m.view._wave.y > 0.0)
	m._end_fall()
	m._picked("play", "")
	m._process(1.0 / 60)
	assert(m.view._hurt == 0.0 and m.view._wave.y == 0.0)
	assert(m.view.shake == 0.0 and m.view._jolt == 0.0)
	assert(m.view.hero._side_v == 0.0 and m.view.hero._air < 0.0)

	for mode in ["skip", "watch", "calm"]:
		m.save.calm = mode == "calm"
		m._start()
		m.sim.t = m.sim.length * 0.25
		m.sim.hp = 1
		m.sim.hurt(500.0)
		m._process(1.0 / 60)
		var paid := int(m.save.embers)
		var frozen := float(m.sim.t)
		assert(m.state == "menu" and not FileAccess.file_exists(m.RUN_FILE))
		assert(m.screens.visible == (mode == "calm"))
		if mode == "watch":
			for frame in 55: m._process(1.0 / 60)
			assert(m.view.hero._full_t >= m.view.hero._clip.die[3])
		elif mode == "skip":
			for j in 3: await process_frame
			# Hidden containers have no layout. Measure the retry button first.
			m.screens.show()
			for j in 4: await process_frame
			var point: Vector2 = root.get_final_transform() * m.screens._col.get_child(-2).get_global_rect().get_center()
			assert(point.x > 0.0)
			m.screens.hide()
			for down in [true, false]:
				var e := InputEventScreenTouch.new()
				e.position = point
				e.pressed = down
				Input.parse_input_event(e)
				await process_frame
		assert(m.screens.visible and m.screens._name == "dead")
		assert(m.sim.t == frozen and m.sim.hp == 0 and not m.sim.revived)
		m._picked("revive", "")
		m._process(1.0 / 60)
		assert(m.state == "play" and m.sim.revived and m.view.hero._full == "")
		assert(m.hud._hurt == 0.0 and m.view._hurt == 0.0 and m.view.shake == 0.0)
		assert(m.save.embers == paid)


func deed_rewards(m: Node) -> void:
	m.save.deeds = []
	m._start()
	var initial := int(m.save.embers)
	for beat in [0.0, 0.24, 0.0, 0.23, 0.0]:
		m.sim.bell = 1.0
		m.sim.ring(false, beat)
	assert(m.sim.toll == 3)
	m.sim.bell = 1.0
	m.sim.ring(false, 0.5)
	assert(m.sim.toll == 0 and m.sim.tally.toll == 3)
	m._bank()
	assert(m.save.deeds == ["ring3"])
	var total := 0
	for d in DB.deeds:
		m.sim.tally[d.count] = int(d.need)
		total += int(d.embers)
	m.sim.kills = int(m.sim.tally.kills)
	m.sim.wins = int(m.sim.tally.wins)
	for i in 2:
		m._bank()
		assert(m._store())
		m._load()
		assert(m.save.deeds.size() == DB.deeds.size())
		assert(int(m.save.embers) == initial + m.sim.earned() + total)


func picture_reset(m: Node) -> void:
	m.left_over = 0.007
	# A stall leaves the rolling window after 300 new intervals.
	m._combat = preload("res://main.gd").CombatFrames.new()
	var clock_ := 1
	m._combat.begin(clock_)
	for i in 301:
		clock_ += 120000 if i == 0 else (80000 if i == 7 else 16000)
		m._combat.work_us = 17100 if i == 7 else 3000
		m._combat.save_us = 4300 if i == 7 else 0
		m._combat.begin(clock_)
		if i == 15: assert(m._combat_result().is_empty())
	var report: Dictionary = m._combat_result()
	assert(report.frames == 300 and report.stalls == 1 and is_equal_approx(report.worst, 80.0))
	assert(is_equal_approx(report.work_ms, 17.1) and is_equal_approx(report.save_ms, 4.3))
	m._on_pause()
	assert(m._combat.last == 0)
	var saved := FileAccess.get_file_as_bytes(m.RUN_FILE)
	assert(not saved.is_empty())
	for i in 2: m.view.ease_off()
	m._eased.append_array(["half the rubble", "small pieces"])
	assert(not m.view.crumbs.visible)
	m._start_test()
	var prior: int = m._eased.size()
	assert(m._test.prior == prior)
	for j in 1260:
		if m.state == "test":
			m._test_quality_us = 31000 if j == 178 else 100
			m._test_update_us = 4500 if j == 178 else 2500
			m._test_scene_us = 9200 if j == 178 else 3200
			m._sample_frame(0.072 if j == 178 else 1.0 / 60.0)
			if j == 640: assert(m._test.longest == 0.0 and m._test.times.is_empty())
			if j == 700:
				var row: Dictionary = m._test.out[0]
				assert(row.stalls == 1 and is_equal_approx(row.worst, 72.0) and is_equal_approx(row.quality_ms, 31.0))
				assert(is_equal_approx(row.update_ms, 4.5) and is_equal_approx(row.scene_ms, 9.2))
				assert(is_equal_approx(m._test.longest, 1.0 / 60.0) and is_equal_approx(m._test.update_ms, 2.5))
	assert(m.state == "menu" and m._eased.size() == prior)
	assert(m._combat_result() == report)
	assert(m.screens._col.get_child(2).get_child(0).get_child(1).text.contains("4.3 ms saving"))
	m._checkpoint()
	assert(FileAccess.get_file_as_bytes(m.RUN_FILE) == saved)
	var label: Label = m.screens._col.get_child(-1)
	assert(label.text.ends_with("during test · 0"))
	assert(m.screens._footer.text == "Back to run")
	m.screens._footer.pressed.emit()
	assert(m.state == "pause" and m._previous_run == null)
	assert(is_equal_approx(m.left_over, 0.007))
	m._picked("light", "")
	m._picked("light", "")
	assert(m.view.crumbs.visible and m.view.eased == 0 and m._eased.is_empty())
	for pool in [m.view.litter, m.view.crumbs]:
		assert(pool._size == pool._capacity and pool.multimesh.instance_count == pool._capacity)
	m._resume()
	m.hud.count_in = 0.0
	m.save.light = false
	var cap: int = m.sim.shot_cap
	for fps in [60, 30, 20, 15]:
		m._picture()
		var initial: float = m._scale
		for j in 2 * fps + 1: m._watch_speed(1.0 / fps)
		if fps == 15:
			assert(root.msaa_3d == Viewport.MSAA_DISABLED)
			assert(m._scale <= initial * 0.71)
		else:
			assert(root.msaa_3d == Viewport.MSAA_2X)
			var drop := 0.0 if fps == 60 else (0.1 if fps == 30 else 0.2)
			assert(is_equal_approx(m._scale, initial - drop))
		assert(m.sim.shot_cap == cap)
	m._picture()
	m._scale = 0.72
	for j in 31: m._watch_speed(1.0 / 15)
	assert(m._scale == 0.5 and m._eased.size() == 1)
	m._picture()
	assert(root.msaa_3d == Viewport.MSAA_2X)


func shot_launch(m: Node) -> void:
	m._start()
	var s: Sim = m.sim
	var v: HallView = m.view
	s.n = 0
	s._grid()
	s.sn = 0
	v._barrel = Vector3(0, 1.2, -1.4)
	s._shot(0, 0, 10, 0.16, 0, Sim.HIT_SHOT, 1, 0, 0, -20.9)
	s._shot(1, 0, 5, 0.16, 0, Sim.HIT_SHOT, 1, 0, 1, -3.0)
	v._draw_shots(0)
	var first := v._sbuf.duplicate()
	s.surge_t = 1.0
	s.add_rune("burn")
	v.look_at_build()
	v.set_gun("lens")
	v._barrel = Vector3(-2, 0.6, -1.8)
	v._draw_shots(0)
	assert(v._sbuf == first)
	# Retire the first shot. The side round moves to index zero, and
	# the next shot must originate from the new muzzle position.
	s._shots(1.0 / 60.0)
	assert(s.sn == 1 and s.sln[0] == 1.0)
	s._shot(-2, 0, 10, 0.16, 0, Sim.HIT_SHOT, 1, 0, 0, -2.0)
	v._draw_shots(0)
	assert(is_equal_approx(v._sbuf[15], 1.6 + s.S.shot_v / 60.0))
	assert(v._sbuf[7] > 1.1 and v._sbuf[8] < 0.0)
	assert(v._sbuf[13] == 0.0 and v._sbuf[29] == 1.0)
	assert(v._sbuf[14] == first[30] and int(v._sbuf[30] / 64) == 5)
	assert(int(v._sbuf[30]) % 8 == 4)
	assert(is_equal_approx(v._sbuf[31], 0.2) and v._sbuf[23] < 0.61)
	var record := s.compact_checkpoint()
	assert(not record.has("shot_slot") and not record.has("shot_serial"))
	assert(not record.has("fired_pairs"))
	assert(s.restore(record))
	v._draw_shots(0)
	assert(is_equal_approx(v._sbuf[15], -1.8 - s.sz[0]))


func burst_reports(m: Node) -> void:
	var sounds: Array = []
	var capture := func(key: String, _amount: float):
		if key.begins_with("fire_") or key in ["spread", "ratchet"]: sounds.append(key)
	m.view.heard.connect(capture)
	for ticks in [1, 2, 3, 4]:
		m._start()
		var s: Sim = m.sim
		s.add_rune("triple")
		s.add_rune("side", 6)
		sounds.clear()
		for frame in ceili(6.0 / ticks):
			for tick in ticks: s._gun(1.0 / 60)
			m.view._events()
		assert(s.volley == 3 and s.sn == 39)
		assert(sounds.size() == 3 and sounds[0].begins_with("fire_"))
		assert(sounds[1] == "spread" and sounds[2] == "ratchet")
	m.view.heard.disconnect(capture)
	var test := Sim.new(41)
	test.add_rune("triple")
	test._gun(0.0)
	var data := test.compact_checkpoint()
	assert(not data.has("fired_burst") and not data.has("fired_report"))
	assert(test.restore(data) and not test.fired_burst and not test.fired_report)
	for tick in 4: test._gun(1.0 / 60)
	assert(test.volley == 3 and not test.fired_report)
	# Old checkpoints have no timed sound. Preserve their regular gun reports.
	for pending in data.burst_q: pending.resize(4)
	assert(test.restore(data))
	for tick in 4: test._gun(1.0 / 60)
	assert(test.volley == 3 and test.fired_report and not test.fired_burst)
	test.S.firerate = 35.0
	test.cool = 0.0
	test._gun(0.0)
	assert(not test.fired_burst and test.fired_report)


func burst_visibility(m: Node) -> void:
	for pairs in [0, 2, 6]:
		m._start()
		var s: Sim = m.sim
		var v: HallView = m.view
		s.add_rune("triple")
		if pairs: s.add_rune("side", pairs)
		s.n = 0
		s.sn = 0
		s.cool = 0
		s._grid()
		var width: int = 1 + pairs * 2
		for tick in 5:
			s._gun(1.0 / 60)
			s._shots(1.0 / 60)
			v._draw_shots(1.0 / 60)
			assert(s.sn == width * (1 + tick / 2) and v._drawn == s.sn)
		var gap: float = s.S.shot_v / 30.0
		for i in s.sn:
			assert(is_equal_approx(v._sbuf[i * 16 + 9], gap))
			if i >= width: assert(is_equal_approx(s.sz[i] - s.sz[i - width], gap))
		m.screens.inventory(true, "", 1)
		var text: String = m.screens._col.get_child(2).get_child(0).get_child(1).text
		assert(text.contains("= %d shots per trigger" % s.sn))
		assert(not text.contains("share a trail"))
		# A later acceleration must not stretch rounds already in flight.
		s.S.firerate = 35.0
		v._draw_shots(0.0)
		assert(is_equal_approx(v._sbuf[9], gap))
		m.screens.inventory(true, "", 1)
		text = m.screens._col.get_child(2).get_child(0).get_child(1).text
		# At full spread, packing reduces the actual trigger cadence
		# enough to separate the three volleys again.
		if pairs == 6:
			assert(s.volley_rate() < 9.0 and text.contains("Dense shots combine"))
			assert(not text.contains("share a trail"))
		else:
			assert(s.volley_rate() > 10.0 and text.contains("share a trail"))
		m.screens.close()


func shot_density(m: Node) -> void:
	m._start()
	var v: HallView = m.view
	var s: Sim = m.sim
	s.runes = {"side": 6, "crank": 9, "drill": 1, "triple": 1}
	s.calc()
	s._grid()
	for i in 45:
		s._gun(1.0 / 60.0)
		s._shots(1.0 / 60.0)
	var width := 0.0
	for fps in [15, 30, 60, 120]:
		v.enter_hall()
		assert(v._few == 1.0 and v._drawn == 0)
		for tick in int(fps / 5): v._draw_shots(1.0 / fps)
		assert(v.shots.multimesh.mesh.get_surface_count() == 2)
		for param in ["few", "dim"]:
			assert(v._shell.get_shader_parameter(param) == v._wake.get_shader_parameter(param))
		assert(s.main_shots() == 2 and v._drawn == s.sn and s.sn >= 200)
		assert(v.shots.multimesh.mesh == v._dense_round)
		assert(is_equal_approx(v._few, pow(0.9, 12)))
		for j in s.sn: assert(is_equal_approx(v._sbuf[16 * j + 3], s.sx[j]))
		var total := 0.0
		for i in v._drawn: total += v._sbuf[i * 16]
		if width == 0.0: width = total
		assert(total > 0 and absf(total / width - 1.0) < 0.04)
		var frozen := v._sbuf.duplicate()
		var dim := v._thick
		for tick in 5: v._draw_shots(0.0)
		assert(v._sbuf == frozen and v._thick == dim)
	# A full spread opens from the original launch lane. At point blank
	# the shader must show each side shot where it can actually hit.
	s.n = 0
	var target := s.spawn(0, 0.0, -10.0)
	for distance in [7.0, 3.5, 1.5]:
		s.mz[target] = -distance - s.mr[target]
		v._draw_crowd(0.0)
		v._draw_shots(0.0)
		var shown := 0
		var sides := 0
		for i in s.sn:
			if s.sw[i] <= 0: continue
			var b := shown * 16
			assert(v._sbuf[b + 4] == s.sln[i])
			assert(is_equal_approx(v._sbuf[b + 6], smoothstep(2.0, 5.0, distance)))
			if s.sln[i] != 0.0:
				assert(is_equal_approx(v._sbuf[b + 3], s.sx[i]))
				sides += 1
			shown += 1
		assert(sides >= 12 and shown > sides)
	# Removing the last body cannot rewind the spread on existing rounds.
	s.n = 0
	v._draw_crowd(0.0)
	v._draw_shots(0.0)
	for i in v._drawn: assert(v._sbuf[i * 16 + 6] == 0.0)
	s.sn = 0
	s._volley(1.0, 1, 6)
	v._draw_shots(0.0)
	assert(v._drawn == 13 and v._sbuf[22] == 1.0)
	assert(v.shots.multimesh.mesh == v._detail_round)


func lessons_and_lanes(m: Node) -> void:
	m._start()
	var s: Sim = m.sim
	var hud: Hud = m.hud
	for mode in ["manual", "auto", "wait"]:
		hud.watch(s)
		s.auto_bell = mode == "auto"
		s.t = 6.0
		s.bell = 1.0
		hud.lesson = 1
		hud._teach()
		assert((hud.note_t > 0) == (mode != "auto"))
		if mode == "manual":
			m._ring(1.4)
			assert(s.rung == "weak")
		var saved := hud.lesson_state()
		hud.watch(s)
		hud.restore_lesson(saved)
		s.t = 24.0
		s.bell = 1.0
		hud.note_t = 0.0
		hud._teach()
		assert((hud.note_small == Hud.HINTS[1]) == (mode == "wait"))
		if mode == "wait":
			hud.note_t = 0.0
			hud._teach()
			assert(hud.note_small == Hud.HINTS[2])
	hud.say("", Hud.HINTS[0])
	s._start_boss()
	hud._teach()
	assert(hud.note_t == 0.0 and hud.lesson == 9)
	hud.restore_lesson({"step": 1, "hint": 0, "left": 2.0})
	assert(hud.lesson == 9 and hud.note_t == 0.0)
	hud.say("It falls")
	hud._teach()
	assert(hud.note_t > 0.0)
	assert(Hud.lane_fraction(Sim.LEFT + Sim.BODY) == 0.0)
	assert(Hud.lane_fraction(Sim.HALF + Sim.BODY) == 1.0)
	s._zone(0, 1, 1)
	var lane: Dictionary = s.zones.back()
	for i in 101:
		s.x = lerpf(Sim.LEFT, Sim.HALF, i * 0.01)
		var marker := Hud.lane_fraction(s.x + Sim.BODY)
		assert(s.in_strike(lane) == (marker > Hud.lane_fraction(-0.6) and marker < Hud.lane_fraction(0.6)))
	s.x = 0
	s.items.mask = 1
	s.calc()
	assert(s.blocks_floor(lane) and not s.in_strike(lane))
	s._zone(0, 1, 1, "drop")
	assert(s.in_strike(s.zones.back()))


func boss_aim(m: Node) -> void:
	m._start()
	var s: Sim = m.sim
	var v: HallView = m.view
	v._barrel = Vector3(0, 1.2, -1.4)
	for hall in DB.hall:
		s.start_hall(hall)
		s._start_boss()
		var width := s.mr[s.boss]
		for depth in [-20.0, -15.0, -9.2]:
			s.mz[s.boss] = depth
			for door in [0.0, 0.5, 1.0]:
				s.door = door
				s.sn = 0
				var end: float = depth + width + 0.16
				var mid := (v._barrel.z + end) * 0.5
				for x in [0.0, width + 0.16, width + 0.58, width + 1.1]:
					s._shot(x, 0.0, 1.0, 0.16, 0, Sim.HIT_SHOT, 1.0, 0.0, 0.0, mid)
				v._draw_shots(0.0)
				assert(v._sbuf[8] > 0.0 and is_equal_approx(v._sbuf[8], v._sbuf[24]))
				assert(v._sbuf[40] > 0.0 and v._sbuf[40] < v._sbuf[24])
				var miss := lerpf(v._barrel.y, 0.85, smoothstep(v._barrel.z, -16.0, mid))
				assert(v._sbuf[56] < 0.0 and is_equal_approx(v._sbuf[55], miss))
				var impact := v._sbuf[7] + v._sbuf[8] * (mid - end)
				assert(is_equal_approx(impact, v._boss_target_y()))
				if s.boss_def.id == "paymaster" and door == 1.0: assert(is_equal_approx(impact, HallView.SAFE_Y))


func compare_banners(m: Node) -> void:
	m._start()
	var s: Sim = m.sim
	var hud: Hud = m.hud
	var w := Hud.card_width(320)
	var example := Sim.new(87)
	hud.watch(example)
	example.banners = 14
	example.rune_gems.heavy = true
	example.add_rune("crank", 4)
	var pair := {"kind": "rune", "l": "heavy", "r": "glass", "used": false}
	var heavy := hud._card_layout(pair, 0, w, 104)
	assert(not heavy.slower and heavy.extra == "" and heavy.pace.contains("11.04 to 11.08/s"))
	example = Sim.new(88)
	hud.watch(example)
	example.add_rune("heavy")
	pair.l = "bore"
	pair.r = "drill"
	var bore := hud._card_layout(pair, 0, w, 104)
	var drill := hud._card_layout(pair, 1, w, 104)
	assert(bore.extra == "Bell Cannon" and "+29 damage" in bore.lines and "+2 pierce" in bore.lines)
	assert(drill.extra == "Steeple Bolt" and "+19 damage" in drill.lines and "+11 pierce" in drill.lines)
	example._take(pair)
	pair.used = true
	assert(hud._card_layout(pair, 1, w, 104).pace == drill.pace)
	hud.watch(s)
	s.gates.clear()
	s._gate("gem", s.dist)
	var gate: Dictionary = s.gates[0]
	gate.l = "rate"
	gate.r = "charge"
	assert(hud._card_layout(gate, 0, w, 78).extra == "4 to 4.72/s")
	assert(hud._card_layout(gate, 1, w, 78).extra == "3.9 to 3.39 s")
	for count_ in [9, 12]:
		s.banners = count_
		s.calc()
		gate.l = "rate" if count_ == 9 else "wild_health"
		var label := hud._card_layout(gate, 0, w, 104)
		assert(label.split == ("Barrels 1 to 2" if count_ == 9 else "Barrels 2 to 1"))
		assert(label.loses == (count_ == 12))
		assert(Kit.TEXT.get_string_size(label.split, HORIZONTAL_ALIGNMENT_LEFT, -1, label.split_size).x <= w)
		assert(hud._card_layout(gate, 1, w, 104).split == "")
	s.banners = 0
	gate.l = "healing"
	gate.r = "armor"
	s.add_gem("wild_bell")
	assert(hud._card_layout(gate, 1, w, 78).extra == "-12 to 3")
	s.add_rune("glass", 2)
	assert(hud._card_layout(gate, 0, w, 78).extra == "400 to 410")
	s.x = 2
	s._things(0)
	s._gift("g_armor", 0, 0)
	assert(s.S.armor_now == 13 and hud._card_layout(gate, 1, w, 78).extra == "-12 to 3")
	var record := s.compact_checkpoint()
	assert(s.restore(record))
	assert(hud._card_layout(s.gates[0], 1, w, 78).extra == "-12 to 3")
	record.gates[0].gem_values[1].prior = NAN
	assert(not Sim.new().restore(record))
	record.gates[0].gem_values[1].erase("prior")
	assert(s.restore(record))
	assert(hud._card_layout(s.gates[0], 1, w, 78).extra == "All run")
	s.items.trade_skin = 2
	s.calc()
	assert(hud._comparison("armor", s.gem_values("armor"), w) == "23 to 38")
	for n in [0, 11, 12, 13]:
		s.banners = n
		var bonus := "+6% either way" if n < 12 else "+2% either way"
		assert(hud._lane_bonus(false) == bonus)
		s.banners += 1
		assert(hud._lane_bonus(true) == bonus)
		var label := hud._card_size(Kit.TEXT, "Base fire rate", w, 15)
		assert(Kit.TEXT.get_string_size("Base fire rate", HORIZONTAL_ALIGNMENT_LEFT, -1, label).x <= w)
		var fs := hud._card_size(Kit.TEXT, bonus, w, 16)
		assert(Kit.TEXT.get_string_size(bonus, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x <= w)


func spread_marks(m: Node) -> void:
	for tight in [false, true]:
		m._start()
		var s: Sim = m.sim
		var hud: Hud = m.hud
		s.add_rune("side")
		if tight:
			s.rune_gems.side = true
			s.calc()
		assert((s.stat("side_tight") > 0.0) == tight)
		for rank in range(1, 14):
			s.sn = 0
			s._volley(1.0, 1, rank)
			for width in [320, 390, 430]:
				var w := Hud.card_width(width)
				var marks := hud._spread_marks(rank, w)
				assert(marks.added.size() == (4 if rank <= Sim.MAX_PAIRS else 0))
				assert(marks.trails.size() == (s.sn - 1) * 2)
				var positions := PackedFloat32Array()
				for batch in [marks.current, marks.added]:
					for j in range(0, batch.size(), 2):
						positions.append(batch[j].x * Sim.HALF / (w * 0.5 - 10.0))
				positions.sort()
				assert(positions.size() == s.sn - 1)
				for j in positions.size(): assert(is_equal_approx(positions[j], s.sx[j + 1]))


func offer_feedback(m: Node) -> void:
	m._start()
	var s: Sim = m.sim
	var v: HallView = m.view
	var hud: Hud = m.hud
	s.plan.clear()
	s.gates.clear()
	s._gate("gem", 36.0)
	var gate: Dictionary = s.gates[0]
	gate.l = "wild_damage"
	gate.r = "spread"
	var w := Hud.card_width(390)
	var risk := hud._card_layout(gate, 0, w, 104)
	assert(risk.cost and risk.extra == "-65 health")
	assert(is_same(risk, hud._card_layout(gate, 0, w, 104)))
	assert(not is_same(risk, hud._card_layout(gate, 0, w + 12, 104)))
	assert(hud._card_layout(gate, 1, w, 104).title == "Spread 1")
	s.add_gem("spread")
	assert(hud._card_layout(gate, 1, w, 104).title == "Spread 2")
	s.S.flare_side = 2
	s.flare_on = 1.0
	var lent := hud._card_layout(gate, 1, w, 104)
	assert(" ".join(lent.lines) == "4 after flare")
	s.flare_on = 0.0
	assert(" ".join(hud._card_layout(gate, 1, w, 104).lines) == "4 side shots")
	s.S.erase("flare_side")
	gate.l = "wild_bell"
	gate.r = "damage"
	assert(hud._card_layout(gate, 0, w, 104).extra == "-12 armor")
	assert(hud._card_layout(gate, 1, w, 104).title == "+2")
	s.n = 0
	var near_id := s.spawn(0, 1.5, -3.3)
	var far_id := s.spawn(0, -1.5, -34.0)
	s.mage[near_id] = 2
	s.mage[far_id] = 2
	for distance in [36.0, 32.0, 23.0]:
		gate.z = -distance
		s.mz[far_id] = gate.z + 2.0
		v.draw(0, 1)
		assert(v.tags.visible and v.tags.multimesh.visible_instance_count == 1)
		assert(is_equal_approx(v._tbuf[11], s.mz[near_id]))
		assert(v.pops.material_override.get_shader_parameter("banner").x == gate.z)
	var sign_node: Node3D = v.gate_nodes[gate.node]
	var panels: Array = sign_node.get_meta("cloth")
	var words: Array = sign_node.get_meta("words")
	assert(panels[0].get_shader_parameter("clearance") == HallView.CLEARANCE)
	for label in words:
		assert(label.visible and label.get_meta("y") > HallView.CLEARANCE)
	# The second banner keeps its faint headline but hides the small print
	# until the first banner clears, independent of the shared font size.
	s._gate("gem", 42.0)
	var next_gate: Dictionary = s.gates.back()
	next_gate.l = "rate"
	next_gate.r = "spread"
	v.draw(0, 1)
	var later: Array = v.gate_nodes[next_gate.node].get_meta("words")
	assert(later.size() == 4)
	for i in later.size():
		assert(later[i].font_size == words[0].font_size)
		assert(later[i].visible == (i % 2 == 0))
		if later[i].visible: assert(is_equal_approx(later[i].modulate.a, 0.5))
		var width: float = later[i].font.get_string_size(later[i].text, HORIZONTAL_ALIGNMENT_LEFT, -1, later[i].font_size).x
		assert(width * later[i].pixel_size <= 3.321)
	s.gates.pop_back()
	assert(v._on_words(HallView.TALL + HallView.CLEARANCE - 0.1, gate.z + 0.1))
	# Aim can change even after the text hands off to the HUD.
	for lane in [-1.0, 1.0, -1.0]:
		s.x = lane
		gate.z = -2.0
		v.draw(0, 1)
		for label in words: assert(not label.visible)
		for side in 2:
			assert(panels[side].get_shader_parameter("aimed") == float(side == s.side()))
		assert(not gate.used)
	gate.at = s.dist + 0.02
	s.x = -1.0
	m._process(1.0 / 60)
	assert(gate.used and v._wall_z == -99.0)
	s.x = 1.0
	v.draw(0, 1)
	assert(sign_node.get_meta("aim") == gate.took and gate.took == 0)
	assert(hud._changes.z < 0 and hud._changes.y > 0)
	assert(hud.floats.back()[5] == "-12 armor")
	hud.ouch(25, s.S.hp)
	hud.tick(0.1)
	assert(hud.floats[0][5] == "-12 armor")
	hud.tick(1.6)
	assert(hud._changes == Vector4.ZERO)
	s.flare_on = 1
	hud.tick(0.01)
	assert(hud._changes == Vector4.ZERO)
	s.flare_on = 0
	s.add_rune("side", 6)
	hud.tick(0.01)
	assert(hud._changes.w > 0)
	s.add_gem("spread")
	hud.tick(0.01)
	assert(hud._changes.w == 0 and s.side_shots() == 12)
	assert(hud._last_values.w == 12)
	s.phase = "won"
	hud.tick(0.0)
	assert(not hud._stat_plate.visible)


func late_floor(m) -> void:
	m._start()
	var s: Sim = m.sim
	var v: HallView = m.view
	s.hall_no = 6
	s.start_hall("belfry")
	for distance in [608.0, 724.0]:
		s.dist = distance
		var state := s.rng.state
		v.enter_hall()
		v._draw_hall(0.0)
		var placed := v.litter._used + v.crumbs._used
		assert(placed >= 500 and v._pile.size() <= 428)
		if distance == 724.0:
			assert(placed <= 856 and v._pile.is_empty())
			assert(v._littered == Sim.BOSS_K)
		for frame in 120: v._draw_hall(0.0)
		assert(v._pile.is_empty() and s.rng.state == state)
		if distance == 724.0: assert(placed == v.litter._used + v.crumbs._used)


func crossing_recovery(m: Node) -> void:
	for kind in ["gem", "rune", "surge"]:
		for side in 2:
			m._start()
			var s: Sim = m.sim
			s.n = 0
			s.plan.clear()
			s.gates.clear()
			s._gate(kind, s.dist + 0.32)
			var g: Dictionary = s.gates[0]
			match kind:
				"gem":
					g.l = "healing"
					g.r = "spread"
				"rune":
					g.l = "triple"
					g.r = "side"
				"surge":
					g.l = {"m": 5.0, "s": 9.0}
					g.r = {"m": 10.0, "s": 5.0}
			s.x = -1.0 if side == 0 else 1.0
			s.tx = s.x
			m._checkpoint()
			m._process(1.0 / 60.0 if side == 0 else 0.067)
			assert(s.banners == 1 and m.view.flash._used >= 12)
			if side == 1:
				# Simulate losing the primary immediately after a pick.
				var file := FileAccess.open(m.RUN_FILE, FileAccess.WRITE)
				file.store_var({})
				file.close()
			assert(m._recover())
			var resumed: Sim = m.sim
			assert(resumed.banners == 1 and resumed.gates[0].used and resumed.gates[0].took == side)
			assert(resumed.hp == s.hp and resumed.S == s.S and resumed.runes == s.runes)
			assert(resumed.surge == s.surge and resumed.surge_t == s.surge_t)
			assert(resumed.dist == s.dist and resumed.rng.state == s.rng.state)
			m._process(0.0)
			assert(m.view.flash._used == 0)
			m._picked("resume", "")
			m.hud.count_in = 0.0
			m._process(0.05)
			assert(resumed.dist > s.dist and resumed.banners == 1 and resumed.hp == s.hp)
			assert(resumed.S == s.S and m._until_save < 5.0)
