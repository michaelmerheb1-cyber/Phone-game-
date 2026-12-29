class_name Hud
extends Control
## Everything drawn over the hall while playing. Laid out for a 390 wide upright phone.
var sim: Sim
var top := 10.0            ## space for the notch
var show_fps := false
var note := ""             ## big words in the middle
var note_small := ""
var note_t := 0.0
var toast := ""
var toast_t := 0.0
var toast_icon: Array = []
var _gold := 0.0
var _hp := 1.0
var _hurt := 0.0
var clock := 0.0
const ORB := preload("res://textures/15-orb.png")
const PLATE := preload("res://textures/15-plate.png")
var fps_text := ""


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	pass


func say(big: String, small := "", t := 1.8) -> void:
	note = big
	note_small = small
	note_t = t


func tell(t: String, icon: Array = []) -> void:
	toast = t
	toast_icon = icon
	toast_t = 1.6


func tick(dt: float) -> void:
	clock += dt
	note_t -= dt
	toast_t -= dt
	_hurt = maxf(0.0, _hurt - dt * 2.5)
	_gold = lerpf(_gold, sim.gold, minf(1.0, dt * 10.0))
	var h: float = sim.hp / sim.S.hp
	if h < _hp - 0.004: _hurt = 1.0
	_hp = h
	queue_redraw()


func _text(at: Vector2, t: String, fs: int, c: Color, align := 0, f: Font = Kit.TITLE, edge := 6) -> void:
	var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var p := at - Vector2(w * 0.5 * align, 0)
	if edge > 0: draw_string_outline(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, edge, Color(0.08, 0.02, 0.01, 0.95))
	draw_string(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, c)


func _bar(r: Rect2, q: float, c: Color, back := Color("#1d0d0bdd")) -> void:
	draw_style_box(Kit.box(back, Kit.BRONZE, int(r.size.y * 0.5), 2, 0), r)
	var i := r.grow(-3)
	i.size.x *= clampf(q, 0.0, 1.0)
	if i.size.x > i.size.y: draw_style_box(Kit.box(c, Color.TRANSPARENT, int(i.size.y * 0.5), 0, 0), i)


