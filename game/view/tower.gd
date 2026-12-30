class_name Tower
extends Node3D
## The bell tower on the home screen. Every floor you pay for is really there: stone, lit windows and lanterns.
## The keeper you picked stands in front of it and the crowd dances round its foot.

const BASE := 4.75
const FLOOR := 3.2
const FLOORS := 9
var built := 0
var coat := Color(1, 1, 1, 0)
var gun_kind := "chain"
var _base: MultiMeshInstance3D
var _floors: MultiMeshInstance3D
var _ruin: MultiMeshInstance3D
var _top: MultiMeshInstance3D
var _halo: MultiMeshInstance3D
var _fans: HallView.Crowd
var _hero := Keeper.new()
var _who := "bell"
var _new := 9.0
var _t := 0.0
var _cheer := 0.0
var _high := 8.0
signal landed


func _ready() -> void:
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://view/world.gdshader")
	mat.set_shader_parameter("skin", load("res://textures/hall.png"))
	mat.set_shader_parameter("thin", 0.40)
	_base = _piece("tower_base", mat, 1)
	var g := MeshInstance3D.new()      # the square in front of it
	var pm := PlaneMesh.new()
	pm.size = Vector2(260, 260)
	g.mesh = pm
	g.position = Vector3(0, 0.03, 0)
	var gm := ShaderMaterial.new()
	gm.shader = preload("res://view/ground.gdshader")
	g.material_override = gm
	add_child(g)
	_floors = _piece("tower_floor", mat, FLOORS)
	_ruin = _piece("tower_ruin", mat, 1)
	_top = _piece("tower_top", mat, 1)
	_halo = MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	var q := QuadMesh.new()
	mm.mesh = q
	mm.instance_count = 100
	_halo.multimesh = mm
	var hm := ShaderMaterial.new()
	hm.shader = preload("res://view/fx.gdshader")
	hm.render_priority = 3
	_halo.material_override = hm
	_halo.custom_aabb = AABB(Vector3(-60, -20, -60), Vector3(120, 90, 160))
	add_child(_halo)
	_fans = HallView.Crowd.new("cinderling", 60, 1.24)
	_fans.split = -99.0
	add_child(_fans.near)
	add_child(_fans.far)
	add_child(_fans.ghost)
	_fans.ghost.hide()
	add_child(_hero)
	_hero.setup("bellkeeper", "gun_chain")
	_hero.home(true)
	wear("chain", coat, "bell")


func _piece(p: String, mat: Material, count: int) -> MultiMeshInstance3D:
	var h := Model.hall(p)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.use_colors = true
	mm.mesh = h.mesh
	mm.instance_count = count
	for i in count: mm.set_instance_color(i, Color.WHITE)
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.material_override = mat
	m.set_meta("lamps", h.lamps)
	m.custom_aabb = AABB(Vector3(-60, -5, -60), Vector3(120, 70, 120))
	add_child(m)
	return m


var _body := "bellkeeper"


func wear(gun: String, c: Color, who: String) -> void:
	gun_kind = gun
	var b := who if ResourceLoader.exists("res://models/%s.glb" % who) else "bellkeeper"
	if b == who or who == "bell": c = Color(1, 1, 1, 0)      # his own body, his own colors
	if b != _body:
		_body = b
		_hero.queue_free()
		_hero = Keeper.new()
		add_child(_hero)
		_hero.setup(b, "gun_" + gun)
		_hero.home(true)
	coat = c
	_hero.arm("gun_" + gun)
	_hero.body_mat.set_shader_parameter("coat", c)
	_hero.scale = Vector3.ONE
	_who = who
	_cheer = 1.2


func stand(floors: int, fresh := false) -> void:
	built = floors
	_new = 0.0 if fresh else 9.0


func height() -> float:
	return BASE + built * FLOOR


