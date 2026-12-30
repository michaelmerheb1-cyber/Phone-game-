class_name Screens
extends Control
## Every screen that is not the hall itself. Each one is a dark sheet with a column in the middle.
signal picked(what: String, id: String)
var sim: Sim
var top := 10.0
var low := 0.0
var _col: VBoxContainer
var _name := ""
var _generation := 0
var _scroll: ScrollContainer
var _top_nodes: Array[Control] = []
var _footer: Button


# The browser can report updated insets after a sheet has already opened.
func fit_insets(upper: float, lower: float) -> void:
	var shift := upper - top
	top = upper
	low = lower
	if not open(): return
	for node in _top_nodes:
		node.position.y += shift
	_scroll.offset_top = top
	_scroll.offset_bottom = -maxf(14.0, low)
	if _footer: _place_footer()


func _place_footer() -> void:
	_scroll.offset_bottom = -maxf(14.0, low) - 78.0
	var side := maxf(18.0, (size.x - 430.0) * 0.5)
	_footer.offset_left = side
	_footer.offset_right = -side
	_footer.offset_bottom = -maxf(14.0, low)
	_footer.offset_top = _footer.offset_bottom - 62.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func close() -> void:
	_generation += 1
	_top_nodes.clear()
	_footer = null
	_name = ""
	for c in get_children():
		remove_child(c)
		c.queue_free()
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func open() -> bool:
	return _name != ""


func _sheet(n: String, dim := 0.86, bottom_aligned := false) -> VBoxContainer:
	close()
	_name = n
	mouse_filter = Control.MOUSE_FILTER_STOP
	var bg := ColorRect.new()
	bg.color = Color(0.07, 0.025, 0.02, dim)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	if dim > 0.0:      # the hall he stands in, painted, behind every screen
		_paint("res://textures/bg-%s.jpg" % (sim.hall_id if sim and sim.hall_id != "" else "crypt"), 1.12 - dim)
	var s := ScrollContainer.new()
	s.set_anchors_preset(Control.PRESET_FULL_RECT)
	s.offset_top = top
	s.offset_bottom = -maxf(14.0, low)
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	s.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	_scroll = s
	add_child(s)
	var m := MarginContainer.new()
	m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	m.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var side := maxf(18.0, (size.x - 430.0) * 0.5)
	m.add_theme_constant_override("margin_left", int(side))
	m.add_theme_constant_override("margin_right", int(side))
	m.add_theme_constant_override("margin_top", 18)
	m.add_theme_constant_override("margin_bottom", 18)
	s.add_child(m)
	_col = VBoxContainer.new()
	_col.add_theme_constant_override("separation", 10)
	_col.alignment = BoxContainer.ALIGNMENT_END if bottom_aligned else BoxContainer.ALIGNMENT_CENTER
	m.add_child(_col)
	return _col


func _paint(path: String, light := 1.0) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load(path)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	t.set_anchors_preset(Control.PRESET_FULL_RECT)
	t.modulate = Color(light, light, light)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(t)
	return t


## The candle frame round the column in the middle.
func _framed() -> void:
	var f := Kit.Frame.new()
	f.hold = _col
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_col.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var margins := _col.get_parent() as MarginContainer
	var fit_frame := func():
		var side := maxi(40, ceili((margins.size.x - 390.0) / 2.0))
		margins.add_theme_constant_override("margin_left", side)
		margins.add_theme_constant_override("margin_right", side)
	margins.resized.connect(fit_frame)
	fit_frame.call()
	add_child(f)
	move_child(f, _scroll.get_index())
	f.room = Vector4(28, 66, 28, 34)
	var gap := Control.new()      # the wax hangs down over the first line
	gap.custom_minimum_size.y = 22
	_col.add_child(gap)


func _b(t: String, what: String, id := "", main := true, sz := 26) -> Button:
	return Kit.button(t, _action(what, id), main, sz)


# Detached buttons can still emit until Godot frees the previous sheet.
func _action(what: String, id: String) -> Callable:
	var generation := _generation
	return func():
		if generation == _generation: picked.emit(what, id)


## A wide card: picture, name, one line, and what it costs.
func _card(kind: String, what: String, id: String, name_: String, text: String, right := "", off := false, pic := "", bonus := "") -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(0, 82)
	b.disabled = off
	for st in ["normal", "hover", "focus"]: b.add_theme_stylebox_override(st, Kit.plate(Color(0.62, 0.50, 0.52), 0.0, 0))
	b.add_theme_stylebox_override("pressed", Kit.plate(Color(0.9, 0.75, 0.7), 2.0, 0))
	b.add_theme_stylebox_override("disabled", Kit.plate(Color(0.32, 0.28, 0.32), 0.0, 0))
	var h := HBoxContainer.new()
	h.set_anchors_preset(Control.PRESET_FULL_RECT)
	h.offset_left = 14; h.offset_right = -26; h.offset_top = 6; h.offset_bottom = -6
	h.add_theme_constant_override("separation", 11)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(h)
	h.add_child(Icon.make(kind, pic if pic != "" else id, 56))
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", -5)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(v)
	v.add_child(Kit.label(name_, 21, Kit.INK, true, false))
	v.add_child(Kit.label(text, 15, Kit.SOFT, false, false))
	if bonus != "": v.add_child(Kit.label(bonus, 15, Kit.GOLD, false, false))
	# The price and the phone width determine how much space the text gets.
	# Keep the label inside its button as the line count changes.
	var resize_card := func():
		b.custom_minimum_size.y = maxf(82.0, v.get_combined_minimum_size().y + 30.0)
	v.minimum_size_changed.connect(resize_card)
	if right != "":
		var r := Kit.label(right, 21, Kit.GOLD if not off else Color("#8a6a58"), true)
		r.size_flags_horizontal = Control.SIZE_SHRINK_END
		r.autowrap_mode = TextServer.AUTOWRAP_OFF
		h.add_child(r)
	if off: h.modulate = Color(1, 1, 1, 0.5)
	b.pressed.connect(_action(what, id))
	return b


## Home: the tower stands behind this, so the middle stays empty.
func title(save: Dictionary, news := "") -> void:
	var c := _sheet("title", 0.0, true)
	var shade := TextureRect.new()
	var g := GradientTexture2D.new()
	g.gradient = Gradient.new()
	g.gradient.set_color(0, Color(0.05, 0.02, 0.05, 0.0)); g.gradient.set_color(1, Color(0.05, 0.02, 0.05, 0.94))
	g.fill_from = Vector2(0, 0.56); g.fill_to = Vector2(0, 0.80)
	shade.texture = g
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	move_child(shade, 1)
	var t := Kit.label("Hordehall", 60, Kit.INK, true)
	t.add_theme_constant_override("outline_size", 16)
	t.add_theme_color_override("font_outline_color", Color("#1a0a1c"))
	t.set_anchors_preset(Control.PRESET_TOP_WIDE)
	t.offset_top = top + 34
	add_child(t)
	var line := news if news != "" else ("Best: hall %d" % int(save.best) if int(save.best) > 0 else "Ring the light back into the dark")
	if news.is_empty() and save.get("quiet_room", false): line += "  •  Five flames saved"
	var u := Kit.label(line, 18, Kit.GOLD if news != "" else Kit.SOFT)
	u.add_theme_constant_override("outline_size", 8)
	u.add_theme_color_override("font_outline_color", Color("#1a0a1c"))
	u.set_anchors_preset(Control.PRESET_TOP_WIDE)
	u.offset_top = top + 98; u.offset_left = 20; u.offset_right = -20
	add_child(u)
	c.add_theme_constant_override("separation", 8)
	# the next floor
	var n := int(save.floors)
	if n < DB.tower.size():
		var f: Dictionary = DB.tower[n]
		var can: bool = int(save.embers) >= int(f.cost)
		var b := _b("", "build", "", false, 20)      # only Play is solid orange
		if can:
			for st in ["normal", "hover", "focus"]: b.add_theme_stylebox_override(st, Kit.plate(Color(1.15, 1.0, 0.75)))
		b.custom_minimum_size.y = 66
		b.disabled = not can
		var v := VBoxContainer.new()
		v.set_anchors_preset(Control.PRESET_FULL_RECT)
		v.offset_left = 12; v.offset_right = -12
		v.alignment = BoxContainer.ALIGNMENT_CENTER
		v.add_theme_constant_override("separation", -4)
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var ink := Color("#fff3c8") if can else Kit.INK
		v.add_child(Kit.label("%s: %s" % ["Build floor %d" % (n + 1) if can else "Floor %d" % (n + 1), f.name], 21, ink, true))
		v.add_child(Kit.label("%d of %d embers.  %s" % [mini(int(save.embers), int(f.cost)), int(f.cost), f.text], 16, ink.lerp(Kit.SOFT, 0.35)))
		b.add_child(v)
		if not can:
			var bar := ColorRect.new()
			bar.color = Color(Kit.FIRE, 0.95)
			bar.set_anchors_preset(Control.PRESET_FULL_RECT)
			bar.anchor_right = clampf(float(save.embers) / f.cost, 0.0, 1.0)
			bar.anchor_top = 1.0
			bar.offset_left = 22; bar.offset_top = -9; bar.offset_bottom = -5; bar.offset_right = -22 if bar.anchor_right > 0.9 else 0
			bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
			bar.visible = bar.anchor_right > 0.03
			b.add_child(bar)
			b.move_child(bar, 0)
		c.add_child(b)
	else:      # the tower stands: the next thing is what a keeper can still learn
		for k in DB.keepers:
			var r_ := int(save.ranks.get(k.id, 0))
			if r_ < 3:
				var b := _b("Teach %s\n%d of %d embers" % [k.name, mini(int(save.embers), [15, 40, 90][r_]), [15, 40, 90][r_]], "keepers", "", false, 19)
				b.custom_minimum_size.y = 62
				c.add_child(b)
				break
	c.add_child(_b("Play", "play", "", true, 34))
	var vows_open := false
	for q in n: vows_open = vows_open or DB.tower[q].has("vow")
	var r := HBoxContainer.new()
	r.add_theme_constant_override("separation", 8)
	for q in [["Keepers", "keepers"], ["Runes", "book"], ["Deeds", "deeds"]] + ([["Vows" + (" +%d%%" % (40 * save.vows.size()) if not save.vows.is_empty() else ""), "vows"]] if vows_open else []):
		var b := _b(q[0], q[1], "", false, 17)
		b.custom_minimum_size.y = 50
		for st in ["normal", "hover", "focus", "pressed"]: b.add_theme_stylebox_override(st, Kit.plate(Color(0.62, 0.52, 0.55), 0.0, 0))
		b.autowrap_mode = TextServer.AUTOWRAP_OFF
		r.add_child(b)
	c.add_child(r)
	var snd := _b("Settings", "sound", "", false, 14)
	snd.custom_minimum_size = Vector2(92, 38)
	snd.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	snd.offset_left = -102; snd.offset_right = -10; snd.offset_top = top; snd.offset_bottom = top + 38
	add_child(snd)
	_top_nodes.assign([t, u, snd])


