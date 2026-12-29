class_name Screens
extends Control
## Every screen that is not the hall itself. Each one is a dark sheet with a column in the middle.
signal picked(what: String, id: String)
var sim: Sim
var top := 10.0
var _col: VBoxContainer
var _name := ""


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func close() -> void:
	_name = ""
	for c in get_children(): c.queue_free()
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func open() -> bool:
	return _name != ""


func _sheet(n: String, dim := 0.86, low := false) -> VBoxContainer:
	close()
	_name = n
	mouse_filter = Control.MOUSE_FILTER_STOP
	var bg := ColorRect.new()
	bg.color = Color(0.07, 0.025, 0.02, dim)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	var s := ScrollContainer.new()
	s.set_anchors_preset(Control.PRESET_FULL_RECT)
	s.offset_top = top
	s.offset_bottom = -14
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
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
	_col.alignment = BoxContainer.ALIGNMENT_END if low else BoxContainer.ALIGNMENT_CENTER
	m.add_child(_col)
	return _col


func _b(t: String, what: String, id := "", main := true, sz := 26) -> Button:
	return Kit.button(t, func(): picked.emit(what, id), main, sz)


## A wide card: picture, name, one line, and what it costs.
func _card(kind: String, what: String, id: String, name_: String, text: String, right := "", off := false, pic := "") -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(0, 78)
	b.disabled = off
	for st in ["normal", "hover", "focus"]: b.add_theme_stylebox_override(st, Kit.box(Kit.PANEL, Kit.BRONZE, 15, 3, 0))
	b.add_theme_stylebox_override("pressed", Kit.box(Kit.PANEL.lightened(0.12), Kit.GOLD, 15, 4, 0))
	b.add_theme_stylebox_override("disabled", Kit.box(Color("#241310"), Color("#4b2f22"), 15, 3, 0))
	var h := HBoxContainer.new()
	h.set_anchors_preset(Control.PRESET_FULL_RECT)
	h.offset_left = 10; h.offset_right = -14; h.offset_top = 6; h.offset_bottom = -6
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
	v.add_child(Kit.label(text, 16, Kit.SOFT, false, false))
	if right != "":
		var r := Kit.label(right, 21, Kit.GOLD if not off else Color("#8a6a58"), true)
		r.size_flags_horizontal = Control.SIZE_SHRINK_END
		r.autowrap_mode = TextServer.AUTOWRAP_OFF
		h.add_child(r)
	if off: h.modulate = Color(1, 1, 1, 0.5)
	b.pressed.connect(func(): picked.emit(what, id))
	return b


func title(best: int, embers: int) -> void:
	var c := _sheet("title", 0.35, true)
	var t := Kit.label("Hordehall", 66, Kit.INK, true)
	t.add_theme_constant_override("outline_size", 16)
	t.add_theme_color_override("font_outline_color", Color("#2a0a05"))
	c.add_child(t)
	c.add_child(Kit.label("Drag your thumb to walk. The gun fires by itself.", 19, Kit.SOFT))
	var gap := Control.new()
	gap.custom_minimum_size.y = 150
	c.add_child(gap)
	c.add_child(_b("Play", "play", "", true, 34))
	if best > 0: c.add_child(Kit.label("Best: hall %d%s" % [best, "    Embers: %d" % embers if embers else ""], 17, Kit.SOFT))
	var r := HBoxContainer.new()
	r.add_theme_constant_override("separation", 10)
	r.add_child(_b("Sound", "sound", "", false, 20))
	r.add_child(_b("Speed test", "test", "", false, 20))
	c.add_child(r)


func pause(auto: bool, sound: bool) -> void:
	var c := _sheet("pause")
	c.add_child(Kit.label("Paused", 46, Kit.INK, true))
	c.add_child(_build())
	c.add_child(_b("Keep going", "resume"))
	var r := HBoxContainer.new()
	r.add_theme_constant_override("separation", 10)
	r.add_child(_b("Bell: %s" % ("by itself" if auto else "you tap"), "auto", "", false, 19))
	r.add_child(_b("Sound: %s" % ("on" if sound else "off"), "sound", "", false, 19))
	c.add_child(r)
	c.add_child(_b("End this run", "quit", "", false, 20))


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
	if sim.runes.is_empty(): v.add_child(Kit.label("No runes yet", 18, Kit.SOFT))
	else: v.add_child(f)
	if not sim.items.is_empty():
		var names: Array = []
		for id in sim.items: names.append(DB.item[id].name + (" x%d" % sim.items[id] if sim.items[id] > 1 else ""))
		v.add_child(Kit.label("Items: " + ", ".join(names), 15, Kit.SOFT))
	v.add_child(Kit.label("Damage %s    Shots a second %s    Weight %d" % [DB.short(sim.S.damage), str(snappedf(sim.S.firerate, 0.1)), int(sim.S.weight_now)], 15, Kit.SOFT))
	return v


