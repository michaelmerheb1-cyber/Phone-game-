class_name HallView
extends Node3D
## Draws a Sim. It never changes the rules, it only looks at them and plays their events.

const MODEL := "res://models/%s.glb"
const BAY := 6.0
const BAYS := 11

var sim: Sim
var cam := Camera3D.new()
var crowds: Array = []          ## one per monster kind
var health: MultiMeshInstance3D
var shade: MultiMeshInstance3D       ## soft shadows on the floor
var _shbuf := PackedFloat32Array()
var pops := Pool.new()
var bits := Pool.new()
var flash := Pool.new()
var shots: MultiMeshInstance3D
var hero := {}
var hero_root := Node3D.new()
var boss_root := Node3D.new()
var boss_parts := {}
var hall_root := Node3D.new()
var bays: Array = []
var gate_nodes := {}
var zone_nodes: Array = []
var pickup_nodes := {}
var clock := 0.0
var scroll := 0.0
var shake := 0.0
var beat := 0.0
var _heat := 0.0
var _hbuf := PackedFloat32Array()
var _sbuf := PackedFloat32Array()
var _hero_mat: ShaderMaterial
var _boss_mat: ShaderMaterial
var _hall_mat: ShaderMaterial
var _hurt := 0.0
var _lean := 0.0
var _spin := 0.0
var _boss_fall := -1.0
var _arcs := 0
var _pops := 0
var _first := PackedInt32Array([0, 0, 0, 0, 0, 0, 0, 0, 0])
var _font: Font = preload("res://fonts/lilita-one.woff2")


class Crowd:
	var node := MultiMeshInstance3D.new()
	var buf := PackedFloat32Array()
	var count := 0
	var cap := 0
	var size := 1.0


func _ready() -> void:
	add_child(cam)
	cam.far = 90.0
	add_child(hall_root)
	_make_hall()
	_make_crowds()
	_make_shade()
	_make_numbers()
	_make_shots()
	_make_hero()
	add_child(boss_root)
	bits.setup(_box(1.0), preload("res://view/bits.gdshader"), 260)
	add_child(bits)
	flash.setup(_quad(), preload("res://view/flash.gdshader"), 170)
	flash.sorting_offset = 4.0
	add_child(flash)


func _box(s: float) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = Vector3(s, s * 0.7, s * 0.85)
	return b


func _quad() -> QuadMesh:
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	return q


static func parts(path: String) -> Dictionary:
	var out := {}
	var s: Node = (load(path) as PackedScene).instantiate()
	for m in s.find_children("*", "MeshInstance3D", true, false):
		out[String(m.name)] = [m.mesh, (m as Node3D).transform]
	s.free()
	return out


## The painted sheet a model wears. Models without one keep their plain block colors.
static func skin(mat: ShaderMaterial, sheet: String) -> void:
	var p := "res://textures/%s.png" % sheet
	mat.set_shader_parameter("skin", load(p) if ResourceLoader.exists(p) else null)
	mat.set_shader_parameter("painted", 1.0 if ResourceLoader.exists(p) else 0.0)


func _make_crowds() -> void:
	var first := {}
	for d in DB.monsters:
		var c := Crowd.new()
		var path: String = MODEL % d.sheet
		if not ResourceLoader.exists(path): path = MODEL % "06-ramhorn"
		if not first.has(path): first[path] = parts(path)
		var mesh: Mesh = first[path].values()[0][0]
		c.cap = Sim.MAX_M if d.part == "crowd" else 48
		c.buf.resize(c.cap * 20)
		c.buf.fill(0.0)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true          # without this the web renderer loses the block colors
		mm.use_custom_data = true
		mm.mesh = mesh
		mm.instance_count = c.cap
		var mat := ShaderMaterial.new()
		mat.shader = preload("res://view/crowd.gdshader")
		skin(mat, path.get_file().get_basename())
		var tall: float = d.height * 2.0
		mat.set_shader_parameter("tall", tall)
		mat.set_shader_parameter("stomp", clampf(1.25 / (0.45 + tall * 0.45), 0.5, 1.0))
		if d.has("tint"):
			mat.set_shader_parameter("tint", Color(d.tint))
			mat.set_shader_parameter("tint_mix", 1.0)
		for i in c.cap:
			c.buf[i * 20] = 1.0
			c.buf[i * 20 + 5] = 1.0
			for q in [10, 12, 13, 14, 15]: c.buf[i * 20 + q] = 1.0
		c.node.multimesh = mm
		c.node.material_override = mat
		c.node.custom_aabb = AABB(Vector3(-6, -1, -60), Vector3(12, 8, 70))
		add_child(c.node)
		crowds.append(c)