func _head(big: String, small: String) -> VBoxContainer:
	var c := _sheet(big, 0.80)
	c.add_child(Kit.label(big, 42, Kit.INK, true))
	c.add_child(Kit.label(small, 17, Kit.SOFT))
	return c


## The way out stays at the bottom, however long the list above it is.
func _back(action := "home") -> void:
	var b := _b("Back", action, "", true, 24)
	b.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_footer = b
	_place_footer()
	add_child(b)


## A row: words on the left, something on the right, a bar under it.
func _row(name_: String, text: String, right: String, fill := -1.0, on := false, pic := "") -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Kit.box(Kit.PANEL if not on else Color("#5a3414"), Kit.GOLD if on else Kit.BRONZE, 12, 2, 9))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 1)
	var h := HBoxContainer.new()
	h.add_child(Kit.label(name_, 18, Kit.INK, true, false))
	var l := Kit.label(right, 17, Kit.GOLD, true)
	l.size_flags_horizontal = Control.SIZE_SHRINK_END
	l.autowrap_mode = TextServer.AUTOWRAP_OFF
	h.add_child(l)
	v.add_child(h)
	if pic != "" and ResourceLoader.exists(pic):
		var both := HBoxContainer.new()
		both.add_theme_constant_override("separation", 10)
		var t := TextureRect.new()
		t.texture = load(pic)
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		t.custom_minimum_size = Vector2(76, 76)
		both.add_child(t)
		var l2 := Kit.label(text, 16, Kit.SOFT, false, false)
		l2.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		both.add_child(l2)
		v.add_child(both)
	elif text != "": v.add_child(Kit.label(text, 16, Kit.SOFT, false, false))
	if fill >= 0.0: v.add_child(_fill(fill))
	p.add_child(v)
	return p


func _fill(q: float) -> ProgressBar:
	var b := ProgressBar.new()
	b.max_value = 1.0
	b.value = clampf(q, 0.0, 1.0)
	b.show_percentage = false
	b.custom_minimum_size.y = 10
	b.add_theme_stylebox_override("background", Kit.box(Color("#1d0d0b"), Color.TRANSPARENT, 5, 0, 0))
	b.add_theme_stylebox_override("fill", Kit.box(Kit.FIRE, Color.TRANSPARENT, 5, 0, 0))
	return b


## Everyone who can walk the hall, and what they have learned.
func keepers(save: Dictionary, own: Array) -> void:
	var keep_at := _scroll.scroll_vertical if _name == "Keepers" else 0
	var c := _head("Keepers", "You have %d embers" % int(save.embers))
	for k in DB.keepers:
		if not (k.id in own):
			var where_ := 0
			for i in DB.tower.size():
				if DB.tower[i].get("keeper", "") == k.id: where_ = i + 1
			var q_ := _row(k.name, "Comes with floor %d of the tower" % where_, "", -1.0, false, "res://textures/keeper-%s.jpg" % k.id)
			q_.modulate = Color(0.55, 0.5, 0.62)
			c.add_child(q_)
			continue
		var rank := int(save.ranks.get(k.id, 0))
		var p := _row(k.name, k.text, "Chosen" if save.keeper == k.id else "", -1.0, save.keeper == k.id, "res://textures/keeper-%s.jpg" % k.id)
		var lessons := [k.learn, "start with %s" % DB.gem[k.gift].name, "start with %s" % DB.rune[k.rune].name]
		for i in lessons.size():
			if i == rank: continue
			var earned := i < rank
			var line := ("Learned: " if earned else "Later: ") + str(lessons[i])
			p.get_child(0).add_child(Kit.label(line, 16, Color("#b2ecc3" if earned else "#f0cfa8"), false, false))
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 8)
		if save.keeper != k.id: h.add_child(_b("Choose", "wear", k.id, true, 17))
		if rank < 3:
			var cost: int = [15, 40, 90][rank]
			var b := _b("Learn: %s\n%d embers" % [lessons[rank], cost], "rank", k.id, false, 16)
			b.disabled = int(save.embers) < cost
			h.add_child(b)
		else:
			var done := Kit.label("Fully trained", 18, Kit.GOLD, true)
			done.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			done.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			h.add_child(done)
		for q in h.get_children(): q.custom_minimum_size.y = 48
		p.get_child(0).add_child(h)
		c.add_child(p)
	_back()
	if keep_at > 0: _scroll.set_deferred("scroll_vertical", keep_at)


## Every pair of runes that turns into something new. Unknown ones only show what goes in once you hold it.
func book(save: Dictionary) -> void:
	var c := _head("Rune book", "Two runes that belong together become one. Found %d of %d." % [save.found.size(), DB.evolves.size()])
	var grid := GridContainer.new()      # what is still unknown stands two by two
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	for e in DB.evolves:
		var on: bool = e.id in save.found
		if not on:
			var q := PanelContainer.new()
			q.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			q.add_theme_stylebox_override("panel", Kit.box(Kit.PANEL, Kit.BRONZE, 12, 2, 8))
			var r := HBoxContainer.new()
			r.alignment = BoxContainer.ALIGNMENT_CENTER
			r.add_theme_constant_override("separation", 6)
			for w in [e.needs[0], "+", e.needs[1]]:
				if w == "+":
					var plus := Kit.label("+", 22, Kit.SOFT, true)
					plus.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
					r.add_child(plus)
				else:
					var i := Icon.make("rune", w, 46)
					i.modulate = Color(0.78, 0.68, 0.74)
					r.add_child(i)
			q.add_child(r)
			grid.add_child(q)
			continue
		var p := _row(e.name, e.text, "", -1.0, true)
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 8)
		for id in e.needs:
			h.add_child(Icon.make("rune", id, 40))
			h.add_child(Kit.label(DB.rune[id].name, 15, Kit.SOFT, false, false))
		p.get_child(0).add_child(h)
		c.add_child(p)
	c.add_child(grid)
	_back()


