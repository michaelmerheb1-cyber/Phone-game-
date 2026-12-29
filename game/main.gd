extends Node
## Runs the game: input, the step loop, screens, saving and keeping the picture smooth.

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
var state := "title"            ## title, play, pause, menu, test
var save := {"best": 0, "embers": 0, "auto": true, "sound": true}
var left_over := 0.0
var drag := -1
var bot_plays := false
var _slow := 0.0
var _frames := 0
var _scale := 1.0
var _ms := 16.0
var _test := {}
var _kick := 0


func _ready() -> void:
	_load()
	add_child(audio)
	add_child(view)
	add_child(layer)
	layer.add_child(hud)
	for b in [[bell_b, _on_bell], [die_b, _on_die], [pause_b, _on_pause]]:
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
	die_b.flat = false
	die_b.visible = false
	die_b.add_theme_font_override("font", Kit.TITLE)
	die_b.add_theme_font_size_override("font_size", 20)
	for st in ["normal", "hover", "pressed", "disabled"]: die_b.add_theme_stylebox_override(st, Kit.box(Color("#efe2c6"), Kit.BRONZE, 14, 4, 2))
	for st in ["font_color", "font_hover_color", "font_pressed_color"]: die_b.add_theme_color_override(st, Color("#3a1a10"))
	layer.add_child(screens)
	screens.picked.connect(_picked)
	view.heard.connect(_heard)
	audio.on = save.sound
	get_viewport().size_changed.connect(_fit)
	# very sharp phone screens draw the hall a little smaller; words and buttons stay sharp
	var dpr := DisplayServer.screen_get_scale()
	if OS.has_feature("web"): dpr = float(JavaScriptBridge.eval("window.devicePixelRatio || 1", true))
	_scale = 0.7 if dpr >= 2.6 else (0.85 if dpr >= 1.8 else 1.0)
	get_viewport().scaling_3d_scale = _scale
	_demo()
	_fit()


func _fit() -> void:
	var s: Vector2 = get_viewport().get_visible_rect().size
	var top := 10.0
	if OS.has_feature("mobile"):
		var safe := DisplayServer.get_display_safe_area()
		top = maxf(10.0, safe.position.y * s.y / maxf(1.0, DisplayServer.window_get_size().y))
	hud.top = top
	screens.top = top
	hud.size = s
	screens.size = s
	view.fit(s)
	bell_b.position = Vector2(s.x - 106, s.y - 142)
	bell_b.size = Vector2(100, 100)
	die_b.position = Vector2(16, s.y - 128)
	die_b.size = Vector2(84, 64)
	pause_b.position = Vector2(s.x - 56, top)
	pause_b.size = Vector2(48, 48)


# ------------------------------------------------------------------ runs

## Behind the title screen the computer plays.
func _demo() -> void:
	sim = Sim.new()
	sim.embers = save.embers
	_attach()
	bot_plays = true
	state = "title"
	screens.title(save.best, save.embers)
	_buttons()


func _start() -> void:
	sim = Sim.new()
	sim.embers = int(save.embers)
	sim.calc()
	sim.hp = sim.S.hp
	sim.auto_bell = save.auto
	bot_plays = false
	_attach()
	state = "play"
	screens.close()
	hud.say("Hall 1", DB.hall[sim.hall_id].name)
	_buttons()


func _attach() -> void:
	hud.sim = sim
	screens.sim = sim
	view.watch(sim)
	left_over = 0.0


func _buttons() -> void:
	var on := state == "play"
	hud.visible = on or state in ["pause", "menu", "test"]
	bell_b.visible = on
	pause_b.visible = on


func _process(dt: float) -> void:
	dt = minf(dt, 0.1)
	_watch_speed(dt)
	var running := state in ["title", "play", "test"]
	if running:
		left_over = minf(left_over + dt, 0.07)
		while left_over >= STEP:
			left_over -= STEP
			if bot_plays:
				_kick += 1
				if _kick % 5 == 0: Bot.steer(sim)
			sim.beat_now = audio.beat
			sim.step(STEP)
			if state == "test": _test_step()
	audio.tick(dt, sim.dance() if state != "title" else 0.35, state in ["pause", "menu"])
	view.draw(dt if running or sim.phase == "won" else 0.0, audio.beat)
	sim.events.clear()
	hud.tick(dt)
	var g := sim.gates.filter(func(q): return not q.used and q.kind != "surge" and q.z > -44.0 and q.z < -3.0)
	die_b.visible = state == "play" and sim.dice > 0 and not g.is_empty()
	die_b.text = "Reroll\n%d left" % sim.dice
	if state == "play": _between()
	elif state == "title" and not (sim.phase in ["walk", "rush", "boss", "won"]):
		if sim.phase == "dead": _demo()
		else: Bot.between(sim)


