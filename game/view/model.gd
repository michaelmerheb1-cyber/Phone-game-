class_name Model
extends RefCounted
## Reads the .bin models that tools/sculpt makes: meshes, bones and finished poses.

static var _have := {}
static var _steps: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/footwork.json"))
var head := {}
var mesh := {}                ## near, far
var clip := {}                ## name -> [first frame, frames, loops, beats]
var bones: ImageTexture
var skin: Texture2D
var skin_far: Texture2D
var _m := PackedFloat32Array()
var _bones := 0


static func get_(name: String) -> Model:
	if not _have.has(name): _have[name] = Model.new(name)
	return _have[name]


static func drop(name: String) -> void:
	_have.erase(name)


static func exists(name: String) -> bool:
	return FileAccess.file_exists("res://models/%s.bin" % name)


func _init(name: String) -> void:
	var raw := unpack("res://models/%s.bin" % name)
	var n := raw.decode_u32(0)
	head = JSON.parse_string(raw.slice(4, 4 + n).get_string_from_utf8())
	var at := 4 + n
	for k in head.meshes:
		var d: Array = head.meshes[k]
		mesh[k] = _mesh(raw.slice(at + int(d[0]), at + int(d[0]) + int(d[1]) * 40).to_float32_array(), raw.slice(at + int(d[2]), at + int(d[2]) + int(d[3]) * 4).to_int32_array())
	_bones = head.bones.size()
	for c in head.clips: clip[c[0]] = [int(c[1]), int(c[2]), bool(c[3]), float(c[4])]
	if int(head.frames) > 0:
		var b := raw.slice(at + int(head.anim), at + int(head.anim) + int(head.frames) * _bones * 48)
		_m = b.to_float32_array()
		if _steps.has(name):
			_plant(_steps[name])
			b = _m.to_byte_array()
		bones = ImageTexture.create_from_image(Image.create_from_data(_bones * 3, int(head.frames), false, Image.FORMAT_RGBAF, b))
	if ResourceLoader.exists("res://textures/%s.png" % name): skin = load("res://textures/%s.png" % name)
	skin_far = load("res://textures/%s_far.png" % name) if ResourceLoader.exists("res://textures/%s_far.png" % name) else skin


## Apply the fitted sole path once, before uploading the animation texture.
## Taper the correction to zero at the joint above the moving bone.
func _plant(curves: Dictionary) -> void:
	for part: String in curves:
		var bone: int = head.bones.find(part)
		var samples: Array = curves[part]
		if bone < 0 or samples.size() != clip.walk[1]: continue
		var side := part.right(2)
		var parent := part
		if part.begins_with("foot"): parent = "shin" + side
		if part.begins_with("hoof"): parent = "leg" + side
		if part.begins_with("heel"): parent = "back" + side
		var joint: int = head.bones.find(parent)
		if joint < 0: continue
		var top := pivot(parent).y
		var base := 0.0 if joint == bone else pivot(part).y
		if top <= base: continue
		for f in samples.size():
			var offset: int = (clip.walk[0] + f) * _bones * 12
			var shear: float = samples[f] / (top - base)
			_m[offset + joint * 12 + 9] -= shear
			_m[offset + joint * 12 + 11] += shear * top
			if joint != bone: _m[offset + bone * 12 + 11] += samples[f]


func _mesh(v: PackedFloat32Array, t: PackedInt32Array) -> ArrayMesh:
	var n := v.size() / 10
	var p := PackedVector3Array(); p.resize(n)
	var q := PackedVector3Array(); q.resize(n)
	var u := PackedVector2Array(); u.resize(n)
	var w := PackedVector2Array(); w.resize(n)
	for i in n:
		var b := i * 10
		p[i] = Vector3(v[b], v[b + 1], v[b + 2])
		q[i] = Vector3(v[b + 3], v[b + 4], v[b + 5])
		u[i] = Vector2(v[b + 6], v[b + 7])
		w[i] = Vector2(v[b + 8], v[b + 9])
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = p; a[Mesh.ARRAY_NORMAL] = q; a[Mesh.ARRAY_TEX_UV] = u; a[Mesh.ARRAY_TEX_UV2] = w; a[Mesh.ARRAY_INDEX] = t
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m