func _make_numbers() -> void:
	var tex: Texture2D = preload("res://textures/digits.png")
	health = MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = _quad()
	mm.instance_count = Sim.MAX_M
	health.multimesh = mm
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://view/number.gdshader")
	mat.set_shader_parameter("digits", tex)
	mat.render_priority = 5
	health.material_override = mat
	health.custom_aabb = AABB(Vector3(-6, -1, -60), Vector3(12, 12, 70))
	add_child(health)
	_hbuf.resize(Sim.MAX_M * 16)
	_hbuf.fill(0.0)
	var pm := pops.setup(_quad(), preload("res://view/number.gdshader"), 110, true)
	pm.set_shader_parameter("digits", tex)
	pm.set_shader_parameter("flying", true)
	pm.render_priority = 6
	add_child(pops)


func _make_shade() -> void:
	shade = MultiMeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(1, 1)
	q.orientation = PlaneMesh.FACE_Y
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = q
	mm.instance_count = Sim.MAX_M + 2
	shade.multimesh = mm
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://view/shade.gdshader")
	mat.render_priority = -1
	shade.material_override = mat
	shade.custom_aabb = AABB(Vector3(-6, -1, -60), Vector3(12, 2, 70))
	add_child(shade)
	_shbuf.resize((Sim.MAX_M + 2) * 12)
	_shbuf.fill(0.0)
	for i in Sim.MAX_M + 2:
		_shbuf[i * 12 + 5] = 1.0
		_shbuf[i * 12 + 7] = 0.03


func _shadow(i: int, px: float, pz: float, w: float) -> void:
	var b := i * 12
	_shbuf[b] = w
	_shbuf[b + 3] = px
	_shbuf[b + 10] = w * 0.8
	_shbuf[b + 11] = pz


func _make_shots() -> void:
	shots = MultiMeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(1, 1)
	q.orientation = PlaneMesh.FACE_Y
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = q
	mm.instance_count = Sim.MAX_S
	shots.multimesh = mm
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://view/shot.gdshader")
	mat.render_priority = 2
	shots.material_override = mat
	shots.custom_aabb = AABB(Vector3(-6, -1, -60), Vector3(12, 8, 70))
	add_child(shots)
	_sbuf.resize(Sim.MAX_S * 16)
	_sbuf.fill(0.0)


func _assemble(root: Node3D, path: String, mat: Material) -> Dictionary:
	for c in root.get_children(): c.queue_free()
	var out := {}
	var p := parts(path)
	for k in p:
		var m := MeshInstance3D.new()
		m.mesh = p[k][0]
		m.transform = p[k][1]
		m.material_override = mat
		m.set_meta("home", p[k][1])
		root.add_child(m)
		out[k] = m
	return out


func _make_hero() -> void:
	_hero_mat = ShaderMaterial.new()
	_hero_mat.shader = preload("res://view/hero.gdshader")
	_boss_mat = ShaderMaterial.new()
	_boss_mat.shader = preload("res://view/hero.gdshader")
	_boss_mat.set_shader_parameter("fog_from", 26.0)
	skin(_hero_mat, "02-bellkeeper")
	add_child(hero_root)
	hero = _assemble(hero_root, MODEL % "02-bellkeeper", _hero_mat)


func _make_hall() -> void:
	_hall_mat = ShaderMaterial.new()
	_hall_mat.shader = preload("res://view/world.gdshader")
	skin(_hall_mat, "10-ember-crypt")
	var p := parts(MODEL % "10-ember-crypt")
	for k in p:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = p[k][0]
		mm.instance_count = BAYS
		var m := MultiMeshInstance3D.new()
		m.multimesh = mm
		m.material_override = _hall_mat
		m.custom_aabb = AABB(Vector3(-8, -1, -70), Vector3(16, 14, 90))
		for i in BAYS: mm.set_instance_transform(i, Transform3D(Basis(), Vector3(0, 0, 7.0 - i * BAY)))
		hall_root.add_child(m)
		bays.append(m)


