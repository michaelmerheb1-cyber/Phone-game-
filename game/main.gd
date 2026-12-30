extends Node
## Runs the game: input, the step loop, screens, saving and keeping the picture smooth.

const RANK_COST: Array[int] = [15, 40, 90]     ## what a keeper asks to learn the next thing
const STEP := 1.0 / 60.0
const SAVE := "user://hordehall.json"

var sim: Sim
var view := HallView.new()
var audio := Audio.new()
var hud := Hud.new()
var screens := Screens.new()
var layer := CanvasLayer.new()
var bell_b := Button.new()
var die_b := Button.new()
var pause_b := Button.new()
var exile_b := Button.new()
var _exiled_in := 0           ## the hall after which he was last asked
var state := "title"            ## title, play, pause, menu, test
var save := {"best": 0, "embers": 0, "auto": false, "sound": true, "music_level": 100, "effects_level": 80, "vibration": true, "calm": false, "hide_damage": false, "floors": 0, "keeper": "bell", "vows": [], "deeds": [], "runs": 0, "paid_stage": 0, "marks": {}, "found": [], "ranks": {}, "light": false, "known": {}}
var tower := Tower.new()
var gain := 0                  ## embers the last run brought home
const TAP_SLOP := 7.0      # logical pixels of fingertip movement
const TAP_MS := 190
var _down := {}                ## tap candidates, keyed by touch index
var left_over := 0.0
var _warning_phase := -1.0
var _count_elapsed := 0.0
var _resume_beat := -1.0
var drag := -1
var bot_plays := false
var _slow := 0.0
var _frames := 0
var _scale := 1.0
var _ms := 16.0
var _eased: Array = []      ## every step taken because the phone was too slow, in order. The speed test shows them
var _test := {}
var _previous_run: Sim
var _previous_fraction := 0.0
var _test_lesson := {}
var _combat := CombatFrames.new()
var _test_frame := 0
var _test_quality_us := 0
var _test_update_us := 0
var _test_scene_us := 0
var _kick := 0
var _stomp_b := 0
var _hall_ready := false
var _pretend_safe := Vector2.ZERO      ## tests: how much the phone covers, top and bottom


func _ready() -> void:
	_restore_web()
	_load()
	add_child(audio)
	add_child(view)
	view.add_child(tower)
	tower.hide()
	tower.landed.connect(func():
		audio.play("tower")
		audio.play("hey"))
	add_child(layer)
	layer.add_child(hud)
	for b in [[bell_b, _on_bell], [die_b, _on_die], [pause_b, _on_pause], [exile_b, _on_exile]]:
		var q: Button = b[0]
		q.flat = true
		q.focus_mode = Control.FOCUS_NONE
		q.button_down.connect(b[1])
		layer.add_child(q)
	pause_b.flat = false
	pause_b.text = "II"
	pause_b.add_theme_font_override("font", Kit.TITLE)
	pause_b.add_theme_font_size_override("font_size", 22)
	for st in ["normal", "hover", "pressed"]: pause_b.add_theme_stylebox_override(st, Kit.box(Color("#1d0d0bcc"), Kit.BRONZE, 12, 2, 2))
	exile_b.flat = false
	exile_b.visible = false
	exile_b.add_theme_font_override("font", Kit.TITLE)
	exile_b.add_theme_font_size_override("font_size", 19)
	for st in ["normal", "hover", "pressed", "disabled"]: exile_b.add_theme_stylebox_override(st, Kit.box(Color("#5a1a16"), Color("#ff8a70"), 14, 2, 2))
	for st in ["font_color", "font_hover_color", "font_pressed_color"]: exile_b.add_theme_color_override(st, Color("#ffe6d8"))
	die_b.flat = false
	die_b.visible = false
	die_b.add_theme_font_override("font", Kit.TITLE)
	die_b.add_theme_font_size_override("font_size", 19)
	for st in ["normal", "hover", "pressed", "disabled"]: die_b.add_theme_stylebox_override(st, Kit.box(Color("#efe2c6"), Kit.BRONZE, 14, 4, 2))
	for st in ["font_color", "font_hover_color", "font_pressed_color"]: die_b.add_theme_color_override(st, Color("#3a1a10"))
	layer.add_child(screens)
	screens.picked.connect(_picked)
	view.heard.connect(_heard)
	_apply_settings()
	get_viewport().size_changed.connect(_fit)
	# very sharp phone screens draw the hall a little smaller; words and buttons stay sharp
	_picture()
	_warm()


## How sharp and how rich the hall is drawn. The page never gives more than twice the points of the screen (web/page.html),
## words and buttons are drawn at that size, the hall a little smaller. "Light" is for older phones.
func _picture() -> void:
	_hall_ready = false
	# A manual choice starts a new adaptation window.
	_frames = 0
	_slow = 0.0
	_eased.clear()
	view.restore_detail()
	var dpr := DisplayServer.screen_get_scale()
	if OS.has_feature("web"):
		var page := JavaScriptBridge.get_interface("window")
		page.hordeCap = 1.5 if save.light else 2.2
		dpr = float(page.devicePixelRatio)
	_scale = (0.72 if dpr >= 2.6 else (0.86 if dpr >= 1.8 else 1.0)) if not save.light else (0.5 if dpr >= 2.6 else (0.7 if dpr >= 1.8 else 0.85))
	get_viewport().scaling_3d_scale = _scale
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED if save.light else Viewport.MSAA_2X
	HallView.Crowd.closer = 6.0 if save.light else 0.0


## Draws one of everything behind a dark sheet, so nothing has to be prepared in the middle of a fight.
func _warm() -> void:
	var cover := ColorRect.new()
	cover.color = Color("#100404")
	cover.set_anchors_preset(Control.PRESET_FULL_RECT)
	layer.add_child(cover)
	sim = Sim.new(1)
	view.watch(sim)
	_fit()
	state = "warm"
	_buttons()
	view.show_everything()
	# Draw the counters and choice cards once beneath the opaque loading cover.
	hud.watch(sim)
	hud.visible = true
	for i in 3: await get_tree().process_frame
	view.end_show()
	sim = null
	if not _recover(): _demo()
	await get_tree().process_frame
	cover.queue_free()


