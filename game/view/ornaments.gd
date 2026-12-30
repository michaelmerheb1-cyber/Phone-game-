extends RefCounted
## Build the relief once per hall section. All pieces share the hall draw call.
var points := PackedVector3Array()
var normals := PackedVector3Array()
var colors := PackedColorArray()
var indices := PackedInt32Array()
const BRONZE := Color("8b502b")
const GOLD := Color("ffbc54")
const IRON := Color("43354b")


func _face(a: Vector3, b: Vector3, c: Vector3, color: Color) -> void:
	var first := points.size()
	var normal := (b - a).cross(c - a).normalized()
	for p in [a, b, c]:
		points.append(p)
		normals.append(normal)
		colors.append(color)
	indices.append(first)
	indices.append(first + 2)
	indices.append(first + 1)


## Lathe in the local vertical axis. Each ring is [height, radius].
func _turn(at: Vector3, rings: Array, palette: Array, n := 8, tilt := 0.0) -> void:
	var rot := Basis(Vector3.BACK, tilt)
	for j in rings.size() - 1:
		var bottom: Array = rings[j]
		var top: Array = rings[j + 1]
		for i in n:
			var x := Vector3(cos(i * TAU / n), 0, sin(i * TAU / n))
			var y := Vector3(cos((i+1) * TAU / n), 0, sin((i+1) * TAU / n))
			var a: Vector3 = at + rot * (x * bottom[1] + Vector3.UP * bottom[0])
			var b: Vector3 = at + rot * (y * bottom[1] + Vector3.UP * bottom[0])
			var c: Vector3 = at + rot * (y * top[1] + Vector3.UP * top[0])
			var d: Vector3 = at + rot * (x * top[1] + Vector3.UP * top[0])
			if bottom[1] > 0: _face(a, c, b, palette[j])
			if top[1] > 0: _face(a, d, c, palette[j])


func _bell(at: Vector3, size: float) -> void:
	var rings := [[-1.14,0],[-1.0,0.15],[-0.76,0.09],[-0.75,0.86],[-0.64,0.86],[-0.4,0.6],[0.30,0.47],[0.34,0.51],[0.4,0.51],[0.43,0.45],[0.65,0.25],[0.68,0.0]]
	for ring in rings:
		ring[0] *= size
		ring[1] *= size
	_turn(at, rings, [GOLD,BRONZE,IRON,GOLD,BRONZE,Color("b7743b"),IRON,GOLD,BRONZE,GOLD,IRON], 10)
	_turn(at, [[0.6 * size,0.085],[8.0,0.085]], [BRONZE], 5)