func watch(s: Sim) -> void:
	sim = s
	enter_hall()


func enter_hall() -> void:
	var h: Dictionary = DB.hall[sim.hall_id]
	RenderingServer.global_shader_parameter_set("hall_light", Color(h.light))
	RenderingServer.global_shader_parameter_set("hall_fog", Color(h.fog))
	RenderingServer.set_default_clear_color(Color(h.fog))
	_hall_mat.set_shader_parameter("tint", Color(h.wall).lightened(0.12))
	for i in crowds.size():
		if DB.monsters[i].get("part") != "helper": crowds[i].node.material_override.set_shader_parameter("flame", Color(h.flame))
	for g in gate_nodes.values(): g.queue_free()
	gate_nodes.clear()
	for p in pickup_nodes.values(): p.queue_free()
	pickup_nodes.clear()
	boss_root.visible = false
	_boss_fall = -1.0


# ------------------------------------------------------------------ each frame

func fit(size: Vector2) -> void:
	# keep the whole width of the hall in view on any phone shape
	var a := size.x / maxf(1.0, size.y)
	cam.keep_aspect = Camera3D.KEEP_WIDTH
	cam.fov = clampf(41.0 + (a - 0.46) * 30.0, 39.0, 62.0)


func draw(dt: float, beats: float) -> void:
	clock += dt
	beat = beats
	var walking := sim.phase in ["walk", "rush"]
	if walking: scroll += Sim.WALK * dt
	_heat = lerpf(_heat, minf(1.0, 0.15 * minf(4.0, sim.fired) + (0.6 if sim.surge_t > 0.0 else 0.0) + (0.4 if sim.flare_on > 0.0 else 0.0)), minf(1.0, dt * 12.0))
	RenderingServer.global_shader_parameter_set("clock", clock)
	RenderingServer.global_shader_parameter_set("scroll", scroll)
	RenderingServer.global_shader_parameter_set("beat", beat)
	RenderingServer.global_shader_parameter_set("dance", sim.dance())
	RenderingServer.global_shader_parameter_set("heat", _heat)
	hall_root.position.z = fmod(scroll, BAY)
	_events()
	_draw_crowd()
	_draw_shots()
	_draw_hero(dt)
	_draw_boss(dt)
	_draw_things(dt)
	shake = maxf(0.0, shake - dt * 2.6)
	var s := shake * shake * 0.45
	cam.position = Vector3(sim.x * 0.3 + sin(clock * 71.0) * s, 11.0 + sin(clock * 83.0) * s, 7.6)
	cam.look_at(Vector3(sim.x * 0.22, 0.0, -8.4))


func _draw_crowd() -> void:
	for c in crowds: c.count = 0
	var hn := 0
	_shadow(0, sim.x, 0.1, 2.3)
	var dark := 1
	# Small ones only show their number when it helps: close by, just hit, or first in their lane. Otherwise numbers bury the dance.
	for q in 9: _first[q] = -1
	for i in sim.n:
		var q := clampi(int((sim.mx[i] + 3.6) / 0.8), 0, 8)
		if _first[q] < 0 or sim.mz[i] > sim.mz[_first[q]]: _first[q] = i
	for i in sim.n:
		_shadow(dark, sim.mx[i], sim.mz[i], sim.mr[i] * (2.7 if i != sim.boss else 4.2))
		dark += 1
		if i == sim.boss: continue
		var k := sim.mk[i]
		var c: Crowd = crowds[k]
		if c.count >= c.cap: continue
		var b := c.count * 20
		c.count += 1
		var px := sim.mx[i]
		var pz := sim.mz[i]
		c.buf[b + 3] = px
		c.buf[b + 11] = pz
		c.buf[b + 16] = sim.mseed[i]
		c.buf[b + 17] = sim.mhit[i]
		var st := sim.ms[i]
		var pose := 0.0
		if st == Sim.S_CHARGE: pose = 3.0 if sim.mt[i] > 0.0 else 1.0
		elif st == Sim.S_HIDE: pose = 2.0
		c.buf[b + 18] = pose
		c.buf[b + 19] = 2.0 if sim.mrott[i] > 0.0 else (1.0 if sim.mburnt[i] > 0.0 else 0.0)
		# health above its head
		var tall: float = DB.monsters[k].height * 2.0
		if pz > -34.0 and sim.mhp[i] > 0.0 and (tall >= 1.2 or pz > -6.5 or sim.mhit[i] > 0.02 or _first[clampi(int((px + 3.6) / 0.8), 0, 8)] == i):
			var h := hn * 16
			hn += 1
			var big := 0.5 if tall < 1.2 else 0.66
			_hbuf[h] = big
			_hbuf[h + 3] = px
			_hbuf[h + 7] = tall * (1.55 if tall < 1.2 else 1.12) + 0.15
			_hbuf[h + 11] = pz
			var v := sim.mhp[i]
			if st == Sim.S_SHIELD: _letters(_hbuf, h + 12, sim.mshield[i], 2.0)
			else: _letters(_hbuf, h + 12, ceilf(v), 0.0 if tall < 1.2 else 1.0)
	for c in crowds:
		c.node.visible = c.count > 0
		if c.count > 0:
			c.node.multimesh.buffer = c.buf
			c.node.multimesh.visible_instance_count = c.count
	shade.multimesh.buffer = _shbuf
	shade.multimesh.visible_instance_count = dark
	health.visible = hn > 0
	if hn > 0:
		health.multimesh.buffer = _hbuf
		health.multimesh.visible_instance_count = hn