func _fit() -> void:
	_hall_ready = false
	var s: Vector2 = get_viewport().get_visible_rect().size
	var top := 10.0
	var low := 0.0       # the home bar at the bottom, the island at the top
	if OS.has_feature("mobile"):
		var safe := DisplayServer.get_display_safe_area()
		var k := s.y / maxf(1.0, DisplayServer.window_get_size().y)
		top = maxf(10.0, safe.position.y * k)
		low = maxf(0.0, s.y - safe.end.y * k)
	elif OS.has_feature("web"):
		var page := JavaScriptBridge.get_interface("window")
		if page.hordeSafe != null:
			# CSS safe areas are in CSS pixels. The HUD uses the stretched viewport.
			var css_scale := s.y / maxf(1.0, float(page.innerHeight))
			top = maxf(10.0, float(page.hordeSafe.top) * css_scale + 4.0)
			low = float(page.hordeSafe.bottom) * css_scale
	if _pretend_safe != Vector2.ZERO:
		top = _pretend_safe.x + 4.0
		low = _pretend_safe.y
	hud.low = low
	hud.top = top
	hud.size = s
	screens.size = s
	screens.fit_insets(top, low)
	view.fit(s)
	bell_b.position = Vector2(s.x - 106, s.y - 142 - low)
	bell_b.size = Vector2(100, 100)
	die_b.position = Vector2(12, s.y - 66 - low)
	die_b.size = Vector2(Hud.card_width(s.x), 48)
	exile_b.position = die_b.position + Vector2(die_b.size.x + Hud.CARD_GAP, 0)
	exile_b.size = die_b.size
	pause_b.position = Vector2(s.x - 56, top)
	pause_b.size = Vector2(48, 48)


# ------------------------------------------------------------------ runs

func _demo() -> void:
	if state == "menu" and _recover(): return
	if sim == null: sim = Sim.new()
	_attach()
	state = "title"
	view.home(tower)
	tower.stand(int(save.floors))
	_dress()
	screens.title(save)
	audio.cue("menu")
	_buttons()


func _dress() -> void:
	var k: Dictionary = DB.keeper[save.keeper]
	tower.wear(k.gun, Color(k.coat), save.keeper)


## Which keepers, runes and vows the tower has opened so far.
static func opened(what: String, floors: int) -> Array:
	var out: Array = ["bell"] if what == "keeper" else []
	for i in floors:
		var f: Dictionary = DB.tower[i]
		if f.has(what): out.append_array(f[what] if f[what] is Array else [f[what]])
	return out


func _start() -> void:
	_warning_phase = -1.0
	_combat = CombatFrames.new()
	sim = Sim.new(0, save.vows)
	sim.keeper = save.keeper
	sim.perks = {"keeper": DB.keeper[save.keeper].mods}
	sim.more_runes = opened("runes", int(save.floors))
	sim.calc()
	sim.hp = sim.S.hp
	var rank := int(save.ranks.get(save.keeper, 0))
	if rank >= 1:
		sim.perks["learned"] = DB.keeper[save.keeper].learn_mods
		sim.calc()
		sim.hp = sim.S.hp
	if rank >= 2: sim.add_gem(DB.keeper[save.keeper].gift)
	if rank >= 3: sim.add_rune(DB.keeper[save.keeper].rune)
	sim.auto_bell = save.auto
	_exiled_in = 0
	bot_plays = false
	save.runs = int(save.runs) + 1
	view.home(null)
	audio.restart()
	_attach()
	state = "play"
	screens.close()
	hud.say("", DB.hall[sim.hall_id].name + ". Every kill lights the hall", 2.6 if save.runs > 1 else 0.0)
	hud.lesson = 0 if save.runs <= 1 else 9
	hud.coach = save.runs <= 5
	_buttons()


func _attach() -> void:
	_hall_ready = false
	sim.rune_pool() # Include tower unlocks and decks from earlier saves before browsing.
	hud.watch(sim)
	hud.known = save.known
	screens.sim = sim
	view.watch(sim)
	left_over = 0.0


func _buttons() -> void:
	var on := state == "play"
	if not on:
		_combat.last = 0
		_down.clear()
		drag = -1
		die_b.hide()
		exile_b.hide()
	hud.visible = on or state in ["test"]
	bell_b.visible = on
	pause_b.text = "×" if state == "test" else "II"
	pause_b.visible = on or state == "test"


# The run is already banked. Only the keeper moves during this beat.
var _fall_left := 0.0
const FALL_TIME := 0.85


func _end_fall() -> void:
	_fall_left = 0.0
	screens.show()


