class_name Kit
## Colors, fonts and ready-made boxes, so every screen looks the same.
const TITLE: Font = preload("res://fonts/lilita-one.woff2")
const TEXT: Font = preload("res://fonts/baloo-2-bold.woff2")
const INK := Color("#fff0d8")
const SOFT := Color("#e8caa6")
const GOLD := Color("#ffc53d")
const BRONZE := Color("#b0743a")
const DARK := Color("#1d0d0b")
const PANEL := Color("#3b1d16")
const FIRE := Color("#ff7a26")
const RED := Color("#e5402b")
const BLUE := Color("#4fb0ff")


## The bronze plate from the art sheet as a box of any size. Its round ends keep their shape.
class Plate extends StyleBox:
	const M := Vector2(92, 60)      ## how much of each end keeps its shape, in points of the picture
	var tex: Texture2D = preload("res://textures/ui_plate.png")
	var tone := Color.WHITE
	var press := 0.0

	func _draw(to: RID, r: Rect2) -> void:
		var t := tex.get_size()
		var k := minf(r.size.y / t.y * 1.05, 0.44)
		r = r.grow(-press)
		var e := Vector2(minf(M.x * k, r.size.x * 0.5), minf(M.y * k, r.size.y * 0.5))
		var xs := [0.0, e.x, r.size.x - e.x, r.size.x]
		var ys := [0.0, e.y, r.size.y - e.y, r.size.y]
		var us := [0.0, M.x, t.x - M.x, t.x]
		var vs := [0.0, M.y, t.y - M.y, t.y]
		for i in 3:
			for j in 3:
				var d := Rect2(r.position + Vector2(xs[i], ys[j]), Vector2(xs[i + 1] - xs[i], ys[j + 1] - ys[j]))
				RenderingServer.canvas_item_add_texture_rect_region(to, d, tex.get_rid(), Rect2(us[i], vs[j], us[i + 1] - us[i], vs[j + 1] - vs[j]), tone)


static func plate(tone: Color, press := 0.0, pad := 10) -> Plate:
	var p := Plate.new()
	p.tone = tone
	p.press = press
	p.set_content_margin_all(pad)
	p.content_margin_left = pad + 8
	p.content_margin_right = pad + 8
	return p


## The frame with the two candles, laid round whatever it is told to hold.
class Frame extends Control:
	var tex: Texture2D = preload("res://textures/ui_frame.png")
	var hold: Control
	var room := Vector4(12, 44, 12, 18)      ## how far it stands off: left, top, right, bottom

	func _process(_d: float) -> void:
		if hold and hold.is_inside_tree():
			var r := hold.get_global_rect()
			# The candle rail scales with width. Match its overhang on
			# short screens where the logical viewport grows wider.
			var width := r.size.x + room.x + room.z
			var above := maxf(room.y, ceilf(width * 0.235))
			var below := maxf(room.w, ceilf(width * 0.11))
			var w := Rect2(r.position - Vector2(room.x, above), Vector2(width, r.size.y + above + below))
			if w != Rect2(position, size):
				position = w.position
				size = w.size
				queue_redraw()

	func _draw() -> void:
		var t := tex.get_size()
		var k := size.x / 566.0
		draw_rect(Rect2(20 * k, 130 * k, size.x - 40 * k, size.y - 150 * k), Color(0.10, 0.035, 0.03, 0.90))
		var up := 256.0      # rows of the picture that keep their shape
		var down := 110.0
		var x := -(t.x * k - size.x) * 0.5
		draw_texture_rect_region(tex, Rect2(x, 0, t.x * k, up * k), Rect2(0, 0, t.x, up))
		draw_texture_rect_region(tex, Rect2(x, up * k, t.x * k, size.y - (up + down) * k), Rect2(0, up, t.x, t.y - up - down))
		draw_texture_rect_region(tex, Rect2(x, size.y - down * k, t.x * k, down * k), Rect2(0, t.y - down, t.x, down))


static var _disc: GradientTexture2D


static func disc(on: CanvasItem, center: Vector2, radius: float, color: Color) -> void:
	# Draw the moving markers as tinted quads. A fresh circle polygon
	# allocates its own vertex and index buffers on every HUD redraw.
	if _disc == null:
		_disc = GradientTexture2D.new()
		_disc.width = 96
		_disc.height = 96
		_disc.gradient = Gradient.new()
		_disc.gradient.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0)])
		_disc.gradient.offsets = PackedFloat32Array([0.96, 1.0])
		_disc.fill = GradientTexture2D.FILL_RADIAL
		_disc.fill_from = Vector2(0.5, 0.5)
		_disc.fill_to = Vector2(1.0, 0.5)
	var extent := Vector2.ONE * radius
	on.draw_texture_rect(_disc, Rect2(center - extent, extent * 2.0), false, color)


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
	var c := Color(1.75, 1.45, 1.15) if main else Color(0.62, 0.52, 0.55)
	for st in ["normal", "hover", "focus"]: b.add_theme_stylebox_override(st, plate(c))
	b.add_theme_stylebox_override("pressed", plate(c * 0.8, 2.0))
	b.add_theme_stylebox_override("disabled", plate(Color(0.34, 0.30, 0.34)))
	var ink := Color("#fff6e0") if main else INK
	b.add_theme_constant_override("outline_size", 9)
	b.add_theme_color_override("font_outline_color", Color("#4a1604") if main else Color("#1d0a08"))
	for st in ["font_color", "font_hover_color", "font_focus_color"]: b.add_theme_color_override(st, ink)
	b.add_theme_color_override("font_pressed_color", ink)
	b.add_theme_color_override("font_disabled_color", Color("#8a6a58"))
	b.pressed.connect(call_)
	return b
