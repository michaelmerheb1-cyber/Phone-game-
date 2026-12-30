class_name Hud
extends Control
## Everything drawn over the hall while playing. Laid out for a 390 wide upright phone.
var sim: Sim
var low := 0.0:             ## space for the home bar
	set(value):
		low = value
		_position_stats()
var top := 10.0:            ## space for the notch
	set(value):
		top = value
		_badges.queue_redraw()
var show_fps := false
var note := ""             ## big words in the middle
var note_small := ""
var note_t := 0.0
var count_in := 0.0
var toast := ""
var toast_t := 0.0
var toast_icon: Array = []
var _gold := 0.0
var _hp := 1.0
var _hurt := 0.0
var _last_stats := {}
var _changes := Vector4.ZERO
var _last_values := Vector4.ZERO
const STAT_KEYS := ["damage", "firerate", "armor_now", "side"]
var clock := 0.0
const ORB := preload("res://textures/15-orb.png")
const PLATE := preload("res://textures/15-plate.png")
var fps_text := ""
var beat := 0.0
var hero_px := Vector2.ZERO
var coach := true          ## the first runs also say which rune fits what comes next
var lesson := 9            ## which hint comes next, 9 = none
var _ring_word := ""
var _ring_t := 0.0
var _ring_good := 0
var _dark := GradientTexture2D.new()


# Keep the geometry of the four icons between frames. Redrawing it
# with every beat makes the compatibility renderer rebuild its buffers.
var _badges := Node2D.new()
var _stat_plate := Node2D.new()
var _stat_numbers := Node2D.new()


func _position_stats() -> void:
	_stat_plate.position = stats_rect().position
	_badges.queue_redraw()


var _hits := Node2D.new()


func _ready() -> void:
	_hits.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(_hits)
	add_child(_badges)
	_badges.draw.connect(_draw_badges)
	add_child(_stat_plate)
	_stat_plate.add_child(_stat_numbers)
	_stat_plate.draw.connect(_draw_stat_plate)
	_stat_numbers.draw.connect(_draw_stat_numbers)
	resized.connect(_position_stats)
	_position_stats()
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dark.gradient = Gradient.new()
	_dark.gradient.set_color(0, Color(0.03, 0.01, 0.05, 0.0))
	_dark.gradient.set_color(1, Color(0.03, 0.01, 0.05, 0.62))
	_dark.gradient.set_offset(0, 0.45)
	_dark.fill = GradientTexture2D.FILL_RADIAL
	_dark.fill_from = Vector2(0.5, 0.45)
	_dark.fill_to = Vector2(1.08, 1.0)


## How well the bell was timed.
func rang(how: String, chain: int) -> void:
	_rang = true
	_ring_good = {"weak": 0, "good": 1, "perfect": 2}[how]
	_ring_word = ["Off the beat", "Good", "On the beat!" if chain < 2 else "On the beat x%d" % chain][_ring_good]
	_ring_t = 0.9


func say(big: String, small := "", t := 1.8) -> void:
	note = big
	note_small = small
	note_t = t


func tell(t: String, icon: Array = []) -> void:
	toast = t
	toast_icon = icon
	toast_t = 1.6


func watch(run: Sim) -> void:
	sim = run
	_rang = false
	_again = 0
	_had.clear()
	_badge_stats = {}
	_last_stats = sim.S
	_last_values = _live_values()
	_changes = Vector4.ZERO
	_stat_numbers.queue_redraw()
	_sync_badges()
	_stat_plate.visible = sim.phase in ["walk", "rush", "boss"]
	count_in = 0.0
	_hp = sim.hp / sim.S.hp
	_gold = sim.gold
	_hurt = 0.0
	_ow_t = -9.0
	_ring_t = 0.0
	note_t = 0.0
	toast_t = 0.0
	omen_t = 0.0
	floats.clear()


func _live_values() -> Vector4:
	return Vector4(snappedf(sim.shot_damage(), 0.1), snappedf(sim.volley_rate(), 0.1), snappedf(sim.armor(), 0.01), sim.side_shots())


func tick(dt: float) -> void:
	omen_t = maxf(0.0, omen_t - dt)
	clock += dt
	var fading := _changes != Vector4.ZERO
	for i in 4: _changes[i] = move_toward(_changes[i], 0.0, dt)
	# Only compare permanent upgrades. Light, stun and temporary fire
	# rate effects can change the displayed numbers on every frame.
	var values := _live_values()
	if not is_same(_last_stats, sim.S):
		for i in 4:
			var key: String = STAT_KEYS[i]
			if sim.S.get(key, 0.0) != _last_stats.get(key, 0.0) or (i == 1 and sim.S.get("side", 0) != _last_stats.get("side", 0)):
				_changes[i] = signf(values[i] - _last_values[i]) * 1.25
		_last_stats = sim.S
	_sync_badges()
	_stat_plate.visible = sim.phase in ["walk", "rush", "boss"]
	if fading or _changes != Vector4.ZERO or values != _last_values:
		_stat_numbers.queue_redraw()
	_last_values = values
	for q in floats: q[2] -= dt
	_count(dt)
	floats = floats.filter(func(q): return q[2] > 0.0)
	note_t -= dt
	toast_t -= dt
	_ring_t -= dt
	_teach()
	_hurt = maxf(0.0, _hurt - dt * 2.5)
	_gold = sim.gold if sim.phase == "won" else lerpf(_gold, sim.gold, minf(1.0, dt * 10.0))
	var h: float = sim.hp / sim.S.hp
	if h < _hp - 0.004: _hurt = 1.0
	_hp = h
	queue_redraw()


## Save the lesson index rather than localized text.
const HINTS := ["Drag to steer. Cross a banner to choose", "Tap when the ring closes on the bell",
	"Numbers show enemy health", "Kill the colored ones, get what they carry"]


func lesson_state() -> Dictionary:
	return {"step": lesson, "again": _again, "rang": _rang, "hint": HINTS.find(note_small) if note_t > 0.0 else -1, "left": note_t}


func restore_lesson(data: Variant) -> void:
	lesson = 9
	_again = 0
	_rang = sim.last_perfect >= 0.0
	if not _opening() or not data is Dictionary or data.get("step") not in [0, 1, 2, 3, 9]: return
	lesson = data.step
	_rang = _rang or (data.get("rang") is bool and data.rang)
	if data.get("again") is int: _again = clampi(data.again, 0, 2)
	if data.get("hint") is int and data.hint >= 0 and data.hint < HINTS.size() and data.get("left") is float:
		if data.hint == 1 and (_rang or sim.auto_bell): return
		say("", HINTS[data.hint], clampf(data.left, 0.0, 5.0))


## The first run explains itself, one line at a time.
var _rang := false          ## he has rung it himself
var _again := 0


func _opening() -> bool:
	return sim.hall_no == 1 and sim.phase in ["walk", "rush"] and sim.boss < 0


func _teach() -> void:
	if sim == null: return
	if not _opening():
		lesson = 9
		if note == "" and note_small in HINTS: note_t = 0.0
		return
	var skip_bell := _rang or sim.auto_bell
	if note_small == HINTS[1] and (skip_bell or sim.bell < 0.95): note_t = 0.0
	if lesson >= 9 or note_t > 0.0: return
	if lesson == 0 and sim.t > 0.2:
		lesson = 1
		say("", HINTS[0], 3.4)
	elif lesson == 1 and sim.t > 5.0:
		if skip_bell:
			lesson = 2
		elif sim.bell >= 1.0:
			lesson = 2
			say("", HINTS[1], 5.0)
	elif lesson in [2, 3] and not skip_bell and sim.t > 23.0 and sim.bell >= 1.0 and _again < 1:
		_again += 1
		say("", HINTS[1], 5.0)
	elif lesson == 2 and sim.t > 17.0: lesson = 3; say("", HINTS[2], 3.6)
	elif lesson == 3 and sim.t > 30.0: lesson = 9; say("", HINTS[3], 3.6)


## One short shout over the hero, where nothing else is written.
func shout(t: String) -> void:
	toast = t
	toast_icon = []
	toast_t = 1.2