func _process(dt: float) -> void:
	if state == "warm":
		view.draw(1.0 / 60.0, 1.0)
		return
	if state == "test":
		var now := Time.get_ticks_usec()
		if _test_frame > 0: _sample_frame((now - _test_frame) * 0.000001)
		_test_frame = now
	var measure := state == "play" and hud.count_in <= 0.0 and (sim.phase == "walk" or sim.phase == "rush" or sim.phase == "boss")
	if measure:
		_combat.begin(Time.get_ticks_usec())
	else:
		_combat.last = 0
	var quality_start := Time.get_ticks_usec() if state == "test" else 0
	_watch_speed(dt)
	if state == "test": _test_quality_us = Time.get_ticks_usec() - quality_start
	dt = minf(dt, 0.1)
	# Allow a thumb to get back to the field. Never advance a partial tick
	# during the count, even on the frame which clears its last number.
	var waiting := state == "play" and hud.count_in > 0.0
	var banners_before := sim.banners
	var running := state in ["play", "test"] and not waiting
	if running:
		if state == "play": _warning_phase = -1.0
		if state == "play" and sim.phase == "won" and sim.won_t < 0.5: dt *= 0.3      # the blow that ends it
		left_over = minf(left_over + dt, 0.07)
		while left_over >= STEP:
			left_over -= STEP
			if bot_plays:
				_kick += 1
				if _kick % 5 == 0: Bot.steer(sim)
			sim.beat_now = audio.beat
			sim.step(STEP)
			if state == "test": _test_step()
	if state == "test": _test_update_us = Time.get_ticks_usec() - _test_frame - _test_quality_us
	if state == "title": audio.cue("menu")
	elif state == "menu" and sim.phase in ["keep", "shop", "door", "spare"]: audio.cue("shop")
	elif state in ["play", "pause", "test"]:
		var hall := "hall" if sim.hall_id == "crypt" else "hall_" + sim.hall_id
		var cue: String = {"rush": "rush", "boss": "boss", "won": "boss"}.get(sim.phase, hall)
		# Use the event clock. Accumulated distance can lag a tick at the boundary.
		audio.cue(cue, sim.hall_no, sim.t >= Sim.STRETCH / Sim.WALK, sim.t >= Sim.RUSH[1] / Sim.WALK)
		# Restoring inside the first rush skips the opening hall cue.
		# Warm the correct return even if no hall buffers survived.
		if sim.phase == "rush":
			audio.soon("boss" if sim.t >= Sim.STRETCH / Sim.WALK else hall)
		elif sim.phase == "walk" and sim.dist > 220.0:
			audio.soon("rush")
	# Follow the encounter on resume, even if the music clock restarted.
	var rush_seconds := sim.t - Sim.RUSH[0] / Sim.WALK if sim.phase == "rush" and sim.dist < Sim.STRETCH else 0.0
	audio.tick(dt, _loud(), state == "pause" or (state == "menu" and (sim.phase == "dead" or _previous_run != null)), rush_seconds)
	if waiting: _count_down(dt)
	view.titled = hud.note_t > 0.2 and not hud.note.is_empty()
	if _fall_left > 0.0:
		view.fall_step = minf(dt, _fall_left) / FALL_TIME
		_fall_left = maxf(0.0, _fall_left - dt)
		if _fall_left <= 0.000001: _end_fall()
	# Keep the last pose while paused and during the countdown. The bell
	# still follows the music. Rebuild once on restore, resize, settings
	# changes or a queued event such as replacing a banner during exile.
	var held := state == "pause" or waiting
	if not held or not _hall_ready or not sim.events.is_empty():
		var frozen := held or view.fall_step > 0.0
		view.draw(dt if running or state == "title" else 0.0, view.beat if frozen else audio.beat)
		_hall_ready = true
	# The bell rim and its moving ring must describe the same rendered beat.
	sim.beat_now = audio.beat
	hud.beat = audio.beat
	if running and state == "play" and int(floorf(audio.beat)) != _stomp_b:      # the crowd's feet, once they really dance
		_stomp_b = int(floorf(audio.beat))
		if sim.n > 40 and sim.dance() > 0.62 and sim.phase in ["walk", "rush"]:
			if _stomp_b % 2 == 0: audio.play("stomp")
			if _stomp_b % 8 == 7: audio.play("hey")
		if sim.bell >= 1.0: view.pulse()
	if running and state == "play" and save.runs <= 4 and not _door_told and hud.note_t <= 0.0:
		for i in sim.n:
			if sim.ms[i] == Sim.S_SHIELD and sim.mz[i] > -20.0:
				_door_told = true
				hud.say("", "Shots bounce off doors. A bell opens them", 3.0)
				break
	hud.hero_px = view.cam.unproject_position(Vector3(sim.x, 2.7, 0.0))
	# Each reward gets one message, even when multiple carriers die together.
	for e in sim.events:
		if e[0] != "gem" and e[0] != "gift": continue
		var info := HallView.gem_info(e[4], e[3])
		var title: String = info.title
		if e[4] == "spread" and sim.stat("side") > Sim.MAX_PAIRS: title = "+1 spread rank"
		var cost: String = info.text if DB.gem[e[4]].get("risky", false) else ""
		hud.rise(title, info.color.lightened(0.55), 25 if e[0] == "gift" else 28, cost)
		if e[4] in ["armor", "g_armor"] and info.text != "": hud.rise(info.text, Kit.GOLD, 23)
	sim.events.clear()
	if running: hud.tick(dt)
	elif waiting: hud.queue_redraw()
	var offer := sim.banner_actions()
	die_b.visible = state == "play" and sim.dice > 0 and not offer.is_empty()
	die_b.text = "Reroll (%d)" % sim.dice
	exile_b.visible = state == "play" and sim.exiles > 0 and offer == "rune"
	exile_b.text = "Exile (%d)" % sim.exiles
	if state == "test": _test_scene_us = Time.get_ticks_usec() - _test_frame - _test_quality_us - _test_update_us
	if state == "play":
		_between()
		_until_save -= dt
		# Save the pick and its used flag together after all ticks in this
		# frame. A forced close can skip the focus-out and pause callbacks.
		if _until_save <= 0.0 or state == "menu" or sim.banners != banners_before:
			var start_save := Time.get_ticks_usec() if measure else 0
			_checkpoint()
			if measure: _combat.save_us = Time.get_ticks_usec() - start_save
		if measure and _combat.last > 0: _combat.work_us = Time.get_ticks_usec() - _combat.last


## The music fills up as the hall lights up and the boss gets angry.
func _loud() -> float:
	if state == "title": return 1.0
	if sim.boss >= 0: return maxf(0.32, 1.0 - sim.mhp[sim.boss] / maxf(1.0, sim.mmax[sim.boss]) * 0.85)
	# a pulse and a bass while they walk. All of it only once it gets heated
	if sim.phase == "rush": return 0.4 if sim.dist < Sim.STRETCH and sim.flare_on <= 0.0 else 1.0      # ablaze, everything plays
	return maxf(maxf(sim.hot, 0.75 if sim.flare_on > 0.0 else 0.0), clampf(0.04 + 0.34 * sim.dist / (sim.length * Sim.WALK) + 0.05 * (sim.hall_no - 1), 0.0, 0.62))


## Opens the right screen when a hall ends.
func _between(resume_runes := false) -> void:
	match sim.phase:
		"spare": screens.spare()
		"keep":
			if sim.wins == 6 and not sim.endless and not sim.tally.has("ending"):
				screens.ending()
			else: screens.keep()
		"shop":
			if resume_runes or (_exiled_in != sim.hall_no and sim.exiles > 0):
				_exiled_in = sim.hall_no
				_from = "shop"
				screens.runes("shop")
			else: screens.shop()
		"door": screens.door()
		"dead":
			_bank()
			var best := gain > 0 and sim.hall_no > int(save.best)
			if best: save.best = sim.hall_no
			_close_run()
			screens.dead(best, gain, _new_deeds, save)
			if state == "play" and not save.calm and view.hero._full == "die":
				screens.hide()
				_fall_left = FALL_TIME
		_: return
	state = "menu"
	if sim.phase in ["keep", "shop", "door", "spare"]: audio.cue("shop")
	_buttons()


var _new_deeds: Array = []
var _banked := 0
var _door_told := false


## Brings this run's embers home. Called again after a revive, it only adds what is new.
func _bank() -> void:
	if _run_of != sim:
		_run_of = sim
		_banked = 0
		_new_deeds = []
	sim.tally.kills = sim.kills
	sim.tally.wins = sim.wins
	var got := sim.earned()
	for k in sim.tally: save.marks[k] = maxf(float(save.marks.get(k, 0)), float(sim.tally[k]))
	for e in sim.evolved:
		if not (e in save.found): save.found.append(e)
	for d in DB.deeds:
		if d.id in save.deeds: continue
		if sim.tally.get(d.count, 0) >= d.need:
			save.deeds.append(d.id)
			_new_deeds.append(d)
	for d in _new_deeds: got += int(d.embers)
	# A revived checkpoint from an earlier version may already have
	# paid more than the current opening bonus. Never charge it back.
	got = maxi(got, _banked)
	gain = got
	save.embers = int(save.embers) + got - _banked
	_banked = got