func vows(save: Dictionary) -> void:
	var keep_at := _scroll.scroll_vertical if _name == "Vows" else 0
	var bonus: int = 40 * save.vows.size()
	var c := _head("Vows", "Each vow adds 40%% more embers. Current bonus: +%d%%" % bonus)
	for q in DB.vows:
		var floor_no := 0
		for i in DB.tower.size():
			if DB.tower[i].get("vow", "") == q.id: floor_no = i + 1
		var open_ := floor_no > 0 and floor_no <= int(save.floors)
		var on: bool = q.id in save.vows
		var p := _row(q.name, q.text, ("Sworn" if on else "") if open_ else "Floor %d" % floor_no, -1.0, on)
		if open_: p.get_child(0).add_child(_b("Take it back" if on else "Swear it", "vow", q.id, not on, 18))
		c.add_child(p)
	_back()
	if keep_at > 0: _scroll.set_deferred("scroll_vertical", keep_at)


func deeds(save: Dictionary) -> void:
	var c := _head("Deeds", "%d of %d complete. Each reward pays once." % [save.deeds.size(), DB.deeds.size()])
	for d in DB.deeds:
		var on: bool = d.id in save.deeds
		var best := minf(float(save.marks.get(d.count, 0)), float(d.need))
		var detail := "%d embers collected" % int(d.embers) if on else "+%d embers" % int(d.embers)
		if d.count == "toll" and not on:
			detail += " • On the beat adds one. Good keeps the chain. Off the beat breaks it."
		c.add_child(_row(d.text, detail, "Done" if on else "%d / %d" % [int(best), int(d.need)], 1.0 if on else best / d.need, on))
	_back()


func mixer(save: Dictionary) -> void:
	var keep_at := _scroll.scroll_vertical if _name == "mixer" and is_instance_valid(_scroll) else 0
	var c := _sheet("mixer", 0.72)
	_framed()
	c.add_child(Kit.label("Settings", 38, Kit.INK, true))
	c.add_child(_b("Mute all" if save.sound else "Unmute all", "mix", "sound", false, 20))
	for pair in [["Music", "music_level"], ["Effects", "effects_level"]]:
		var row := HBoxContainer.new()
		var level := int(save[pair[1]])
		for step in [-20, 20]:
			if step > 0:
				var label := Kit.label("%s  %d%%" % [pair[0], level], 18, Kit.INK, true)
				label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
				row.add_child(label)
			var b := _b("−" if step < 0 else "+", "mix", "%s/%d" % [pair[1], step], false, 26)
			b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			b.custom_minimum_size = Vector2(54, 54)
			b.disabled = (level == 0 and step < 0) or (level == 100 and step > 0)
			row.add_child(b)
		c.add_child(row)
	if OS.has_feature("mobile"):
		c.add_child(_b("Vibration on" if save.vibration else "Vibration off", "mix", "vibration", false, 18))
	c.add_child(_b("Camera motion: reduced" if save.calm else "Camera motion: full", "mix", "calm", false, 18))
	c.add_child(_b("Damage dealt: hidden" if save.hide_damage else "Damage dealt: shown", "mix", "hide_damage", false, 18))
	c.add_child(_b("Done", "mix_done"))
	if keep_at > 0: _scroll.set_deferred("scroll_vertical", keep_at)


func pause(auto: bool, sound: bool, light := false) -> void:
	var c := _sheet("pause", 0.62)
	_framed()
	c.add_child(Kit.label("Paused", 46, Kit.INK, true))
	c.add_child(Kit.label(_live_stats(), 18, Kit.SOFT))
	c.add_child(_b("Keep going", "resume"))
	c.add_child(_b("What I carry", "inventory", "", false, 21))
	c.add_child(_b("Runes this run: %s left" % _many(sim.exiles, "exile"), "runes", "pause", false, 20))
	var r := HBoxContainer.new()
	r.add_theme_constant_override("separation", 10)
	r.add_child(_b("Bell: %s" % ("by itself" if auto else "you tap"), "auto", "", false, 19))
	r.add_child(_b("Settings" if sound else "Settings · muted", "sound", "", false, 19))
	c.add_child(r)
	var last := HBoxContainer.new()
	last.add_theme_constant_override("separation", 10)
	last.add_child(_b("Picture: %s" % ("light" if light else "rich"), "light", "", false, 18))
	last.add_child(_b("Speed test", "test", "", false, 18))
	c.add_child(last)
	c.add_child(_b("End this run", "ask_quit", "", false, 18))


func _live_stats() -> String:
	var frequency := "%.1f triggers/s" if sim.stat("burst") > 0.0 else "%.1f volleys/s"
	return "%s base damage    " % DB.short(sim.shot_damage()) + frequency % sim.volley_rate()


## Describe the equipped stack. Conditional effects use the current build,
## before enemy defenses. Socket and evolution bonuses are listed separately.
func _rune_detail(id: String) -> String:
	var count: int = sim.runes[id]
	var mods: Dictionary = DB.rune[id].mods
	var damage: float = sim.S.damage
	match id:
		"crank", "wild":
			var rate := roundi(mods.rate * 100 * count)
			return "+%d%% of base fire rate before gear weight." % rate + (" Shots sway sideways." if id == "wild" else "")
		"heavy": return "+%d base damage before multipliers." % (int(mods.dmg) * count)
		"drill": return "Pierce %d extra enemies. +%d base damage." % [int(mods.pierce) * count, int(mods.dmg) * count]
		"bore": return "+%d%% shot radius, +%d damage and +%d%% base fire rate." % [roundi(mods.radius * count * 100), int(mods.dmg) * count, roundi(mods.rate * count * 100)]
		"side": return "%d side shots per volley at %.1f damage each." % [sim.side_shots(), sim.volley_stats().side]
		"triple": return "%d extra volleys per trigger. Each repeats your spread." % (int(mods.burst) * count)
		"arc": return "Each hit can jump to %d nearby targets." % (int(mods.arc) * count)
		"big": return "+%d HP and +%d armor. Your body is wider." % [int(mods.hp) * count, int(mods.armor) * count]
		"fourth": return "Every fourth volley deals ×%.1f damage and pierces 2 more enemies." % sim.fourth_multiplier()
		"ahead": return "+%d damage against enemies within 0.6 m of your aim. Less sway." % (int(mods.ahead) * count)
		"fever": return "×%.1f fire rate while the bell rings." % (1.0 + 2.0 * sim.stat("fever"))
		"loaded": return "Ring to fire one giant shot for %.1f damage." % (damage * 45.0 * sim.stat("loaded"))
		"shoulder": return "+%d armor. Ring for %.1f extra damage up close." % [int(mods.armor) * count, damage * 12.0 * sim.stat("slam")]
		"light": return "While the bell rings, a beam adds %.1f damage every 0.1 s." % (damage * 0.8 * sim.stat("beam"))
		"glass", "allin":
			var bonus := "+%d%% fire rate" % roundi(mods.rate_mul * count * 100) if id == "glass" else "+%d base damage and +%d%% damage" % [int(mods.dmg) * count, roundi(mods.dmg_mul * count * 100)]
			var scale := roundi(100 * maxf(0.2, 1.0 + sim.stat("hp_mul")))
			return "%s. Max HP is at %d%% of its normal value%s." % [bonus, scale, " (minimum)" if scale == 20 else ""]
		"hot": return "×%.1f fire rate in a flare, including its normal boost." % (1.6 + sim.stat("flare_rate"))
		"burn": return "Each hit adds %.1f%% of its damage per second. Hits refresh the 3 s burn." % (100.0 * sim.stat("burn") / 6.0)
		"marks": return "Every fourth hit on the same enemy adds ×%.1f the hit damage plus %.0f." % [3.0 * sim.stat("marks") * (1.0 + 1.5 * sim.stat("marks_big")), 60.0 * sim.stat("marks") * (1.0 + 1.5 * sim.stat("marks_big"))]
		"pool": return "Kills within 7 m leave a pool for 2.5 s. %.1f damage per pulse." % ((8.0 + damage * 0.5) * sim.stat("pool") * 0.4)
		"fbarrels": return "+%d spread ranks during flares. Above 12 shots, ranks add damage." % (int(mods.flare_side) * count)
		"rot": return "Each hit adds %.0f%% of its damage plus %.0f per second for 5 s. Death spreads 60%% to nearby enemies." % [12 * sim.stat("rot"), 2 * sim.stat("rot")]
		"grudge", "spite":
			var target := "the toughest nearby enemy" if id == "grudge" else "all nearby enemies"
			return "When hurt, strike %s. +%d%% regeneration." % [target, roundi(mods.regen_mul * count * 100)]
		"moth":
			var bite := (10.0 + damage * 0.5) * sim.stat("moth")
			return "Bites for %.1f every 0.35 s. Heals up to %.1f HP per bite." % [bite, minf(bite * 0.05, sim.S.hp * 0.01) * sim.healing_factor()]
		"debt": return "+%d armor. Blocking builds a counterattack against a tough enemy." % (int(mods.armor) * count)
		"toll": return "×%.1f bell damage. A good ring reaches %.1f m." % [1.0 + sim.stat("toll"), sim.S.bell_far]
		"wall": return "+%d HP. Up to +%d%% shot damage near walls." % [int(mods.hp) * count, roundi(90 * sim.stat("wall"))]
		"cannon": return "+%d base damage and +%d%% damage. Larger shots and heavier gear." % [int(mods.dmg) * count, roundi(mods.dmg_mul * count * 100)]
		"echo": return "Repeat %d%% of hit damage after %.1f s." % [roundi(100 * sim.stat("echo")), 0.4 if sim.stat("echo_fast") > 0 else 0.8]
		"tide": return "Fire rate cycles between ×%.1f and ×%.1f." % [maxf(0.0, 1.0 - 0.3 * sim.stat("tide")), 1.0 + 1.5 * sim.stat("tide")]
		"halo": return "Wider shots pierce %d more enemies. Shot speed falls to 55%%." % (int(mods.pierce) * count)
		"doors": return "Six openings fire %d shots per volley at %d%% power each." % [6 * (1 + int(sim.stat("doors_extra"))), roundi(22 * sim.stat("doors"))]
		"shadow": return "Mirrors the main barrels at %d%% power. Side shots stay with you." % roundi(33 * sim.stat("shadow"))
	return DB.rune[id].text