## Opens the right screen when a hall ends.
func _between() -> void:
	match sim.phase:
		"spare": screens.spare()
		"keep": screens.keep()
		"shop": screens.shop()
		"door": screens.door()
		"dead":
			var best := sim.hall_no > int(save.best)
			save.best = maxi(int(save.best), sim.hall_no)
			save.embers = maxi(int(save.embers), sim.embers)
			_store()
			screens.dead(best)
		_: return
	state = "menu"
	_buttons()


func _picked(what: String, id: String) -> void:
	audio.begin()
	audio.play("click")
	match what:
		"play": _start()
		"home": _demo()
		"resume":
			state = "play"
			screens.close()
		"auto":
			save.auto = not save.auto
			sim.auto_bell = save.auto
			_store()
			screens.pause(save.auto, save.sound)
		"sound":
			save.sound = not save.sound
			audio.on = save.sound
			_store()
			if state == "pause": screens.pause(save.auto, save.sound)
			else: hud.tell("")
		"quit":
			sim.hp = 0.0
			sim.revived = true
			sim.phase = "dead"
			state = "play"
		"spare":
			sim.spare(id == "1")
			state = "play"
		"keep":
			sim.keep(id)
			state = "play"
		"buy":
			if sim.buy(int(id)): audio.play("buy")
			screens.shop()
		"restock":
			sim.restock()
			screens.shop()
		"leave":
			sim.leave_shop()
			save.embers = maxi(int(save.embers), sim.embers)
			_store()
			state = "play"
		"door":
			sim.enter(id)
			state = "play"
			screens.close()
			hud.say("Hall %d" % sim.hall_no, DB.hall[id].name)
		"revive": _pretend_ad()
		"test": _start_test()
	_buttons()


func _pretend_ad() -> void:
	for i in 3:
		screens.words("Pretend ad", "Back in %d" % (3 - i))
		await get_tree().create_timer(0.7).timeout
	sim.revive()
	state = "play"
	screens.close()
	_buttons()


func _on_bell() -> void:
	if state == "play": sim.ring()


func _on_die() -> void:
	if state == "play": sim.reroll()


func _on_pause() -> void:
	if state != "play": return
	state = "pause"
	screens.pause(save.auto, save.sound)
	_buttons()


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_WINDOW_FOCUS_OUT] and is_node_ready(): _on_pause()


## The hero follows the thumb's movement, not its place, so it never jumps and the thumb never covers it.
func _input(e: InputEvent) -> void:
	if state != "play": return
	if e is InputEventScreenTouch:
		if e.pressed and drag < 0 and e.position.y > 170.0 and not bell_b.get_global_rect().has_point(e.position) and not (die_b.visible and die_b.get_global_rect().has_point(e.position)): drag = e.index
		elif not e.pressed and e.index == drag: drag = -1
	elif e is InputEventScreenDrag and e.index == drag:
		var w: float = minf(get_viewport().get_visible_rect().size.x, 460.0)
		sim.tx = clampf(sim.tx + e.relative.x * Sim.HALF * 2.0 / (w * 0.62), -Sim.HALF, Sim.HALF)
	elif e is InputEventKey:
		if e.pressed and e.keycode == KEY_SPACE: sim.ring()
		elif e.keycode in [KEY_LEFT, KEY_A]: sim.tx = -Sim.HALF if e.pressed else sim.x
		elif e.keycode in [KEY_RIGHT, KEY_D]: sim.tx = Sim.HALF if e.pressed else sim.x