var _run_of: Sim


func _apply_settings() -> void:
	_hall_ready = false
	view.calm = save.calm
	view.hide_damage = save.hide_damage
	audio.on = save.sound
	audio.set_mix(float(save.music_level) / 100.0, float(save.effects_level) / 100.0)


func _picked(what: String, id: String) -> void:
	if _fall_left > 0.0: _end_fall()
	audio.begin()
	audio.play("click")
	match what:
		"play": _start()
		"home": _demo()
		"build":
			if screens._name != "title" or int(save.floors) >= DB.tower.size(): return
			var f: Dictionary = DB.tower[int(save.floors)]
			if int(save.embers) >= int(f.cost):
				save.embers = int(save.embers) - int(f.cost)
				save.floors = int(save.floors) + 1
				_store()
				tower.stand(int(save.floors), true)
				audio.play("unlock")
				screens.title(save, f.text)
		"keeper":
			var own := opened("keeper", int(save.floors))
			save.keeper = own[(own.find(save.keeper) + 1) % own.size()]
			_store()
			_dress()
			screens.title(save)
		"vow":
			if screens._name != "Vows" or id not in opened("vow", int(save.floors)): return
			if id in save.vows: save.vows.erase(id)
			else: save.vows.append(id)
			_store()
			screens.vows(save)
		"vows": screens.vows(save)
		"deeds": screens.deeds(save)
		"book": screens.book(save)
		"keepers": screens.keepers(save, opened("keeper", int(save.floors)))
		"wear":
			if screens._name != "Keepers" or id not in opened("keeper", int(save.floors)): return
			save.keeper = id
			_store()
			_dress()
			screens.keepers(save, opened("keeper", int(save.floors)))
		"rank":
			if screens._name != "Keepers" or id not in opened("keeper", int(save.floors)): return
			var r := int(save.ranks.get(id, 0))
			if r < 3 and int(save.embers) >= RANK_COST[r]:
				save.embers = int(save.embers) - RANK_COST[r]
				save.ranks[id] = r + 1
				_store()
				audio.play("unlock")
			screens.keepers(save, opened("keeper", int(save.floors)))
		"resume": _resume()
		"runes": screens.runes(id)
		"runes_done":
			if id == "shop":
				if sim.phase != "shop" or screens._name != "runes": return
				screens.shop()
				_checkpoint()
			elif id == "play": _resume()
			else: screens.pause(save.auto, save.sound, save.light)
		"favor":
			sim.favor(id)
			screens.runes(_runes_from())
		"exile":
			var on_banner := sim.gates.any(func(q): return q.kind == "rune" and not q.used and id in [q.l, q.r])
			if sim.exile(id):
				audio.play("break", 1.0)
				screens.runes(_runes_from(), "%s is gone%s" % [DB.rune[id].name, ". The banner shows another one now" if on_banner else " for this run"])
		"auto":
			save.auto = not save.auto
			sim.auto_bell = save.auto
			_store()
			screens.pause(save.auto, save.sound, save.light)
		"sound": screens.mixer(save)
		"mix":
			if id in ["sound", "vibration", "calm", "hide_damage"]: save[id] = not save[id]
			else:
				var parts := id.split("/")
				if parts[0] not in ["music_level", "effects_level"]: return
				save[parts[0]] = clampi(int(save[parts[0]]) + int(parts[1]), 0, 100)
			_apply_settings()
			_store()
			screens.mixer(save)
			if id.begins_with("effects"): audio.play("shot")
			if id == "vibration" and save.vibration and OS.has_feature("mobile"): Input.vibrate_handheld(30)
		"mix_done":
			if state == "pause": screens.pause(save.auto, save.sound, save.light)
			else: screens.title(save)
		"light":
			save.light = not save.light
			_store()
			_picture()
			screens.pause(save.auto, save.sound, save.light)
		"inventory":
			if state == "pause": screens.inventory()
		"inventory_done":
			if state == "pause": screens.pause(save.auto, save.sound, save.light)
		"ask_quit":
			if state == "pause" and screens._name == "pause": screens.confirm_quit()
		"cancel_quit":
			if state == "pause" and screens._name == "confirm_quit": screens.pause(save.auto, save.sound, save.light)
		"quit":
			if state != "pause" or screens._name != "confirm_quit": return
			sim.hp = 0.0
			sim.revived = true
			sim.phase = "dead"
			_between()
		"spare":
			if sim.phase != "spare" or id not in ["0", "1"]: return
			sim.spare(id == "1")
			_between()
		"finish", "endless":
			if sim.wins != 6 or sim.phase != "keep" or sim.tally.has("ending"): return
			sim.count("ending")
			save.best = maxi(int(save.best), sim.hall_no)
			if sim.wicks >= 5:
				save["quiet_room"] = true
				audio.play("bell_perfect")
			if what == "finish":
				_bank()
				_close_run()
				_demo()
				screens.title(save, "+%d embers brought home" % gain)
			else:
				_store()
				_checkpoint()
				screens.keep()
		"keep":
			if sim.phase != "keep" or screens._name != "keep": return
			if not sim.runes.has(id) and not (id == "" and sim.runes.is_empty()): return
			sim.keep(id)
			_between()
		"buy":
			if sim.phase != "shop" or screens._name != "shop": return
			if not id.is_valid_int() or int(id) < 0 or int(id) >= sim.offers.size(): return
			if sim.buy(int(id)): audio.play("buy")
			screens.shop()
		"restock":
			if sim.phase != "shop" or screens._name != "shop": return
			sim.restock()
			screens.shop()
		"leave":
			if sim.phase != "shop" or screens._name != "shop": return
			sim.leave_shop()
			_store()
			_between()
		"door":
			if sim.phase != "door" or id not in sim.doors: return
			sim.enter(id)
			_combat = CombatFrames.new()
			hud.watch(sim)
			state = "play"
			screens.close()
			hud.say("Hall %d" % sim.hall_no, DB.hall[id].name)
		"revive":
			if sim.phase == "dead" and not sim.revived: _pretend_ad()
		"test": _start_test()
		"back_to_run": _return_from_test()
	if what in ["play", "buy", "restock", "exile", "favor", "door", "revive", "leave", "keep", "spare"]: _checkpoint()
	_buttons()