# Show where the side rounds settle, using the same split as the gun.
# Compare one rank with everything else held constant, including temporary
# bonuses and the gun's limit on simultaneous volleys.
func _spread_table(ranks: int, current: Dictionary, next: Dictionary) -> GridContainer:
	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 3)
	grid.add_theme_constant_override("v_separation", 1)
	var rows := [["Rank", "Shots", "Dmg each", "Width"],
			[str(ranks), str(sim.side_shots()), "%.1f" % current.side, "%.2f m" % (2 * sim.spread_width(ranks))],
			[str(ranks + 1), str(next.sides), "%.1f" % next.side, "%.2f m" % (2 * sim.spread_width(ranks + 1))]]
	var colors := [Kit.SOFT, Kit.INK, Color("#6befe6")]
	for i in rows.size():
		for value in rows[i]:
			var label := Kit.label(value, 16, colors[i])
			label.autowrap_mode = TextServer.AUTOWRAP_OFF
			grid.add_child(label)
	return grid


func _draw_spread(chart: Control, ranks: int) -> void:
	var lanes := mini(Sim.MAX_PAIRS, ranks)
	var gap := sim.spread_width(ranks) / lanes if lanes else 0.0
	var split := sim.spread_split(lanes, gap) if lanes else Vector2i.ZERO
	var mid := chart.size.x * 0.5
	var scale := (mid - 12.0) / Sim.HALF
	var muzzle := Vector2(mid + sim.x * scale, 78)
	var gold := Color("#ffce68")
	var blue := Color("#6befe6")
	chart.draw_style_box(Kit.box(Color("#1b111a"), Kit.BRONZE, 9, 1, 0), Rect2(Vector2.ZERO, chart.size))
	for side in [-1, 1]:
		var edge: float = mid + side * Sim.HALF * scale
		chart.draw_line(Vector2(edge, 8), Vector2(edge, 84), Color("#905937"), 2)
		var slots := split.x if side < 0 else split.y
		var reach := Sim.spread_reach(lanes, slots, gap)
		for i in slots:
			var px := clampf(sim.x + side * reach * (i + 1) / slots, -Sim.HALF, Sim.HALF)
			var tip := Vector2(mid + px * scale, 12)
			var elbow := tip + Vector2(0, 29)
			chart.draw_line(muzzle, elbow, Color(blue, 0.5), 1.7, true)
			chart.draw_line(elbow, tip, Color(blue, 0.75), 1.7, true)
			chart.draw_line(tip, tip + Vector2(0, 7), blue, 4, true)
	chart.draw_line(muzzle, Vector2(muzzle.x, 10), gold, 2, true)
	chart.draw_circle(muzzle, 6, gold, true, -1, true)
	chart.draw_circle(muzzle, 3, Color("#522210"), true, -1, true)



func _fan_chart(parent: Control, ranks: int, title: String) -> void:
	var column := VBoxContainer.new()
	column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(column)
	if ranks:
		var lanes := mini(Sim.MAX_PAIRS, ranks)
		var split := sim.spread_split(lanes, sim.spread_width(ranks) / lanes)
		title += "  •  %d L / %d R" % [split.x, split.y]
	column.add_child(Kit.label(title, 16, Kit.INK))
	var chart := Control.new()
	chart.custom_minimum_size.y = 92
	chart.mouse_filter = Control.MOUSE_FILTER_IGNORE
	chart.draw.connect(_draw_spread.bind(chart, ranks))
	column.add_child(chart)


func _spread_panel(body: Control, stacks: int, volley: Dictionary) -> void:
	var gate := _visible_gem()
	var lane := ""
	if not gate.is_empty():
		if gate.l == "spread": lane = "Left"
		elif gate.r == "spread": lane = "Right"
	# A real banner also oils the gun and can change volley packing.
	var next := sim.volley_stats(1) if lane == "" else sim.volley_stats(0, "spread")
	body.add_child(_spread_table(stacks, volley, next))
	var effect := "adds two shots."
	if stacks >= Sim.FAN_W.size() - 1: effect = "adds damage at max width."
	elif stacks >= Sim.MAX_PAIRS: effect = "adds width and damage."
	var choice := "Next rank" if lane == "" else lane + " lane"
	body.add_child(Kit.label(choice + " " + effect, 16, Color("#6befe6")))
	var kept := int(sim.stat("side"))
	if kept < stacks:
		var after := "After Flare, %d to %d side shots." % [Sim.spread_count(kept), Sim.spread_count(kept + 1)]
		if kept >= Sim.MAX_PAIRS: after = "After Flare, 12 stronger shots."
		body.add_child(Kit.label("Flare lends %s. " % _many(stacks - kept, "rank") + after, 16, Kit.GOLD))
	var charts := HBoxContainer.new()
	body.add_child(charts)
	if stacks >= Sim.FAN_W.size() - 1:
		_fan_chart(charts, stacks, "Same pattern")
	else:
		_fan_chart(charts, stacks, "Now")
		_fan_chart(charts, stacks + 1, "Next" if lane == "" else lane)
	body.add_child(Kit.label("Gold shows your aim. Width uses centered aim.", 16, Kit.SOFT))


func _visible_gem() -> Dictionary:
	for gate in sim.gates:
		if Sim.offer_alpha(gate) <= 0.0: continue
		if gate.used or gate.kind != "gem": break
		return gate
	return {}


static func _gun_amount(value: float) -> String:
	if value >= 1000000: return "%.2fM" % (value / 1000000.0)
	if value >= 10000: return "%.1fK" % (value / 1000.0)
	return "%.1f" % value


func _gun_table(current: Dictionary, focus: int, gate: Dictionary) -> GridContainer:
	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 4)
	grid.add_theme_constant_override("v_separation", 2)
	var live := not gate.is_empty()
	var rows := [["Lane" if live else "Example", "Triggers/s" if sim.stat("burst") > 0 else "Volleys/s", "Main shots", "DPS"]]
	var names := ["Now", "Left", "Right"] if live else ["Now", "Damage", "Rate"]
	var choices := ["", gate.l, gate.r] if live else ["", "damage", "rate"]
	var colors := [Kit.SOFT, Kit.INK, Color("#ff976e"), Kit.GOLD]
	for id in choices:
		var v := current if id == "" else sim.volley_stats(0, id)
		rows.append([names[rows.size() - 1], "%.2f" % v.rate,
				"%d × %s" % [v.fans, _gun_amount(v.main)], _gun_amount(v.dps)])
	for i in rows.size():
		for value in rows[i]:
			var label := Kit.label(value, 16, colors[i], not live and i == focus + 2)
			label.autowrap_mode = TextServer.AUTOWRAP_OFF
			grid.add_child(label)
	return grid


func _rune_card(focus_rune: String) -> PanelContainer:
	var rune: Dictionary = DB.rune[focus_rune]
	var detail := _rune_detail(focus_rune)
	if sim.rune_gems.has(focus_rune): detail += "\nGem · " + rune.gem_text
	for id in sim.evolved:
		if focus_rune in DB.evolve[id].needs: detail += "\n" + DB.evolve[id].name + " · " + DB.evolve[id].text
	return _row(rune.name, detail, "×%d" % sim.runes[focus_rune], -1, true)