func _heard(what: String, amount: float) -> void:
	if state == "title": return
	audio.play(what, amount)
	match what:
		"rune":
			for e in sim.events:
				if e[0] == "rune": hud.tell(DB.rune[e[4]].name + (" x%d" % sim.runes[e[4]] if sim.runes[e[4]] > 1 else ""), [DB.rune[e[4]], HallView.rune_color(e[4])])
		"gem":
			for e in sim.events:
				if e[0] == "gem": hud.tell(DB.gem[e[4]].name)
		"boon":
			for e in sim.events:
				if e[0] == "boon": hud.tell(e[4])
		"seal": hud.tell("Seal, +10 health")
		"ember": hud.tell("Ember, +10 health for good")
		"rush": hud.say("Rush!", "Gold is doubled")
		"boss": hud.say(sim.boss_def.name, "Stay out of the red")
		"won": hud.say("It falls", "")
		"steal": hud.tell("It took some of your gold")


# ------------------------------------------------------------------ smoothness

## Draws the hall smaller, then fewer shots, if the phone can't keep up. Goes back up when it can.
func _watch_speed(dt: float) -> void:
	_ms = lerpf(_ms, dt * 1000.0, 0.05)
	hud.fps_text = "%d fps  %d monsters  %d shots  %d%%" % [roundi(1000.0 / maxf(1.0, _ms)), sim.n, sim.sn, int(_scale * 100)]
	if OS.has_feature("headless") or _test.get("fixed", false): return
	_slow += dt
	_frames += 1
	if _frames < 45: return
	var avg := _slow / _frames
	_slow = 0.0
	_frames = 0
	if avg > 0.021:
		if _scale > 0.5:
			_scale = maxf(0.5, _scale - 0.1)
			get_viewport().scaling_3d_scale = _scale
		else: sim.shot_cap = maxi(160, sim.shot_cap - 50)


## Speed test: 300 dancing monsters, then a build so full of spread that shots fill the hall.
func _start_test() -> void:
	sim = Sim.new(7)
	bot_plays = false
	_attach()
	state = "test"
	screens.close()
	hud.show_fps = true
	sim.plan = []
	sim.hall_no = 3
	_test = {"t": 0.0, "part": 0, "times": [], "out": []}
	hud.say("300 monsters", "Leave it alone for 20 seconds")


func _test_step() -> void:
	sim.hp = sim.S.hp
	sim.phase = "walk"
	sim.t = 60.0
	while sim.n < 300:
		var i := sim.spawn(0, randf_range(-3.5, 3.5), randf_range(-50.0, -4.0))
		if i < 0: break
	if _test.part == 0:
		for i in sim.n:
			sim.mhp[i] = maxf(sim.mhp[i], 60.0)
			if sim.mz[i] > -1.4: sim.mz[i] -= 44.0


func _physics_process(dt: float) -> void:
	if state != "test": return
	_test.t += dt
	if _test.t > 1.0: _test.times.append(1.0 / maxf(1.0, Engine.get_frames_per_second()))
	if _test.t < 10.0: return
	var fps: Array = _test.times.map(func(q): return 1.0 / q)
	fps.sort()
	var mean := 0.0
	for q in fps: mean += q
	_test.out.append([mean / maxf(1.0, fps.size()), fps[int(fps.size() * 0.05)] if fps.size() else 0.0])
	_test.t = 0.0
	_test.times = []
	_test.part += 1
	if _test.part == 1:
		sim.runes = {"side": 6, "crank": 8, "wild": 4, "triple": 2, "arc": 3, "drill": 1}
		sim.calc()
		hud.say("Huge spread build", "10 seconds")
	else:
		var o: Array = _test.out
		state = "menu"
		hud.show_fps = false
		var words := "300 monsters: %d frames a second, lowest %d\nHuge spread: %d frames a second, lowest %d\nHall drawn at %d%% size" % [o[0][0], o[0][1], o[1][0], o[1][1], int(_scale * 100)]
		screens.result("Speed test", words)
		_test = {}
		_buttons()


# ------------------------------------------------------------------ saving

func _load() -> void:
	if FileAccess.file_exists(SAVE):
		var d = JSON.parse_string(FileAccess.get_file_as_string(SAVE))
		if d is Dictionary: save.merge(d, true)


func _store() -> void:
	var f := FileAccess.open(SAVE, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(save))