## This is where an ad will go one day. Nothing is shown and nothing is asked for yet.
func _pretend_ad() -> void:
	sim.revive()
	audio.clear_combat()
	hud.watch(sim)
	view.revived()
	state = "play"
	screens.close()
	_buttons()


func _on_bell() -> void:
	if state == "play": _ring()


func _ring(pressed_beat := -1.0) -> void:
	if sim.bell < 1.0 or sim.phase in ["won", "dead"]: return
	sim.beat_now = audio.beat
	hud.count_in = 0.0
	sim.ring(false, pressed_beat if pressed_beat >= 0.0 else audio.pressed_beat())
	if save.vibration and OS.has_feature("mobile"): Input.vibrate_handheld(35 if sim.rung == "perfect" else 18)
	hud.rang(sim.rung, sim.toll)


func _on_die() -> void:
	if state == "play" and sim.reroll(): _checkpoint()


var _from := "pause"
func _runes_from() -> String:
	return _from


## The hall stands still while he decides.
func _on_exile() -> void:
	if state != "play": return
	_on_pause()
	_from = "play"
	screens.runes("play")


# Resume an active boss pattern at the point in the beat where it
# froze. Choose once, after the mixer has restored its clock. Scale
# the dial across all three numbers and bound the wait if audio stalls.
func _count_down(dt: float) -> void:
	_count_elapsed += dt
	var remaining := hud.count_in - dt
	if _warning_phase >= 0.0:
		var period := 60.0 / Sim.BPM
		if _resume_beat < 0.0:
			var ideal := audio.beat + 3.0 - _count_elapsed / period
			_resume_beat = roundf(ideal - _warning_phase) + _warning_phase
		var left := (_resume_beat - audio.beat) * period
		if left <= dt * 0.5 + 0.000001 or _count_elapsed >= 3.5 * period:
			remaining = 0.0
		else:
			remaining = minf(hud.count_in, 3.0 * period * left / (_count_elapsed + left))
	hud.count_in = 0.0 if remaining <= 0.000001 else remaining


func _resume() -> void:
	if state != "pause": return
	state = "play"
	screens.close()
	if sim.phase in ["walk", "rush", "boss"]:
		_count_elapsed = 0.0
		_resume_beat = -1.0
		hud.count_in = 3.0 * 60.0 / Sim.BPM


func _inspect_stats(rune := "", stat := -1) -> void:
	if state != "play" or sim.phase not in ["walk", "rush", "boss"]: return
	_on_pause()
	screens.inventory(true, rune, stat)


func _frozen_phase() -> float:
	if sim.boss < 0 or (sim.boss_wind <= 0.0 and sim.zones.is_empty()): return -1.0
	if _warning_phase >= 0.0: return _warning_phase
	return fposmod(sim.beat_now if sim.beat_now >= 0.0 else audio.beat, 1.0)


func _on_pause() -> void:
	if state == "test":
		_return_from_test()
		return
	if state != "play": return
	_from = "pause"
	# A released key or finger can disappear while the app is hidden.
	# Save the lane the player sees when the countdown starts.
	sim.stop_steering()
	_warning_phase = _frozen_phase()
	_checkpoint()
	state = "pause"
	screens.pause(save.auto, save.sound, save.light)
	_buttons()


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_WINDOW_FOCUS_OUT] and is_node_ready():
		if state == "test": _return_from_test()
		else: _on_pause()


## The hero follows the thumb's movement, not its place, so it never jumps and the thumb never covers it.
func _input(e: InputEvent) -> void:
	if _fall_left > 0.0:
		if (e is InputEventScreenTouch or e is InputEventMouseButton) and e.pressed:
			# A touch can also deliver a mouse press during this dispatch.
			# Keep the buttons hidden until both have passed.
			_end_fall.call_deferred()
			get_viewport().set_input_as_handled()
		return
	if state != "play": return
	if e is InputEventScreenTouch:
		var field: bool = e.position.y > 170.0 and not bell_b.get_global_rect().has_point(e.position) and not _on_button(e.position)
		if e.pressed and not e.canceled:
			_down.erase(e.index)
			var rune := hud.rune_at(e.position)
			var stat := hud.stat_at(e.position)
			var more := hud.more_runes_at(e.position)
			if field or rune != "" or stat >= 0 or more:
				if drag < 0: drag = e.index
				if stat >= 0:
					_down[e.index] = {"at": e.position, "ms": Time.get_ticks_msec(), "stat": stat}
				elif rune != "":
					_down[e.index] = {"at": e.position, "ms": Time.get_ticks_msec(), "rune": rune}
				elif more:
					_down[e.index] = {"at": e.position, "ms": Time.get_ticks_msec(), "more": true}
				elif sim.bell >= 1.0:
					_down[e.index] = {"at": e.position, "ms": Time.get_ticks_msec(), "beat": audio.pressed_beat()}
		else:
			if e.index == drag:
				if e.canceled: sim.stop_steering()
				drag = -1
			var tap: Dictionary = _down.get(e.index, {})
			_down.erase(e.index)
			# Wait for release to distinguish a tap from steering, but grade
			# the beat the player touched, just like the dedicated bell button.
			if not e.canceled and tap and Time.get_ticks_msec() - tap.ms < TAP_MS and e.position.distance_to(tap.at) < TAP_SLOP:
				if tap.has("stat"):
					_inspect_stats("", tap.stat)
				elif tap.has("rune"):
					if sim.runes.has(tap.rune) and sim.phase in ["walk", "rush"]:
						_inspect_stats(tap.rune)
				elif tap.has("more"):
					if hud.more_runes_at(tap.at):
						_on_pause()
						screens.extra_runes(hud.visible_runes())
				elif field: _ring(tap.beat)
	elif e is InputEventScreenDrag:
		var dx: float = e.relative.x
		if _down.has(e.index):
			var tap: Dictionary = _down[e.index]
			var delta: Vector2 = e.position - tap.at
			# A tap must never steer into the other banner or start the
			# countdown early. On commitment, catch up the whole gesture.
			if delta.length() < TAP_SLOP and Time.get_ticks_msec() - tap.ms < TAP_MS: return
			_down.erase(e.index)
			dx = delta.x
		if e.index != drag or dx == 0.0: return
		hud.count_in = 0.0
		var w: float = minf(get_viewport().get_visible_rect().size.x, 460.0)
		sim.tx = clampf(sim.tx + dx * Sim.HALF * 2.0 / (w * 0.62), Sim.LEFT, Sim.HALF)
	elif e is InputEventKey:
		if e.pressed and e.keycode in [KEY_LEFT, KEY_A, KEY_RIGHT, KEY_D]: hud.count_in = 0.0
		if e.pressed and not e.echo and e.keycode == KEY_SPACE: _ring()
		elif e.keycode in [KEY_LEFT, KEY_A]: sim.tx = Sim.LEFT if e.pressed else sim.x
		elif e.keycode in [KEY_RIGHT, KEY_D]: sim.tx = Sim.HALF if e.pressed else sim.x


