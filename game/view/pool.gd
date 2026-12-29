class_name Pool
extends MultiMeshInstance3D
## A ring of "write once and forget" things: pieces, flashes and flying numbers.
## Each one's start time and motion live in its matrix, and the shader plays it.

var _at := 0
var _size := 0
var _used := 0            ## what was never written yet is not drawn


func setup(mesh: Mesh, shader: Shader, count: int, custom := false) -> ShaderMaterial:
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
