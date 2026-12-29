class_name Icon
extends Control
## A rune, gem or item picture. Until the icon sheets arrive it draws a colored coin with a letter or two.
## When res://textures/<sheet>.png exists, its 4 x 3 cell is used instead.
var info := {}
var tint := Color.WHITE
var letters := ""
static var _sheets := {}


static func make(kind: String, id: String, size: float) -> Icon:
	var i := Icon.new()
	i.custom_minimum_size = Vector2(size, size)
	i.mouse_filter = Control.MOUSE_FILTER_IGNORE
	i.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	i.set_what(kind, id)
	return i


func set_what(kind: String, id: String) -> void:
	info = DB.item[id] if kind == "item" else (DB.gem[id] if kind == "common" else DB.rune[id])
	tint = HallView.rune_color(id) if kind in ["rune", "gem"] else (Color(info.color) if kind == "common" else Color("#a86a34"))
	var w: PackedStringArray = info.name.split(" ")
	letters = w[0].left(1) + (w[1].left(1) if w.size() > 1 else w[0].substr(1, 1))
	if kind == "common": letters = ""
	queue_redraw()


func _draw() -> void:
	paint(self, Rect2(Vector2.ZERO, size), info, tint, letters)


static func paint(on: CanvasItem, r: Rect2, info_: Dictionary, tint_: Color, letters_: String) -> void:
	var c := r.get_center()
	var rad := minf(r.size.x, r.size.y) * 0.5
	on.draw_circle(c, rad, Kit.BRONZE)
	on.draw_circle(c, rad * 0.88, Color("#1a0c0a"))
	var sheet: String = info_.get("sheet", "")
	if sheet != "":
		if not _sheets.has(sheet):
			var p := "res://textures/%s.png" % sheet
			_sheets[sheet] = load(p) if ResourceLoader.exists(p) else null
		var t: Texture2D = _sheets[sheet]
		if t:
			var cell := Vector2(t.get_width() / 4.0, t.get_height() / 3.0)
			var n := int(info_.cell)
			on.draw_texture_rect_region(t, Rect2(c - Vector2.ONE * rad * 0.8, Vector2.ONE * rad * 1.6), Rect2(Vector2(n % 4, n / 4) * cell + Vector2((cell.x - cell.y) * 0.5, 0), Vector2(cell.y, cell.y)))
			return
	on.draw_circle(c, rad * 0.8, tint_)
	on.draw_circle(c - Vector2(0, rad * 0.25), rad * 0.5, Color(1, 1, 1, 0.12))
	if letters_ != "":
		var fs := int(rad * 0.95)
		var w := Kit.TITLE.get_string_size(letters_, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		on.draw_string(Kit.TITLE, c + Vector2(-w * 0.5, fs * 0.36), letters_, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color("#fff4e2"))