func _on_button(p: Vector2) -> bool:
	return hud.stats_rect().has_point(p) or die_b.visible and die_b.get_global_rect().has_point(p) or exile_b.visible and exile_b.get_global_rect().has_point(p)


func _heard(what: String, amount: float) -> void:
	if state == "title": return
	audio.play(what, amount)
	match what:
		"rune":
			for e in sim.events:
				if e[0] == "rune" and not sim.events.any(func(q): return q[0] in ["evolve"]): hud.tell(DB.rune[e[4]].name + (" x%d" % sim.runes[e[4]] if sim.runes[e[4]] > 1 else ""), [DB.rune[e[4]], HallView.rune_color(e[4])])
		"gift":
			audio.play("seal")
			audio.play("gem")
		"pain":
			hud.ouch(amount, sim.S.hp)
			if save.vibration and OS.has_feature("mobile") and amount >= sim.S.hp * 0.1: Input.vibrate_handheld(25)
		"boon":
			for e in sim.events:
				if e[0] == "boon": hud.tell(e[4])
		"seal":
			if sim.seals <= 2: hud.tell("Seal, +10 health")
		"ember": hud.tell("Ember for the tower")
		"evolve":
			for e in sim.events:
				if e[0] == "evolve": hud.say(DB.evolve[e[4]].name, DB.evolve[e[4]].text, 2.4)
		"break":
			if amount > 0.5: hud.shout("Swing broken!")
			else: hud.shout("It cracks!")
		"met":
			for e in sim.events:
				if e[0] == "met": hud.say("", e[4], 3.2)
		"gust": hud.say("", "The lamps are out! Ring the bell", 2.6)
		"relight":
			hud.note_t = 0.0
			hud.shout("Light!")
		"double": hud.shout("Taken twice!")
		"roar": hud.shout("It has seen you!")
		"rage": hud.shout("It is furious!")
		"flare": hud.shout("Ablaze!")
		"rush":
			if sim.dist < Sim.STRETCH: hud.say("Rush!", "Gold is doubled")
		"captain": hud.say(sim.captain().name, "", 1.5)
		"captain_down": hud.say("Down it goes!", "+1 reroll, a seal, three gems", 1.6)
		"stretch":
			hud.omen_t = 1.9
			hud.say("%d m to the boss" % int(roundf(sim.to_boss() / 10.0) * 10.0), "They throw everything at you")
		"won": hud.say("It falls", "")
		"steal": hud.shout("%d gold stolen" % int(amount))
		"reclaim":
			hud.rise("+%d gold back" % int(amount), Kit.GOLD, 20)
			audio.play("buy")
		"door": audio.play("seal")


# ------------------------------------------------------------------ smoothness

## Reduce rendering work only. Lowering the simulation shot cap changes gun timing.
func _watch_speed(dt: float) -> void:
	_ms = lerpf(_ms, dt * 1000.0, 0.05)
	if hud.show_fps: hud.fps_text = "%d fps  %d monsters  %d shots  %d%%" % [roundi(1000.0 / maxf(1.0, _ms)), sim.n, sim.sn, int(_scale * 100)]
	if OS.has_feature("headless") or _test.get("fixed", false): return
	if state not in ["play", "test"] or (state == "play" and hud.count_in > 0.0): return
	dt = minf(dt, 0.10)  # bound a single stall without ignoring sustained low fps
	_slow += dt
	_frames += 1
	if _slow < 2.0: return
	var avg := _slow / _frames
	_slow = 0.0
	_frames = 0
	if avg <= 0.020: return
	# Below 20 fps, cut the pixel count in half and drop MSAA together.
	# Both changes can share the same priming draw. Keep the smaller
	# steps on devices closer to target so they retain detail.
	var severe := avg > 0.050001
	var next_scale := maxf(0.5, _scale - (0.2 if avg > 0.034 else 0.1))
	if severe:
		# Round down to whole percentages so 72% goes straight to 50%
		# instead of allocating a second target for a 0.4% change.
		next_scale = maxf(0.5, floorf(_scale * 70.0 + 0.00001) / 100.0)
	var step := "picture %d%%" % roundi(next_scale * 100.0)
	if _scale > 0.501 and (view.eased >= _eased.size() - view.eased or view.eased >= HallView.EASE.size()):
		_scale = next_scale
		if _scale < 0.65: HallView.Crowd.closer = 5.0
		get_viewport().scaling_3d_scale = _scale
		if severe and get_viewport().msaa_3d != Viewport.MSAA_DISABLED:
			get_viewport().msaa_3d = Viewport.MSAA_DISABLED
			step += " without smooth edges"
	elif view.eased < HallView.EASE.size():
		step = HallView.EASE[view.eased]
		view.ease_off()
	elif get_viewport().msaa_3d != Viewport.MSAA_DISABLED:
		step = "smooth edges"
		get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	else:
		return
	# On the compatibility renderer the first draw after a resize can lose the hall lighting.
	# Prime the replacement render target before presenting the frame.
	if DisplayServer.get_name() != "headless" and (step.begins_with("picture") or step == "smooth edges"):
		RenderingServer.force_draw(false)
	_eased.append(step)
	print("too slow, left out: ", step)


## Speed test: 300 dancing monsters, then a build so full of spread that shots fill the hall.
func _start_test() -> void:
	if state != "pause" or _previous_run != null: return
	_test_lesson = hud.lesson_state()
	audio.clear_combat()
	_previous_fraction = left_over
	_previous_run = sim
	_test_frame = 0
	_frames = 0
	_slow = 0.0
	sim = Sim.new(7)
	sim.auto_bell = false
	bot_plays = false
	_attach()
	state = "test"
	screens.close()
	hud.show_fps = true
	hud.lesson = 9
	sim.plan = []
	sim.row_t = 60.0
	sim.n = 0
	sim.hall_no = 3
	sim.hot = 1.0
	sim.phase = "rush"
	sim.safe = 60.0
	_test = {"t": 0.0, "part": 0, "times": [], "out": [], "shots": 0, "peak": 0, "scale": _scale, "prior": _eased.size(), "longest": 0.0, "quality_ms": 0.0, "update_ms": 0.0, "scene_ms": 0.0}
	_test_step()
	hud.say("300 monsters", "20 seconds • Tap × to stop")
	_buttons()