## Packs a number into four floats for number.gdshader: up to five letters.
func _letters(buf: PackedFloat32Array, at: int, v: float, color: float) -> void:
	var a := 0
	var b := 0
	var c := 0
	var d := 0
	var e := 0
	var many := 1
	if v < 10.0: a = int(v)
	elif v < 100.0:
		var q := int(v)
		a = q / 10; b = q % 10
		many = 2
	elif v < 1000.0:
		var q := int(v)
		a = q / 100; b = q / 10 % 10; c = q % 10
		many = 3
	else:
		var unit := 11
		while v >= 1000000.0 and unit < 14:
			v /= 1000.0
			unit += 1
		var q := int(v / 100.0)      # tenths
		if q < 100:
			a = q / 10; b = 10; c = q % 10; d = unit
			many = 4
		else:
			q /= 10
			if q < 100:
				a = q / 10; b = q % 10; c = unit
				many = 3
			else:
				a = q / 100; b = q / 10 % 10; c = q % 10; d = unit
				many = 4
	buf[at] = a + b * 16
	buf[at + 1] = c + d * 16
	buf[at + 2] = e + many * 16
	buf[at + 3] = color


func _draw_shots() -> void:
	var m := sim.sn
	var hot := 1.0 if sim.surge_t > 0.0 else 0.0
	for i in m:
		var b := i * 16
		var r := sim.sr[i]
		var wide := 0.2 + r * 1.1
		var long := 0.95 + r * 1.6
		var sl: float = sim.svx[i] / sim.S.shot_v
		_sbuf[b] = wide
		_sbuf[b + 2] = -sl * long
		_sbuf[b + 3] = sim.sx[i]
		_sbuf[b + 5] = 1.0
		_sbuf[b + 7] = 0.85
		_sbuf[b + 10] = long
		_sbuf[b + 11] = sim.sz[i]
		_sbuf[b + 12] = 1.0 if sim.sk[i] == Sim.HIT_GIANT else 0.0
		_sbuf[b + 13] = hot
	shots.visible = m > 0
	if m > 0:
		shots.multimesh.buffer = _sbuf
		shots.multimesh.visible_instance_count = m


func _home(p: Node3D) -> Transform3D:
	return p.get_meta("home")