func extra_runes(first: int) -> void:
	var c := _head("More runes", "Paused • These bonuses are active")
	for id in sim.runes.keys().slice(first):
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 10)
		line.add_child(Icon.make("rune", id, 48))
		var card := _rune_card(id)
		card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		line.add_child(card)
		c.add_child(line)
	_back("resume")
	_footer.text = "Keep going"


func inventory(direct := false, focus_rune := "", focus_stat := -1) -> void:
	var c := _head("Run stats" if direct else "What I carry", "Paused • Your current build" if direct else _live_stats())
	if direct:
		if sim.runes.has(focus_rune):
			c.add_child(_rune_card(focus_rune))
		var first := c.get_child_count()
		var stats: Array[PanelContainer] = []
		var volley := sim.volley_stats()
		var main := "%d main shots at %.1f each" % [volley.fans, volley.main] if volley.fans > 1 else "One main shot at %.1f" % volley.main
		if sim.surge_t > 0: main += " • x%d surge for %.1fs" % [int(sim.surge), sim.surge_t]
		if focus_stat == 0:
			if volley.sides > 0: main += "\n%d side shots at %s each" % [volley.sides, _gun_amount(volley.side)]
			if volley.shadow > 0: main += "\nTwin Shadow adds " + _gun_amount(volley.shadow)
			if volley.door > 0: main += "\nSix Doors adds " + _gun_amount(volley.door)
			main += "\n%s per volley" % _gun_amount(volley.regular)
			if sim.stat("fourth") > 0: main += " • %s every fourth" % _gun_amount(volley.giant)
		stats.append(_row("Base damage", main, "%.1f" % sim.shot_damage(), -1, focus_stat == 0))
		c.add_child(stats.back())
		var rate := "Volleys per second"
		if volley.pack > 1.0: rate = "Dense volleys combine into stronger shots"
		if sim.stat("burst") > 0.0:
			var repeats := 1 + int(sim.stat("burst"))
			var rounds := sim.volley_size(volley.fans, sim.side_pairs())
			rate = "Triggers/s • %.1f volleys/s" % (volley.rate * repeats)
			if focus_stat == 1:
				rate += "\n%d volleys × %s = %d shots per trigger." % [repeats, _many(rounds, "shot"), repeats * rounds]
				var groups := sim.burst_groups(volley.rate, sim.side_pairs(), repeats)
				if groups == 1: rate += " Close bursts share a trail."
				elif groups < repeats: rate += "\nFirst and last volleys show. All can hit."
			if volley.pack > 1.0: rate += " Dense shots combine."
		if sim.flare_on > 0.0: rate += " • Flare %.1fs" % sim.flare_on
		if sim.stun > 0.0: rate = "Stunned for %.2fs" % sim.stun
		if focus_stat == 1:
			var next := roundi((sim.oil(1) - sim.oil()) * 100)
			rate += "\nEither lane adds %d%% of base speed." % next
			if sim.banners > 0:
				rate += "\n%d%% from crossing %s." % [roundi(sim.oil() * 100), _many(sim.banners, "banner")]
			var choices := 0.0
			for id in sim.gems:
				choices += sim.gems[id] * DB.gem[id].mods.get("rate", 0.0)
			if choices > 0.0:
				rate += " +%d%% from rate gems." % roundi(choices * 100)
		if focus_stat == 1 and sim.S.weight_now >= 3.0:
			rate += "\nGear slows firing by %d%%." % roundi(100.0 * (1.0 - Sim.weight_factor(sim.S.weight_now)))
		stats.append(_row("Fire rate", rate, "%.1f/s" % volley.rate, -1, focus_stat == 1))
		c.add_child(stats.back())
		if sim.stat("fourth") > 0.0:
			var hit := "Every 4th volley, including bursts. Pierces 2 more enemies."
			if sim.stat("fourth_boom") > 0.0: hit += " Explodes on impact."
			c.add_child(_row("Fourth Shot", hit, "×%.1f damage" % sim.fourth_multiplier()))
		var protection := "Blocks damage per hit, up to 90%" if sim.armor() >= 0.0 else "Negative armor increases damage taken per hit"
		if focus_stat == 2:
			if sim.flare_on > 0.0 and sim.stat("flare_armor") > 0.0:
				protection += "\n+%.0f from Flare for %.1fs." % [sim.stat("flare_armor"), sim.flare_on]
			if sim.bell < 1.0 and sim.stat("quiet") > 0.0:
				protection += "\n+%.0f while the bell charges." % sim.stat("quiet")
			var armor_gain := sim.gem_values("armor")
			protection += "\nNext armor banner"
			if armor_gain.armor > 0.0: protection += " +%s armor" % _stat_number(armor_gain.armor)
			if armor_gain.damage > 0.0: protection += " +%s damage" % _stat_number(armor_gain.damage)
			if sim.stat("shadow_armor") > 0:
				var shadow := sim.volley_stats(0, "armor")
				protection += "\nTwin Shadow per volley\n%s now   •   %s after pickup" % [_gun_amount(volley.shadow), _gun_amount(shadow.shadow)]
			var hit := _stat_number(sim.after_armor(100.0))
			var upgraded := _stat_number(sim.after_armor(100.0, armor_gain.armor))
			protection += "\n100 damage before armor\n%s taken now   •   %s after pickup" % [hit, upgraded]
		stats.append(_row("Armor", protection, _stat_number(sim.armor()), -1, focus_stat == 2))
		c.add_child(stats.back())
		var stacks := sim.side_pairs()
		var spread := "Spread adds a pair of side shots."
		if focus_stat == 3:
			spread = ""
		elif stacks > 0:
			spread = "%.1f damage each • %s" % [volley.side, _many(stacks, "rank")]
			if stacks > int(sim.stat("side")): spread += " (%d from flare)" % (stacks - int(sim.stat("side")))
			if stacks >= Sim.FAN_W.size() - 1: spread += "\nMax width. Extra ranks add damage."
			elif stacks >= Sim.MAX_PAIRS: spread += "\nExtra ranks add width and damage."
		stats.append(_row("Side shots", spread, str(sim.side_shots()), -1, focus_stat == 3))
		c.add_child(stats.back())
		if focus_stat >= 0 and focus_stat < stats.size():
			c.move_child(stats[focus_stat], first)
		if focus_stat in [0, 1] and sim.stun <= 0.0:
			var gun := stats[focus_stat].get_child(0)
			var gate := _visible_gem()
			gun.add_child(_gun_table(volley, focus_stat, gate))
			if not gate.is_empty():
				for lane in 2:
					var info := HallView.offer_info(sim, gate, lane)
					var line := ("Left   " if lane == 0 else "Right   ") + str(info.title)
					if (gate.l if lane == 0 else gate.r) == "spread":
						var fan := sim.volley_stats(0, "spread")
						line = ("Left" if lane == 0 else "Right") + "   Spread  •  %d side shots at %.1f each" % [fan.sides, fan.side]
					elif info.text != "": line += "  •  " + str(info.text)
					gun.add_child(Kit.label(line, 16, Color("#ff976e") if lane == 0 else Kit.GOLD, false, false))
			if volley.pack > 1.0:
				gun.add_child(Kit.label("Extra speed adds damage when volleys combine.", 16, Kit.GOLD, false, false))
			var detail := "DPS is damage per second if every shot hits once, before defenses."
			if sim.stat("burst") > 0: detail += " Includes bursts."
			if sim.stat("fourth") > 0: detail += " Averages three regular volleys and one giant."
			gun.add_child(Kit.label(detail, 16, Kit.SOFT, false, false))
		if focus_stat == 3:
			_spread_panel(stats[3].get_child(0), stacks, volley)
		var healing := "Regen %.2f HP/s" % (sim.S.regen_now * sim.healing_factor())
		if sim.phase == "boss": healing += " • You heal at 35% in boss fights"
		var health_focus := focus_stat == Hud.HEALTH_STAT
		if health_focus:
			var gain: int = roundi(sim.gem_values("healing").hp)
			healing += "\nNext health banner adds %d to current and max HP." % gain
			healing += "\nAfter pickup   %d / %d HP" % [ceili(sim.hp) + gain, ceili(sim.S.hp) + gain]
		var health_row := _row("Health", healing, "%d / %d" % [ceili(sim.hp), ceili(sim.S.hp)], -1, health_focus)
		c.add_child(health_row)
		if health_focus: c.move_child(health_row, first)
		var bell := "Ready" if sim.bell >= 1.0 else "Ready in %.2fs" % ((1.0 - sim.bell) * sim.S.bell_time_now)
		c.add_child(_row("Bell recharge", bell, "%.2fs" % sim.S.bell_time_now))
		c.add_child(_row("Pierce", "Extra enemies a shot passes through", str(int(sim.stat("pierce")))))
		c.add_child(_row("Burst", "Extra volleys per trigger", str(int(sim.stat("burst")))))
		c.add_child(_row("Movement", "Maximum sideways speed", "%.1f m/s" % (sim.S.steer * (1.35 if sim.speed_t > 0 else 1.0))))
	else:
		c.add_child(Kit.label("%d / %d health    %s armor" % [ceili(sim.hp), ceili(sim.S.hp), DB.short(sim.armor())], 18, Kit.GOLD, true))
	if focus_stat != 1 and sim.S.weight_now >= 3.0:
		c.add_child(Kit.label("Gear slows firing by %d%%" % roundi(100.0 - 100.0 * Sim.weight_factor(sim.S.weight_now)), 16, Kit.SOFT))
	if not sim.evolved.is_empty():
		c.add_child(Kit.label("Evolutions", 24, Kit.GOLD, true))
		for id in sim.evolved:
			var e: Dictionary = DB.evolve[id]
			c.add_child(_row(e.name, e.text, ""))
	for group in [["Runes", sim.runes, DB.rune, "rune"], ["Items", sim.items, DB.item, "item"]]:
		c.add_child(Kit.label(group[0], 24, Kit.GOLD, true))
		if group[1].is_empty():
			c.add_child(Kit.label("None yet", 17, Kit.SOFT))
		for id in group[1]:
			var entry: Dictionary = group[2][id]
			var line := HBoxContainer.new()
			line.add_theme_constant_override("separation", 10)
			var pic := Icon.make(group[3], id, 48)
			pic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			line.add_child(pic)
			var details: String = _rune_detail(id) if group[3] == "rune" else entry.text
			if group[3] == "rune" and id == "side": details += " Keep at most one rune between halls."
			if group[3] == "rune" and sim.rune_gems.has(id): details += "\nGem · " + entry.gem_text
			var row := _row(entry.name, details, "×%d" % group[1][id])
			row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			line.add_child(row)
			c.add_child(line)
	for id in sim.rune_gems:
		if not sim.runes.has(id): c.add_child(_row(DB.rune[id].name + " gem", "Find this rune to reactivate", ""))
	if not sim.gems.is_empty():
		c.add_child(Kit.label("Base bonuses", 24, Kit.GOLD, true))
		c.add_child(Kit.label("Each copy adds the amount shown before gear and runes modify it.", 16, Kit.GOLD))
		for id in sim.gems:
			var gem: Dictionary = DB.gem[id]
			if id == "spread":
				c.add_child(_row("Spread", "These ranks stay between halls. Each adds two shots up to 12, then increases side damage.", "×%d" % sim.gems[id]))
			else:
				c.add_child(_row(gem.name, "+20 weight" if id == "wild_health" else gem.get("but", ""), "×%d" % sim.gems[id]))
	_back("resume" if direct else "inventory_done")
	if direct: _footer.text = "Keep going"