func _test_step() -> void:
	sim.hp = sim.S.hp
	sim.phase = "rush"
	sim.hot = 1.0
	sim.t = 60.0
	while sim.n < 300:
		var i := sim.spawn(0, sim.rng.randf_range(-3.5, 3.5), sim.rng.randf_range(-50.0, -4.0))
		if i < 0: break
	# Leave enough travel time for the second workload's volleys to overlap.
	for i in sim.n:
		if _test.part == 0:
			sim.mhp[i] = maxf(sim.mhp[i], 60.0)
			if sim.mz[i] > -1.4: sim.mz[i] -= 44.0
		elif sim.mz[i] > -18.0:
			sim.mz[i] -= 29.0


func _return_from_test() -> void:
	if _previous_run == null: return
	audio.clear_combat()
	sim = _previous_run
	_previous_run = null
	_slow = 0.0
	_frames = 0
	_test = {}
	hud.show_fps = false
	_attach()
	left_over = _previous_fraction
	hud.restore_lesson(_test_lesson)
	state = "pause"
	screens.pause(save.auto, save.sound, save.light)
	_buttons()


# Bounded, in-memory history. A pause, a countdown or a benchmark
# breaks the interval. No frame data is written to the player's save.
class CombatFrames:
	const LIMIT := 300
	var times := PackedInt64Array()
	var work := PackedInt64Array()
	var saves := PackedInt64Array()
	var last := 0
	var work_us := 0
	var save_us := 0
	var cursor := 0
	var count_ := 0

	func _init() -> void:
		times.resize(LIMIT)
		work.resize(LIMIT)
		saves.resize(LIMIT)

	func begin(now: int) -> void:
		if last > 0 and now > last:
			times[cursor] = now - last
			work[cursor] = work_us
			saves[cursor] = save_us
			cursor = (cursor + 1) % LIMIT
			count_ = mini(count_ + 1, LIMIT)
		last = now
		work_us = 0
		save_us = 0


func _combat_result() -> Dictionary:
	if _combat.count_ < 30: return {}
	var times := []
	var worst := 0
	for i in _combat.count_:
		times.append(_combat.times[i] * 0.000001)
		if _combat.times[i] > _combat.times[worst]: worst = i
	var stats := frame_stats(times)
	return {"fps": stats[0], "p95": stats[1], "stalls": stats[2], "worst": stats[3],
		"frames": times.size(), "work_ms": _combat.work[worst] * 0.001,
		"save_ms": _combat.saves[worst] * 0.001}


## One sample per rendered frame. A physics tick repeats at 60 Hz even on a 30 Hz phone.
static func frame_stats(times: Array) -> Array:
	if times.is_empty(): return [0.0, 0.0, 0, 0.0]
	var sorted := times.duplicate()
	sorted.sort()
	var elapsed := 0.0
	var stalls := 0
	for seconds in sorted:
		elapsed += seconds
		if seconds > 0.05: stalls += 1
	var p95: float = sorted[ceili(sorted.size() * 0.95) - 1]
	return [sorted.size() / elapsed, p95 * 1000.0, stalls, sorted.back() * 1000.0]


func _sample_frame(dt: float) -> void:
	if dt <= 0.0: return
	if _test.t >= 1.0:
		# The elapsed interval belongs to the preceding frame. Measure
		# game work and scene preparation for that exact interval only.
		# The remaining time includes presentation and frame pacing.
		if dt > _test.longest:
			_test.longest = dt
			_test.quality_ms = _test_quality_us * 0.001
			_test.update_ms = _test_update_us * 0.001
			_test.scene_ms = _test_scene_us * 0.001
		_test.times.append(dt)
		_test.shots += view._drawn
		_test.peak = maxi(_test.peak, view._drawn)
	_test.t += dt
	if _test.t < 10.0 or _test.times.is_empty(): return
	var result := frame_stats(_test.times)
	_test.out.append({
		"quality_ms": _test.quality_ms, "update_ms": _test.update_ms, "scene_ms": _test.scene_ms,
		"fps": result[0], "p95": result[1], "stalls": result[2], "worst": result[3],
		"frames": _test.times.size(), "average": roundi(float(_test.shots) / _test.times.size()),
		"peak": _test.peak, "before": roundi(_test.scale * 100), "after": roundi(_scale * 100)
	})
	_test.longest = 0.0
	_test.shots = 0
	_test.peak = 0
	_test.scale = _scale
	_test.t = 0.0
	_test.times = []
	_test.part += 1
	if _test.part == 1:
		sim.runes = {"side": 6, "crank": 12, "doors": 1, "triple": 1, "arc": 3, "drill": 1}
		sim.banners = 12
		sim.calc()
		view.look_at_build()
		_test_step()
		hud.say("Huge spread build", "10 seconds")
	else:
		state = "menu"
		hud.show_fps = false
		audio.clear_combat()
		screens.speed_result(_test.out, _eased.size() - int(_test.prior), save.light, _combat_result())
		_test = {}
		_buttons()


# ------------------------------------------------------------------ saving

func _load() -> void:
	for path in [SAVE, SAVE + ".bak"]:
		if not FileAccess.file_exists(path): continue
		var json := JSON.new()
		if json.parse(FileAccess.get_file_as_string(path)) != OK: continue
		if _valid_profile(json.data):
			save.merge(json.data, true)
			return


func _valid_profile(profile: Variant) -> bool:
	if not profile is Dictionary or not DB.keeper.has(profile.get("keeper", "")): return false
	for key in save:
		if not profile.has(key): continue  # older profiles lack newer settings
		if typeof(save[key]) == TYPE_INT:
			if typeof(profile[key]) not in [TYPE_INT, TYPE_FLOAT]: return false
			if profile[key] < 0 or profile[key] != int(profile[key]): return false
		elif typeof(profile[key]) != typeof(save[key]): return false
	if profile.get("floors", 0) > DB.tower.size(): return false
	for key in ["music_level", "effects_level"]:
		if profile.get(key, 0) > 100: return false
	for value in profile.get("marks", {}).values():
		if typeof(value) not in [TYPE_FLOAT, TYPE_INT] or not is_finite(value) or value < 0: return false
	if not Sim.valid_vows(profile.get("vows", [])): return false
	for level in profile.get("ranks", {}).values():
		if typeof(level) not in [TYPE_INT, TYPE_FLOAT] or level < 0 or level > 3 or level != int(level): return false
	return true