func _draw_hero(dt: float) -> void:
	var want := clampf((sim.tx - sim.x) * 0.5, -1.0, 1.0)
	_lean = lerpf(_lean, want, minf(1.0, dt * 14.0))
	_hurt = maxf(0.0, _hurt - dt * 4.0)
	_hero_mat.set_shader_parameter("hit", maxf(_hurt, 0.35 * (0.5 + 0.5 * sin(clock * 30.0)) if sim.safe > 0.0 else 0.0))
	_hero_mat.set_shader_parameter("hit_color", Color(1, 0.2, 0.1) if _hurt > 0.0 else Color(1, 0.95, 0.7))
	var walk := beat * PI
	var up := absf(sin(walk)) * 0.07
	hero_root.position = Vector3(sim.x, up, 0)
	var s: float = 1.0 + (sim.S.body / 0.55 - 1.0)
	hero_root.scale = Vector3.ONE * s
	hero_root.rotation = Vector3(-0.06, 0, -_lean * 0.2)
	var down := 0.0
	if sim.phase == "dead": down = 1.0
	hero_root.rotation.x -= down * 0.5
	var kick := 0.09 if sim.fired > 0 else 0.0
	_pose("head", Vector3(0.05 * sin(walk * 2.0), -_lean * 0.35, 0))
	_pose("bell", Vector3(sin(walk) * 0.12 + (0.7 * sin(clock * 26.0) if sim.bell_on > 0.0 else 0.0), 0, sin(walk * 0.5) * 0.16 + _lean * 0.3))
	_pose("arm", Vector3(sin(walk) * 0.35, 0, 0))
	_pose("leg_l", Vector3(sin(walk) * 0.6, 0, 0))
	_pose("leg_r", Vector3(-sin(walk) * 0.6, 0, 0))
	_pose("gun", Vector3.ZERO, Vector3(0, 0, kick))
	_spin += dt * minf(40.0, 6.0 + sim.fire_rate() * 1.4)
	_pose("barrels", Vector3(0, 0, _spin), Vector3(0, 0, kick * 1.5))


func _pose(k: String, r: Vector3, move := Vector3.ZERO) -> void:
	var p: Node3D = hero.get(k)
	if p:
		var h := _home(p)
		p.transform = Transform3D(h.basis * Basis.from_euler(r), h.origin + move)


func _draw_boss(dt: float) -> void:
	if sim.boss >= 0:
		var i := sim.boss
		boss_root.position = Vector3(sim.mx[i], absf(sin(beat * PI * 0.5)) * 0.18, sim.mz[i])
		_boss_mat.set_shader_parameter("hit", clampf(sim.mhit[i], 0.0, 1.0) * 0.35)
		var wind := clampf(sim.mt[i] / 1.2, 0.0, 1.0)
		for k in boss_parts:
			var p: Node3D = boss_parts[k]
			var h := _home(p)
			var r := Vector3.ZERO
			if k == "arm_r": r.x = -2.2 * sin(wind * PI) + sin(beat * PI * 0.5) * 0.12
			elif k == "arm_l": r.x = sin(beat * PI * 0.5 + 1.0) * 0.25 - 0.8 * sin(wind * PI)
			elif k == "head": r.z = sin(beat * PI * 0.5) * 0.09
			p.transform = Transform3D(h.basis * Basis.from_euler(r), h.origin)
	elif _boss_fall >= 0.0:
		_boss_fall += dt
		boss_root.rotation.x = -minf(1.4, _boss_fall * _boss_fall * 1.6)
		boss_root.position.y = -maxf(0.0, _boss_fall - 1.0) * 2.4
		if int(_boss_fall * 12.0) != int((_boss_fall - dt) * 12.0) and _boss_fall < 1.6:
			burst(boss_root.position + Vector3(randf_range(-1.6, 1.6), randf_range(0.6, 5.0), 1.0), 1.7, randi() % 2)
			scatter(boss_root.position + Vector3(0, 2.5, 0), 5, 0.45, 1 + randi() % 2)
		if _boss_fall > 2.6: boss_root.visible = false