func draw(dt: float, beat: float, cam: Camera3D, fov: float, calm := false) -> void:
	_t += dt
	var was := _new
	_new += dt
	_cheer = maxf(0.0, _cheer - dt)
	if was < 0.55 and _new >= 0.55: landed.emit()
	var turn := 0.52 + sin(_t * 0.11) * 0.30
	var b := Basis(Vector3.UP, turn)
	var done := built >= FLOORS
	var h := []
	_base.multimesh.set_instance_transform(0, Transform3D(b, Vector3.ZERO))
	_base.multimesh.set_instance_custom_data(0, Color(1, 0, 0, 0))
	h.append([_base, Transform3D(b, Vector3.ZERO), 1.0])
	for i in built:
		var y := BASE + i * FLOOR
		var on := 1.0
		if i == built - 1 and _new < 1.6:
			var f := clampf(_new / 0.55, 0.0, 1.0)
			y += 16.0 * (1.0 - f * f)
			on = clampf((_new - 0.7) * 2.0, 0.0, 1.0)
		var at := Transform3D(b, Vector3(0, y, 0))
		_floors.multimesh.set_instance_transform(i, at)
		_floors.multimesh.set_instance_custom_data(i, Color(on, 0, 0, 0))
		h.append([_floors, at, on])
	_floors.multimesh.visible_instance_count = built
	_floors.visible = built > 0
	var end := Transform3D(b, Vector3(0, height(), 0))
	for m in [_ruin, _top]:
		m.visible = (m == _top) == done
		m.multimesh.set_instance_transform(0, end)
		m.multimesh.set_instance_custom_data(0, Color(1, 0, 0, 0))
		if m.visible: h.append([m, end, 1.0])
	_draw_halos(h)
	# the camera steps back as the tower grows
	_high = lerpf(_high, height() + (12.0 if done else 10.0), minf(1.0, dt * 1.5) if dt < 0.5 else 1.0)
	var d := clampf((_high - 2.6) / 0.40, 17.0, 108.0)
	var pitch := maxf(0.0, atan((_high - 2.6) / d) - 0.42)
	var shake := 0.0 if calm else maxf(0.0, 0.35 - absf(_new - 0.62)) * 0.5
	cam.fov = fov
	cam.position = Vector3(sin(_t * 90.0) * shake * 0.3, 2.7 + sin(_t * 77.0) * shake * 0.4, d)
	cam.rotation = Vector3(pitch - 0.17, 0, 0)
	# the keeper always stands just in front of us
	var hz := d - 6.9
	var hb := Basis(Vector3.UP, -0.42 + sin(_t * 0.5) * 0.1)
	var at := Transform3D(hb, Vector3(0.1, 0.0 + pitch * 6.9, hz))
	_hero.transform = Transform3D(at.basis * Basis.from_scale((HallView.BUILD.get(_who, Vector3.ONE) if _body != _who else Vector3.ONE) * 1.12), at.origin)
	if _cheer > 0.0 or _new < 2.4: _hero.cheer(true)
	else: _hero.home(true)
	_hero.tick(dt, 0.0, 0.0)
	RenderingServer.global_shader_parameter_set("hero_at", Vector4(-1.0, 1.0, hz + 1.6, 1.1))
	# the crowd round the foot
	var bar := int(floorf(beat / 8.0))
	var id: String = ["sway", "pull", "sway", "star"][posmod(bar, 4)]
	var cl: Array = _fans.model.clip[id]
	var f: float = fposmod(beat / cl[3], 1.0) * cl[1]
	for i in 30:
		var a := i * 0.6283 * 0.62 - 2.9
		var r := 6.6 + 1.3 * (i % 3) + 0.4 * sin(i * 7.3)
		var p := Vector3(sin(a) * r, 0.0, cos(a) * r)
		if p.z > hz - 3.0: continue
		_fans.add(p.x, 0.10 * absf(sin(beat * PI)), p.z, 0.95, atan2(-p.x, 14.0 - p.z) * 0.6, cl[0] + int(f), cl[0] + (int(f) + 1) % int(cl[1]), f - int(f), 0.0, Color(1, 1, 1, 0))
	_fans.done()


func _draw_halos(h: Array) -> void:
	var i := 0
	var mm := _halo.multimesh
	for e in h:
		for l in e[0].get_meta("lamps"):
			if i >= 60 or e[2] < 0.05: continue
			var at: Vector3 = e[1] * Vector3(l[0], l[1], l[2])
			var big := 3.6 if l[3] > 1.0 else 1.5
			mm.set_instance_transform(i, Transform3D(Basis(Vector3(big, 0, e[2] * 0.8), Vector3(0, 0.01, 0), Vector3(1000.0, 0, 0.01)), at))
			i += 1
	while i < 60:
		mm.set_instance_transform(i, Transform3D(Basis(Vector3(0.01, 0, 0), Vector3(0, 0.01, 0), Vector3(1000.0, 0, 0.01)), Vector3(0, -60, 0)))
		i += 1
	if not _halo.has_meta("dust"):
		_halo.set_meta("dust", true)
		for j in range(60, 100): mm.set_instance_transform(j, Transform3D(Basis(Vector3(randf_range(0.08, 0.16), 1, 1.0), Vector3(0, 0.01, 0), Vector3(randf(), 0, 0.01)), Vector3(randf_range(-9, 9), randf() * 9.0, randf() * 22.0 - 6.0)))