func _draw() -> void:
	if sim == null: return
	var w := size.x
	var h := size.y
	# red edge when hurt or low
	var low := 0.35 * (0.6 + 0.4 * sin(clock * 6.0)) if _hp < 0.3 and sim.phase != "dead" else 0.0
	var red := maxf(_hurt * 0.55, low)
	if red > 0.01:
		for i in 6:
			var g := 7.0 * i
			draw_rect(Rect2(g, g, w - g * 2, h - g * 2), Color(0.9, 0.08, 0.03, red * (1.0 - i / 6.0) * 0.5), false, 7.0)
	# health
	var c := Vector2(44, top + 40)
	draw_texture_rect(ORB, Rect2(c - Vector2(38, 38), Vector2(76, 76)), false)
	var q := clampf(_hp, 0.0, 1.0)
	var pts := PackedVector2Array()
	var y := 27.0 - 54.0 * q
	var a0 := asin(clampf(y / 27.0, -1.0, 1.0))
	for i in 21:
		var a := lerpf(PI - a0, TAU + a0, i / 20.0)
		pts.append(c + Vector2(cos(a), sin(a)) * 27.0)
	if q < 0.98: draw_colored_polygon(pts, Color(0.09, 0.02, 0.02, 0.86))       # the empty part of the glass
	_text(c + Vector2(0, 8), DB.short(maxf(1.0, ceilf(sim.hp)) if sim.phase != "dead" else 0.0), 21, Color.WHITE, 1)
	var ar := sim.armor()
	if ar > 0.0:
		draw_style_box(Kit.box(Color("#1d0d0bdd"), Color("#9aa3b5"), 9, 2, 0), Rect2(c.x - 27, top + 72, 54, 20))
		_text(Vector2(c.x, top + 88), "%d" % int(ar), 15, Color("#dfe6f2"), 1, Kit.TITLE, 0)
	# gold and seals, left of the pause button
	_text(Vector2(w - 66, top + 32), DB.short(_gold), 25, Kit.GOLD, 2)
	draw_circle(Vector2(w - 66 - Kit.TITLE.get_string_size(DB.short(_gold), HORIZONTAL_ALIGNMENT_LEFT, -1, 25).x - 14, top + 24), 8, Kit.GOLD)
	var sx := sim.streak_x()
	if sx > 1.0: _text(Vector2(w - 66, top + 56), "gold x%s" % str(sx).trim_suffix(".0"), 17, Color("#ffe39a"), 2)
	if sim.seals > 0: _text(Vector2(w - 66, top + 78), "%d seal%s" % [sim.seals, "" if sim.seals == 1 else "s"], 15, Color("#c9d3e6"), 2, Kit.TEXT)
	# way to the boss
	if sim.boss >= 0:
		var r := Rect2(70, top + 118, w - 140, 24)
		_text(Vector2(w * 0.5, top + 112), sim.boss_def.name, 21, Color("#ffd9a8"), 1)
		_bar(r, sim.mhp[sim.boss] / sim.mmax[sim.boss], Kit.RED)
		_text(Vector2(w * 0.5, r.end.y - 4), DB.short(sim.mhp[sim.boss]), 16, Color.WHITE, 1, Kit.TITLE, 4)
	elif sim.phase in ["walk", "rush"]:
		var r := Rect2(92, top + 20, maxf(60.0, w - 92 - 150), 10)
		_bar(r, sim.t / sim.length, Kit.FIRE)
		_text(Vector2(r.position.x, top + 50), "Hall %d" % sim.hall_no, 16, Kit.SOFT, 0, Kit.TEXT, 4)
	# what the next gates give, big enough to read with one glance
	for g in sim.gates:
		if g.used or g.z < -44.0: continue
		var show := clampf((g.z + 44.0) / 5.0, 0.0, 1.0)
		var left := sim.x < 0.0
		for s in 2:
			var o = g.l if s == 0 else g.r
			var info := HallView.gate_info(g.kind, o)
			var on := left == (s == 0)
			var cw := (w - 28.0) * 0.5
			var r := Rect2(10 + s * (cw + 8), top + 104 - (1.0 - show) * 30.0, cw, 86 if g.kind == "rune" else 56)
			draw_style_box(Kit.box(Color(info.color.darkened(0.45), 0.93 * show), Kit.GOLD if on else Color(Kit.BRONZE, 0.8), 13, 4 if on else 2, 0), r)
			var tx := r.position.x + 10
			var room := cw - 16
			if g.kind == "rune":
				Icon.paint(self, Rect2(r.position + Vector2(7, 17), Vector2(46, 46)), DB.rune[o], HallView.rune_color(o), DB.rune[o].name.left(1) + (DB.rune[o].name.split(" ")[1].left(1) if DB.rune[o].name.contains(" ") else DB.rune[o].name.substr(1, 1)))
				tx += 48
				room -= 48
			var ts := 20
			while ts > 12 and Kit.TITLE.get_string_size(info.title, HORIZONTAL_ALIGNMENT_LEFT, -1, ts).x > room: ts -= 1
			if g.kind == "surge":
				_text(Vector2(r.get_center().x, r.position.y + 36), info.title, 34, Color.WHITE, 1)
				_text(Vector2(r.get_center().x, r.position.y + 51), info.text, 14, Color("#d8ecff"), 1, Kit.TEXT, 0)
			else:
				var ty := r.position.y + (24 if g.kind == "rune" else 34)
				_text(Vector2(tx, ty), info.title, ts, Color.WHITE, 0, Kit.TITLE, 5)
				if g.kind == "rune":
					_lines(Vector2(tx, ty + 17), info.text, 14, room, Color("#ffeeda"))
					var have: int = sim.runes.get(o, 0)
					if have > 0: _text(Vector2(r.position.x + 30, r.end.y - 3), "x%d" % (have + 1), 16, Kit.GOLD, 1)
		break
	# bell and flare, bottom right, under the thumb's reach
	var b := Vector2(w - 56, h - 92)
	draw_texture_rect(PLATE, Rect2(b - Vector2(44, 44), Vector2(88, 88)), false, Color.WHITE if sim.bell >= 1.0 else Color(0.62, 0.58, 0.56))
	draw_arc(b, 39, -PI * 0.5, -PI * 0.5 + TAU * sim.bell, 40, Color("#ffe27a") if sim.bell >= 1.0 else Kit.FIRE, 7, true)
	var k := 1.0 + (0.08 * sin(clock * 9.0) if sim.bell >= 1.0 else 0.0)
	_bell(b + Vector2(0, 2), 21.0 * k, Color("#3a160c"))
	_bell(b, 20.0 * k, Color("#ffe39a") if sim.bell >= 1.0 else Color("#d8ab78"))
	var f := Vector2(w - 56, h - 158)
	if sim.flare > 0.02 or sim.flare_on > 0.0:
		draw_circle(f, 18, Color("#1d0d0bcc"))
		var fl: float = sim.flare_on / maxf(0.1, sim.S.flare_len) if sim.flare_on > 0.0 else sim.flare
		draw_arc(f, 15, -PI * 0.5, -PI * 0.5 + TAU * clampf(fl, 0.0, 1.0), 26, Color("#ffe14a") if sim.flare_on > 0.0 else Kit.FIRE, 6, true)
		draw_circle(f, 6 + (2.0 * sin(clock * 20.0) if sim.flare_on > 0.0 else 0.0), Kit.FIRE)
	# surge
	if sim.surge_t > 0.0:
		var p := 1.0 + 0.08 * sin(clock * 22.0)
		_text(Vector2(w * 0.5, h * 0.5 - 60), "x%d" % int(sim.surge), int(74 * p), Kit.BLUE, 1, Kit.TITLE, 14)
		_bar(Rect2(w * 0.5 - 60, h * 0.5 - 48, 120, 12), sim.surge_t / 6.0, Kit.BLUE)
	# words
	if note_t > 0.0:
		var ny := h * (0.27 if sim.surge_t > 0.0 else 0.36)
		var a := clampf(note_t * 3.0, 0.0, 1.0)
		var fs := 54
		while fs > 26 and Kit.TITLE.get_string_size(note, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > w - 40: fs -= 2
		_text(Vector2(w * 0.5, ny), note, fs, Color(1, 0.9, 0.72, a), 1, Kit.TITLE, int(12 * a))
		if note_small != "": _text(Vector2(w * 0.5, ny + 28), note_small, 20, Color(1, 0.85, 0.65, a), 1, Kit.TEXT, int(7 * a))
	if toast_t > 0.0:
		var a := clampf(toast_t * 3.0, 0.0, 1.0)
		var tw := Kit.TITLE.get_string_size(toast, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
		var y0 := h - 168.0 - 10.0 * clampf(toast_t - 1.3, 0.0, 1.0)
		var x0 := w * 0.5 - (22 if not toast_icon.is_empty() else 0) * 0.0
		if not toast_icon.is_empty():
			var i: Dictionary = toast_icon[0]
			Icon.paint(self, Rect2(x0 - tw * 0.5 - 50, y0 - 30, 42, 42), i, toast_icon[1], i.name.left(1))
		_text(Vector2(x0, y0), toast, 24, Color(1, 0.95, 0.85, a), 1, Kit.TITLE, int(8 * a))
	if show_fps: _text(Vector2(8, h - 12), fps_text, 13, Color("#b9ffb0"), 0, Kit.TEXT, 4)


func _bell(c: Vector2, r: float, col: Color) -> void:
	var p := PackedVector2Array()
	for s in [[-0.95, 0.6], [-0.7, 0.35], [-0.6, -0.3], [-0.35, -0.8], [0, -0.95], [0.35, -0.8], [0.6, -0.3], [0.7, 0.35], [0.95, 0.6]]:
		p.append(c + Vector2(s[0], s[1]) * r)
	draw_colored_polygon(p, col)
	draw_circle(c + Vector2(0, r * 0.78), r * 0.24, col)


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