func _draw_things(_dt: float) -> void:
	# gates
	for g in sim.gates:
		var id: int = g.get_or_add("node", randi())
		if not gate_nodes.has(id): gate_nodes[id] = _gate(g)
		var n: Node3D = gate_nodes[id]
		n.position.z = g.z
		if n.get_meta("l") != str(g.l) or n.get_meta("r") != str(g.r):
			n.queue_free()
			gate_nodes[id] = _gate(g)
			gate_nodes[id].position.z = g.z
		if g.used and not n.has_meta("used"):
			n.set_meta("used", true)
			var tw := n.create_tween()
			tw.tween_property(n, "scale", Vector3(1.0, 0.02, 1.0), 0.18)
	for id in gate_nodes.keys():
		var live := false
		for g in sim.gates:
			if g.get("node", -1) == id: live = true
		if not live:
			gate_nodes[id].queue_free()
			gate_nodes.erase(id)
	# marked lanes on the floor
	while zone_nodes.size() < sim.zones.size():
		var m := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(1, 1)
		m.mesh = pm
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.blend_mode = BaseMaterial3D.BLEND_MODE_MIX
		mat.render_priority = 1
		m.material_override = mat
		add_child(m)
		zone_nodes.append(m)
	for i in zone_nodes.size():
		var m: MeshInstance3D = zone_nodes[i]
		m.visible = i < sim.zones.size() and sim.zones[i].wait <= 0.0
		if not m.visible: continue
		var z: Dictionary = sim.zones[i]
		var l := maxf(-Sim.HALF - 0.4, z.x - z.w * 0.5)
		var r := minf(Sim.HALF + 0.4, z.x + z.w * 0.5)
		m.position = Vector3((l + r) * 0.5, 0.04, -6.0)
		m.scale = Vector3(r - l, 1, 17.0)
		var q: float = 1.0 - z.t / z.m
		if z.t > 0.0: m.material_override.albedo_color = Color(1.0, 0.12 + 0.2 * q, 0.05, 0.28 + 0.3 * q + (0.2 if fmod(z.t, 0.2) < 0.1 else 0.0))
		else: m.material_override.albedo_color = Color(1.0, 0.75, 0.3, maxf(0.0, z.done * 2.4))
	# things to pick up
	var seen := {}
	for d in sim.drops:
		var id: int = d.get_or_add("node", randi())
		seen[id] = true
		if not pickup_nodes.has(id): pickup_nodes[id] = _pickup(d)
		var n: Node3D = pickup_nodes[id]
		n.position = Vector3(d.x, 0.75 + 0.15 * sin(clock * 5.0 + d.x), d.z)
		n.rotation.y = clock * 3.0
	for id in pickup_nodes.keys():
		if not seen.has(id):
			pickup_nodes[id].queue_free()
			pickup_nodes.erase(id)


var _pick := {}


func _pickup(d: Dictionary) -> Node3D:
	if _pick.is_empty(): _pick = parts(MODEL % "pickups")
	var m := MeshInstance3D.new()
	m.mesh = _pick[d.kind][0]
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(DB.gem[d.id].color) if d.kind == "gem" else (Color("#b9c2d2") if d.kind == "seal" else Color("#ff8a2a"))
	mat.render_priority = 3
	mat.no_depth_test = true
	m.material_override = mat
	m.scale = Vector3.ONE * 1.5
	add_child(m)
	return m


var _gp := {}


func _gate(g: Dictionary) -> Node3D:
	if _gp.is_empty(): _gp = parts(MODEL % "gates")
	var root := Node3D.new()
	root.set_meta("l", str(g.l))
	root.set_meta("r", str(g.r))
	for s in [-1.0, 0.0, 1.0]:
		var m := MeshInstance3D.new()
		m.mesh = _gp.post[0]
		m.material_override = _hero_mat_plain()
		m.position.x = s * 4.0
		root.add_child(m)
	for side in 2:
		var o = g.l if side == 0 else g.r
		var info := gate_info(g.kind, o)
		var m := MeshInstance3D.new()
		m.mesh = _gp.banner[0]
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.albedo_color = Color(info.color, 0.72 if g.kind != "surge" else 0.5)
		m.material_override = mat
		m.position.x = -2.0 if side == 0 else 2.0
		root.add_child(m)
		var t := Label3D.new()
		t.font = _font
		t.text = info.title
		t.font_size = 96 if g.kind != "surge" else 200
		t.pixel_size = 0.0062
		t.outline_size = 26
		t.modulate = Color("#fff3df")
		t.outline_modulate = Color(0.1, 0.02, 0.02)
		t.width = 520.0
		t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		t.position = Vector3(m.position.x, 1.75, 0.12)
		t.no_depth_test = true
		t.render_priority = 7
		t.outline_render_priority = 6
		root.add_child(t)
	add_child(root)
	return root


var _plain: ShaderMaterial


func _hero_mat_plain() -> ShaderMaterial:
	if _plain == null:
		_plain = ShaderMaterial.new()
		_plain.shader = preload("res://view/hero.gdshader")
	return _plain