func decorate(a: Array, id: String, alt: bool) -> void:
	points = a[Mesh.ARRAY_VERTEX]
	normals = a[Mesh.ARRAY_NORMAL]
	colors = a[Mesh.ARRAY_COLOR]
	indices = a[Mesh.ARRAY_INDEX]
	var start := points.size()
	var z := -3.0 if alt else -5.6
	for side in [-1.0,1.0]:
		var base := Vector3(4.06 * side, 4.7, z)
		# Tie each sconce or pipe bank to the masonry.
		if id in ["crypt", "treasury", "choir"]:
			var drop := {"crypt": -0.52, "treasury": -1.1, "choir": -1.64}
			var support: Vector3 = base + Vector3(0,drop[id],0)
			_turn(support + Vector3(0.7*side,0,0), [[-0.7,0.25],[0.0,0.38],[0.7,0.26]], [IRON,BRONZE], 6, side * PI/2)
			var width := 1.41 if id == "choir" else 0.83
			_turn(support, [[-0.52,0],[-0.07,width],[0.06,width],[0.08,0]], [IRON,BRONZE,IRON], 8)
		match id:
			"crypt":
				for i in 3:
					var h := 1.2 if i == 1 else 0.72
					_turn(base + Vector3(0,0,(i-1)*0.54), [[-0.7,0],[-0.18,0.28],[0,0.28],[0.04,0.17],[h,0.17],[h+0.07,0.1],[h+0.57,0]], [IRON,GOLD,BRONZE,Color("f2c68b"),Color("ff821d"),Color("fff492")], 6)
			"choir":
				for i in 5:
					var h := 4.9 - 1.3 * absf(i - 2)
					_turn(base + Vector3(0, -1, (i-2)*0.54), [[-1,0],[-0.3,0.24],[0,0.24],[0.18,0.23],[h,0.23],[h+0.14,0.29],[h+0.15,0]], [BRONZE,GOLD,IRON,Color("66b7ad"),GOLD,IRON], 6)
			"orangery":
				for i in 5:
					var at := base + Vector3(-side * sin(i*0.8)*0.48, i*0.76-0.9, 0)
					_turn(at, [[-0.58,0.12],[0.58,0.14]], [Color("58814f")], 5, side*cos(i*0.8)*0.55)
					_turn(at, [[0,0.09],[0.36,0.32],[1.13,0]], [Color("939b36"),Color("8ec94d")], 4, side*(1.5 if i%2 else 0.88))
					if i%2: _turn(at + Vector3(-side*0.43,0,0.24), [[-0.36,0],[-0.08,0.36],[0.36,0.22],[0.53,0]], [Color("a61f4e"),Color("fc5063"),GOLD], 6)
			"vault":
				for i in 7:
					var h := 1.4 + 2.2 * absf(sin(2.4 * i + side))
					_turn(base + Vector3(-side*0.12*(i%3), 3.55, 0.54*(i-3)), [[-h,0],[-0.7,0.33],[0.1,0.22],[2.9,0]], [Color("6ddcff"),Color("438bcf"),Color("24519c")], 5, -side * (0.05 + 0.055*(i%3)))
			"treasury":
				for i in 3:
					_turn(base + Vector3(0,0.7,0), [[-1.8,0.18],[-0.75,0.11],[0,0.33],[0.65,0.12],[1.9,0]], [BRONZE,GOLD,Color("ffda74"),GOLD], 6, (i-1)*0.64)
				_turn(base, [[-1.2,0.05],[-0.9,0.69],[-0.73,0.67],[-0.7,0]], [BRONZE,GOLD,IRON])
			"belfry":
				_bell(base + Vector3(-side*0.52,1.35,0), 0.94)

	_finish(a, id, start, z)


func _finish(a: Array, id: String, start: int, z: float) -> void:
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var kinds: PackedFloat32Array = a[Mesh.ARRAY_CUSTOM0]
	uv.resize(points.size())
	kinds.resize(points.size())
	# Material swatches from tools/sculpt/halls.py
	var tile: Vector2 = {"vault": Vector2(856,560), "orangery": Vector2(344,560), "treasury": Vector2(344,688)}.get(id, Vector2(792,688))
	for i in range(start, points.size()):
		if colors[i].a < 0.5:
			# Use the hall shader's animated candle region.
			kinds[i] = 4.0
			uv[i] = Vector2(912.0 + colors[i].r * 92.0, 255.0 - colors[i].g * 126.0) / 1024.0
			continue
		kinds[i] = 6.0
		var pos := points[i]
		var center := Vector2(pos.x - signf(pos.x)*4.06 + pos.z-z, pos.y-5.3)
		var tex := tile
		if id == "orangery" and colors[i].r > 0.6: tex = Vector2(472,560)
		if id == "belfry":
			center = Vector2(pos.x - signf(pos.x)*3.54, pos.y-6.05)
			uv[i] = (tex + Vector2(96,96) + center * Vector2(100,-100)).clamp(tex + Vector2.ONE*4, tex + Vector2.ONE*188)/1024.0
		else:
			uv[i] = (tex + Vector2(64,64) + center*Vector2(24,-17)).clamp(tex + Vector2.ONE*4, tex + Vector2.ONE*124)/1024.0
	a[Mesh.ARRAY_VERTEX] = points
	a[Mesh.ARRAY_NORMAL] = normals
	a[Mesh.ARRAY_COLOR] = colors
	a[Mesh.ARRAY_INDEX] = indices
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_CUSTOM0] = kinds