func spare() -> void:
	var c := _sheet("spare", 0.6, true)
	c.add_child(Kit.label(sim.boss_def.name, 40, Kit.INK, true))
	c.add_child(Kit.label("It kneels in front of you.", 20, Kit.SOFT))
	c.add_child(_b("Spare it", "spare", "1"))
	c.add_child(Kit.label("Get a wick. Five wicks open another ending. You have %d." % sim.wicks, 16, Kit.SOFT))
	c.add_child(_b("Snuff it out", "spare", "0", false))
	c.add_child(Kit.label("Get %s gold." % DB.short(250.0 * sim.hall_no), 16, Kit.SOFT))


func keep() -> void:
	var c := _sheet("keep", 0.93)
	c.add_child(Kit.label("Keep one rune", 42, Kit.INK, true))
	c.add_child(Kit.label("It comes with you. The others stay behind.", 18, Kit.SOFT))
	for id in sim.runes:
		c.add_child(_card("rune", "keep", id, DB.rune[id].name, DB.rune[id].text))
	if sim.runes.is_empty(): c.add_child(_b("Go on", "keep", ""))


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
		move_child(t, 1)
	c.add_child(Kit.label(names[DB.hall[sim.hall_id].shop], 38, Kit.INK, true))
	c.add_child(Kit.label("%s gold%s     Health %s of %s" % [DB.short(sim.gold), "   %d seals" % sim.seals if sim.seals else "", DB.short(sim.hp), DB.short(sim.S.hp)], 19, Kit.GOLD))
	for q in c.get_children():
		q.add_theme_constant_override("outline_size", 10)
		q.add_theme_color_override("font_outline_color", Color("#1d0805"))
	for i in sim.offers.size():
		var o: Dictionary = sim.offers[i]
		var poor: bool = (sim.seals if o.seals else sim.gold) < o.price
		var cost := "Sold" if o.sold else ("%d seals" % o.price if o.seals else ("Free" if o.price == 0 else DB.short(o.price)))
		if o.kind == "gem": c.add_child(_card("gem", "buy", str(i), DB.rune[o.id].name + " gem", "Only works with %s. %s" % [DB.rune[o.id].name, DB.rune[o.id].gem_text], cost, o.sold or poor, o.id))
		else: c.add_child(_card("item", "buy", str(i), DB.item[o.id].name, DB.item[o.id].text, cost, o.sold or poor, o.id))
	var r := _b("New goods: 1 die, you have %d" % sim.dice, "restock", "", false, 20)
	r.disabled = sim.dice <= 0
	c.add_child(r)
	c.add_child(_b("Leave", "leave"))


func door() -> void:
	var c := _sheet("door", 0.9)
	c.add_child(Kit.label("Pick a door", 42, Kit.INK, true))
	c.add_child(Kit.label("Next is hall %d. Monsters have twice the health." % (sim.hall_no + 1), 18, Kit.SOFT))
	for id in sim.doors:
		var h: Dictionary = DB.hall[id]
		var b := _b(h.name, "door", id, false, 30)
		b.custom_minimum_size.y = 130
		for st in ["normal", "hover", "focus"]: b.add_theme_stylebox_override(st, Kit.box(Color(h.wall), Color(h.light), 18, 4, 10))
		c.add_child(b)
		var boss: Dictionary = DB.boss[h.boss]
		c.add_child(Kit.label("%s. %s." % [boss.name, boss.line], 17, Kit.SOFT))


func dead(new_best: bool) -> void:
	var c := _sheet("dead", 0.72)
	c.add_child(Kit.label("The light went out", 38, Kit.INK, true))
	c.add_child(Kit.label("Hall %d, %s. %s kills.%s" % [sim.hall_no, DB.hall[sim.hall_id].name, DB.short(sim.kills), " Your best yet!" if new_best else ""], 20, Kit.SOFT))
	c.add_child(_build())
	if not sim.revived:
		c.add_child(_b("Watch an ad to get back up", "revive", "", true, 24))
		c.add_child(Kit.label("Pretend ad for now. Once a run.", 15, Kit.SOFT))
	c.add_child(_b("Run again", "play", "", sim.revived, 28))
	c.add_child(_b("Home", "home", "", false, 20))


func words(big: String, small: String) -> void:
	var c := _sheet("words", 0.92)
	c.add_child(Kit.label(big, 40, Kit.INK, true))
	c.add_child(Kit.label(small, 19, Kit.SOFT))


func result(big: String, lines: String) -> void:
	words(big, lines)
	_col.add_child(_b("Home", "home"))