func confirm_quit() -> void:
	var c := _sheet("confirm_quit", 0.74)
	_framed()
	c.add_child(Kit.label("End this run?", 36, Kit.INK, true))
	c.add_child(Kit.label("Hall %d  •  %s" % [sim.hall_no, DB.hall[sim.hall_id].name], 21, Kit.GOLD, true))
	c.add_child(Kit.label("You keep your embers.\nYou can’t resume or revive.", 20, Kit.SOFT))
	c.add_child(_b("Back to pause", "cancel_quit"))
	c.add_child(_b("End run and collect", "quit", "", false, 20))


static func _stat_number(n: float) -> String:
	return str(snappedf(n, 0.01)).trim_suffix(".0")


static func _many(k: int, what: String) -> String:
	return "%d %s%s" % [k, what, "" if k == 1 else "s"]


## Every rune this run was dealt. Throw one out and it never shows up again, star one and it comes up more often.
func runes(back: String, news := "") -> void:
	var keep_at := _scroll.scroll_vertical if _name == "runes" and is_instance_valid(_scroll) else 0
	var c := _sheet("runes", 0.80)
	c.add_theme_constant_override("separation", 7)
	c.add_child(Kit.label("Runes this run", 38, Kit.INK, true))
	c.add_child(Kit.label(news if news != "" else "An exiled rune never shows up again this run. A star makes one show up more.", 17, Kit.GOLD if news != "" else Kit.SOFT))
	c.add_child(Kit.label("You can exile %d more" % sim.exiles if sim.exiles > 0 else "No exiles left. Each boss gives one more", 20, Color("#ff9a80"), true))
	var now := []
	for g in sim.gates:
		if g.kind == "rune" and not g.used: now.append_array([g.l, g.r])
	var order: Array = sim.deck.duplicate()
	order.sort_custom(func(a, b): return _rank(a, now) < _rank(b, now))
	for id in order:
		var out: bool = id in sim.exiled
		var r: Dictionary = DB.rune[id]
		var p := PanelContainer.new()
		p.add_theme_stylebox_override("panel", Kit.box(Color(HallView.rune_color(id).darkened(0.55), 0.95) if not out else Color("#1a1016"), Color("#7a2a22") if out else (Kit.GOLD if sim.favorite == id else HallView.rune_color(id)), 12, 2, 7))
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 9)
		p.add_child(h)
		var pic: Control = Icon.make("rune", id, 50)
		pic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(pic)
		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.alignment = BoxContainer.ALIGNMENT_CENTER
		v.add_theme_constant_override("separation", -4)
		v.add_child(Kit.label(r.name, 18, Kit.INK, true, false))
		var line: String = "Exiled. It won't show up again" if out else r.text
		v.add_child(Kit.label(line, 15, Color("#ff8a78") if out else Kit.SOFT, false, false))
		var tag := ""
		var pair := sim.evolution_with(id)
		if not out and not pair.is_empty(): tag = "Makes " + pair.name
		elif not out and id in now: tag = "On a banner now"
		elif not out and sim.runes.has(id): tag = "You carry it"
		if tag != "": v.add_child(Kit.label(tag, 14, Kit.GOLD, false, false))
		h.add_child(v)
		if out:
			pic.modulate = Color(0.45, 0.4, 0.45)
			var x := Cross.new()
			x.set_anchors_preset(Control.PRESET_FULL_RECT)
			x.mouse_filter = Control.MOUSE_FILTER_IGNORE
			pic.add_child(x)
		else:
			var st := _b("", "favor", id, false, 24)
			st.custom_minimum_size = Vector2(46, 46)
			st.size_flags_horizontal = Control.SIZE_SHRINK_END
			st.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			var star := Star.new()
			star.on = sim.favorite == id
			star.set_anchors_preset(Control.PRESET_FULL_RECT)
			star.mouse_filter = Control.MOUSE_FILTER_IGNORE
			st.add_child(star)
			h.add_child(st)
			var b := _b("Exile", "exile", id, false, 17)
			b.custom_minimum_size = Vector2(72, 46)
			b.size_flags_horizontal = Control.SIZE_SHRINK_END
			b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			b.disabled = sim.exiles <= 0 or sim.deck.size() - sim.exiled.size() <= 4
			h.add_child(b)
		c.add_child(p)
	var b := _b({"play": "Back to the hall", "shop": "Go on"}.get(back, "Back"), "runes_done", back, true, 24)
	b.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_footer = b
	_place_footer()
	add_child(b)
	if keep_at > 0: _scroll.set_deferred("scroll_vertical", keep_at)


func _rank(id: String, now: Array) -> int:
	var group := 3 if id in sim.exiled else 0 if id in now else 1 if not sim.evolution_with(id).is_empty() else 2
	return group * DB.runes.size() + DB.runes.find(DB.rune[id])


class Cross extends Control:
	func _draw() -> void:
		for q in [[Color("#1a0608"), 11.0], [Color("#ff3a2a"), 6.0]]:
			draw_line(Vector2(7, 7), size - Vector2(7, 7), q[0], q[1], true)
			draw_line(Vector2(size.x - 7, 7), Vector2(7, size.y - 7), q[0], q[1], true)


class Star extends Control:
	var on := false
	func _draw() -> void:
		var p := PackedVector2Array()
		for i in 10:
			var a := -PI * 0.5 + PI * i / 5.0
			p.append(size * 0.5 + Vector2(cos(a), sin(a)) * (14.0 if i % 2 == 0 else 6.2))
		if on: draw_colored_polygon(p, Color("#ffd24a"))
		p.append(p[0])
		draw_polyline(p, Color("#ffe9a8") if on else Color("#d8b48a"), 2.0, true)