## Paired landmarks stand on the back of the dais, outside the attack lanes.
func arena(a: Array, id: String) -> void:
	points = a[Mesh.ARRAY_VERTEX]
	normals = a[Mesh.ARRAY_NORMAL]
	colors = a[Mesh.ARRAY_COLOR]
	indices = a[Mesh.ARRAY_INDEX]
	var start := points.size()
	for side in [-1.0, 1.0]:
		var foot := Vector3(7.3 * side, 0, -22)
		match id:
			"crypt":
				for i in 3:
					var h := 6.8 + i*1.67
					var at := foot + Vector3(side*(i-1)*1.18 - side*0.65, 0, -i*1.1)
					_turn(at, [[0,0.83],[1,0.78],[1.3,0.52],[h,0.52],[h+0.18,0.45],[h+0.22,0]], [BRONZE,GOLD,Color("ebaf83"),GOLD,IRON])
					var wick := at + Vector3(0,h+0.19,0)
					var left := wick - Vector3.RIGHT*0.91
					var right := wick + Vector3.RIGHT*0.91
					var flame := Vector3.UP*2.2
					_face(left, right, right+flame, Color.TRANSPARENT)
					_face(left, right+flame, left+flame, Color.TRANSPARENT)
					for j in 6:
						colors[colors.size()-6+j] = Color(1 if j in [1,2,4] else 0, 1 if j in [2,4,5] else 0, 0, 0)
			"choir":
				for i in 6:
					var h := 5.9 + i*1.56
					var at := foot + Vector3(side*(i-2)*0.93, 0, -i*0.6)
					_turn(at, [[0,0.28],[2,0.45],[h-2.1,0.45],[h-1.15,0.38],[h-1.10,0.46],[h,0.46],[h+0.22,0.52],[h+0.23,0]], [BRONZE,Color("65bdac"),IRON,GOLD,Color("84d8ce"),GOLD,IRON])
			"orangery":
				for i in 9:
					var at := foot + Vector3(side * sin(i*0.79), i*1.48, 0)
					_turn(at, [[-1.1,0.32],[1.1,0.34]], [Color("537738")], 6, -side*cos(i*0.79)*0.52)
					_turn(at, [[0,0.06],[0.95,0.65],[2.65,0]], [Color("476b30"),Color("9ed04d")], 5, side*(1.3 if i%2 else -1.21))
					if i%3 == 1:
						for j in 5:
							var angle := j * TAU / 5
							_turn(at+Vector3(0,0,0.68), [[0,0.1],[0.91,0.52],[1.63,0]], [Color("cb2859"),Color("ff7890")], 5, angle)
						_turn(at+Vector3(0,0,1.07), [[-0.46,0],[0,0.54],[0.46,0]], [BRONZE,GOLD])
			"vault":
				for i in 5:
					var h: int = [8,13,11,14,9][i]
					_turn(foot+Vector3(side*(i-2)*0.8,-1,-i*0.84), [[0,1],[h-3,0.84],[h,0]], [Color("408dd6"),Color("83d4ff")], 5, side*(2-i)*0.095)
			"treasury":
				for i in 3:
					var at := foot+Vector3(side*(i-1)*1.6,0,-i*1.25)
					_turn(at, [[0,0.94],[0.8,0.9],[1.35,0.64],[6,0.64],[6.36,0.89],[6.54,0.85],[7,0.26],[9+i*2,0]], [BRONZE,GOLD,BRONZE,GOLD,IRON,GOLD,Color("ffdc83")])
					for j in 5:
						_turn(at+Vector3(0,1.7+j*0.88,0), [[-0.05,0.64],[0,0.74],[0.16,0.74],[0.21,0.64]], [IRON,GOLD,Color("ffda82")])
			"belfry":
				_bell(foot+Vector3(0,9.8,0), 2.46)
				_bell(foot+Vector3(-side*2.75,12,-3), 1.62)
	_finish(a, id, start, -22.0)