## Where a bone is in one pose, for things that hang on it.
func bone_at(frame: float, id: String) -> Transform3D:
	var k: int = head.bones.find(id)
	var o := (int(frame) * _bones + k) * 12
	return Transform3D(Vector3(_m[o], _m[o + 4], _m[o + 8]), Vector3(_m[o + 1], _m[o + 5], _m[o + 9]), Vector3(_m[o + 2], _m[o + 6], _m[o + 10]), Vector3(_m[o + 3], _m[o + 7], _m[o + 11]))


func pivot(id: String) -> Vector3:
	var p: Array = head.pivots[head.bones.find(id)]
	return Vector3(p[0], p[1], p[2])


## The files are packed so the game downloads faster: gzip as they arrive, brotli once tools/squeeze.py has been over them.
static func unpack(path: String) -> PackedByteArray:
	var b := FileAccess.get_file_as_bytes(path)
	return b.decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP if b[0] == 0x1f and b[1] == 0x8b else FileAccess.COMPRESSION_BROTLI)


## One hall piece: see tools/sculpt/hall.py
static func hall(name: String) -> Dictionary:
	var raw := unpack("res://models/hall_%s.bin" % name)
	var n := raw.decode_u32(0)
	var h: Dictionary = JSON.parse_string(raw.slice(4, 4 + n).get_string_from_utf8())
	var c := int(h.verts)
	var v := raw.slice(4 + n, 4 + n + c * 52).to_float32_array()
	var t := raw.slice(4 + n + c * 52).to_int32_array()
	var p := PackedVector3Array(); p.resize(c)
	var q := PackedVector3Array(); q.resize(c)
	var u := PackedVector2Array(); u.resize(c)
	var l := PackedColorArray(); l.resize(c)
	var k := PackedFloat32Array(); k.resize(c)
	for i in c:
		var b := i * 13
		p[i] = Vector3(v[b], v[b + 1], v[b + 2])
		q[i] = Vector3(v[b + 3], v[b + 4], v[b + 5])
		u[i] = Vector2(v[b + 6], v[b + 7])
		l[i] = Color(v[b + 8], v[b + 9], v[b + 10], v[b + 11])
		k[i] = v[b + 12]
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = p; a[Mesh.ARRAY_NORMAL] = q; a[Mesh.ARRAY_TEX_UV] = u; a[Mesh.ARRAY_COLOR] = l; a[Mesh.ARRAY_CUSTOM0] = k; a[Mesh.ARRAY_INDEX] = t
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_R_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return {"mesh": m, "arrays": a, "lamps": h.lamps}


## Only what the camera in the hall can ever see: nothing that faces away from it or lies on top of the vault.
## thin > 0 also leaves out slivers, like the worn edges of the stones, which nobody sees from far away.
static func seen(of: Array, thin: float) -> ArrayMesh:
	var a := of.duplicate()      # the lists as read from the file: asking the graphics chip for them back is slow on a phone
	var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var q: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var t: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var kind: PackedFloat32Array = a[Mesh.ARRAY_CUSTOM0]
	var keep := PackedInt32Array()
	for i in range(0, t.size(), 3):
		var x := t[i]
		var y := t[i + 1]
		var z := t[i + 2]
		var n := q[x] + q[y] + q[z]
		if n.z < -0.9 or (n.y > 1.5 and minf(p[x].y, minf(p[y].y, p[z].y)) > 9.0): continue
		if thin > 0.0 and kind[x] < 2.5:
			var e := maxf(p[x].distance_squared_to(p[y]), maxf(p[y].distance_squared_to(p[z]), p[z].distance_squared_to(p[x])))
			if (p[y] - p[x]).cross(p[z] - p[x]).length_squared() < thin * thin * e: continue
		keep.append(x); keep.append(y); keep.append(z)
	a[Mesh.ARRAY_INDEX] = keep
	var r := ArrayMesh.new()
	r.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_R_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return r