# Fade text and outline together through alpha. Varying stroke width
# every frame rasterizes a separate glyph set for each thickness.
func _text(at: Vector2, t: String, fs: int, c: Color, align := 0, f: Font = Kit.TITLE, edge := 6) -> void:
	var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var p := at - Vector2(w * 0.5 * align, 0)
	if edge > 0: draw_string_outline(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, edge, Color(0.08, 0.02, 0.01, 0.95 * c.a * c.a))
	draw_string(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, c)


# Same outlined digit cells used for enemy HP. Keep the count-up and
# size animation independent of font rasterization.
const DIGITS := preload("res://textures/digits.png")
const DIGIT_STEP := 0.56


func _hit_number(at: Vector2, text: String, height: float, color: Color) -> void:
	var step := height * DIGIT_STEP
	var pos := at - Vector2(((text.length() - 1) * step + height) * 0.5, height * 0.88)
	for i in text.length():
		var cell := 15 if i == 0 else text.unicode_at(i) - 48
		var source := Rect2((cell % 4) * 128, (cell / 4) * 128, 128, 128)
		DIGITS.draw_rect_region(_hits.get_canvas_item(), Rect2(pos, Vector2.ONE * height), source, color)
		pos.x += step


func _bar(r: Rect2, q: float, c: Color, back := Color("#1d0d0bdd")) -> void:
	draw_style_box(Kit.box(back, Kit.BRONZE, int(r.size.y * 0.5), 2, 0), r)
	var i := r.grow(-3)
	i.size.x *= clampf(q, 0.0, 1.0)
	if q > 0.0: i.size.x = maxf(i.size.x, i.size.y)      # the last drop still shows
	if q > 0.0: draw_style_box(Kit.box(c, Color.TRANSPARENT, int(i.size.y * 0.5), 0, 0), i)