static func gate_info(kind: String, o) -> Dictionary:
	if kind == "surge": return {"title": "x%d" % int(o.m), "text": "%s seconds" % str(snappedf(o.s, 0.1)).trim_suffix(".0"), "color": Color("#2a8fe8")}
	if kind == "gem": return {"title": DB.gem[o].name, "text": "", "color": Color(DB.gem[o].color)}
	var r: Dictionary = DB.rune[o]
	return {"title": r.name, "text": r.text, "color": rune_color(o)}


static func rune_color(id: String) -> Color:
	var i: int = DB.runes.find(DB.rune[id])
	return Color.from_hsv(fmod(0.02 + i * 0.137, 1.0), 0.62, 0.72)


# ------------------------------------------------------------------ events

func burst(at: Vector3, size: float, color: int, life := 0.32) -> void:
	flash.add(Vector3(clock, life, 0), Vector3(size, 0, 0), Vector3(color, scroll, randf()), at)


func ring(at: Vector3, size: float, color: int, life := 0.5) -> void:
	flash.add(Vector3(clock, life, 1), Vector3(size, 0, 0), Vector3(color, scroll, randf()), at)


func scatter(at: Vector3, count: int, size: float, color: int) -> void:
	for i in count:
		bits.add(Vector3(clock, size * randf_range(0.6, 1.3), color if randf() < 0.65 else 1),
			Vector3(randf_range(-3.2, 3.2), randf_range(2.5, 6.5), randf_range(-5.0, 2.5)), Vector3(randf_range(-14.0, 14.0), scroll, 0), at)


func _num(px: float, y: float, pz: float, v: float, color: int, size: float) -> void:
	var c := PackedFloat32Array([0, 0, 0, 0])
	_letters(c, 0, v, color)
	pops.add(Vector3(1, 0, 0), Vector3(clock, randf_range(-1.0, 1.0), size), Vector3.ZERO, Vector3(px, y, pz), Color(c[0], c[1], c[2], c[3]))


const BIT := {"cinderling": 0, "gilt": 3, "lead": 4, "censer": 2, "ramhorn": 0, "powderback": 2, "doorman": 5, "raiser": 2}
const NUM_COLOR := [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]

signal heard(what: String, amount: float)


