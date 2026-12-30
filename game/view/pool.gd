class_name Pool
extends MultiMeshInstance3D
## A ring of "write once and forget" things: pieces, flashes and flying numbers.
## Each one's start time and motion live in its matrix, and the shader plays it.

var _at := 0
var _size := 0
var _capacity := 0
var _used := 0            ## what was never written yet is not drawn


func setup(mesh: Mesh, shader: Shader, count: int, custom := false) -> ShaderMaterial:
	_capacity = count
	_size = count
	var mat := ShaderMaterial.new()
	mat.shader = shader
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = custom
	mm.mesh = mesh
	mm.instance_count = count
	multimesh = mm
	clear()
	material_override = mat
	custom_aabb = AABB(Vector3(-30, -5, -70), Vector3(60, 40, 90))
	return mat


func clear() -> void:
	_at = 0
	_used = 0
	multimesh.visible_instance_count = 0
	for i in _size: multimesh.set_instance_transform(i, Transform3D(Basis(Vector3(-99, 0.01, 0), Vector3.ZERO, Vector3.ZERO), Vector3(0, -50, 0)))


func add(a: Vector3, b: Vector3, c: Vector3, at: Vector3, custom := Color.BLACK) -> void:
	multimesh.set_instance_transform(_at, Transform3D(Basis(a, b, c), at))
	if multimesh.use_custom_data: multimesh.set_instance_custom_data(_at, custom)
	_at = (_at + 1) % _size
	if _used < _size:
		_used += 1
		multimesh.visible_instance_count = _used


## Half as many, for a phone that can't keep up: every second one goes, so the floor only looks a little cleaner.
func halve() -> void:
	if _size < 2: return
	var b := multimesh.buffer
	# The dummy renderer has no readable instance buffer. Leave a working
	# pool intact when the renderer cannot return a complete copy.
	if b.size() < _size or b.size() % _size != 0: return
	var each := b.size() / _size
	var half := PackedFloat32Array()
	for i in range(0, _size - 1, 2): half.append_array(b.slice(i * each, (i + 1) * each))
	_size = half.size() / each
	multimesh.instance_count = _size
	multimesh.buffer = half
	_at = (_at / 2) % _size
	_used = mini(_size, _used / 2)
	multimesh.visible_instance_count = _used


## Keep the surviving debris while restoring room for new pieces.
func restore_capacity() -> void:
	if _size >= _capacity: return
	var data := multimesh.buffer
	# A full ring may wrap anywhere. Resume writing after the retained
	# instances so every newly visible slot has actually been filled.
	_at = _used
	_size = _capacity
	multimesh.instance_count = _size
	data.resize(_size * (16 if multimesh.use_custom_data else 12))
	multimesh.buffer = data
	multimesh.visible_instance_count = _used