func _draw() -> void:
	RenderingServer.canvas_item_clear(_hits.get_canvas_item())
	if sim == null or sim.phase in ["spare", "keep", "shop", "door"]: return
	var w := size.x
	var h := size.y
	draw_texture_rect(_dark, Rect2(0, 0, w, h), false)
	var foot := h - low
	# red edge when hurt or low
	var low := 0.35 * (0.6 + 0.4 * sin(clock * 6.0)) if _hp < 0.3 and sim.phase != "dead" else 0.0
	var red := maxf(_hurt * 0.55, low)
	if red > 0.01:
		for i in 6:
			var g := 7.0 * i
			draw_rect(Rect2(g, g, w - g * 2, h - g * 2), Color(0.9, 0.08, 0.03, red * (1.0 - i / 6.0) * 0.5), false, 7.0)
	# health
	var c := health_center()
	draw_texture_rect(ORB, Rect2(c - Vector2(38, 38), Vector2(76, 76)), false)
	var q := clampf(_hp, 0.0, 1.0)
	if q < 0.98:
		var pts := PackedVector2Array()
		var y := 27.0 - 54.0 * q
		var a0 := asin(clampf(y / 27.0, -1.0, 1.0))
		for i in 21:
			var a := lerpf(PI - a0, TAU + a0, i / 20.0)
			pts.append(c + Vector2(cos(a), sin(a)) * 27.0)
		draw_colored_polygon(pts, Color(0.09, 0.02, 0.02, 0.86))       # the empty part of the glass
	var hpv := maxf(1.0, ceilf(sim.hp)) if sim.phase != "dead" else 0.0
	_text(c + Vector2(0, 8), str(int(hpv)) if hpv < 10000.0 else DB.short(hpv), 21 if hpv < 1000.0 else 19, Color.WHITE, 1)
	# The gold rim drains in real combat time, including after a restore.
	if sim.safe > 0.0:
		draw_arc(c, 39, -PI * 0.5, -PI * 0.5 + TAU * minf(1.0, sim.safe / 3.0), 48, Color("#fff5ae"), 4, true)
	# gold and seals, left of the pause button
	if sim.boss < 0: _text(Vector2(w - 66, top + 32), DB.short(_gold), 25, Kit.GOLD, 2)
	if sim.boss < 0: Kit.disc(self, Vector2(w - 66 - Kit.TITLE.get_string_size(DB.short(_gold), HORIZONTAL_ALIGNMENT_LEFT, -1, 25).x - 14, top + 24), 8, Kit.GOLD)
	# way to the boss
	if sim.boss >= 0:
		var r := Rect2(92, top + 26, w - 92 - 66, 22)
		_text(Vector2(r.get_center().x, top + 18), sim.boss_def.name, 20, Color("#ffd9a8"), 1)
		_bar(r, sim.mhp[sim.boss] / sim.mmax[sim.boss], Kit.RED)
		_boss_readout(r, w, foot)
	_omen(w, top)
	if sim.phase in ["walk", "rush"]:
		_road(Rect2(17, top + 122, 13, foot - 190.0 - top - 122.0))
	if sim.cap_i >= 0 and sim.boss < 0:
		var r := Rect2(w * 0.5 - 96, top + 74, 192, 16)
		if note_t <= 0.0: _text(Vector2(w * 0.5, top + 68), sim.captain().name, 18, Color("#ffd9a8"), 1)
		_bar(r, sim.mhp[sim.cap_i] / sim.mmax[sim.cap_i], Kit.RED)
	# how much of the hall burns. Empty means the dark bites
	if sim.phase in ["walk", "rush"]:
		var r := Rect2(110, top + 16, maxf(60.0, w - 92 - 168), 15)
		var burning := sim.flare_on > 0.0
		var lv: float = 1.0 if burning else sim.light
		var low_ := lv < 0.14 and not burning
		_bar(r, lv, (Color("#fff0a0") if fposmod(clock, 0.24) < 0.12 else Kit.GOLD) if burning else (Color("#5a7dff") if low_ and fposmod(clock, 0.5) < 0.25 else Kit.FIRE))
		var fc := Vector2(100, top + 23)
		var fs := 1.0 + 0.12 * exp(-4.5 * fposmod(beat, 1.0))
		_flame(fc + Vector2(0, 2), 13.0 * fs, Color("#ff7a26") if not low_ else Color("#4a62c8"))
		_flame(fc + Vector2(0, 5), 7.0 * fs, Color("#ffe27a") if not low_ else Color("#a8b8ff"))
		if burning: draw_arc(fc, 15.0, -PI * 0.5, -PI * 0.5 + TAU * clampf(sim.flare_on / maxf(0.1, sim.S.flare_len), 0.0, 1.0), 32, Color("#fff6c8"), 4.0, true)      # how long it still burns
		if lv < 0.02 and not burning and coach and fposmod(clock, 9.0) < 3.0 and note_t <= 0.0: _text(Vector2(r.position.x + 6, top + 50), "The dark bites", 15, Color("#a8b8ff"), 0, Kit.TEXT, 4)
	# the bell. When it is ready a ring closes in on it with every beat: tap when they meet
	var b := Vector2(w - 56, foot - 92)
	var on_beat := sim.off_beat() <= 0.17
	draw_texture_rect(PLATE, Rect2(b - Vector2(44, 44), Vector2(88, 88)), false, Color.WHITE if sim.bell >= 1.0 else Color(0.55, 0.50, 0.52))
	if sim.bell < 1.0: draw_arc(b, 39, -PI * 0.5, -PI * 0.5 + TAU * sim.bell, 40, Kit.FIRE, 7, true)
	else:
		var f := fposmod(beat, 1.0)
		draw_arc(b, 43, 0, TAU, 48, Color("#fff6c8") if on_beat else Color("#d89a3a"), 7 if on_beat else 4, true)
		draw_arc(b, 43.0 + 30.0 * (1.0 - f), 0, TAU, 48, Color(1.0, 0.89, 0.48, 0.25 + 0.75 * f), 4, true)
	var k := 1.0 + (0.14 * exp(-5.0 * fposmod(beat, 1.0)) if sim.bell >= 1.0 else 0.0)
	_bell(b + Vector2(0, 2), 21.0 * k, Color("#3a160c"))
	_bell(b, 20.0 * k, Color("#ffe39a") if sim.bell >= 1.0 else Color("#a88058"))
	_offer(w, foot)
	# what he got and what it cost him, rising over his head
	# Lay out newest first. At the wall, damage and rewards must share
	# one side of the keeper. Reserve the full height of each line.
	var below := INF
	for index in range(floats.size() - 1, -1, -1):
		var fl_: Array = floats[index]
		var a_: float = clampf(fl_[2] * 2.5, 0.0, 1.0)
		var up_: float = (1.5 - fl_[2]) * 34.0
		var space := maxf(90.0, w * 0.5 - 32.0)
		var hit: bool = fl_[0].begins_with("-")
		var font_size: float
		var half_: float
		if hit:
			var cells: float = fl_[0].length() * DIGIT_STEP
			font_size = minf(fl_[3] * 1.18, space / cells)
			half_ = cells * font_size * 0.5
		else:
			font_size = _card_size(Kit.TITLE, fl_[0], space, fl_[3])
			half_ = Kit.TITLE.get_string_size(fl_[0], HORIZONTAL_ALIGNMENT_LEFT, -1, int(font_size)).x * 0.5
		var cost: String = fl_[5]
		var small := _card_size(Kit.TEXT, cost, space, 17) if cost != "" else 0
		if small > 0: half_ = maxf(half_, Kit.TEXT.get_string_size(cost, HORIZONTAL_ALIGNMENT_LEFT, -1, small).x * 0.5)
		var at_: Vector2
		if hit:      # what it costs him stands beside him, on the side away from the good news: never on him, never on a banner
			var left_ := hero_px.x < w * 0.52 and hero_px.x - half_ * 2.0 - 58.0 > 60.0 or hero_px.x + half_ * 2.0 + 58.0 > w - 8.0
			at_ = Vector2(clampf(hero_px.x + (half_ + 54.0) * (-1.0 if left_ else 1.0), 24.0 + half_, w - 10.0 - half_), hero_px.y + 124.0)
		else:      # what he picks up stands right beside him, on the side with room
			var right_ := hero_px.x < w * 0.52
			at_ = Vector2(clampf(hero_px.x + (half_ + 52.0) * (1.0 if right_ else -1.0), 26.0 + half_, w - 12.0 - half_), hero_px.y + 92.0)
		var line := at_ + Vector2(0, -26.0 - up_ - fl_[4])
		line.y = minf(line.y, below)
		if small > 0:
			_text(line, cost, small, Color(Color("#ffae95"), a_), 1, Kit.TEXT, 7)
			line.y -= 21
		below = line.y - ceilf(font_size * 0.82) - 9.0
		if hit:
			_hit_number(line, fl_[0], font_size, Color(fl_[1], a_))
		else:
			_text(line, fl_[0], int(font_size), Color(fl_[1], a_), 1, Kit.TITLE, 7)
	if _ring_t > 0.0:
		var a := clampf(_ring_t * 4.0, 0.0, 1.0)
		var up := (0.9 - _ring_t) * 26.0
		# how well it was rung stands over the bell itself
		var guarded := sim.boss >= 0 and sim.boss_wind > 0 and sim.boss_guard > 0
		var fs: int = _card_size(Kit.TITLE, _ring_word, 145, 18 if guarded else 21)
		_text(Vector2(w - 12.0, stats_rect().position.y - 7.0 - up * 0.5), _ring_word, fs, Color([Color("#b8a8b8"), Color("#ffd98a"), Color("#fff2a0")][_ring_good], a), 2, Kit.TITLE, 9)
	# surge
	# one line of news at a time, always in the same place under the bars
	var slot := top + 128.0
	if sim.surge_t > 0.0 and note_t <= 0.0 and count_in <= 0.0:
		var p := 1.0 + 0.08 * sin(clock * 22.0)
		var small_ := sim.boss >= 0      # at the boss it steps aside, off his face
		var at_s := Vector2(w * 0.5, slot + 14.0) if not small_ else Vector2(52.0, slot + 62.0)
		# Pulse the existing glyphs without creating a new font size every frame.
		draw_set_transform(at_s, 0.0, Vector2(p, p))
		_text(Vector2.ZERO, "x%d" % int(sim.surge), 54 if not small_ else 36, Kit.BLUE, 1, Kit.TITLE, 14 if not small_ else 10)
		draw_set_transform(Vector2.ZERO)
		var wide_ := 100.0 if not small_ else 70.0
		_bar(Rect2(at_s.x - wide_ * 0.5, at_s.y + 10.0, wide_, 11), sim.surge_fraction(), Kit.BLUE)
		_text(at_s + Vector2(0, 43), "%.1f s" % maxf(0.1, sim.surge_t), 19, Color.WHITE, 1, Kit.TEXT, 7)
	# words
	if count_in > 0:
		_return_to_play(Vector2(w * 0.5, slot))
	elif note_t > 0.0:
		var ny := slot + 8.0
		if note == "":       # a hint: down by the thumb, on its own plate
			ny = top + 98.0
			var hw := minf(w - 116.0, Kit.TEXT.get_string_size(note_small, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x + 30.0)      # clear of the meters on the left and the runes on the right
			draw_style_box(Kit.box(Color(0.08, 0.03, 0.05, 0.96 * clampf(note_t * 3.0, 0.0, 1.0)), Color(Kit.BRONZE, clampf(note_t * 3.0, 0.0, 1.0)), 12, 2, 0), Rect2(w * 0.5 - hw * 0.5, ny + 6, hw, 32))
		var a := clampf(note_t * 3.0, 0.0, 1.0)
		var fs := 38
		while fs > 26 and Kit.TITLE.get_string_size(note, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > w - 40: fs -= 2
		_text(Vector2(w * 0.5, ny), note, fs, Color(1, 0.9, 0.72, a), 1, Kit.TITLE, 12)
		if note_small != "": _text(Vector2(w * 0.5, ny + 28), note_small, _fit(note_small, w - 136.0), Color(1, 0.85, 0.65, a), 1, Kit.TEXT, 7)
	if toast_t > 0.0 and count_in <= 0.0:
		var a := clampf(toast_t * 3.0, 0.0, 1.0)
		var age := 1.6 - toast_t
		if not toast_icon.is_empty() and age < 0.62:       # what you took, big, over the hero
			var z := 78.0 * (0.55 + 0.45 * minf(1.0, age * 9.0)) * (1.0 + 0.25 * maxf(0.0, 0.16 - age))
			Icon.paint(self, Rect2(hero_px + Vector2(-z * 0.5, -z - 8.0 - age * 26.0), Vector2(z, z)), toast_icon[0], toast_icon[1], toast_icon[0].name.left(1))
		var quiet := note_t > 0.0 or sim.surge_t > 0.0
		if not quiet and sim.boss >= 0:      # the window behind is bright, so the words get a plate
			var tw := Kit.TITLE.get_string_size(toast, HORIZONTAL_ALIGNMENT_LEFT, -1, 23).x + 28.0
			draw_style_box(Kit.box(Color(0.08, 0.03, 0.05, 0.85 * a), Color(Kit.BRONZE, a), 12, 2, 0), Rect2(w * 0.5 - tw * 0.5, slot - 24, tw, 34))
		if not quiet: _text(Vector2(w * 0.5, slot), toast, 23, Color(1, 0.95, 0.85, a), 1, Kit.TITLE, 8)
	if show_fps: _text(Vector2(8, foot - 12), fps_text, 13, Color("#b9ffb0"), 0, Kit.TEXT, 4)


func _return_to_play(center: Vector2) -> void:
	var remaining := count_in * Sim.BPM / 60.0
	var number := clampi(ceili(remaining), 1, 3)
	var panel := Rect2(center - Vector2(119, 29), Vector2(238, 58))
	draw_style_box(Kit.box(Color("#1b0d0ef5"), Kit.BRONZE, 18, 2, 0), panel)
	var dial := center - Vector2(88, 0)
	draw_arc(dial, 21, 0, TAU, 48, Color("#724122"), 3, true)
	draw_arc(dial, 21, -PI / 2, TAU * (remaining - number + 1) - PI / 2, 48, Kit.GOLD, 4, true)
	_text(dial + Vector2(0, 9), str(number), 26, Kit.GOLD, 1, Kit.TITLE, 0)
	_text(center + Vector2(25, -2), "Get ready", 21, Kit.INK, 1, Kit.TITLE, 0)
	_text(center + Vector2(25, 17), "Drag to start now", 16, Kit.SOFT, 1, Kit.TEXT, 0)


func _fit(s: String, room: float) -> int:
	for q in [18, 17, 16, 15, 14, 13]:
		if Kit.TEXT.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, q).x < room: return q
	return 12


## [words, color, seconds left, size, rise offset, tradeoff]
var floats: Array = []


## What a hit cost. Hits that come close together add up in one number, so a crowd does not leave a ladder of them.
var _ow := 0.0
var _ow_t := -9.0      ## when this number began. After a second a new one starts, so it never says more than one blow cost
var _ow_shown := 0.0      ## it counts up to what the hits together cost
var _ow_big := 0.0        ## the worst single hit in it, as a part of all his health: only that makes it big
func ouch(amount: float, all: float) -> void:
	for q in floats:
		if q[0].begins_with("-") and q[2] > 0.7 and clock - _ow_t < 0.9:
			_ow += amount
			_ow_big = maxf(_ow_big, amount / all)
			q[2] = 1.5
			return
	_ow = amount
	_ow_t = clock
	_ow_big = amount / all
	_ow_shown = amount * 0.4
	floats = floats.filter(func(q): return not q[0].begins_with("-"))      # one pain number at a time
	rise("-%d" % int(_ow_shown), Color("#ff5a48"), 22)


func _count(dt: float) -> void:
	_ow_shown = minf(_ow, _ow_shown + (_ow * 2.5 + 20.0) * dt)
	for q in floats:
		if q[0].begins_with("-"):
			q[0] = "-%d" % int(_ow_shown)
			q[3] = lerpf(q[3], 22.0 + 16.0 * clampf(_ow_big / 0.25, 0.0, 1.0), minf(1.0, dt * 14.0))


func rise(t: String, c: Color, sz := 24, cost := "") -> void:
	for q in floats:      # the same thing twice is one line with a number
		var many: PackedStringArray = q[0].split("  x")
		if many[0] == t and q[5] == cost and q[2] > 0.3:
			q[0] = "%s  x%d" % [t, (int(many[1]) if many.size() > 1 else 1) + 1]
			q[2] = 1.5
			return
	if floats.size() > 3: floats.pop_front()
	for q in floats:      # the ones before it make room
		q[4] += 27.0 if cost == "" else 48.0
		q[2] = minf(q[2], 1.1)
	floats.append([t, c, 1.5, sz, 0.0, cost])


# The marker represents the keeper's body. The gun is offset to the right.
static func lane_fraction(body_x: float) -> float:
	return clampf(inverse_lerp(Sim.LEFT + Sim.BODY, Sim.HALF + Sim.BODY, body_x), 0.0, 1.0)



const ATTACK := {
	"pour": "Leave the wax lane", "march": "Move wide", "pour2": "Two strikes",
	"sweep": "Find the gap", "swing": "Cross behind the fire", "keys": "Switch lanes",
	"flood": "Hold the center", "drop": "Dodge the circles", "rain": "Keep moving",
	"charge": "Avoid the thorns", "roots": "Slip between roots", "cage": "Dodge inside the ice",
	"clapper": "Swing • watch the walls", "hush": "Find the lit gap", "steal": "Dodge to keep your gold",
	"crowd": "Reinforcements"
}


func _boss_readout(r: Rect2, w: float, foot: float) -> void:
	var center := r.get_center().x
	var y := r.end.y + 21
	var hint := ""
	var ink := Color("#ffdeb2")
	match sim.boss_def.id:
		"silence":
			_bar(Rect2(r.position.x, y - 16, r.size.x, 8), sim.light, Kit.FIRE)
			y += 11
			if sim.light < 0.26: hint = "Kill the crowd for light"
		"paymaster":
			hint = "Aim inside" if sim.door > 0.5 else "Armored"
			hint += "  ·  %d gold" % int(sim.gold)
			if sim.stolen > 0:
				_text(Vector2(center, y + 20), "Win back %d gold" % sim.stolen, 15, Color("#ffad89"), 1, Kit.TEXT, 4)
			if sim.door > 0.5: ink = Kit.GOLD
		"gardeners":
			var mate := sim.mk.find(DB.kind["thin"])
			if mate >= 0 and mate < sim.n:
				ink = Color("#87ffc2")
				_bar(Rect2(r.position.x, y - 16, r.size.x, 8), sim.mhp[mate] / sim.mmax[mate], ink)
				y += 11
				hint = "Healer on the right"
			elif sim.fight > 1.0: hint = "Healer returns in %ds" % ceili(sim.mate_t)
	if hint != "": _text(Vector2(center, y), hint, 15, ink, 1, Kit.TEXT, 4)
	if sim.zones.is_empty() and sim.boss_wind <= 0: return
	if not sim.zones.is_empty() and sim.zones.all(sim.blocks_floor):
		_text(Vector2((w - 100) * 0.5, foot - 122), "Soot Mask blocks the fire", 18, Color("#72ffd5"), 1)
		return
	# Project the whole reachable floor into a strip above the thumb. The next
	# strike fills from the bottom. Later rows of keys must not hide this one.
	var band := Rect2(22, foot - 110, w - 144, 22)
	var mid := band.get_center().x
	var exposed := false
	draw_style_box(Kit.box(Color("#120d19ee"), Kit.BRONZE, 6, 1, 0), band.grow(3))
	for z in sim.zones:
		if z.wait > 0 or (z.t <= 0 and z.stay <= 0) or sim.blocks_floor(z): continue
		var radius: float = z.w * 0.5 + 0.1
		var left := band.position.x + lane_fraction(z.x - radius) * band.size.x
		var right := band.position.x + lane_fraction(z.x + radius) * band.size.x
		if sim.in_strike(z): exposed = true
		if left >= right: continue
		var fill := clampf(1.0 - z.t / z.m, 0.0, 1.0)
		var color := Color("#ff5850") if not z.iron else Color("#cc8aff")
		draw_rect(Rect2(left, band.position.y, right - left, band.size.y), Color(color, 0.36))
		draw_rect(Rect2(left, band.position.y, right - left, 2.0), color)
		draw_rect(Rect2(left, band.end.y - band.size.y * fill, right - left, band.size.y * fill), color)
	var pos := Vector2(band.position.x + lane_fraction(sim.x + Sim.BODY) * band.size.x, band.get_center().y)
	Kit.disc(self, pos, 13, Color("#120d19"))
	if exposed:
		Kit.disc(self, pos, 10, Color("#fff9d7"))
		draw_line(pos + Vector2.UP * 7, pos + Vector2.DOWN, Color.BLACK, 3.5)
		Kit.disc(self, pos + Vector2.DOWN * 5, 1.9, Color.BLACK)
	else:
		Kit.disc(self, pos, 9, Color("#72ffd5"))
		Kit.disc(self, pos, 4, Color("#120d19"))
	var callout: String = ATTACK.get(sim.boss_move, "")
	if sim.boss_move == "swing":
		for z in sim.zones:
			if z.t <= 0 or not z.has("sweep_side"): continue
			var side: float = z.sweep_side
			var dest := band.position.x + lane_fraction(side * 1.05) * band.size.x
			var here := (sim.x + Sim.BODY) * side > 0.15 and not exposed
			callout = ("Hold " if here else "Move ") + ("right" if side > 0 else "left")
			draw_line(Vector2(dest - 12, band.end.y + 7), Vector2(dest + 12, band.end.y + 7), Color("#72ffd5"), 4)
			break
	# Keep the dodge instruction even when the bell is ready.
	_text(Vector2(mid, band.position.y - 12), callout, _card_size(Kit.TITLE, callout, band.size.x, 19), Color("#fff1ca"), 1, Kit.TITLE, 5)
	if sim.boss_wind > 0 and (sim.boss_guard > 0 or sim.bell >= 1.0):
		var guarded := sim.boss_guard > 0
		var cue := "Guarded · no interrupt" if guarded else "Ring on beat to stop it"
		var rim := Color("#dbacff") if guarded else Kit.GOLD
		var tag := Rect2(mid - 106, band.position.y - 62, 212, 29)
		draw_style_box(Kit.box(Color("#1a101bf5"), rim, 9, 2, 0), tag)
		var at := Vector2(tag.position.x + 18, tag.get_center().y)
		if guarded:
			draw_colored_polygon(PackedVector2Array([at + Vector2(-8,-7), at + Vector2(0,-9), at + Vector2(8,-7), at + Vector2(7,3), at + Vector2(0,9), at + Vector2(-7,3)]), rim)
		else:
			_bell(at, 9.0, rim)
		_text(Vector2(mid + 11, tag.end.y - 8), cue, 16, rim, 1, Kit.TITLE, 0)


func stats_rect() -> Rect2:
	return Rect2(size.x - 90, size.y - low - 261, 82, 110)


const HEALTH_STAT := 4


func health_center() -> Vector2:
	return Vector2(44, top + 40)


func stat_at(p: Vector2) -> int:
	if p.distance_squared_to(health_center()) <= 38.0 * 38.0: return HEALTH_STAT
	var box := stats_rect()
	if not box.has_point(p): return -1
	return clampi(floori((p.y - box.position.y - 3.0) / 26.0), 0, 3)


func _draw_stat_plate() -> void:
	_stat_plate.draw_style_box(Kit.box(Color("#190f19ed"), Kit.BRONZE, 12, 2, 0), Rect2(Vector2.ZERO, stats_rect().size))
	for i in 4:
		var at := Vector2(16, 16 + 26 * i)
		var ink: Color = [Color("#ff8651"), Kit.GOLD, Color("#bcd9ff"), Color("#68efdb")][i]
		if i > 0: _stat_plate.draw_line(at + Vector2(-9,-13), at + Vector2(58,-13), Color("#604337"))
		match i:
			0:
				_stat_plate.draw_circle(at, 7, ink, false, 2, true)
				_stat_plate.draw_circle(at, 2.6, ink)
				for d in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
					_stat_plate.draw_line(at + d * 5, at + d * 10, ink, 2, true)
			1:
				for j in 2:
					var v := at + Vector2(j * 7 - 6, 0)
					_stat_plate.draw_polyline(PackedVector2Array([v + Vector2(0,-7), v + Vector2(6,0), v + Vector2(0,7)]), ink, 3, true)
			2:
				_stat_plate.draw_colored_polygon(PackedVector2Array([at+Vector2(-7,-6), at+Vector2(0,-9), at+Vector2(7,-6), at+Vector2(6,3), at+Vector2(0,9), at+Vector2(-6,3)]), ink)
				_stat_plate.draw_line(at+Vector2(0,-5), at+Vector2(0,4), Color("#617b98"), 2)
			3:
				for j in [-1,0,1]:
					_stat_plate.draw_line(at+Vector2(j*3,7), at+Vector2(j*7,-6), ink, 2, true)
					_stat_plate.draw_circle(at+Vector2(j*7,-6), 2, ink)


func _draw_stat_numbers() -> void:
	var rate := _last_values.y
	var base := _last_values.x
	var armor := _last_values.z
	var values := [DB.short(base) if base >= 100.0 else ("%.1f" % base).trim_suffix(".0"), DB.short(rate) if rate >= 100.0 else "%.1f" % rate, DB.short(armor) if absf(armor) >= 100.0 else str(snappedf(armor, 0.01)).trim_suffix(".0"), str(int(_last_values.w))]
	for i in 4:
		var at := Vector2(16, 16 + 26 * i)
		var change := _changes[i]
		var value_color := Color.WHITE
		if not is_zero_approx(change):
			var accent := Color("#72ffbb") if change > 0 else Color("#ff856e")
			var strength := smoothstep(0.0, 0.55, absf(change))
			value_color = value_color.lerp(accent, strength)
			var tip := at + Vector2(15, -3 * signf(change))
			var base_y := Vector2(0, 6 * signf(change))
			_stat_numbers.draw_colored_polygon(PackedVector2Array([tip, tip + base_y + Vector2.LEFT * 4, tip + base_y + Vector2.RIGHT * 4]), Color(accent, strength))
		var fs := _card_size(Kit.TITLE, values[i], 36 if change else 48, 17)
		var width := Kit.TITLE.get_string_size(values[i], HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		_stat_numbers.draw_string(Kit.TITLE, at + Vector2(56 - width, 6), values[i], HORIZONTAL_ALIGNMENT_LEFT, -1, fs, value_color)


const CARD_GAP := 8.0


static func card_width(w: float) -> float:
	return floorf((w - 128.0 - CARD_GAP) * 0.5)


func _card_size(font: Font, text: String, room: float, start: int) -> int:
	while start > 12 and font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, start).x > room:
		start -= 1
	return start


static func _gain(value: float) -> String:
	if absf(value) >= 1000.0: return ("+" if value > 0 else "-") + DB.short(absf(value))
	return ("+" if value > 0 else "") + str(snappedf(value, 0.01)).trim_suffix(".0")


static func rune_terms(id: String, card: Dictionary, fallback: String) -> String:
	var detail := fallback
	if card.has("rate") and card.has("pair"):
		var hit := _gain(card.damage) + " damage"
		var pierce := "+%d pierce" % roundi(card.pierce)
		var jump := "+1 jump" if card.arc == 1 else "+%d jumps" % roundi(card.arc)
		var burst := "+1 volley" if card.burst == 1 else "+%d volleys" % card.burst
		var aim := _gain(card.ahead) + " on aim"
		var armor := _gain(card.armor) + " armor"
		var hp := _gain(card.hp) + " max HP"
		var fan := "%d side shots" % Sim.spread_count(card.spread)
		match card.pair:
			"grinder": return fan + "\n%.1f%% each" % (100 * Sim.spread_share(card.spread))
			"carillon": return hit + "\n" + burst + "\n" + fan
			"storm": return jump + "\nStronger arcs" + ("\n" + fan if card.spread else "")
			"cannon2": return hit + "\n" + pierce + "\nKnockback"
			"hammer": return hit + "\n4th volley blasts"
			"bolt": return hit + "\n" + pierce
			"glass2": return "Front beam" + ("\n" + aim if card.ahead else "")
			"candles": return hit + "\n" + jump + "\nBurn on hit"
			"wicks": return burst + "\nWider shots\nBurn on hit"
			"hook": return pierce + "\n" + jump + ("\n" + hit if card.damage else "")
			"tower2": return hit + ("\n" + hp if card.hp else "") + ("\n" + armor if card.armor else "") + "\n45% less dmg"
			"needle": return aim + "\n" + pierce + ("\n" + hit if card.damage else "")
		match id:
			"drill": return hit + "\n" + pierce
			"bore": return hit + "\n+%d%% radius" % roundi(100 * card.radius)
			"cannon": return hit + "\nWider shots"
			"crank": return "Faster fire" + ("\n" + hit if card.damage else "")
			"wild": return "Faster fire\nWild aim"
			"glass": return "Faster fire\n" + (hp if card.hp else "HP unchanged")
	if card.has("rate"):
		var rate := "Base %.1f/s" % card.rate
		var hp := _gain(card.hp) + " max HP" if card.hp else "HP unchanged"
		var damage := _gain(card.damage) + " damage"
		var armor := _gain(card.armor) + " armor"
		var protection := armor
		if card.damage: protection = damage if not card.armor else armor + "\n" + damage
		match id:
			"allin": detail = damage + "\n" + hp
			"glass": detail = rate + "\n" + hp
			"wall": detail = hp + "\nUp to +90% near walls"
			"big": detail = hp + "\n" + protection + "\nWider body"
			"debt": detail = protection + "\nBlocks charge a strike"
			"shoulder": detail = protection + "\nBell slams nearby"
			"crank": detail = rate
			"heavy": detail = damage
			"triple": detail = "+%d volleys" % card.burst
			"wild": detail = rate + "\nWild aim"
	if card.spread > 0:
		var fan := "%d side shots\n%.1f%% each" % [Sim.spread_count(card.spread), 100.0 * Sim.spread_share(card.spread)]
		detail = fan if id == "side" else detail + "\n" + fan
	return detail


# Keep just the two visible layouts. A reroll can change either option in
# place, and picking up a gem rebuilds S even while the banner approaches.
var _layouts: Array[Dictionary] = [{}, {}]


# Use permanent stats here. Temporary buffs still appear in the live rail.
func _comparison(id: String, gain: Dictionary, width: float) -> String:
	if not gain.has("prior"): return ""
	var before: float = gain.prior
	var after: float
	var suffix := ""
	match id:
		"damage": after = before + gain.damage
		"armor":
			# Keep the second benefit visible on partial armor conversions.
			if not is_zero_approx(gain.armor) and not is_zero_approx(gain.damage): return ""
			after = before + (gain.damage if is_zero_approx(gain.armor) else gain.armor)
		"rate":
			after = gain.rate
			suffix = "/s"
		"charge":
			after = gain.recharge
			suffix = " s"
		"healing": after = before + gain.hp
		_: return ""
	var left := str(snappedf(before, 0.01)).trim_suffix(".0")
	var right := str(snappedf(after, 0.01)).trim_suffix(".0")
	if left == right: return ""
	var text := left + " to " + right + suffix
	if Kit.TEXT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x > width:
		text = "To " + right + suffix
	return text if Kit.TEXT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x <= width else ""


# Centered permanent pattern, on one scale across ranks. The live chart in
# Run Stats also accounts for wall redirects and temporary flare barrels.
func _spread_marks(ranks: int, width: float) -> Dictionary:
	var pairs := mini(ranks, Sim.MAX_PAIRS)
	var reach := sim.spread_width(ranks) * (width * 0.5 - 10.0) / Sim.HALF
	var current := PackedVector2Array()
	var added := PackedVector2Array()
	var trails := PackedVector2Array()
	for direction in [-1, 1]:
		for step in range(1, pairs + 1):
			var offset: float = direction * reach * step / pairs
			var fresh := ranks <= Sim.MAX_PAIRS and step == pairs
			var marks := added if fresh else current
			marks.append(Vector2(offset, -9 if fresh else -7))
			marks.append(Vector2(offset, -1))
			trails.append(Vector2(offset, 0))
			trails.append(Vector2(offset * 0.3, 9))
	return {"current": current, "added": added, "trails": trails}


func _card_layout(g: Dictionary, side: int, half: float, tall: float) -> Dictionary:
	var o = g.l if side == 0 else g.r
	var after_flare: bool = g.kind == "gem" and o == "spread" and sim.flare_on > 0.0 and sim.stat("flare_side") > 0.0
	var prev := _layouts[side]
	if not prev.is_empty() and is_same(prev.gate, g) and is_same(prev.stats, sim.S) \
			and prev.after_flare == after_flare and prev.option == o and prev.width == half and prev.height == tall and prev.used == g.used:
		return prev
	var i := HallView.offer_info(sim, g, side)
	var title: String = i.title
	var extra := ""
	var compares := false
	var evolves := false
	var cost := false
	var detail: String = i.text
	var marks := {}
	var pace := ""
	var slower := false
	var barrels := Vector2i.ZERO
	if g.kind == "gem":
		var gain: Dictionary = g.gem_values[side] if g.has("gem_values") else sim.gem_values(o)
		barrels = gain.get("barrels", Vector2i.ZERO)
		title = i.sign[0]
		detail = i.get("terms", i.sign[1])
		extra = i.text if i.text != "" else "All run"
		cost = extra.begins_with("-") or o == "wild_rate" or (o == "wild_health" and extra != "No slowdown")
		if o in ["damage", "armor", "rate", "charge", "healing"]:
			var forecast := _comparison(o, gain, half - 8)
			if forecast != "":
				compares = true
				extra = forecast
				cost = false
				if o == "healing": detail = "HP & max"
				if o == "charge": detail = "Bell speed"
				if o == "rate": detail = "Fire rate"
		if o == "spread":
			var ranks := sim.spread_reward(g)
			title = "Spread %d" % ranks
			marks = _spread_marks(ranks, half)
			detail = ("%d after flare" if after_flare else "%d side shots") % Sim.spread_count(ranks)
			extra = ("%.1f" % (100.0 * Sim.spread_share(ranks))).trim_suffix(".0") + "% each"
	elif g.kind == "rune":
		var card: Dictionary = g.rune_preview[side] if g.has("rune_preview") else sim.rune_preview(o)
		barrels = card.get("barrels", Vector2i.ZERO)
		extra = card.evolution
		evolves = extra != ""
		if card.has("prior") and card.has("rate"):
			var speeds := "%s to %s/s" % [str(snappedf(card.prior, 0.01)).trim_suffix(".0"), str(snappedf(card.rate, 0.01)).trim_suffix(".0")]
			pace = "Fire " + speeds
			if Kit.TEXT.get_string_size(pace, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x > half - 6:
				pace = speeds
			slower = card.rate < card.prior
		elif not evolves and card.penalty > 0:
			cost = true
			extra = "-%d%% fire rate" % card.penalty
		if card.copies > 1: title += " ×%d" % card.copies
		detail = rune_terms(o, card, detail)
	var ts := _card_size(Kit.TITLE, title, half - 10, 18 if g.kind == "rune" else 22)
	if g.kind == "rune" and Kit.TITLE.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, ts).x > half - 10:
		title = title.replace("Shoulder Ring", "Shoulder").replace("Twin Shadow", "Shadow").replace("Wild Fire Rate", "Wild Fire").replace("Flare Barrels", "Flare Guns")
	var fs := 19 if g.kind == "gem" else 15
	var lines := _wrap(detail, fs, half - 10)
	var room := tall - 30.0 - (20.0 if extra != "" else 0.0) - (24.0 if not marks.is_empty() else 0.0)
	while fs > 12 and lines.size() * fs > room:
		fs -= 1
		lines = _wrap(detail, fs, half - 10)
	var line_h := minf(fs + 2.0, room / maxi(1, lines.size()))
	var star := evolves and Kit.TEXT.get_string_size(extra, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x <= half - 22
	var xs := _card_size(Kit.TEXT, extra, half - (22 if star else 8), 18 if compares else 15) if extra != "" else 0
	var tint: Color = i.color
	var strip := Kit.box(tint.darkened(0.26), Color.TRANSPARENT, 9, 0, 0)
	strip.corner_radius_bottom_left = 2
	strip.corner_radius_bottom_right = 2
	var panel := Kit.box(tint.darkened(0.74), Kit.BRONZE, 11, 1, 0)
	var split := "" if barrels == Vector2i.ZERO else "Barrels %d to %d" % [barrels.x, barrels.y]
	var layout := {"after_flare": after_flare, "pace": pace, "pace_size": _card_size(Kit.TEXT, pace, half - 6, 15), "slower": slower,
		"split": split, "loses": barrels.x > barrels.y, "split_size": _card_size(Kit.TEXT, split, half - 6, 16), "marks": marks, "panel": panel, "strip": strip, "cost": cost, "gate": g, "stats": sim.S, "option": o, "width": half, "height": tall, "used": g.used,
		"color": i.color, "title": title, "ts": ts, "lines": lines, "fs": fs, "room": room,
		"line_h": line_h, "extra": extra, "xs": xs, "star": star}
	_layouts[side] = layout
	return layout


# Crossings 1–12 add more than later ones. Keep the previous step
# during the fade, even if crossing just changed the bonus tier.
func _lane_bonus(used: bool) -> String:
	var offset := -1 if used else 0
	return "+%d%% either way" % roundi(100 * (sim.oil(offset + 1) - sim.oil(offset)))


## The arrow follows the keeper until the choice locks in.
## Keep the chosen card bright as the pair fades.
func _offer(w: float, foot: float) -> void:
	for g in sim.gates:
		# Both choices must be readable whenever the reroll button can be used.
		var show := Sim.offer_alpha(g)
		if show <= 0.0: continue
		if g.used and g.has("took"): known[_name_of(g.kind, g.l if g.took == 0 else g.r)] = true
		var half := card_width(w)
		var risk: bool = g.kind == "gem" and (DB.gem[g.l].has("risky") or DB.gem[g.r].has("risky"))
		var spread: bool = g.kind == "gem" and (g.l == "spread" or g.r == "spread")
		var tall := 104.0 if g.kind == "rune" or risk or spread else 78.0
		# The second button slot is reserved for exile on rune offers.
		if g.kind == "gem":
			var center := 12.0 + half * 1.5 + CARD_GAP
			var bonus := _lane_bonus(g.used)
			_text(Vector2(center, foot - 47), "Base fire rate", _card_size(Kit.TEXT, "Base fire rate", half, 15), Color("#fff1ca", show), 1, Kit.TEXT, 4)
			_text(Vector2(center, foot - 27), bonus, _card_size(Kit.TEXT, bonus, half, 16), Color("#96ffce", show), 1, Kit.TEXT, 4)
		for side in 2:
			var i := _card_layout(g, side, half, tall)
			var took: bool = g.used and g.get("took", 0) == side
			var a := show * (0.2 if g.used and not took else 1.0)
			var t := Rect2(12 + side * (half + CARD_GAP), foot - 73.0 - tall, half, tall)
			var x := t.get_center().x
			var y := t.position.y
			var tint: Color = i.color
			# Follow the keeper's collision centre, which sits left of the muzzle.
			var lined_up: bool = not g.used and side == sim.side()
			var rim := Color("#fff2b0") if took else (Color("#ffce64") if lined_up else tint.lightened(0.35))
			var panel: StyleBoxFlat = i.panel
			panel.bg_color = Color(tint.darkened(0.74), 0.96 * a)
			panel.border_color = Color(rim, a)
			panel.set_border_width_all(3 if took or lined_up else 1)
			draw_style_box(panel, t)
			var top_edge := y
			if i.pace != "":
				top_edge -= 21
				var ink := Color("#ffab90" if i.slower else "#96ffce", a)
				draw_rect(Rect2(t.position.x, top_edge, half, 21), Color("#1c100e", a))
				_text(Vector2(x, top_edge + 16), i.pace, i.pace_size, ink, 1, Kit.TEXT, 0)
			if i.split != "":
				top_edge -= 21
				var ink := Color("#ffab90" if i.loses else "#96ffce", a)
				draw_rect(Rect2(t.position.x, top_edge, half, 21), Color("#1c100e", a))
				_text(Vector2(x, top_edge + 16), i.split, i.split_size, ink, 1, Kit.TEXT, 0)
			if lined_up:
				var tip := Vector2(x, top_edge - 1)
				draw_colored_polygon(PackedVector2Array([tip, tip + Vector2(-12, -13), tip + Vector2(12, -13)]), Color("#26120e", a))
				draw_colored_polygon(PackedVector2Array([tip, tip + Vector2(-9, -11), tip + Vector2(9, -11)]), Color(rim, a))
			var head := Rect2(t.position + Vector2(2, 2), Vector2(half - 4, 27))
			var strip: StyleBoxFlat = i.strip
			strip.bg_color = Color(tint.darkened(0.26), a)
			draw_style_box(strip, head)
			var title: String = i.title
			var ts: int = i.ts
			_text(Vector2(x, y + 15 + ts * 0.35), title, ts, Color(1, 1, 1, a), 1, Kit.TITLE, 4)
			var fs: int = i.fs
			var lines: PackedStringArray = i.lines
			var room: float = i.room
			var line_h: float = i.line_h
			var extra: String = i.extra
			if not i.marks.is_empty():
				var origin := Vector2(x, y + 68)
				draw_set_transform(origin)
				draw_multiline(i.marks.trails, Color("#419990", a), 1.3, true)
				if not i.marks.current.is_empty(): draw_multiline(i.marks.current, Color("#6edfd7", a), 2.6)
				if not i.marks.added.is_empty(): draw_multiline(i.marks.added, Color("#cbfff3", a), 4.0)
				draw_line(Vector2(0, -10), Vector2(0, 8), Color(Kit.GOLD, a), 3.0)
				draw_set_transform(Vector2.ZERO)
			var baseline := y + 30 + (room - lines.size() * line_h) * 0.5 + line_h * 0.5 + fs * 0.34
			for line in lines:
				var ink := Color(1, 0.95, 0.88, a)
				if line.begins_with("+") or line == "45% less dmg": ink = Color("#96ffce", a)
				if line.begins_with("-"): ink = Color("#ffab90", a)
				_text(Vector2(x, baseline), line, fs, ink, 1, Kit.TEXT, 0)
				baseline += line_h
			if extra != "":
				var xs: int = i.xs
				var ink := Color(Color("#ffab90") if i.cost else Color("#ffe27a"), a)
				var at := Vector2(x, t.end.y - 7)
				if i.star:
					at.x += 7
					var center := at - Vector2(9 + Kit.TEXT.get_string_size(extra, HORIZONTAL_ALIGNMENT_LEFT, -1, xs).x * 0.5, 5)
					var star := PackedVector2Array()
					for j in 8:
						star.append(center + Vector2.RIGHT.rotated(j * PI / 4) * (5.5 if j % 2 == 0 else 2.2))
					draw_colored_polygon(star, ink)
				_text(at, extra, xs, ink, 1, Kit.TEXT, 0)
		break


var known := {}      ## every upgrade he ever picked, kept from run to run
func _name_of(kind: String, o) -> String: return o if o is String else "%s %s" % [kind, str(o.get("do", o.get("m", "")))]


func _wrap(t: String, fs: int, room: float) -> PackedStringArray:
	var out: PackedStringArray = []
	for part in t.split("\n", false):
		var line := ""
		for word in part.split(" ", false):
			var next := word if line == "" else line + " " + word
			if line != "" and Kit.TEXT.get_string_size(next, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > room:
				out.append(line)
				line = word
			else: line = next
		if line != "": out.append(line)
	return out


## The road to the boss, up the left edge: where he is, where it gets hot, and how many meters are left.
var _face_of := ""
var _face: Texture2D
var _whole: Texture2D
var omen_t := 0.0          ## the boss looks in from the side for this long


## Its picture slides in from the right when the last stretch begins, and out again.
## The build so far, down the right side: every rune he carries, how many, and a gold ring round what they grew into.
var _had := {}
func _rank_stride() -> float:
	return clampf((stats_rect().position.y - top - 156.0) / 8.0, 33.0, 39.0)


func visible_runes() -> int:
	var room := stats_rect().position.y - 82.0 - (top + 74.0)
	return clampi(1 + floori(room / _rank_stride()), 0, mini(9, sim.runes.size()))


func rune_at(p: Vector2) -> String:
	if sim.phase not in ["walk", "rush"] or p.x < size.x - 48.0: return ""
	var stride := _rank_stride()
	var index := floori((p.y - top - 86.5) / stride + 0.5)
	if index < 0 or index >= visible_runes(): return ""
	return sim.runes.keys()[index]


func more_runes_at(p: Vector2) -> bool:
	if sim.phase not in ["walk", "rush"] or p.x < size.x - 48.0: return false
	var count := visible_runes()
	return count < sim.runes.size() and absf(p.y - (top + 86.5 + count * _rank_stride())) <= 16.0


# Keep the badge draw commands until a build change, resize or pickup pulse.
var _badge_stats := {}
var _pulse_until := -1.0


func _sync_badges() -> void:
	_badges.visible = sim.phase in ["walk", "rush"] and not sim.runes.is_empty()
	if not _badges.visible: return
	if not is_same(_badge_stats, sim.S):
		_badge_stats = sim.S
		for id in sim.runes:
			if sim.runes[id] > _had.get(id, 0):
				_had[id] = sim.runes[id]
				_had[id + "!"] = clock
				_pulse_until = clock + 0.7
		_badges.queue_redraw()
	if _pulse_until >= 0.0:
		_badges.queue_redraw()
		if clock >= _pulse_until: _pulse_until = -1.0


func _draw_badges() -> void:
	if sim == null: return
	var w := size.x
	var y := top + 74.0
	var stride := _rank_stride()
	var count := visible_runes()
	var keys := sim.runes.keys()
	for k in count:
		var id: String = keys[k]
		var many: int = sim.runes[id]
		var new_ := clampf(1.0 - (clock - _had.get(id + "!", -9.0)) / 0.7, 0.0, 1.0)
		var r := Rect2(w - 41, y, 25, 25).grow(2.0 * new_)
		Kit.disc(_badges, r.get_center(), r.size.x * 0.5 + 2.0, Color(0.08, 0.03, 0.03, 0.72))
		Icon.paint(_badges, r, DB.rune[id], HallView.rune_color(id), DB.rune[id].name.left(1))
		var grown := false
		for e in sim.evolved: grown = grown or id in DB.evolve[e].needs
		if grown: _badges.draw_arc(r.get_center(), r.size.x * 0.5 + 1.5, 0, TAU, 28, Kit.GOLD, 2.5, true)
		if new_ > 0.0: _badges.draw_arc(r.get_center(), r.size.x * 0.5 + 1.5, 0, TAU, 28, Color("#fff0b3", new_), 2.5, true)
		if many > 1:
			var badge := Rect2(w - (30 if many >= 10 else 23), y + 10, 24 if many >= 10 else 17, 19)
			_badges.draw_style_box(Kit.box(Color("#1c0e10"), Kit.BRONZE, 6, 1, 0), badge)
			_badges.draw_string(Kit.TITLE, badge.position + Vector2(0, 15), str(many), HORIZONTAL_ALIGNMENT_CENTER, badge.size.x, 14, Color("#fff3df"))
		y += stride
	if keys.size() > count:
		var more := Rect2(w - 45, y, 36, 25)
		_badges.draw_style_box(Kit.box(Color("#1c0e10"), Kit.BRONZE, 9, 1, 0), more)
		_badges.draw_string(Kit.TITLE, more.position + Vector2(0, 18), "+%d" % (keys.size() - count), HORIZONTAL_ALIGNMENT_CENTER, more.size.x, 16, Kit.GOLD)


func _omen(w: float, top: float) -> void:
	if omen_t <= 0.0 or _whole == null: return
	var q := smoothstep(0.0, 0.35, omen_t) * smoothstep(0.0, 0.3, 1.9 - omen_t)
	var h := 210.0
	var ww := h * _whole.get_width() / _whole.get_height()
	draw_texture_rect(_whole, Rect2(w - ww * 0.86 * q + 6.0 * sin(clock * 34.0) * exp(-3.0 * (1.9 - omen_t)), top + 176.0, ww, h), false, Color(1, 1, 1, q))


func _road(r: Rect2) -> void:
	var all := sim.length * Sim.WALK
	var at := func(m: float) -> float: return r.end.y - r.size.y * clampf(m / all, 0.0, 1.0)
	var hot := sim.phase == "rush"
	draw_style_box(Kit.box(Color("#120808e6"), Kit.BRONZE, 7, 2, 0), r.grow(2))
	for z in [[Sim.RUSH[0], Sim.RUSH[1], Color("#7a2a12")], [Sim.STRETCH, all, Color("#a01c14")]]:      # the hot parts are marked, so you see them coming
		var y1: float = at.call(z[1])
		draw_rect(Rect2(r.position.x, y1, r.size.x, float(at.call(z[0])) - y1), z[2])
	var y: float = at.call(sim.dist)
	var col := Color("#ff4a2a") if hot else Color("#ffb45a")
	draw_rect(Rect2(r.position.x, y, r.size.x, r.end.y - y), col)
	draw_rect(Rect2(r.position.x + 2.0, y, 3.0, r.end.y - y), Color(1, 1, 1, 0.28))
	for g in Sim.GATES: draw_rect(Rect2(r.position.x, at.call(g[0] * Sim.PIECE + 4.0), r.size.x, 1.5), Color(1, 0.9, 0.7, 0.35))
	# its captain stands half way
	var cy := Vector2(r.get_center().x, at.call(Sim.RUSH[1] + 20.0))
	Kit.disc(self, cy, 9.5, Kit.BRONZE)
	Kit.disc(self, cy, 7.5, Color("#c21f14") if sim.cap_i >= 0 else (Color("#3a130c") if sim.dist < Sim.RUSH[1] + 20.0 else Color("#4a3a2a")))
	draw_colored_polygon(PackedVector2Array([cy + Vector2(-5, -3), cy + Vector2(-2, 1), cy + Vector2(0, -5), cy + Vector2(2, 1), cy + Vector2(5, -3), cy + Vector2(4, 4), cy + Vector2(-4, 4)]), Color("#ffe0a0"))
	# the boss waits at the top
	var e := Vector2(r.get_center().x + 5.0, r.position.y - 10.0)
	var near := all - sim.dist < all - Sim.STRETCH
	var k := 1.0 + (0.16 * exp(-4.0 * fposmod(beat, 1.0)) if near else 0.0)
	var id: String = DB.hall[sim.hall_id].boss
	if _face_of != id:
		_face_of = id
		_face = load("res://textures/face-%s.png" % id)
		_whole = load("res://textures/boss-%s.png" % id)
	Kit.disc(self, e, 20.0 * k, Color("#ff4a2a") if near else Kit.BRONZE)
	draw_texture_rect(_face, Rect2(e - Vector2.ONE * 17.5 * k, Vector2.ONE * 35.0 * k), false)
	# him, and how far it still is
	var c := Vector2(r.get_center().x, y)
	Kit.disc(self, c, 11.0, Color("#120808"))
	Kit.disc(self, c, 9.0, Color("#fff0d8"))
	Kit.disc(self, c, 5.0, col)
	var left := int(ceilf(sim.to_boss()))
	# Near the entrance the distance can sit under the left choice arrow.
	var bottom := r.end.y - 7.0
	for gate in sim.gates:
		if gate.kind == "rune" and Sim.offer_alpha(gate) > 0.0:
			bottom -= 26.0
			break
	var label_y := minf(c.y + 7, bottom)
	_text(Vector2(c.x + 17, label_y), "%d m" % left, 23 if near else 20, Color("#ff9a80") if near else Color("#fff0d8"), 0, Kit.TITLE, 7)


func _flame(c: Vector2, r: float, col: Color) -> void:
	Kit.disc(self, c, r * 0.62, col)
	draw_colored_polygon(PackedVector2Array([c + Vector2(-r * 0.58, -r * 0.2), c + Vector2(0.12 * r * sin(clock * 9.0), -r * 1.35), c + Vector2(r * 0.58, -r * 0.2)]), col)


func _bell(c: Vector2, r: float, col: Color) -> void:
	var p := PackedVector2Array()
	for s in [[-0.95, 0.6], [-0.7, 0.35], [-0.6, -0.3], [-0.35, -0.8], [0, -0.95], [0.35, -0.8], [0.6, -0.3], [0.7, 0.35], [0.95, 0.6]]:
		p.append(c + Vector2(s[0], s[1]) * r)
	draw_colored_polygon(p, col)
	Kit.disc(self, c + Vector2(0, r * 0.78), r * 0.24, col)


func _lines(at: Vector2, t: String, fs: int, room: float, col: Color) -> void:
	var line := ""
	for word in t.split(" "):
		var next := word if line == "" else line + " " + word
		if line != "" and Kit.TEXT.get_string_size(next, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > room:
			draw_string(Kit.TEXT, at, line, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)
			at.y += fs + 1
			line = word
		else: line = next
	draw_string(Kit.TEXT, at, line, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)