## What the run is made of right now.
func _build() -> Control:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	var f := HFlowContainer.new()
	f.alignment = FlowContainer.ALIGNMENT_CENTER
	for id in sim.runes:
		var h := VBoxContainer.new()
		h.custom_minimum_size.x = 82
		h.add_child(Icon.make("rune", id, 48))
		h.get_child(0).size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		var l := Kit.label(DB.rune[id].name + ("  x%d" % sim.runes[id] if sim.runes[id] > 1 else ""), 13, Kit.INK)
		h.add_child(l)
		f.add_child(h)
	for e in sim.evolved: v.add_child(Kit.label("%s: %s" % [DB.evolve[e].name, DB.evolve[e].text], 16, Color("#ffe27a"), true))
	if sim.runes.is_empty():
		f.free()
		v.add_child(Kit.label("No runes yet", 18, Kit.SOFT))
	else: v.add_child(f)
	for id in sim.rune_gems:
		var active := sim.runes.has(id)
		var effect: String = DB.rune[id].gem_text if active else "Find this rune to reactivate"
		v.add_child(Kit.label("%s gem • %s" % [DB.rune[id].name, effect], 16, Kit.GOLD if active else Kit.SOFT))
	if not sim.items.is_empty():
		var names: Array = []
		for id in sim.items: names.append(DB.item[id].name + (" x%d" % sim.items[id] if sim.items[id] > 1 else ""))
		v.add_child(Kit.label("Items: " + ", ".join(names), 15, Kit.SOFT))
	v.add_child(Kit.label("Damage %s   %s shots a second%s" % [DB.short(sim.S.damage), str(snappedf(sim.S.firerate, 0.1)), "" if sim.S.weight_now < 3.0 else "   %d%% slower" % int(100.0 - 100.0 * Sim.weight_factor(sim.S.weight_now))], 16, Kit.SOFT))
	return v


## From see-through to dark, between two heights of the screen.
func _fade(from: float, to: float, at: int) -> void:
	var fade := TextureRect.new()
	var g := GradientTexture2D.new()
	g.gradient = Gradient.new()
	g.gradient.set_color(0, Color(0.07, 0.025, 0.02, 0.0)); g.gradient.set_color(1, Color(0.07, 0.025, 0.02, 0.96))
	g.fill_from = Vector2(0, from); g.fill_to = Vector2(0, to)
	fade.texture = g
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(fade)
	move_child(fade, at)


func spare() -> void:
	var c := _sheet("spare", 0.42, true)
	var who := _paint("res://textures/boss-%s.png" % sim.boss_def.id)
	who.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	who.anchor_bottom = 0.60
	_top_nodes.append(who)
	who.offset_top = top + 24
	who.offset_left = 14; who.offset_right = -14
	move_child(who, 2)
	_fade(0.40, 0.70, 3)
	c.add_child(Kit.label(sim.boss_def.name, 40, Kit.INK, true))
	c.add_child(Kit.label("Its flame still burns in the wax.", 20, Kit.SOFT))
	c.add_child(_b("Spare the flame", "spare", "1"))
	var reward := "Get a wick. Five wicks open another ending. You have %d." % sim.wicks
	if sim.endless:
		reward = "Bring %d extra embers home to the tower." % (sim.earned(Sim.ENDLESS_EMBERS) - sim.earned())
	c.add_child(Kit.label(reward, 16, Kit.SOFT))
	c.add_child(_b("Put it out", "spare", "0", false))
	c.add_child(Kit.label("Get %d gold." % sim.snuff_gold(), 16, Kit.SOFT))


class WickLights extends Control:
	var lit := 0
	var elapsed := 0.0

	func _process(dt: float) -> void:
		elapsed += dt
		if elapsed < 1.6: queue_redraw()

	func _draw() -> void:
		for i in 5:
			var at := Vector2(size.x / 2 + (i - 2) * 46, 53 - (2 - absi(i - 2)) * 6)
			draw_rect(Rect2(at - Vector2(8, 0), Vector2(16, 83 - at.y)), Color("#c77d47"))
			draw_rect(Rect2(at - Vector2(6, 0), Vector2(6, 83 - at.y)), Color("#ffce80"))
			draw_line(at, at - Vector2(0, 9), Color("#6d3625"), 3)
			if i >= lit: continue
			var glow := smoothstep(i * 0.2, i * 0.2 + 0.4, elapsed)
			var flame := at - Vector2(0, 13)
			for radius in [28, 20, 14]: draw_circle(flame, radius, Color(1, 0.45, 0.05, 0.12 * glow))
			draw_colored_polygon(PackedVector2Array([flame + Vector2(-7, 2), flame + Vector2(2, -20), flame + Vector2(7, 2)]), Color(1, 0.48, 0.08, glow))
			draw_circle(flame, 7, Color(1, 0.72, 0.15, glow))
			draw_circle(flame + Vector2(0, 2), 4, Color(1, 1, 0.84, glow))


func ending() -> void:
	var c := _sheet("ending", 0.80)
	var saved := sim.wicks >= 5
	c.add_child(Kit.label("The Quiet Room" if saved else "The last toll", 38, Kit.INK, true))
	var lights := WickLights.new()
	lights.lit = sim.wicks
	lights.custom_minimum_size.y = 96
	c.add_child(lights)
	var story := "The bell falls silent. You carry its last note home. Spare all five flames on another descent to open the Quiet Room."
	if saved: story = "You set five wicks in the cold wax. One by one, the keepers you spared take their places at the bell. For the first time in a hundred years, it rings for morning."
	c.add_child(Kit.label(story, 19, Kit.INK))
	c.add_child(Kit.label("6 halls   •   %d kills   •   %d/5 wicks" % [sim.kills, sim.wicks], 18, Kit.GOLD, true))
	c.add_child(_b("Return to the tower", "finish", "", true, 23))
	c.add_child(Kit.label("Bank your embers and end this run.", 16, Kit.SOFT))
	c.add_child(_b("Enter Endless", "endless", "", false, 22))
	c.add_child(Kit.label("Keep playing with tougher enemies each hall.", 16, Kit.SOFT))


func keep() -> void:
	var c := _sheet("keep", 0.72)
	c.add_child(Kit.label("Keep one rune", 42, Kit.INK, true))
	c.add_child(Kit.label("Keep one copy. Stat bonuses, spread, items and evolutions stay. Rune gems need their rune.", 18, Kit.SOFT))
	for id in sim.runes:
		var bonus := "Gem • " + str(DB.rune[id].gem_text) if sim.rune_gems.has(id) else ""
		var effect: String = DB.rune[id].text
		if id == "side":
			var ranks := int(sim.stat("side")) - int(sim.runes[id]) + 1
			effect = "Keep one rank • %d side shots at %.1f%% each" % [Sim.spread_count(ranks), 100.0 * Sim.spread_share(ranks)]
		c.add_child(_card("rune", "keep", id, DB.rune[id].name, effect, "", false, "", bonus))
	if sim.runes.is_empty(): c.add_child(_b("Go on", "keep", ""))


func _price_effect(o: Dictionary) -> String:
	var after := sim.purchase_stats(o)
	var changes: PackedStringArray = []
	for pair in [["hp", "Max HP"], ["damage", "Damage"], ["armor_now", "Armor"], ["firerate", "Shots/s"],
			["regen_now", "HP/s"], ["steer", "Move"], ["bell_time_now", "Recharge (s)"], ["bell_len", "Ring (s)"],
			["flare_len", "Flare (s)"], ["flare_kills", "Flare kills"]]:
		var key: String = pair[0]
		var before_text := str(snappedf(sim.S[key], 0.01)).trim_suffix(".0")
		var after_text := str(snappedf(after[key], 0.01)).trim_suffix(".0")
		if before_text != after_text: changes.append("%s %s to %s" % [pair[1], before_text, after_text])
	return "\n".join(changes)


