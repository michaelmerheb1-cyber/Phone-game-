class_name Kit
## Colors, fonts and ready-made boxes, so every screen looks the same.
const TITLE: Font = preload("res://fonts/lilita-one.woff2")
const TEXT: Font = preload("res://fonts/baloo-2-bold.woff2")
const INK := Color("#fff0d8")
const SOFT := Color("#d9b48c")
const GOLD := Color("#ffc53d")
const BRONZE := Color("#b0743a")
const DARK := Color("#1d0d0b")
const PANEL := Color("#3b1d16")
const FIRE := Color("#ff7a26")
const RED := Color("#e5402b")
const BLUE := Color("#4fb0ff")


static func box(bg: Color, edge := Color.TRANSPARENT, r := 14, w := 3, pad := 12) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.set_corner_radius_all(r)
	s.border_color = edge
	s.set_border_width_all(w if edge.a > 0.0 else 0)
	s.set_content_margin_all(pad)
	s.anti_aliasing = true
	return s


static func label(t: String, size: int, color := INK, title := false, center := true) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_override("font", TITLE if title else TEXT)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_constant_override("line_spacing", -4)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER if center else HORIZONTAL_ALIGNMENT_LEFT
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


static func button(t: String, call_: Callable, main := true, size := 26) -> Button:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size = Vector2(0, 62 if main else 54)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.add_theme_font_override("font", TITLE)
	b.add_theme_font_size_override("font_size", size)
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var c := FIRE if main else Color("#5a2d20")
	for st in ["normal", "hover", "focus"]: b.add_theme_stylebox_override(st, box(c, Color("#ffd08a") if main else BRONZE, 16, 3, 8))
	b.add_theme_stylebox_override("pressed", box(c.darkened(0.25), GOLD, 16, 3, 8))
	b.add_theme_stylebox_override("disabled", box(Color("#35201b"), Color("#5b3a2c"), 16, 3, 8))
	var ink := Color("#2a0d06") if main else INK
	for st in ["font_color", "font_hover_color", "font_focus_color"]: b.add_theme_color_override(st, ink)
	b.add_theme_color_override("font_pressed_color", ink)
	b.add_theme_color_override("font_disabled_color", Color("#8a6a58"))
	b.pressed.connect(call_)
	return b