func _events() -> void:
	_arcs = 0
	_pops = 0
	var died := 0
	for e in sim.events:
		match e[0]:
			"die":
				died += 1
				var d: Dictionary = DB.monsters[e[4]]
				var tall: float = d.height * 2.0
				var at := Vector3(e[1], tall * 0.5, e[2])
				# fewer pieces each when lots die at once, so it stays smooth
				var many := (3 if died < 6 else (1 if died < 18 else 0)) + (6 if tall > 1.4 else 0)
				scatter(at, many, 0.17 + tall * 0.06, BIT.get(d.id, 0))
				if died < 14: burst(at, 0.55 + tall * 0.35, 0 if d.part == "crowd" else 1, 0.24)
				if d.part != "crowd": heard.emit("die_big", 1.0)
			"num":
				_pops += 1
				if _pops <= 14:
					var v: float = e[3]
					var share := clampf(v / maxf(1.0, sim.crowd_hp()), 0.0, 4.0)
					_num(e[1], 1.5 if e[4] != Sim.HIT_BURN else 1.0, e[2], v, NUM_COLOR[e[4]], 0.42 + 0.12 * share)
			"spark": burst(Vector3(e[1], 0.8, e[2]), 0.3 + e[3] * 0.5, 1, 0.13)
			"arc":
				_arcs += 1
				if _arcs <= 16: flash.add(Vector3(clock, 0.16, 2), Vector3(0.7, e[3], e[4]), Vector3(2, scroll, randf()), Vector3(e[1], 0.7, e[2]))
			"boom":
				burst(Vector3(e[1], 1.0, e[2]), e[3] * 1.1, 0, 0.45)
				ring(Vector3(e[1], 0.1, e[2]), e[3] * 1.2, 3)
				scatter(Vector3(e[1], 1.0, e[2]), 12, 0.3, 5)
				shake = minf(1.0, shake + 0.45)
				heard.emit("boom", 1.0)
			"mark", "strike":
				burst(Vector3(e[1], 1.0, e[2]), 1.0, 6, 0.28)
				if e[0] == "strike": flash.add(Vector3(clock, 0.3, 4), Vector3(0.6, 0, 0), Vector3(6, scroll, 0.3), Vector3(e[1], 0, e[2]))
			"moth": flash.add(Vector3(clock, 0.2, 2), Vector3(0.35, e[1], e[2]), Vector3(1, scroll, randf()), Vector3(sim.x, 1.6, 0))
			"bell":
				for q in 3: flash.add(Vector3(clock + q * 0.12, 0.75, 1), Vector3(minf(24.0, e[1]) * (1.0 - q * 0.2), 0, 0), Vector3(1, scroll, 0.2), Vector3(sim.x, 0.15, 0))
				shake = minf(1.0, shake + 0.4)
				heard.emit("bell", 1.0)
			"flare":
				ring(Vector3(sim.x, 0.2, -1), 7.0, 0, 0.5)
				burst(Vector3(sim.x, 1.4, 0), 2.4, 0, 0.4)
				heard.emit("flare", 1.0)
			"spite": ring(Vector3(sim.x, 0.2, 0), 9.0, 6, 0.45)
			"hurt":
				_hurt = 1.0
				shake = minf(1.0, shake + 0.25 + 1.2 * e[1] / sim.S.hp)
				heard.emit("hurt", 1.0)
			"block":
				scatter(Vector3(e[1], 0.8, e[2]), 5, 0.24, 0)
				burst(Vector3(e[1], 0.9, e[2] - 0.3), 1.1, 6, 0.25)
			"shield": scatter(Vector3(e[1], 1.0, e[2]), 9, 0.3, 5); heard.emit("shield", 1.0)
			"slam":
				for q in 5:
					burst(Vector3(clampf(e[1], -3.0, 3.0) + randf_range(-0.4, 0.4), 0.8, -1.0 - q * 2.6), 1.9, 0, 0.45)
				flash.add(Vector3(clock, 0.7, 3), Vector3(e[2] * 0.6, 0, 0), Vector3(3, scroll, randf()), Vector3(e[1], 0.08, -1.5))
				shake = minf(1.0, shake + 0.4)
				heard.emit("slam", 1.0)
			"boss":
				skin(_boss_mat, _boss_model().get_file().get_basename())
				boss_parts = _assemble(boss_root, _boss_model(), _boss_mat)
				boss_root.visible = true
				boss_root.rotation = Vector3.ZERO
				_boss_fall = -1.0
				shake = 0.8
				heard.emit("boss", 1.0)
			"won":
				_boss_fall = 0.0
				shake = 1.0
				ring(boss_root.position, 14.0, 1, 0.9)
				heard.emit("won", 1.0)
			"raise": ring(Vector3(e[1], 0.1, e[2]), 1.8, 4, 0.5); heard.emit("raise", 1.0)
			"rally": ring(Vector3(e[1], 0.1, e[2]), 3.2, 8, 0.5)
			"mend": ring(Vector3(e[1], 0.1, e[2]), 4.0, 4, 0.7)
			"snort": burst(Vector3(e[1], 1.0, e[2]), 1.0, 6, 0.3); heard.emit("snort", 1.0)
			"dash": burst(Vector3(e[1], 1.0, e[2]), 0.9, 8, 0.2)
			"saved": ring(Vector3(sim.x, 0.2, 0), 12.0, 7, 0.8); heard.emit("bell", 1.0)
			"surge": burst(Vector3(sim.x, 1.3, -1), 3.0, 2, 0.5); shake = minf(1.0, shake + 0.4); heard.emit("surge", 1.0)
			"hall": enter_hall()
			"rune", "gem", "seal", "ember", "gold", "dice", "buy", "rush", "windup", "boon", "gate", "choice", "steal", "dead", "miss", "shop", "surge_end": heard.emit(e[0], float(e[3]) if e[0] == "gold" else 1.0)
	if died > 0: heard.emit("die", float(died))
	if sim.fired > 0: heard.emit("shot", float(sim.fired))


func _boss_model() -> String:
	var p: String = MODEL % sim.boss_def.sheet
	return p if ResourceLoader.exists(p) else MODEL % "11-candlemaker"