func shop() -> void:
	var names := {"tallow": "The Tallow Man", "bell": "The Bell Cart", "coal": "The Coal Seller", "bone": "The Bone Doctor", "money": "The Moneylender", "seal": "The Seal Keeper"}
	var c := _sheet("shop", 0.93, true)
	var paint: String = {"tallow": "12-shop-tallow-man", "bell": "19-shop-bell-seller", "coal": "24-shop-coal-seller", "bone": "28-shop-bone-doctor", "money": "36-shop-moneylender", "seal": "32-shop-seal-keeper"}.get(DB.hall[sim.hall_id].shop, "")
	if ResourceLoader.exists("res://textures/%s.jpg" % paint):
		var t := TextureRect.new()
		t.texture = load("res://textures/%s.jpg" % paint)
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		t.set_anchors_preset(Control.PRESET_TOP_WIDE)
		t.offset_bottom = maxf(size.x * 1.5, size.y * 0.62)
		t.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(t)
		move_child(t, 2)
		var fade := TextureRect.new()
		var g := GradientTexture2D.new()
		g.gradient = Gradient.new()
		g.gradient.set_color(0, Color(0.07, 0.025, 0.02, 0.0)); g.gradient.set_color(1, Color(0.07, 0.025, 0.02, 1.0))
		g.fill_from = Vector2(0, 0.30); g.fill_to = Vector2(0, 0.62)
		fade.texture = g
		fade.set_anchors_preset(Control.PRESET_FULL_RECT)
		fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(fade)
		move_child(fade, 3)
	c.add_child(Kit.label(names[DB.hall[sim.hall_id].shop], 38, Kit.INK, true))
	# Spendable whole gold and exact prices must agree at the purchase threshold.
	var wallet := "%d gold" % floori(sim.gold)
	if sim.seals > 0 or sim.offers.any(func(o): return o.seals):
		wallet += "   •   " + _many(sim.seals, "seal")
	c.add_child(Kit.label(wallet, 21, Kit.GOLD, true))
	var health := "Health %d of %d" % [ceili(sim.hp), ceili(sim.S.hp)]
	if sim.S.has("rich_armor") or sim.S.has("rich_dmg") or sim.S.has("rich_rate") or sim.S.has("rich_regen"):
		health += "\nSpending gold can lower bonuses earned per 500 gold. Preview includes the cost."
	c.add_child(Kit.label(health, 17, Kit.INK))
	for q in c.get_children():
		q.add_theme_constant_override("outline_size", 10)
		q.add_theme_color_override("font_outline_color", Color("#1d0805"))
	for i in sim.offers.size():
		var o: Dictionary = sim.offers[i]
		var poor: bool = (sim.seals if o.seals else sim.gold) < o.price
		var cost := "Sold" if o.sold else (_many(o.price, "seal") if o.seals else ("Free" if o.price == 0 else str(int(o.price))))
		var capped: bool = o.kind == "item" and not sim.can_stack(o.id)
		if capped and not o.sold: cost = "Max"
		var off: bool = o.sold or poor or capped
		var effect := "" if off else _price_effect(o)
		if o.kind == "gem":
			var rune: Dictionary = DB.rune[o.id]
			c.add_child(_card("gem", "buy", str(i), rune.name + " gem", "Only works with %s. %s" % [rune.name, rune.gem_text], cost, off, o.id, effect))
		else:
			var item: Dictionary = DB.item[o.id]
			c.add_child(_card("item", "buy", str(i), item.name, item.text, cost, off, o.id, effect))
	var r := _b("New goods: 1 die, you have %d" % sim.dice, "restock", "", false, 20)
	r.disabled = sim.dice <= 0
	c.add_child(r)
	c.add_child(_b("Leave", "leave"))


func door() -> void:
	var c := _sheet("door", 0.86)
	c.add_child(Kit.label("Pick a door", 42, Kit.INK, true))
	c.add_child(Kit.label("Hall %d • Choose your next boss" % (sim.hall_no + 1), 18, Kit.SOFT))
	for id in sim.doors:
		var h: Dictionary = DB.hall[id]
		var b := _b(h.name, "door", id, false, 30)
		b.custom_minimum_size.y = 150
		var pic := TextureRect.new()
		pic.texture = load("res://textures/door-%s.jpg" % id)
		pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		pic.set_anchors_preset(Control.PRESET_FULL_RECT)
		pic.offset_left = 5; pic.offset_top = 5; pic.offset_right = -5; pic.offset_bottom = -5
		pic.modulate = Color(0.78, 0.78, 0.78)
		pic.show_behind_parent = false
		pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(pic)
		var name_ := Kit.label(h.name, 32, Color.WHITE, true)
		name_.set_anchors_preset(Control.PRESET_FULL_RECT)
		name_.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
		name_.offset_bottom = -10
		name_.add_theme_constant_override("outline_size", 12)
		name_.add_theme_color_override("font_outline_color", Color("#1a0a10"))
		b.add_child(name_)
		for st in ["normal", "hover", "focus"]: b.add_theme_stylebox_override(st, Kit.box(Color(h.wall), Color(h.light), 18, 4, 10))
		c.add_child(b)
		var boss: Dictionary = DB.boss[h.boss]
		c.add_child(Kit.label("%s. %s." % [boss.name, boss.line], 17, Kit.SOFT))


func dead(new_best: bool, gain: int, fresh: Array, save: Dictionary) -> void:
	var c := _sheet("dead", 0.74)
	_framed()
	c.add_child(Kit.label("Lights out", 34, Kit.INK, true))
	var progress := "%d%% of the way" % int(minf(1.0, sim.t / sim.length) * 100)
	if sim.boss >= 0:
		var left := ceili(sim.mhp[sim.boss] / sim.mmax[sim.boss] * 100.0)
		progress = "%s had %d%% left" % [sim.boss_def.name, left]
	var kills := "1 kill" if sim.kills == 1 else "%s kills" % DB.short(sim.kills)
	c.add_child(Kit.label("Hall %d • %s\n%s%s" % [sim.hall_no, progress, kills, " • New best!" if new_best else ""], 19, Kit.SOFT))
	c.add_child(Kit.label("Run total • " + _many(gain, "ember") if gain > 0 else "No embers yet", 25, Kit.GOLD, true))
	if int(save.floors) < DB.tower.size():       # what the next floor brings, and how close it is
		var f: Dictionary = DB.tower[int(save.floors)]
		var near: bool = int(save.embers) >= int(f.cost)
		c.add_child(_row("Floor %d: %s" % [int(save.floors) + 1, f.name], f.text, "Ready to build" if near else "%d / %d" % [int(save.embers), int(f.cost)], float(save.embers) / f.cost, near))
	for d in fresh: c.add_child(Kit.label("Deed • +%d embers • %s" % [int(d.embers), d.text], 16, Color("#ffd98a")))
	var more := _build()      # what the run was made of waits behind a tap
	more.visible = false
	var peek := Kit.button("What I carried", func(): more.visible = not more.visible, false, 18)
	peek.custom_minimum_size.y = 40
	peek.flat = true
	c.add_child(peek)
	c.add_child(more)
	if not sim.revived:
		c.add_child(_b("Get back up, once a run", "revive", "", false, 21))
	c.add_child(_b("Run again", "play", "", true, 28))
	c.add_child(_b("Go to the tower", "home", "", false, 28))


func words(big: String, small: String) -> void:
	var c := _sheet("words", 0.92)
	c.add_child(Kit.label(big, 40, Kit.INK, true))
	c.add_child(Kit.label(small, 19, Kit.SOFT))


func speed_result(rows: Array, reductions: int, light: bool, combat := {}) -> void:
	var c := _head("Speed test", "Target 60 fps  •  " + ("Light" if light else "Rich") + " picture")
	var slow := false
	var spikes := false
	if not combat.is_empty():
		var recent := "Last %d frames • %d over 50 ms\n" % [combat.frames, combat.stalls]
		recent += "95%% within %.1f ms • Worst %.1f ms\n" % [combat.p95, combat.worst]
		recent += "Worst frame • %.1f ms update" % combat.work_ms
		if combat.save_ms >= 0.1: recent += " • %.1f ms saving" % combat.save_ms
		c.add_child(_row("Recent combat", recent, "%.1f fps" % combat.fps))
		spikes = combat.stalls > 0
		slow = combat.fps < 55.0
	for i in rows.size():
		var r: Dictionary = rows[i]
		slow = slow or r.fps < 55.0
		spikes = spikes or r.stalls > 0
		var detail := "95%% within %.1f ms  •  Worst %.1f ms\n" % [r.p95, r.worst]
		detail += "Worst frame · %.1f ms game, %.1f ms scene\n" % [r.update_ms, r.scene_ms]
		if r.quality_ms >= 1.0: detail += "Quality adjustment · %.1f ms\n" % r.quality_ms
		detail += "%d of %d frames over 50 ms\n" % [r.stalls, r.frames]
		detail += "3D scale %d%% to %d%%" % [r.before, r.after]
		if i == 1: detail += "\nShots on screen • %d avg, %d peak" % [r.average, r.peak]
		c.add_child(_row("300 dancers" if i == 0 else "Huge spread", detail, "%.1f fps" % r.fps, r.fps / 60.0))
	var tip := "Both scenes ran close to target."
	if slow or spikes:
		tip = "Some frames stalled." if spikes else "Below target in at least one scene."
		if not light: tip += " Try Light from Pause and test again."
	c.add_child(Kit.label(tip, 17, Kit.INK))
	c.add_child(Kit.label("Detail reductions during test · %d" % reductions, 16, Kit.SOFT))
	_back("back_to_run")
	_footer.text = "Back to run"