# Never truncate the last good file. Mirror the committed bytes so recovery
# after a revive cannot roll back the once-per-run flag to an earlier save.
func _replace_file(path: String, bytes: PackedByteArray) -> bool:
	var dest := ProjectSettings.globalize_path(path)
	var f := FileAccess.open(dest + ".tmp", FileAccess.WRITE)
	if not f: return false
	var written := f.store_buffer(bytes)
	f.flush()
	var ok := written and f.get_error() == OK and f.get_length() == bytes.size()
	f.close()
	return ok and DirAccess.rename_absolute(dest + ".tmp", dest) == OK


# Renaming a file commits it to Godot's virtual filesystem. Ask the browser
# to persist the whole action together, including both mirrors and deletions.
var _sync_pending := false
var _recovery: JavaScriptObject
var _hide_callback: JavaScriptObject


func _web_hidden(_args: Array) -> void:
	if not is_node_ready(): return
	_on_pause()
	# A pending menu action or focus-out checkpoint also needs to reach
	# local storage before the browser can suspend the event loop.
	if _sync_pending: _flush_web()


func _restore_web() -> void:
	if not OS.has_feature("web"): return
	_recovery = JavaScriptBridge.get_interface("hordeRecovery")
	if not _recovery: return
	_hide_callback = JavaScriptBridge.create_callback(_web_hidden)
	_recovery.onHide(_hide_callback)
	var record = _recovery.read()
	if not record is String or record.is_empty(): return
	var json := JSON.new()
	if json.parse(record) != OK or not json.data is Dictionary: return
	var profile = json.data.get("profile")
	var encoded = json.data.get("run")
	if not _valid_profile(profile) or not encoded is String: return
	var bytes := PackedByteArray()
	if not encoded.is_empty():
		bytes = Marshalls.base64_to_raw(encoded)
		if bytes.size() < 8 or bytes.decode_u32(0) != bytes.size() - 4: return
		var data = bytes_to_var(bytes.slice(4))
		if not _valid_run(data) or not Sim.new().restore(data.sim): return
	var saved := JSON.stringify(profile).to_utf8_buffer()
	for suffix in ["", ".bak"]:
		_replace_file(SAVE + suffix, saved)
		if not bytes.is_empty(): _replace_file(RUN_FILE + suffix, bytes)
	if bytes.is_empty(): _discard_run()
	_sync_web()


func _sync_web() -> void:
	if not OS.has_feature("web") or _sync_pending: return
	_sync_pending = true
	_flush_web.call_deferred()


func _flush_web() -> void:
	if not _sync_pending: return
	_sync_pending = false
	if _recovery:
		var run := ""
		if FileAccess.file_exists(RUN_FILE):
			run = Marshalls.raw_to_base64(FileAccess.get_file_as_bytes(RUN_FILE))
		_recovery.write(JSON.stringify({"profile": save, "run": run}))
	if OS.is_userfs_persistent(): JavaScriptBridge.force_fs_sync()


func _store() -> bool:
	var bytes := JSON.stringify(save).to_utf8_buffer()
	if _replace_file(SAVE, bytes):
		_replace_file(SAVE + ".bak", bytes)
		_sync_web()
		return true
	return false


# Each run can pay twice, once before a revive and once after.
# Save the receipt with the payout before deleting either checkpoint.
func _stage(runs: int, revived: bool) -> int:
	return 2 * runs + int(revived) + 1


func _close_run() -> void:
	save.paid_stage = _stage(int(save.runs), sim.revived)
	if _store(): _discard_run()


const RUN_FILE := "user://run-v1.bin"
var _until_save := 0.0


func _discard_run() -> void:
	for path in [RUN_FILE, RUN_FILE + ".bak", RUN_FILE + ".tmp", RUN_FILE + ".bak.tmp"]:
		if FileAccess.file_exists(path): DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	_sync_web()


func _checkpoint() -> void:
	if _previous_run != null: return # Includes the benchmark results screen.
	if sim == null or sim.phase == "dead" or state in ["test", "title", "warm"] or bot_plays: return
	_until_save = 5.0
	var bytes := var_to_bytes({"sim": sim.compact_checkpoint(), "score": audio.bookmark(),
		"warning_phase": _frozen_phase(), "lesson": hud.lesson_state(),
		"shop_runes": sim.phase == "shop" and screens._name == "runes",
		"bank": _banked if _run_of == sim else 0,
		"deeds": _new_deeds if _run_of == sim else [], "exiled": _exiled_in, "runs": int(save.runs)})
	# Same length-prefixed format as FileAccess.store_var in existing saves.
	var size := bytes.size()
	bytes = PackedByteArray([0, 0, 0, 0]) + bytes
	bytes.encode_u32(0, size)
	if _replace_file(RUN_FILE, bytes):
		_replace_file(RUN_FILE + ".bak", bytes)
		_sync_web()


func _recover() -> bool:
	for path in [RUN_FILE, RUN_FILE + ".bak"]:
		if FileAccess.file_exists(path) and _resume_file(path): return true
	return false


func _valid_run(data: Variant) -> bool:
	if not data is Dictionary or not data.get("sim") is Dictionary: return false
	for key in ["bank", "exiled", "runs"]:
		if not data.get(key) is int or data[key] < 0: return false
	if not data.get("deeds") is Array: return false
	for deed in data.deeds:
		if not deed is Dictionary or not deed.has("embers"): return false
	return data.sim.get("phase") != "dead"


func _resume_file(path: String) -> bool:
	var f := FileAccess.open(path, FileAccess.READ)
	if not f or f.get_length() < 8 or f.get_32() != f.get_length() - 4: return false
	f.seek(0)
	var data = f.get_var(false)
	f.close()
	if not _valid_run(data): return false
	var resumed := Sim.new()
	if not resumed.restore(data.sim) or resumed.phase == "dead": return false
	if _stage(data.runs, resumed.revived) <= int(save.paid_stage): return false
	sim = resumed
	audio.restore_music(data.get("score"))
	var frozen: Variant = data.get("warning_phase", -1.0)
	_warning_phase = frozen if frozen is float and frozen >= 0.0 and frozen < 1.0 and sim.boss >= 0 else -1.0
	_combat = CombatFrames.new()
	_run_of = sim
	_banked = data.bank
	_new_deeds = data.deeds
	_exiled_in = data.exiled
	save.runs = data.runs
	sim.auto_bell = save.auto
	view.home(null)
	_attach()
	hud.restore_lesson(data.get("lesson"))
	hud.coach = save.runs <= 5
	hud.show_fps = false
	state = "play"
	# A reload during the shop's rune choice must not dismiss it.
	_between(data.get("shop_runes", false) == true)
	if state == "play": _on_pause()
	return true
