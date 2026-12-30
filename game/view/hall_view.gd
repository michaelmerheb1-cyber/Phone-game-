class_name HallView
extends Node3D
## Draws a Sim. It never changes the rules, it only looks at them and plays their events.
## The rules see a straight hall; the shaders bend it (view/common.gdshaderinc), so everything curves together.

const SHOWN := 11                  ## hall pieces drawn at once
const PIECES := ["nave", "alt"]

var sim: Sim
var cam := Camera3D.new()
var crowds := {}                   ## model name -> Crowd
var kinds: Array = []              ## monster number -> [Crowd, tint, height]
var health: MultiMeshInstance3D
var shade: MultiMeshInstance3D
var pops := Pool.new()
var titled := false      # a big title is up: nothing else is written there
var bits := Pool.new()
var crumbs := Pool.new()
var litter := Pool.new()      ## what already lies in the hall before he gets there. More of it the further in
var _littered := -1
var _pile: Array = []
var _spots := {}      ## where a shot landed last, and when
var eased := 0      ## what was left out so far because the phone could not keep up. Never anything he has to react to
const EASE := ["half the rubble", "small pieces", "shadows of the small ones"]
func ease_off() -> void:
	if eased >= EASE.size(): return
	eased += 1
	if eased == 1:
		litter.halve()
		crumbs.halve()
	elif eased == 2: crumbs.visible = false


func restore_detail() -> void:
	eased = 0
	litter.restore_capacity()
	crumbs.restore_capacity()
	crumbs.visible = _home == null


var flash := Pool.new()
var shots: MultiMeshInstance3D
var _shell: ShaderMaterial
var _wake: ShaderMaterial
var _detail_round: ArrayMesh
var _dense_round: ArrayMesh
var halo: MultiMeshInstance3D
var hero: Keeper
var _pace := 0.0
var _was_dist := 0.0
var boss: Actor
var pieces := {}
var far_pieces := {}              ## the same, without the worn edges of the stones: from 25 m on
var portal: MultiMeshInstance3D
var apse: MultiMeshInstance3D
var sky := MeshInstance3D.new()
var gate_nodes := {}
var zone_nodes: Array = []
var pickup_nodes := {}
var clock := 0.0
var scroll := 0.0
var shake := 0.0
var beat := 0.0
var lit := 0.35                    ## follows sim.light, a little slower
var party := 0.0
var lamps_on := 0.0                ## how many pieces ahead are burning
var bend := Vector4.ZERO
var gun_kind := "chain"
var gun_size := 1.0
var calm := false                  ## setting: no shaking
var hide_damage := false:
	set(value):
		hide_damage = value
		pops.visible = not value and _home == null
var _home: Tower
signal heard(what: String, amount: float)

var _hall_mat: ShaderMaterial
var _hbuf := PackedFloat32Array()
var _sbuf := PackedFloat32Array()
var _launch_id := PackedInt64Array()
# Per-slot muzzle height, muzzle depth and remaining room for a curved launch.
var _launch := PackedVector3Array()
var _finish := PackedVector3Array()
var _shbuf := PackedFloat32Array()
const NOBODY := []
var _stood := {}      ## how each near monster stood in the last picture: [when, how far into the dance, -, size, move, picture, picture it comes from, when the move changed]
var _dead: Array = []              ## monsters still falling over
var _lamp := [Vector4.ZERO, Vector4.ZERO, Vector4.ZERO]
var _next_lamp := 1
var _hurt := 0.0
var _lean := 0.0
var _spin := 0.0
var _kick := 0.0
var _ring_t := 9.0
var _boss_t := -1.0
var _roar := 0.0
var _arcs := 0
var _stack := {}      ## column in the hall -> [when it was last hit, how many numbers stand on each other]
var _pops := 0
var _num_t := 0.0
var _boom_t := -1.0
var _boss_spark := -1.0
var _wave := Vector4.ZERO
var _k0 := -99
var _halo_for := -1.0
var _cam_mode := 0.0
var _fov := 44.0
var _font: Font = preload("res://fonts/lilita-one.woff2")


## Many of one model in one or two draws: a full one close by, a light one far away.
class Crowd:
	const GHOSTS := 20
	var model: Model
	var near := MultiMeshInstance3D.new()
	var far := MultiMeshInstance3D.new()
	var ghost := MultiMeshInstance3D.new()      ## the few that stand between you and the keeper
	var gb := PackedFloat32Array()
	var gn := 0
	static var hero_x := 0.0
	var nb := PackedFloat32Array()
	var fb := PackedFloat32Array()
	var nn := 0
	var fn := 0
	var cap := 0
	var tall := 1.0
	var split := -14.0
	var stride: float
	var run_stride: float
	var healer: bool
	var can_run: bool
	static var full := 0.0        ## the same, when the hall is packed
	static var closer := 0.0      ## light picture: the full model only very near

	func _init(name: String, count: int, tall: float) -> void:
		model = Model.get_(name)
		stride = model.head.get("stride", STRIDE)
		run_stride = model.head.get("run_stride", STRIDE)
		healer = model.clip.has("mend")
		can_run = model.clip.has("run")
		cap = count
		self.tall = tall
		_one(near, nb, "near", model.skin, tall)
		_one(far, fb, "far", model.skin_far, tall)
		_one(ghost, gb, "near", model.skin, tall)
		ghost.multimesh.instance_count = GHOSTS
		var clear: ShaderMaterial = ghost.material_override
		clear.shader = preload("res://view/crowd_ghost.gdshader")
		var first: ShaderMaterial = clear.duplicate()
		first.shader = preload("res://view/crowd_ghost_depth.gdshader")
		first.render_priority = 8
		clear.render_priority = 9
		first.next_pass = clear
		ghost.material_override = first
		nb.resize(cap * 20); fb.resize(cap * 20); gb.resize(GHOSTS * 20)

	func _one(node: MultiMeshInstance3D, _b: PackedFloat32Array, which: String, skin: Texture2D, tall: float) -> void:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.use_custom_data = true
		mm.mesh = model.mesh.get(which, model.mesh.near)
		mm.instance_count = cap
		node.multimesh = mm
		var mat := ShaderMaterial.new()
		mat.shader = preload("res://view/crowd.gdshader")
		mat.set_shader_parameter("bones", model.bones)
		mat.set_shader_parameter("skin", skin)
		mat.set_shader_parameter("tall", tall)
		mat.set_shader_parameter("dye", float(model.head.get("dye", 0.0)))
		var legs := 0
		for k in model.head.bones.size(): if String(model.head.bones[k]).get_slice("_", 0) in ["leg", "shin", "foot", "hoof", "heel", "back"]: legs |= 1 << k
		mat.set_shader_parameter("legs", legs)
		if legs > 0 and model.head.bones.has("leg_l"):
			mat.set_shader_parameter("hip", model.pivot("leg_l").y)
			mat.set_shader_parameter("walk", Vector2i(model.clip.walk[0], model.clip.walk[1]))
		mat.set_shader_parameter("calm", 0.72 if tall > 1.3 else 0.12)
		mat.set_shader_parameter("deep", float(model.head.get("deep", {1.8: 0.85, 3.4: 0.8, 2.6: 0.3, 2.4: 0.3}.get(tall, 0.0))))
		node.material_override = mat
		node.custom_aabb = AABB(Vector3(-30, -10, -70), Vector3(60, 40, 90))

	## one monster: place, size, turn, pose
	func add(px: float, py: float, pz: float, size: float, yaw: float, f0: float, f1: float, t: float, state: float, tint: Color, run := 0.0) -> void:
		if (pz > -0.3 or state > 7.5) and gn < GHOSTS and absf(px - hero_x) < 0.8 + 0.46 * tall * size:
			# Same packed transform, tint and pose as the opaque batches.
			# Avoid allocating 21 temporary arrays per overlapping monster.
			var g := gn * 20
			gn += 1
			var gc := cos(yaw) * size
			var gs := sin(yaw) * size
			gb[g] = gc; gb[g + 1] = 0.0; gb[g + 2] = gs; gb[g + 3] = px
			gb[g + 4] = run; gb[g + 5] = size; gb[g + 6] = 0.0; gb[g + 7] = py
			gb[g + 8] = -gs; gb[g + 9] = 0.0; gb[g + 10] = gc; gb[g + 11] = pz
			gb[g + 12] = tint.r; gb[g + 13] = tint.g; gb[g + 14] = tint.b; gb[g + 15] = tint.a
			gb[g + 16] = f0; gb[g + 17] = f1; gb[g + 18] = state; gb[g + 19] = t
			return
		if state > 7.5: state -= 8.0
		var is_far := pz < split + (maxf(closer, full) if split > -16.0 else maxf(closer, full * 0.75))
		var i := fn if is_far else nn
		if i >= cap: return
		var o := i * 20
		var c := cos(yaw) * size
		var s := sin(yaw) * size
		if is_far:
			fn += 1
			fb[o] = c; fb[o + 1] = 0.0; fb[o + 2] = s; fb[o + 3] = px
			fb[o + 4] = run; fb[o + 5] = size; fb[o + 6] = 0.0; fb[o + 7] = py
			fb[o + 8] = -s; fb[o + 9] = 0.0; fb[o + 10] = c; fb[o + 11] = pz
			fb[o + 12] = tint.r; fb[o + 13] = tint.g; fb[o + 14] = tint.b; fb[o + 15] = tint.a
			fb[o + 16] = f0; fb[o + 17] = f1; fb[o + 18] = state; fb[o + 19] = t
		else:
			nn += 1
			nb[o] = c; nb[o + 1] = 0.0; nb[o + 2] = s; nb[o + 3] = px
			nb[o + 4] = run; nb[o + 5] = size; nb[o + 6] = 0.0; nb[o + 7] = py
			nb[o + 8] = -s; nb[o + 9] = 0.0; nb[o + 10] = c; nb[o + 11] = pz
			nb[o + 12] = tint.r; nb[o + 13] = tint.g; nb[o + 14] = tint.b; nb[o + 15] = tint.a
			nb[o + 16] = f0; nb[o + 17] = f1; nb[o + 18] = state; nb[o + 19] = t

	func done() -> void:
		near.visible = nn > 0
		far.visible = fn > 0
		if nn > 0:
			near.multimesh.buffer = nb
			near.multimesh.visible_instance_count = nn
		if fn > 0:
			far.multimesh.buffer = fb
			far.multimesh.visible_instance_count = fn
		ghost.visible = gn > 0
		if gn > 0:
			ghost.material_override.set_shader_parameter("hero_x", hero_x)
			ghost.material_override.next_pass.set_shader_parameter("hero_x", hero_x)
			ghost.multimesh.buffer = gb
			ghost.multimesh.visible_instance_count = gn
		nn = 0
		fn = 0
		gn = 0


## One big moving thing: the hero, the gun, the boss.
class Actor extends MultiMeshInstance3D:
	var who := ""
	var model: Model
	var clip := "walk"
	var frame := 0.0
	var hit := 0.0
	var state := 0.0
	var mat := ShaderMaterial.new()

	func setup(name: String, bright := 1.0) -> void:
		model = Model.get_(name)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.use_custom_data = true
		mm.mesh = model.mesh.near
		mm.instance_count = 1
		mm.set_instance_color(0, Color(1, 1, 1, 0))
		multimesh = mm
		who = name
		_from = -1.0
		var gloss := "res://textures/%s_gloss.png" % name
		if ResourceLoader.exists(gloss):      # real shine on metal, wax and ice
			mat.shader = preload("res://view/boss.gdshader")
			mat.set_shader_parameter("detail", load(gloss))
		else: mat.shader = preload("res://view/crowd.gdshader")
		mat.set_shader_parameter("deep", float(model.head.get("deep", 0.25)))
		mat.set_shader_parameter("bones", model.bones)
		mat.set_shader_parameter("skin", model.skin)
		mat.set_shader_parameter("bright", bright)
		material_override = mat
		custom_aabb = AABB(Vector3(-30, -10, -70), Vector3(60, 40, 90))

	var _from := -1.0
	var _mix := 1.0      ## the view moves this on, about a sixth of a second

	## q = 0..1 through the clip
	func pose(id: String, q: float, at: Transform3D) -> void:
		var c: Array = model.clip.get(id, model.clip.values()[0])
		var f: float = fposmod(q, 1.0) * c[1] if c[2] else clampf(q, 0.0, 1.0) * (c[1] - 1)
		var a := int(f)
		var b := (a + 1) % int(c[1]) if c[2] else mini(a + 1, c[1] - 1)
		if id != clip:      # one move melts into the next
			_from = frame
			_mix = 0.0
		clip = id
		frame = c[0] + a
		multimesh.set_instance_transform(0, at)
		if _mix < 1.0 and _from >= 0.0: multimesh.set_instance_custom_data(0, Color(_from, c[0] + (a if f - a < 0.5 else b), clampf(hit, 0.0, 1.0) + state * 2.0, smoothstep(0.0, 1.0, _mix)))
		else: multimesh.set_instance_custom_data(0, Color(c[0] + a, c[0] + b, clampf(hit, 0.0, 1.0) + state * 2.0, f - a))


func _ready() -> void:
	add_child(cam)
	add_child(_moth)
	_moth.hide()
	cam.far = 170.0
	cam.near = 0.3
	_make_hall()
	_make_crowds()
	_make_shade()
	_make_numbers()
	_make_shots()
	hero = Keeper.new()
	add_child(hero)
	hero.setup("bellkeeper", "gun_chain")
	set_gun("chain")
	boss = Actor.new()
	boss.setup("candlemaker", 1.02)
	boss.mat.set_shader_parameter("calm", 0.62)
	boss.mat.set_shader_parameter("edge", 0.55)
	boss.mat.set_shader_parameter("thin", 0.22)
	boss.visible = false
	add_child(boss)
	bits.setup(_rock(), preload("res://view/bits.gdshader"), 1800)
	add_child(bits)
	litter.setup(_rock(), preload("res://view/bits.gdshader"), 900)
	crumbs.setup(_crumb(), preload("res://view/bits.gdshader"), 1500)
	litter.material_override.set_shader_parameter("stay", 9000.0)
	crumbs.material_override.set_shader_parameter("stay", 9000.0)
	add_child(crumbs)
	add_child(litter)
	flash.setup(_quad(), preload("res://view/flash.gdshader"), 180)
	flash.sorting_offset = 4.0
	add_child(flash)


func _quad() -> QuadMesh:
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	return q


## A broken chunk with six rough sides. The shader makes shards, petals, coins and slabs out of it (bits.gdshader).
func _crumb() -> ArrayMesh:
	var c := [Vector3(0.52, 0, 0.05), Vector3(-0.50, 0.04, 0), Vector3(0, 0.50, 0.06), Vector3(0.05, -0.50, 0), Vector3(0, 0.05, 0.52), Vector3(0.04, 0, -0.50)]
	var at := PackedVector3Array()
	var up := PackedVector3Array()
	for f in [[0, 4, 2], [4, 1, 2], [1, 5, 2], [5, 0, 2], [4, 0, 3], [1, 4, 3], [5, 1, 3], [0, 5, 3]]:
		var flat: Vector3 = (c[f[0]] + c[f[1]] + c[f[2]]).normalized()
		for q in f:
			at.append(c[q])
			up.append((flat * 0.6 + c[q].normalized() * 0.4).normalized())
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = at
	arr[Mesh.ARRAY_NORMAL] = up
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m


func _rock() -> ArrayMesh:
	var c: Array[Vector3] = []
	var g := 1.618
	for v in [[-1, g, 0], [1, g, 0], [-1, -g, 0], [1, -g, 0], [0, -1, g], [0, 1, g], [0, -1, -g], [0, 1, -g], [g, 0, -1], [g, 0, 1], [-g, 0, -1], [-g, 0, 1]]:
		var i := c.size()
		c.append(Vector3(v[0], v[1], v[2]).normalized() * (0.50 + 0.07 * sin(i * 2.7)))
	var at := PackedVector3Array()
	var up := PackedVector3Array()
	for f in [[0, 5, 11], [0, 1, 5], [0, 7, 1], [0, 10, 7], [0, 11, 10], [1, 9, 5], [5, 4, 11], [11, 2, 10], [10, 6, 7], [7, 8, 1], [3, 4, 9], [3, 2, 4], [3, 6, 2], [3, 8, 6], [3, 9, 8], [4, 5, 9], [2, 11, 4], [6, 10, 2], [8, 7, 6], [9, 1, 8]]:
		var flat := (c[f[0]] + c[f[1]] + c[f[2]]).normalized()
		for q in f:      # half round, half chipped
			at.append(c[q])
			up.append((flat * 0.55 + c[q].normalized() * 0.45).normalized())
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = at
	arr[Mesh.ARRAY_NORMAL] = up
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m


func _make_hall() -> void:
	_hall_mat = ShaderMaterial.new()
	_hall_mat.shader = preload("res://view/world.gdshader")
	_hall_mat.set_shader_parameter("crooked", 1.0)
	_hall_mat.set_shader_parameter("skin", load("res://textures/hall_crypt.png"))
	for p in PIECES:
		pieces[p] = _piece(p, SHOWN)
		far_pieces[p] = _piece(p, SHOWN)
	portal = _piece("portal", 1)
	apse = _piece("apse", 1)
	sky.mesh = QuadMesh.new()
	(sky.mesh as QuadMesh).size = Vector2(2, 2)
	var m := ShaderMaterial.new()
	m.shader = preload("res://view/sky.gdshader")
	sky.material_override = m
	sky.custom_aabb = AABB(Vector3(-200, -200, -200), Vector3(400, 400, 400))
	add_child(sky)
	halo = MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = _quad()
	mm.instance_count = 260
	halo.multimesh = mm
	var hm := ShaderMaterial.new()
	hm.shader = preload("res://view/fx.gdshader")
	hm.render_priority = 3
	halo.material_override = hm
	halo.custom_aabb = AABB(Vector3(-40, -20, -100), Vector3(80, 60, 130))
	add_child(halo)


func _piece(p: String, count: int) -> MultiMeshInstance3D:
	var h := Model.hall("crypt_" + p)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.use_colors = true
	mm.mesh = h.mesh
	mm.instance_count = count
	mm.visible_instance_count = 0
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.material_override = _hall_mat
	m.set_meta("lamps", h.lamps)
	m.custom_aabb = AABB(Vector3(-40, -30, -110), Vector3(80, 70, 140))
	add_child(m)
	return m


# Static traits indexed by monster kind. Keep the live radius separate
# because miniatures and giants use the same type as ordinary monsters.
var _base_radius := PackedFloat64Array()
var _gifts_by_kind := PackedStringArray()
var _thin_kind := -1


func _make_crowds() -> void:
	_thin_kind = DB.kind.thin
	for d in DB.monsters:
		_base_radius.append(d.radius)
		_gifts_by_kind.append(d.get("gift", ""))
		var name: String = d.id if Model.exists(d.id) else d.model
		kinds.append([null, Color(Color(d.tint), 0.85) if d.has("tint") and name != d.id else (Color(0.22, 0.17, 0.42, 0.35) if name == "hush" else Color(1, 1, 1, 0)), d.tall, name, name == "cinderling" or name == d.id and d.get("part", "") in ["crowd", "helper"]])


## The body of a kind of monster. Loaded when it is first needed.
func _crowd(k: int) -> Crowd:
	var kd: Array = kinds[k]
	if kd[0] == null:
		if not crowds.has(kd[3]):
			var c := Crowd.new(kd[3], Sim.MAX_M + 170 if kd[4] else 40, kd[2])
			add_child(c.near)
			add_child(c.far)
			add_child(c.ghost)
			crowds[kd[3]] = c
			if not kd[4]: c.split = -18.0
		kd[0] = crowds[kd[3]]
	return kd[0]


## A phone has little memory for pictures, so only the monsters of the open hall stay.
func _cast() -> void:
	var h: Dictionary = DB.hall[sim.hall_id]
	var want := ["cinderling", "gilt", "censer", "ramhorn", "powderback", "doorman", "raiser", "mender", "plater", "smith", "crankman", "ringer", h.small, h.special, h.captain.kind]
	if h.boss == "gardeners": want.append("thin")
	if h.boss == "paymaster": want.append("mimic")
	if sim.visited.size() > 2: want.append(DB.hall[sim.visited[-2]].small)
	var keep := {}
	for id in want:
		if id != "": keep[kinds[DB.kind[id]][3]] = true
	for name in crowds.keys():
		if keep.has(name): continue
		var c: Crowd = crowds[name]
		c.near.queue_free()
		c.far.queue_free()
		c.ghost.queue_free()
		crowds.erase(name)
		Model.drop(name)
		for kd in kinds:
			if kd[3] == name: kd[0] = null
	for id in want:
		if id != "": _crowd(DB.kind[id])


func _make_numbers() -> void:
	var tex: Texture2D = preload("res://textures/digits.png")
	health = MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = _quad()
	mm.instance_count = 60
	health.multimesh = mm
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://view/bar.gdshader")
	mat.render_priority = 5
	health.material_override = mat
	health.custom_aabb = AABB(Vector3(-30, -10, -70), Vector3(60, 40, 90))
	add_child(health)
	_hbuf.resize(60 * 16)
	_hbuf.fill(0.0)
	var pm := pops.setup(_quad(), preload("res://view/number.gdshader"), 70, true)
	pm.set_shader_parameter("digits", tex)
	pm.set_shader_parameter("flying", true)
	pm.render_priority = 6
	add_child(pops)


# The keeper casts one body shadow and a contact shadow under each boot.
const KEEPER_SHADOWS := 3


func _make_shade() -> void:
	shade = MultiMeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(1, 1)
	q.orientation = PlaneMesh.FACE_Y
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = q
	mm.instance_count = Sim.MAX_M + KEEPER_SHADOWS
	shade.multimesh = mm
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://view/shade.gdshader")
	mat.render_priority = -1
	shade.material_override = mat
	shade.custom_aabb = AABB(Vector3(-30, -10, -70), Vector3(60, 20, 90))
	add_child(shade)
	_shbuf.resize(mm.instance_count * 12)
	_shbuf.fill(0.0)
	for i in mm.instance_count:
		_shbuf[i * 12 + 5] = 1.0
		_shbuf[i * 12 + 7] = 0.045


func _shadow(i: int, px: float, pz: float, w: float) -> void:
	var b := i * 12
	_shbuf[b] = w
	_shbuf[b + 3] = px
	_shbuf[b + 10] = w * 0.8
	_shbuf[b + 11] = pz


# Indexed rings around the flight axis. Each profile closes at the tip
# and the exhaust, and still fits one MultiMesh for the whole volley.
func _round_mesh(sides: int, jet: int) -> ArrayMesh:
	var points := PackedVector3Array()
	var indices := PackedInt32Array()
	for ring in 9:
		for j in sides:
			var angle := TAU * j / sides
			points.append(Vector3(cos(angle), sin(angle), ring))
			if ring == 0: continue
			var a := (ring - 1) * sides + j
			var b := (ring - 1) * sides + (j + 1) % sides
			# Both end rings collapse to a single point in the shader.
			if ring > 1: indices.append_array(PackedInt32Array([a, b, a + sides]))
			if ring < 8: indices.append_array(PackedInt32Array([b, b + sides, a + sides]))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(0, _shell)

	# An open jet and its footprint share the same instance buffer.
	points.clear()
	indices.clear()
	for ring in 3:
		for j in jet:
			var angle := TAU * j / jet
			points.append(Vector3(cos(angle), sin(angle), ring))
			if ring == 0: continue
			var a := (ring - 1) * jet + j
			var b := (ring - 1) * jet + (j + 1) % jet
			indices.append_array(PackedInt32Array([a, b, a + jet, b, b + jet, a + jet]))
	var base := points.size()
	for y in [-1, 1]:
		for x in [-1, 1]: points.append(Vector3(x, y, 3))
	indices.append_array(PackedInt32Array([base, base + 1, base + 2, base + 1, base + 3, base + 2]))
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_INDEX] = indices
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(1, _wake)
	return mesh


func _make_shots() -> void:
	shots = MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	_shell = ShaderMaterial.new()
	_shell.shader = preload("res://view/shot.gdshader")
	_wake = ShaderMaterial.new()
	_wake.shader = preload("res://view/wake.gdshader")
	_wake.render_priority = 1
	_detail_round = _round_mesh(10, 6)
	_dense_round = _round_mesh(6, 4)
	mm.mesh = _detail_round
	mm.instance_count = Sim.MAX_S
	shots.multimesh = mm
	shots.custom_aabb = AABB(Vector3(-30, -10, -70), Vector3(60, 40, 90))
	add_child(shots)
	_launch_id.resize(Sim.MAX_S)
	_launch.resize(Sim.MAX_S)
	_finish.resize(Sim.MAX_S)
	_sbuf.resize(Sim.MAX_S * 16)
	_sbuf.fill(0.0)


## The home screen shows the tower instead of the hall.
func home(t: Tower) -> void:
	if t != null:
		# The tower has its own keeper. Retire the combat pose and all
		# dynamic batches until the first draw of the next run fills them.
		for c in get_children():
			if c is GeometryInstance3D and c != sky: c.hide()
		t.show()
	elif _home != null:
		_home.hide()
		# Everything else sets its own visibility from live instance counts.
		for c in [halo, shade, bits, flash, litter]: c.show()
		crumbs.visible = eased < 2
		pops.visible = not hide_damage
	hero.visible = t == null
	_home = t


## For the first frames only: puts every kind of thing in view once.
func show_everything() -> void:
	for i in DB.monsters.size(): sim.spawn(i, (i % 9 - 4) * 0.8, -8.0 - (i / 9) * 14.0)
	# Exercise the two-pass transparency at the keeper and the billboard
	# reward material in front of the first gate during the covered draw.
	sim.spawn(DB.kind.cinderling, sim.x, -0.1)
	sim.spawn(DB.kind.mender, -1.5, -9.0)
	for k in range(1, 9): sim.course[k] = ["alt", "nave"][k % 2]
	# Prime the common card layout and the outlined percentage glyphs
	# during the existing covered draw, before the first Play tap.
	sim._gate("gem", 20.0)
	sim.gates[0].l = "rate"
	sim.gates[0].r = "spread"
	sim._gate("rune", 26.0)
	sim._gate("surge", 34.0)
	sim._zone(0.0, 2.0, 2.0)
	for q in ["gem", "seal", "ember"]: sim.drops.append({"kind": q, "id": DB.gems[0].id, "x": 0.0, "z": -5.0})
	sim._shot(0.0, 0.0, 1.0, 0.2, 0, 0)
	apse.multimesh.set_instance_transform(0, Transform3D(Basis(), Vector3(0, 0, -20)))
	boss.visible = true
	boss.pose("dance", 0.0, Transform3D(Basis(), Vector3(0, 0, -14)))
	for q in 5: flash.add(Vector3(clock, 9.0, q), Vector3(1, 1, -4), Vector3(0, scroll, 0), Vector3(0, 1, -4))
	scatter(Vector3(0, 1, -5), 3, 0.2, 0)
	_num(0.0, 2.0, -5.0, 12.0, 1, 0.5)


func end_show() -> void:
	for g in gate_nodes.values(): g.queue_free()
	gate_nodes.clear()
	for p in pickup_nodes.values(): p.queue_free()
	pickup_nodes.clear()
	for z in zone_nodes: z.visible = false
	boss.visible = false
	flash.clear()
	bits.clear()
	litter.clear()
	crumbs.clear()
	pops.clear()


func watch(s: Sim) -> void:
	sim = s
	_consume_entry()
	enter_hall()


# Discard queued effects only through the last door. Keep, for example,
# the opening rune or a bell rung on the first frame of the new hall.
func _consume_entry() -> bool:
	for i in range(sim.events.size() - 1, -1, -1):
		if sim.events[i][0] == "hall":
			sim.events = sim.events.slice(i + 1)
			return true
	return false


func enter_hall() -> void:
	var h: Dictionary = DB.hall[sim.hall_id]
	_tone = Color.BLACK
	RenderingServer.set_default_clear_color(Color(h.night).darkened(0.5))
	_furnish(sim.hall_id)
	_cast()
	var body: String = h.boss if Model.exists(h.boss) else "candlemaker"
	if boss.who != body: boss.setup(body, 1.02)
	boss.mat.set_shader_parameter("crack_", {"organ": Vector3(0.35, 1.0, 0.80), "gardeners": Vector3(0.62, 1.0, 0.25), "warden": Vector3(0.75, 0.97, 1.0), "paymaster": Vector3(1.0, 0.80, 0.25), "silence": Vector3(1.0, 0.95, 0.85)}.get(body, Vector3(1.0, 0.50, 0.10)))
	for g in gate_nodes.values(): g.queue_free()
	gate_nodes.clear()
	for p in pickup_nodes.values(): p.queue_free()
	pickup_nodes.clear()
	# A checkpoint has no one-shot entrance or defeat events. Restore their
	# visible state directly without replaying the sound, shake or reward.
	var fighting := sim.boss >= 0
	var won := sim.phase == "won"
	_boss_t = sim.won_t if won else -1.0
	_boss_x = sin(sim.t * 0.7) * 1.5 if won else 0.0
	boss.visible = fighting or (won and _boss_t <= 2.6)
	boss.position = Vector3.ZERO
	boss.clip = ""
	boss.frame = -1.0
	boss._mix = 1.0
	_enter = maxf(0.0, 3.0 - sim.fight) if fighting else 0.0
	_cam_mode = 2.0 if fighting or won else (1.0 if sim.phase == "rush" else 0.0)
	_cam_x = sim.x
	_flinch = 0.0
	_roar = 0.0
	_worn = [0.0, 0.05, 0.18, 0.80][clampi(sim.boss_worn, 0, 3)] if fighting or won else 0.0
	_boss_sum = 0.0
	_boss_num = -1.0
	_stack.clear()
	pops.clear()
	_dead.clear()
	_stood.clear()
	_k0 = -99
	_littered = -1
	_pile.clear()
	litter.clear()
	crumbs.clear()
	lit = smoothstep(0.06, 1.0, sim.light)
	lamps_on = lit * 9.0
	scroll = floorf(scroll) + 1000.0 if scroll > 0.0 else 1000.0      # a jump clears what still lies about
	look_at_build()
	_reset_pose()
	_ring_t = 9.0
	_wave = Vector4.ZERO
	party = 1.0 if won or sim.flare_on > 0.0 else 0.0
	_show = 0.0
	_land = 0.0
	_toll = 0
	_thick = 0.0
	_slim = 1.0
	_few = 1.0
	_drawn = 0
	_launch_id.fill(-1)
	_boom_t = -1.0
	_boss_spark = -1.0
	_kick = 0.0
	_fire = 0.0
	_since = 9.0
	_gun_on = 0.0
	_lamp.fill(Vector4.ZERO)
	_next_lamp = 1
	_spots.clear()
	_gifts.clear()
	if bits._used: bits.clear()
	if flash._used: flash.clear()


func _reset_pose() -> void:
	_side = 0.8
	hero.spawn_at(sim.x - _side)
	_was_dist = sim.dist
	_pace = 0.0
	_lean = 0.0
	fall_step = 0.0
	shake = 0.0
	_jolt = 0.0
	_hurt = 0.0
	_blow = -9.0
	_swing = 0.0


func revived() -> void:
	_reset_pose()
	pops.clear()
	_stack.clear()


var _hall_now := ""


## Every hall is built from its own stones (tools/sculpt/halls.py).
func _furnish(id: String) -> void:
	if id == _hall_now: return
	_hall_now = id
	for p in ["nave", "alt", "portal", "apse"]:
		var h := Model.hall("%s_%s" % [id, p])
		if far_pieces.has(p): preload("res://view/ornaments.gd").new().decorate(h.arrays, id, p == "alt")
		elif p == "apse": preload("res://view/ornaments.gd").new().arena(h.arrays, id)
		var node: MultiMeshInstance3D = {"portal": portal, "apse": apse}.get(p, pieces.get(p))
		node.multimesh.mesh = Model.seen(h.arrays, 0.0)
		if far_pieces.has(p): far_pieces[p].multimesh.mesh = Model.seen(h.arrays, 0.09)
		node.set_meta("lamps", h.lamps)
	_hall_mat.set_shader_parameter("skin", load("res://textures/hall_%s.png" % id))
	var look: Dictionary = DB.hall[id]
	_hall_mat.set_shader_parameter("gloss", look.gloss)
	_hall_mat.set_shader_parameter("wet", look.wet)
	_hall_mat.set_shader_parameter("ground_tone", Vector3(look.ground[0], look.ground[1], look.ground[2]))
	_hall_mat.set_shader_parameter("fire", Color(Color(look.light), look.cold))


# ------------------------------------------------------------------ each frame

func fit(size: Vector2) -> void:
	var a := size.x / maxf(1.0, size.y)
	cam.keep_aspect = Camera3D.KEEP_WIDTH
	_fov = clampf(43.0 + (a - 0.46) * 46.0, 40.0, 72.0)
	cam.fov = _fov


## Same bend as the shaders, for the few things that are placed one by one.
func bent(p: Vector3) -> Vector3:
	var d := maxf(0.0, 4.0 - p.z)
	return p + Vector3(bend.x * d * d, bend.y * d * d, 0)


func draw(dt: float, beats: float) -> void:
	clock += dt
	beat = beats
	if _home:
		_at_home(dt)
		return
	if not sim.events.is_empty() and _consume_entry(): enter_hall()
	var was := scroll
	scroll = 1000.0 + sim.dist
	if absf(scroll - was) > 3.0: scroll = 1000.0 + sim.dist
	lit = lerpf(lit, (smoothstep(0.06, 1.0, sim.light) if sim.boss < 0 else (maxf(0.85, sim.light) if sim.boss_def.id != "silence" else maxf(0.10, sim.light))) if sim.flare_on <= 0.0 else 1.0, minf(1.0, dt * (2.5 if sim.gust_t <= 0.0 else 9.0)))      # a third of the light still looks like night
	party = move_toward(party, 1.0 if sim.flare_on > 0.0 or sim.phase == "won" else 0.0, dt * 3.0)
	var g := RenderingServer
	g.global_shader_parameter_set("clock", clock)
	_mood(dt)
	g.global_shader_parameter_set("scroll", scroll)
	g.global_shader_parameter_set("beat", beat)
	g.global_shader_parameter_set("dance", sim.dance())
	g.global_shader_parameter_set("lit", lit)
	g.global_shader_parameter_set("party", party)
	g.global_shader_parameter_set("bend", bend)
	_protect_offer()
	_events()
	# Flush a final isolated hit even if no new shots arrive this frame.
	if sim.boss >= 0 and _boss_sum > 0.0 and clock - _boss_num >= 0.32:
		_boss_num = clock
		_boss_side = -_boss_side
		_num(sim.mx[sim.boss] + _boss_side * 2.0, 3.8, sim.mz[sim.boss] + 1.6, _boss_sum, 1, 0.62)
		_boss_sum = 0.0
	_draw_hall(dt)
	_draw_crowd(dt)
	_draw_hero(dt)
	_draw_shots(dt)
	_draw_boss(dt)
	_draw_things(dt)
	_lights(dt)
	_camera(dt)


## The light of a hall changes along the way, and turns hot when the music kicks in.
var _tone := Color.BLACK
var _dusk := Color.BLACK
var _away := Color.BLACK


func _mood(dt: float) -> void:
	var h: Dictionary = DB.hall[sim.hall_id]
	var last: int = h.lights.size() - 1
	var p := clampf(sim.dist / (sim.length * Sim.WALK), 0.0, 0.9999) * last
	var next := smoothstep(0.35, 0.65, p - int(p))
	var want := Color(h.lights[int(p)]).lerp(Color(h.lights[mini(last, int(p) + 1)]), next)
	var night := Color(h.nights[int(p)]).lerp(Color(h.nights[mini(last, int(p) + 1)]), next)
	if sim.phase == "rush" or (sim.boss >= 0 and sim.boss_mad):
		var hot := Color(h.get("rush", h.hot) if sim.dist < 420.0 else h.hot)
		want = want.lerp(hot, 0.50)
		night = night.lerp(hot.darkened(0.62), 0.6)
	var far_ := Color(h.fars[int(p)]).lerp(Color(h.fars[mini(last, int(p) + 1)]), next)
	var k := minf(1.0, dt * 1.8) if _tone != Color.BLACK else 1.0
	_away = _away.lerp(far_, k)
	RenderingServer.global_shader_parameter_set("hall_far", _away)
	_hall_mat.set_shader_parameter("grime", 0.34 + 0.56 * smoothstep(0.05, 0.9, sim.dist / (sim.length * Sim.WALK)))
	_tone = _tone.lerp(want, k)
	_dusk = _dusk.lerp(night, k)
	RenderingServer.global_shader_parameter_set("hall_light", _tone)
	RenderingServer.global_shader_parameter_set("hall_night", _dusk)


func _at_home(dt: float) -> void:
	var g := RenderingServer
	lit = 0.10 + 0.55 * _home.built / float(Tower.FLOORS)
	for q in [["clock", clock], ["scroll", 1000.0], ["beat", beat], ["dance", 0.8], ["lit", lit], ["party", 0.0], ["bend", Vector4.ZERO], ["lamp_a", Vector4.ZERO], ["lamp_b", Vector4.ZERO], ["lamp_c", Vector4.ZERO]]: g.global_shader_parameter_set(q[0], q[1])
	_home.draw(dt, beat, cam, _fov, calm)


var _cam_x := 0.0
var _jolt := 0.0
var _boss_sum := 0.0
var _boss_num := 0.0
var _boss_side := 1.0


func _camera(dt: float) -> void:
	var mode := 0.0
	if sim.phase == "rush": mode = 1.0
	elif sim.phase in ["boss", "won"]: mode = 2.0
	_cam_mode = lerpf(_cam_mode, mode, minf(1.0, dt * 1.3))
	shake = maxf(0.0, shake - dt * 2.8)
	_jolt = lerpf(_jolt, shake * shake * (0.0 if calm else 0.18), 1.0 - exp(-dt * 26.0))      # it swells in over three pictures, never from nothing to full in one
	var s := 0.0 if calm else _jolt
	_cam_x = lerpf(_cam_x, sim.x, 1.0 - exp(-dt * 11.0))      # it glides after him, however fast the thumb is
	var jolt := Vector3(sin(clock * 47.0), sin(clock * 39.0 + 1.0), 0.0) * s
	var r := clampf(_cam_mode, 0.0, 1.0)
	var b := clampf(_cam_mode - 1.0, 0.0, 1.0)
	var back := lerpf(lerpf(6.4, 6.9, r), 7.6, b)
	var up := lerpf(lerpf(5.6, 6.1, r), 4.9, b)
	var aim := lerpf(lerpf(0.35, 0.15, r), 2.2, b)
	cam.fov = _fov + (0.0 if calm else 3.0 * party) + 2.0 * r + 3.0 * b
	cam.position = Vector3(_cam_x * 0.62, up + (0.0 if calm else 0.03 * sin(beat * PI)), back) + jolt
	cam.look_at(Vector3(_cam_x * 0.50, aim, -7.0) + jolt * 0.6)
	if not calm: cam.rotate_object_local(Vector3.FORWARD, _lean * 0.012)


var _gun_on := 0.0
var _since := 9.0      ## seconds since the last shot
var _fire := 0.0      ## how long the gun has been going: it lights the floor around him


func _lights(dt: float) -> void:
	_kick = maxf(0.0, _kick - dt * 9.0)
	var muzzle := bent(Vector3(sim.x + 0.55, 1.5, -1.6))
	_fire = lerpf(_fire, 1.0 if _kick > 0.0 else 0.0, minf(1.0, dt * 4.0))
	_lamp[0] = Vector4(muzzle.x, muzzle.y, muzzle.z - 1.2 * _fire, 1.5 * _fire + _kick * 1.8)
	for i in [1, 2]: _lamp[i].w = maxf(0.0, _lamp[i].w - dt * (_lamp[i].w * 5.0 + 1.0))
	if sim.boss >= 0 and _lamp[2].w < 1.5:      # its furnace lights the floor between them
		var fire := bent(Vector3(sim.mx[sim.boss], 2.6, sim.mz[sim.boss] + 3.4))
		_lamp[2] = Vector4(fire.x, fire.y, fire.z, 1.5 + 0.25 * sin(clock * 9.0) * sin(clock * 5.3))
	elif sim.cap_i >= 0 and sim.mz[sim.cap_i] > -48.0 and _lamp[2].w < 1.8:      # the lesser boss walks in his own light
		var near_ := bent(Vector3(sim.mx[sim.cap_i], 3.6, sim.mz[sim.cap_i] + 2.6))
		_lamp[2] = Vector4(near_.x, near_.y, near_.z, 1.8 + 0.2 * sin(clock * 8.0))
	var g := RenderingServer
	# the pool on the floor stays lit while he keeps firing and only breathes with the shots: a big light must never flicker
	_since = 0.0 if _kick > 0.5 else _since + dt
	_gun_on = lerpf(_gun_on, 1.0 if _since < 0.45 else 0.0, 1.0 - exp(-dt * 6.0))
	g.global_shader_parameter_set("gun_light", _gun_on + 0.15 * _kick * _gun_on)
	g.global_shader_parameter_set("lamp_a", _lamp[0])
	g.global_shader_parameter_set("lamp_b", _lamp[1])
	g.global_shader_parameter_set("lamp_c", _lamp[2])
	g.global_shader_parameter_set("hero_at", Vector4(sim.x - _side, 0.0, 0.0, (0.62 if sim.boss < 0 else 1.15) + 0.3 * party + 0.05 * sin(clock * 7.0)))


func light_up(at: Vector3, power: float) -> void:
	power = minf(power, 3.2 if sim.boss < 0 else 2.2)
	if power < _lamp[_next_lamp].w: return
	_lamp[_next_lamp] = Vector4(at.x, at.y, at.z, power)
	_next_lamp = 3 - _next_lamp


## Lays the pieces that can be seen. How far the lamps burn follows the light you made.
func _draw_hall(dt: float) -> void:
	var before := lamps_on
	var want := sim.light * 9.6 + 0.4 if sim.gust_t <= 0.0 else -2.0      # blown out means every flame, the near ones too
	lamps_on = move_toward(lamps_on, want, dt * (5.0 if want > lamps_on else (3.0 if sim.gust_t <= 0.0 else 26.0)))
	if floorf(lamps_on) > floorf(before) and dt > 0.0: heard.emit("lamp", floorf(lamps_on))
	var k0 := int(floorf(sim.dist / Sim.PIECE)) - 1
	var n := {}
	var nf := {}
	for p in pieces: n[p] = 0; nf[p] = 0
	var doors := 0
	var last := Sim.BOSS_K
	for q in SHOWN:
		var k := k0 + q
		if k >= last: break
		var p := sim.course[k] if k >= 0 and k < sim.course.size() else "nave"
		var z := sim.dist - k * Sim.PIECE
		var far_ := q > 3
		var node: MultiMeshInstance3D = far_pieces[p] if far_ else pieces[p]
		var i: int = nf[p] if far_ else n[p]
		if far_: nf[p] = i + 1
		else: n[p] = i + 1
		node.multimesh.set_instance_transform(i, Transform3D(Basis(), Vector3(0, 0, z)))
		node.multimesh.set_instance_color(i, Color.WHITE)
		node.multimesh.set_instance_custom_data(i, Color(lamps_on, 1.0, 0, 0))      # the shader works out who burns, corner by corner
	var az := sim.dist - last * Sim.PIECE
	if az > -86.0:
		apse.visible = true
		apse.multimesh.visible_instance_count = 1
		apse.multimesh.set_instance_transform(0, Transform3D(Basis(), Vector3(0, 0, az)))
		apse.multimesh.set_instance_color(0, Color.WHITE)
		apse.multimesh.set_instance_custom_data(0, Color(1.0, 0, 0, 0))
		if doors < 1:
			portal.multimesh.set_instance_transform(doors, Transform3D(Basis(), Vector3(0, 0, az)))
			portal.multimesh.set_instance_color(doors, Color.WHITE)
			portal.multimesh.set_instance_custom_data(doors, Color(1, 0, 0, 0))
			doors += 1
	else: apse.visible = false
	for p in pieces:
		pieces[p].multimesh.visible_instance_count = n[p]
		pieces[p].visible = n[p] > 0
		far_pieces[p].multimesh.visible_instance_count = nf[p]
		far_pieces[p].visible = nf[p] > 0
	portal.multimesh.visible_instance_count = doors
	portal.visible = doors > 0
	# On resume, start one section behind the player (the camera trails them).
	# Fill the near floor immediately. Keep the far end within the debris rings
	# even in the dense final rush, so it cannot evict the floor underfoot.
	_littered = maxi(_littered, k0 - 1)
	while _littered < mini(k0 + 2, Sim.BOSS_K):
		_littered += 1
		_strew(_littered)
		_place_debris(_pile.size())
	if _pile.is_empty() and _littered < mini(k0 + 4, Sim.BOSS_K):
		_littered += 1
		_strew(_littered)
	_place_debris(mini(_pile.size(), 24))
	if k0 != _k0 or absf(lamps_on - _halo_for) > 0.08: _halos(k0)


func _place_debris(count: int) -> void:
	for q in count:
		var one: Array = _pile.pop_back()
		one[2].y = scroll
		one[3].z += sim.dist - one[4]
		if eased < 2 or one[0].y > 0.52: (litter if one[0].y > 0.52 else crumbs).add(one[0], one[1], one[2], one[3])      # the small ones have fewer sides


## Old bones, chips and dust of the fights before his.
func _strew(k: int) -> void:
	var far_ := clampf(k / float(Sim.BOSS_K), 0.0, 1.0)
	var own: int = BIT.get(DB.hall[sim.hall_id].small, 0)
	var hot: bool = absf(k * Sim.PIECE - 0.5 * (Sim.RUSH[0] + Sim.RUSH[1])) < 50.0 or k * Sim.PIECE > Sim.STRETCH - 30.0      # where the crowds are, the floor has seen the most
	var many := int((84.0 + 86.0 * smoothstep(0.10, 0.70, far_) + (70.0 if hot else 0.0)) * (1.0 + 0.08 * mini(sim.hall_no - 1, 5)))
	if eased > 0: many /= 2
	var heap := randf_range(-3.0, 3.0)
	for i in many:
		var side := randf()
		var px := randf_range(-3.6, 3.6)
		if side < 0.45: px = (3.6 - absf(randfn(0.0, 0.7))) * (1.0 if randf() < 0.5 else -1.0)      # swept against the walls
		elif side < 0.65: px = clampf(heap + randfn(0.0, 0.5), -3.5, 3.5)
		var big := randf()
		_pile.append([Vector3(clock - 5.0, 0.20 + (0.56 if hot else 0.50) * pow(big, 1.6), [0, 2, 8, own, own, 5][randi() % 6]), Vector3.ZERO,
			Vector3(randf_range(-40.0, 40.0), scroll, 0), Vector3(px, 0.06, sim.dist - k * Sim.PIECE - randf() * Sim.PIECE), sim.dist])
	if k < 1: return
	# heaps against the walls, higher the further in
	for h in (2 if randf() < 0.35 + 0.65 * far_ else 1):
		var wall := 1.0 if (k + h) % 2 == 0 else -1.0
		var mid := sim.dist - k * Sim.PIECE - randf() * Sim.PIECE
		var tall := randf_range(0.60, 0.85) + 0.35 * far_
		var long := randf_range(0.9, 1.3) + 0.5 * far_
		for i in int(30 + 16 * far_):
			var a := randf() * TAU
			var out := sqrt(randf())
			var side := absf(cos(a)) * out          # it leans on the wall
			_pile.append([Vector3(clock - 5.0, randf_range(0.42, 0.78) * (1.0 - 0.35 * out), [0, 0, 5, own, 0][randi() % 5]), Vector3.ZERO,
				Vector3(randf_range(-40.0, 40.0), scroll, 0.02 + tall * (1.0 - out)), Vector3(wall * (3.72 - side * (1.0 + 0.4 * far_)), 0.06, mid + sin(a) * out * long), sim.dist])


## Where a leaning wall carries something that hangs on it. The same sum as lean() in world.gdshader.
func _crook(w: Vector3) -> Vector3:
	var z := w.z - scroll
	var side := smoothstep(-4.0, 4.0, w.x)
	var y := maxf(0.0, w.y)
	var l := sin(z * 0.53) + 0.7 * sin(z * 1.13 + 1.0)
	var r := sin(z * 0.47 + 2.6) + 0.7 * sin(z * 1.21 + 4.0)
	var tl := sin(z * 0.71 + 0.8)
	var tr := sin(z * 0.63 + 3.9)
	return w + Vector3(-w.x * y * (0.018 + 0.014 * lerpf(l, r, side)), y * 0.035 * lerpf(tr, tl, side), y * 0.11 * lerpf(tl, tr, side))


func _halos(k0: int) -> void:
	_k0 = k0
	_halo_for = lamps_on
	var i := 0
	var mm := halo.multimesh
	for q in SHOWN:
		var k := k0 + q
		var p := "nave"
		if k >= Sim.BOSS_K:
			if k > Sim.BOSS_K: break
			p = "apse"
		elif k >= 0: p = sim.course[k]
		var burn := smoothstep(0.0, 1.0, lamps_on - q + 1.6) if p != "apse" else 1.0
		var lamps: Array = (apse if p == "apse" else pieces[p]).get_meta("lamps")
		for l in lamps:
			if l[3] < 0.4 and q > 5: continue
			if burn < 0.03 or i >= 200: continue
			var at := _crook(Vector3(l[0], l[1], l[2] + sim.dist - k * Sim.PIECE))
			mm.set_instance_transform(i, Transform3D(Basis(Vector3((3.4 if l[3] > 1.0 else 1.6) * (1.5 if l[3] > 3.0 else 1.0), 0, burn * (0.95 if l[3] > 1.0 else 0.75)), Vector3(0, 0.01, 0), Vector3(scroll, 0, 0.01)), at))
			i += 1
	while i < 200:
		mm.set_instance_transform(i, Transform3D(Basis(Vector3(0.01, 0, 0), Vector3(0, 0.01, 0), Vector3(scroll, 0, 0.01)), Vector3(0, -40, 0)))
		i += 1
	if not halo.has_meta("dust"):
		halo.set_meta("dust", true)
		for j in range(200, 260):
			mm.set_instance_transform(j, Transform3D(Basis(Vector3(randf_range(0.05, 0.12), 1, 1.0), Vector3(0, 0.01, 0), Vector3(randf(), 0, 0.01)), Vector3(randf_range(-6, 6), randf() * 8.0, -randf() * 38.0)))


var leaning := 0.0
const BLOW := 0.60      ## how far into its move an attack lands
const DANCES := ["sway", "star", "sway", "pull", "sway", "bang", "sway", "stomp"]
const NONE := Color(1, 1, 1, 0)
const STRIDE := 0.86       ## floor covered in one walk cycle, for a body one unit tall


var _fan_space := 1.0


func _draw_crowd(dt: float) -> void:
	var front := -10.0
	var hn := 0
	_shadow(0, sim.x - _side, -0.14, 2.5)
	# a small dark spot under each boot while it stands
	for k in 2:
		var foot := hero.foot(k)
		_shadow(1 + k, foot.x, foot.z, 0.95 * smoothstep(0.34, 0.14, foot.y))
	var dark := KEEPER_SHADOWS
	var dn := sim.dance()
	# once the music kicks in, the whole hall does the same move and changes it every four bars
	var group_move: String = DANCES[posmod(int(floorf(beat / 16.0)), 8)]
	var held := _held()
	var rushing := sim.phase == "rush"
	var flourish := _show > 0.0 and dn > 0.3
	# the whole hall leans with the move it does: at the ends of a sway on the beat, at the top of a jump between two
	var want: float = cos(beat * PI)
	if group_move in ["star", "bang"]: want = sin(beat * PI)
	elif group_move == "stomp": want = cos((beat - 1.5) * PI * 0.5)
	want = signf(want) * pow(absf(want), 0.65)
	leaning = want if dt <= 0.0 else lerpf(leaning, want, clampf(fposmod(beat, 16.0) / 0.8, 0.05, 1.0))      # flows into the next move
	RenderingServer.global_shader_parameter_set("crowd_lean", leaning)
	_heads()
	_boxes(dt)
	Crowd.hero_x = sim.x - _side * 0.5
	Crowd.full = 9.0 * smoothstep(55.0, 150.0, float(sim.n)) + 2.0 * smoothstep(150.0, 260.0, float(sim.n))
	# These packed arrays stay read-only until the next simulation step.
	# Read them once per frame instead of looking them up for each body.
	var positions := sim.mx
	var depths := sim.mz
	var radii := sim.mr
	var seeds := sim.mseed
	var types := sim.mk
	var ages := sim.mage
	var states := sim.ms
	var stuns := sim.mstun
	var timers := sim.mt
	var ids := sim.mid
	var rot := sim.mrott
	var burn := sim.mburnt
	var hits := sim.mhit
	var captain := sim.cap_i
	var boss_index := sim.boss
	var distance := sim.dist
	var player_x := sim.x
	var hit_light := lerpf(0.98, 0.55, _thick)
	for i in sim.n:
		var kind := types[i]
		var kd: Array = kinds[kind]
		var tall: float = kd[2]
		var radius := radii[i]
		var seed_ := seeds[i]
		var pz := depths[i]
		var px := positions[i]
		if pz < 0.0: front = maxf(front, pz + radius)
		if eased < 3 or tall > 1.6 or i == boss_index:
			_shadow(dark, px, pz, radius * 2.7 if i != boss_index else 7.4 + 2.5 * radius)
			dark += 1
		if i == boss_index: continue
		var leave := smoothstep(0.9, 1.9, pz) if tall > 1.6 else smoothstep(0.9, 2.1, pz)      # what got past him sinks away, so nothing big covers the buttons
		if tall <= 1.6 and pz > -0.2: leave = maxf(leave, smoothstep(-0.2, 0.9, pz) * smoothstep(1.7, 1.1, absf(px - player_x)))      # right beside him they go under at once, so they never cover him
		if leave > 0.95: continue
		var c: Crowd = kd[0] if kd[0] != null else _crowd(kind)
		var clips: Dictionary = c.model.clip
		var st := states[i]
		var id := "walk"
		var q := 0.0
		var one := false
		var legs_ := 0.0
		var into := 0.0      # how far it has gone from walking to dancing. Not all at once: it spreads through the crowd
		var big := 2.1 if i == captain else _body_scale(kind, tall, radius, seed_)
		if i == captain and sim.cap_wind > 0.0:      # it winds up and comes down with the mark
			id = "lunge"; q = 1.0 - sim.cap_wind; one = true
		elif i == captain and ages[i] < 1.3:
			id = "stun" if ages[i] < 0.62 else "lunge"; q = clampf(1.3 - ages[i], 0.0, 0.68) * 1.2; one = true
		elif ages[i] < 0.6:
			id = "rise"; q = ages[i] / 0.6; one = true
		elif stuns[i] > 0.0: id = "stun"
		elif st == Sim.S_CHARGE and timers[i] > 0.0:
			id = "lunge"; q = 0.42 * (1.0 - timers[i] / 0.55); one = true
		elif st == Sim.S_WALK and pz > -radius - 3.1 and pz < 0.4 and absf(px - player_x) < radius + 0.9:
			# the blow lands in the picture in which it reaches him and he is hurt, not before
			var gap := -radius - 0.45 - pz
			id = "lunge"; q = BLOW * (1.0 - gap / 2.65) if gap > 0.0 else minf(1.0, BLOW - gap * 0.32); one = true
		elif st == Sim.S_HIDE and clips.has("hide"): id = "hide"
		elif c.can_run and (st == Sim.S_CHARGE or timers[i] > 0.6 and DB.monsters[kind].get("act", "") == "dash"): id = "run"
		var move := group_move
		if not one and id == "walk" and st == Sim.S_WALK:
			# Only nearby walkers join the flourish. Neither the next row nor
			# a stunned or charging monster should inherit this one's move.
			if flourish and kd[4] and pz > -15.0 and clips.has("star"):
				move = "star"
				into = 1.0
			else:
				into = smoothstep(0.0, 0.35, dn - 0.65 * seed_)
			if into >= 1.0: id = move
		if c.healer and id not in ["stun", "rise", "die"]:
			id = "mend"
			into = 0.0
		var cl: Array = clips[id]
		var f0 := 0
		var f1 := 0
		var t := 0.0
		if one:
			var f: float = clampf(q, 0.0, 1.0) * (cl[1] - 1)
			f0 = cl[0] + int(f)
			f1 = cl[0] + mini(int(f) + 1, cl[1] - 1)
			t = f - int(f)
		else:
			# feet follow the floor, dances follow the music
			var step_length := c.run_stride if id == "run" else c.stride
			var b := (distance - pz) / (step_length * tall * big) + seed_ * 7.0
			var walking := id == "walk" or id == "run"
			if into > 0.0 and not walking:      # his legs run on while the rest of him dances, in longer strides the faster he comes
				var wl: Array = clips.walk
				legs_ = 1.0 + wl[0] + fposmod(-b * (0.72 if rushing else 1.0), 1.0) * wl[1] + (10000.0 if rushing else 0.0)
			b = -b if walking else (held if id == "star" else beat) / cl[3]
			var f: float = fposmod(b, 1.0) * cl[1]
			f0 = cl[0] + int(f)
			f1 = cl[0] + (int(f) + 1) % int(cl[1])
			t = f - int(f)
			if into > 0.0 and into < 1.0:
				var dl: Array = clips[move]
				f0 = f0 if t < 0.5 else f1
				f1 = dl[0] + int(fposmod((held if move == "star" else beat) / dl[3], 1.0) * dl[1])
				t = into
		if pz > -17.0:      # near enough to see a cut: each change of move flows out of the pose it stood in
			var key: int = ids[i]
			var now := f0 if t < 0.5 else f1
			var w: Array = _stood.get(key, NOBODY)
			if w.is_empty():
				w = [clock, into, 0, 1.0, id, now, now, -9.0]
				_stood[key] = w
			elif w[4] != id:
				w[7] = -9.0 if w[4] == "walk" and id == move and w[1] > 0.9 else clock      # walking into the dance has its own blend
				w[6] = w[5]
				w[4] = id
			w[0] = clock; w[1] = into; w[3] = big; w[5] = now
			var over: float = clock - w[7]
			if over < 0.20:
				over /= 0.20 if id == move else 0.13
				if over < 1.0:
					f0 = w[6]; f1 = now
					t = smoothstep(0.0, 1.0, over)
		var status := 2.0 if rot[i] > 0.0 else (1.0 if burn[i] > 0.0 else 0.0)
		var up := 0.0
		if i == captain and ages[i] < 0.62:      # it falls out of the dark
			up = 15.0 * (1.0 - pow(ages[i] / 0.62, 2.0))
		up -= leave * tall * big * 1.1      # he sinks through the floor, he does not shrink
		c.add(px, up, pz, big, 0.0, f0, f1, t, clampf(hits[i], 0.0, 1.0) * hit_light + status * 2.0, kd[1], legs_)
		# doors wear a bar until they are broken open
		if tall >= 1.7 and hn < 5 and pz > -14.0 and pz < -1.5 and sim.mhp[i] > 0.0 and st == Sim.S_SHIELD and i != captain:
			var h := hn * 16
			hn += 1
			_hbuf[h] = 0.46
			_hbuf[h + 3] = px
			_hbuf[h + 7] = tall * (0.88 if tall > 3.0 else 1.08) + 0.25
			_hbuf[h + 11] = pz
			_hbuf[h + 5] = 1.0; _hbuf[h + 10] = 1.0
			_hbuf[h + 12] = clampf(sim.mshield[i] / 60.0, 0.05, 1.0) if st == Sim.S_SHIELD else clampf(sim.mhp[i] / sim.mmax[i], 0.0, 1.0)
			_hbuf[h + 13] = 1.0 if st == Sim.S_SHIELD else 0.0
	# the ones that are still falling over
	var i := _dead.size() - 1
	while i >= 0:
		var d: Array = _dead[i]
		d[3] += dt / d[6]
		if d[3] >= 1.0: _dead.remove_at(i)
		else:
			var kd: Array = kinds[d[2]]
			if kd[0] == null: _crowd(d[2])
			var cl: Array = kd[0].model.clip.die
			var f: float = d[3] * (cl[1] - 1)
			var g0: int = cl[0] + int(f)
			var g1: int = cl[0] + mini(int(f) + 1, cl[1] - 1)
			var gt := f - int(f)
			var since: float = d[3] * d[6] / 0.10
			if d[8] >= 0 and since < 1.0:
				g0 = d[8]
				gt = smoothstep(0.0, 1.0, since)
			kd[0].add(d[0], 0.0, d[1] + scroll - d[4], d[7], d[5] * smoothstep(0.0, 0.35, d[3]), g0, g1, gt, maxf(0.0, 0.9 - d[3] * 4.0) + (8.0 if d[1] + scroll - d[4] > -1.8 else 0.0), kd[1])
		i -= 1
	if _stood.size() > sim.n + 120:      # the ones that are gone
		for k in _stood.keys():
			if _stood[k][0] < clock - 0.5: _stood.erase(k)
	for c in crowds.values(): c.done()
	if _land > 0.0:
		_land -= dt
		if _land <= 0.0 and sim.cap_i >= 0:
			var at := Vector3(sim.mx[sim.cap_i], 0.2, sim.mz[sim.cap_i])
			shake = 1.0
			ring(at, 9.0, 0, 0.7)
			ring(at, 5.0, 1, 0.5)
			scatter(at + Vector3(0, 0.4, 0), 26, 0.5, 4)
			for q in 4: burst(at + Vector3(randf_range(-1.6, 1.6), 0.3, 0.6), 2.4, q % 2, 0.4)
			light_up(at + Vector3(0, 2, 0), 7.0)
			heard.emit("slam", 1.0)
	shade.multimesh.buffer = _shbuf
	shade.multimesh.visible_instance_count = dark
	health.visible = hn > 0
	if hn > 0:
		health.multimesh.buffer = _hbuf
		health.multimesh.visible_instance_count = hn
	# Close targets need the round in its actual hit lane immediately.
	_fan_space = smoothstep(2.0, 5.0, -front)


## The star jump, one a beat: arms fly up at once, stay up most of the beat, and drop just before the next.
func _held() -> float:
	var q := fposmod(beat, 1.0)
	return posmod(int(floorf(beat)), 2) + 0.56 * smoothstep(0.0, 0.2, q) + 0.44 * smoothstep(0.82, 1.0, q)


func _size(i: int) -> float:
	if i == sim.cap_i: return 2.1
	var k := sim.mk[i]
	return _body_scale(k, kinds[k][2], sim.mr[i], sim.mseed[i])


func _body_scale(kind: int, h: float, radius: float, seed_: float) -> float:
	if kind == _thin_kind: return 1.2
	var own := _base_radius[kind]
	return (1.34 if h < 1.6 else (0.8 if h > 3.0 else 1.0)) * (0.90 + 0.17 * fposmod(seed_ * 7.3, 1.0)) * (0.7 if radius < own * 0.8 else (1.5 if radius > own * 1.3 else 1.0))


## Every one at the head of its lane, and every big one, wears what is left of its health over its head.
## What a carrier has hangs over its head in its own color: a box with a sign, and what it gives in words.
var _box: Array = []
var _gifts: Array = []     ## on their way to him: [from, what, seconds]
const SIGNS := {"g_health": 0, "g_armor": 1, "g_damage": 2, "g_rate": 3, "g_bell": 4}


func _boxes(dt: float) -> void:
	var need := []
	var shut := -99.0      # nothing is written above a banner he has not walked through yet
	for g in sim.gates:
		if not g.used and g.z > -46.0: shut = maxf(shut, g.z)
	var types := sim.mk
	var depths := sim.mz
	var healths := sim.mhp
	var cutoff := shut if shut > -24.0 or shut < -90.0 else -24.0
	for i in sim.n:
		var gift := _gifts_by_kind[types[i]]
		if gift.is_empty(): continue
		var z := depths[i]
		if healths[i] > 0.0 and z < 0.6 and z > -46.0 and z > cutoff:
			need.append([Vector3(sim.mx[i], kinds[types[i]][2] * _size(i) * 0.30, z + 0.7), gift, 1.0])
	need.sort_custom(func(a, b): return a[0].z > b[0].z)
	var q := _gifts.size() - 1
	while q >= 0:
		var g: Array = _gifts[q]
		g[2] += dt * 2.2
		if g[2] >= 1.0: _gifts.remove_at(q)
		else: need.append([(g[0] as Vector3).lerp(Vector3(sim.x + Sim.BODY, 1.4, 0.0), g[2] * g[2]) + Vector3(0, 1.6 * sin(g[2] * PI), 0), g[1], 1.0 - 0.5 * g[2]])
		q -= 1
	while _box.size() < mini(8, need.size()):
		var s := Sprite3D.new()
		s.texture = preload("res://textures/carry.png")
		s.hframes = 5
		s.pixel_size = 0.0072
		s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		s.shaded = false
		s.no_depth_test = true
		s.render_priority = 5
		s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		var t := _word("", 60, 0.0, 0.0)
		t.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		t.no_depth_test = true
		t.autowrap_mode = TextServer.AUTOWRAP_OFF
		s.add_child(t)
		add_child(s)
		_box.append(s)
	var first := Rect2()
	var first_unit := 1.0
	for i in _box.size():
		var s: Sprite3D = _box[i]
		s.visible = i < need.size() and not titled and sim.phase != "dead" and (i < 1 or need[i][2] < 1.0 or i == 1 and (need[0][0].z - need[1][0].z > 15.0 or absf(need[0][0].x - need[1][0].x) > 2.2))      # the next two are enough to choose between
		if not s.visible: continue
		var at: Vector3 = need[i][0]
		var far := 0.36 + 0.022 * maxf(0.0, -at.z + 1.0)      # far ones stay big enough to read
		s.position = at + Vector3(0, 0.04 * sin(clock * 4.0 + i) , 0)
		s.scale = Vector3.ONE * far * float(need[i][2])
		s.modulate.a = smoothstep(-30.0, -20.0, at.z)      # from afar you know him by what he carries
		s.frame = SIGNS[need[i][1]]
		var t: Label3D = s.get_child(0)
		var g: Dictionary = DB.gem[need[i][1]]
		t.visible = need[i][2] >= 1.0 and at.z > -22.0
		if not t.visible: continue
		var gift_info := gem_info(g.id, sim.gem_values(g.id))
		var reward: String = gift_info.title
		if g.id == "g_armor" and gift_info.text != "":
			reward = gift_info.sign[0] + " arm " + gift_info.text.replace("damage", "dmg")
		if t.text != reward:
			t.text = reward
			t.set_meta("width", t.font.get_string_size(t.text, HORIZONTAL_ALIGNMENT_LEFT, -1, t.font_size).x)
		t.modulate = Color(g.color).lightened(0.45)
		# Keep the reward legible at range. Work in viewport pixels, then
		# convert back to the local coordinates of the moving icon.
		var pos := cam.unproject_position(s.position)
		var wide := cam.unproject_position(s.position + Vector3.RIGHT).x - pos.x
		var unit := maxf(1.0, wide * s.scale.x)
		var screen := get_viewport().get_visible_rect().size.x
		var font_px := clampf(14.0 * screen / 390.0, 12.0, 26.0)
		t.pixel_size = font_px / (unit * t.font_size)
		var room := float(t.get_meta("width")) * t.pixel_size * unit * 0.5 + 4.0
		var left := 36.0 * screen / 390.0
		var right := screen - 4.0
		var center := clampf(pos.x, left + room, right - room)
		var drop := 0.70 * unit + font_px * 0.55
		var bounds := Rect2(center - room, pos.y + drop - font_px * 0.6, 2.0 * room, font_px * 1.2)
		if i == 0:
			first = bounds
			first_unit = unit
		elif first.intersects(bounds):
			# Share the gap between two neighboring carriers, respecting both walls.
			var a := first.size.x * 0.5
			var direction := 1.0 if center >= first.get_center().x else -1.0
			var seam := (first.get_center().x + center + direction * (a - room)) * 0.5
			seam = clampf(seam, left + (first.size.x if direction > 0 else bounds.size.x), right - (bounds.size.x if direction > 0 else first.size.x))
			var other: Label3D = _box[0].get_child(0)
			other.position.x += (seam - direction * a - first.get_center().x) / first_unit
			center = seam + direction * room
		t.position = Vector3((center - pos.x) / unit, -drop / unit, 0)


var tags: MultiMeshInstance3D
var _tbuf := PackedFloat32Array()
const TAGS := 40


func _heads() -> void:
	if tags == null:
		tags = MultiMeshInstance3D.new()
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = _quad()
		mm.instance_count = TAGS
		tags.multimesh = mm
		var mat := ShaderMaterial.new()
		mat.shader = preload("res://view/number.gdshader")
		mat.set_shader_parameter("digits", preload("res://textures/digits.png"))
		mat.render_priority = 5
		tags.material_override = mat
		tags.custom_aabb = AABB(Vector3(-30, -10, -70), Vector3(60, 40, 90))
		add_child(tags)
		_tbuf.resize(TAGS * 16)
		_tbuf.fill(0.0)
	var pick := []
	var depths := sim.mz
	var positions := sim.mx
	var states := sim.ms
	var types := sim.mk
	var healths := sim.mhp
	var ages := sim.mage
	var boss_index := sim.boss
	var captain := sim.cap_i
	var sparse := boss_index < 0 and sim.n < 16
	var limit := -40.0 if sparse else (-34.0 if sim.n < 45 else -17.0)
	var front := -0.8 if sparse else -1.6
	var first := PackedInt32Array()
	if not sparse:
		first.resize(9)
		first.fill(-1)
	for i in sim.n:
		var z := depths[i]
		if z < limit or z > front or i == boss_index or i == captain or states[i] == Sim.S_SHIELD or healths[i] <= 0.0 or ages[i] < 0.6: continue
		if sparse:
			if z > limit and z < front: pick.append(i)
		elif kinds[types[i]][2] > 1.6: pick.append(i)
		else:
			var l := clampi(roundi(positions[i] / Sim.COL) + 4, 0, 8)
			if first[l] < 0 or z > depths[first[l]]: first[l] = i
	if boss_index >= 0:
		# Keep the boss silhouette clear. Only label nearby threats and the thin gardener.
		for i in first:
			if i >= 0: pick.append(i)
		var thin: int = DB.kind["thin"]
		pick = pick.filter(func(i): return depths[i] > -12.0 or types[i] == thin)
		pick.sort_custom(func(a, b): return depths[a] > depths[b])
	elif not sparse:
		pick.sort_custom(func(a, b): return depths[a] > depths[b])
		pick = pick.slice(0, 5)
		var near_ := []
		for i in first:
			if i >= 0 and depths[i] > -24.0: near_.append(i)
		near_.sort_custom(func(a, b): return depths[a] > depths[b])
		pick.append_array(near_.slice(0, 8 - pick.size()))
	# Compare against positions already written. Only visible labels can
	# occlude a later one, and the boss has room for just three.
	var cap := 3 if boss_index >= 0 else TAGS
	var m := 0
	for i in pick:
		var z := depths[i]
		var x := positions[i]
		var h: float = kinds[types[i]][2]
		var y := h * (0.92 if h > 3.0 else 1.05) + 0.42
		if _on_words(y, z): continue
		var width := 0.7 + 0.02 * absf(z)
		var depth := 0.9 + 0.05 * absf(z)
		var overlaps := false
		for j in m:
			if absf(x - _tbuf[j * 16 + 3]) < width and absf(z - _tbuf[j * 16 + 11]) < depth:
				overlaps = true
				break
		if overlaps: continue
		var o := m * 16
		var big := h > 1.6
		var s := 0.50 if big else 0.36
		_tbuf[o] = s; _tbuf[o + 3] = x
		_tbuf[o + 5] = s; _tbuf[o + 7] = y
		_tbuf[o + 10] = 1.0; _tbuf[o + 11] = z
		_letters(_tbuf, o + 12, maxf(1.0, ceilf(healths[i])), 6 if not big else 7)
		m += 1
		if m == cap: break
	tags.visible = m > 0 and sim.phase != "dead"
	if m > 0:
		tags.multimesh.buffer = _tbuf
		tags.multimesh.visible_instance_count = m


# Update before consuming hits, including the first frame after a reload.
func _protect_offer() -> void:
	var z := -99.0
	for g in sim.gates:
		if not g.used and g.z > -56.0: z = maxf(z, g.z)
	if z != _wall_z:
		_wall_z = z
		pops.material_override.set_shader_parameter("banner", Vector3(z, HALL_W, TALL + CLEARANCE))


func _on_words(y: float, z: float) -> bool:
	if _wall_z < -56.0: return false
	if z <= _wall_z: return true
	var c := cam.position
	var h := c.y + (bent(Vector3(0, y, z)).y - c.y) * (_wall_z - c.z) / minf(-0.5, z - c.z)
	h -= bent(Vector3(0, 0, _wall_z)).y
	return h > -0.7 and h < TALL + CLEARANCE + 0.7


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
		if q < 100 and unit == 11:      # 1300 reads better than 1.3K in the middle of a fight
			q *= 10
			a = q / 100; b = q / 10 % 10; c = q % 10; d = 0
			many = 4
		elif q < 100:
			a = q / 10; b = unit
			many = 2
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


var _thick := 0.0
var _drawn := 0
var _few := 1.0
var _slim := 1.0           ## how small the shaped shots are drawn, so together they never cover more than a part of the floor
var _show := 0.0           ## seconds left of the big dance after a perfect bell or a blaze


## The shape a pick gives the shots, and how much wider and longer that makes them. The newest one shows in the straight shots, the one before it in those to the side.
const SHAPES := {"drill": 1, "ahead": 1, "bore": 2, "loaded": 2, "cannon": 3, "halo": 4, "burn": 5, "hot": 5, "arc": 6, "marks": 7, "glass": 8, "rot": 9, "triple": 10}
const WIDER: Array[float] = [1.0, 0.95, 1.55, 1.75, 1.45, 1.5, 1.6, 2.0, 1.45, 1.5, 1.05, 0.95]
const LONGER: Array[float] = [1.0, 1.6, 2.0, 2.5, 1.15, 1.75, 1.6, 1.5, 1.35, 1.5, 0.95, 0.85]
var _shape_a := 0
const SAFE_Y := 6.3      ## the middle of the open safe


## The Paymaster's door stands open: now every shot counts.
# Aim at the front of the collision volume, including during a lunge.
# Keep the open safe transition continuous as the door swings.
func _boss_target_y() -> float:
	var chest := float(sim.boss_def.height) * BIG * 0.55
	if sim.boss_def.id == "paymaster":
		return lerpf(chest, SAFE_Y, smoothstep(0.0, 1.0, sim.door))
	return chest


func _safe_open() -> bool:
	return sim.boss >= 0 and sim.boss_def.id == "paymaster" and sim.door > 0.5


var _shape_b := 0


func _look_at_shapes() -> void:
	var got := []
	for e in sim.evolved:
		for k in DB.evolve[e].get("needs", []):
			if SHAPES.has(k): got.append(SHAPES[k])
	for k in sim.runes:
		if SHAPES.has(k): got.append(SHAPES[k])
	_shape_a = got[-1] if got.size() > 0 else 0
	_shape_b = 0 if sim.runes.has("side") or sim.runes.has("fbarrels") else _shape_a      # the ones to the side stay plain glowing bolts
	for q in got:
		if q != _shape_a: _shape_b = q


const DYES := [["burn", 1], ["rot", 2], ["arc", 3], ["marks", 4], ["glass", 5]]


func _draw_shots(dt: float) -> void:
	var m := sim.sn
	var slots := sim.shot_slot
	var serials := sim.shot_serial
	var style := float(["chain", "rapid", "fan", "heavy", "lens"].find(gun_kind))
	var dye_a := 0
	var dye_b := 0
	for q in DYES:      # what he picked shows in the color of his shots. The straight ones wear the first, the ones to the side the second
		if sim.runes.has(q[0]):
			if dye_a == 0: dye_a = q[1]
			else: dye_b = q[1]
	if dye_b == 0: dye_b = dye_a
	# Adapt to this volley in elapsed game time. A pause redraw must not
	# change the size or brightness of the frozen projectiles.
	var blend := 1.0 - pow(0.9, dt * 60.0)
	var weights := sim.sw
	var lanes := sim.sln
	var depths := sim.sz
	var speed: float = sim.S.shot_v
	var boosted := sim.surge_t > 0.0
	var fighting := sim.boss >= 0
	var boss_x := sim.mx[sim.boss] if fighting else 0.0
	var boss_width := sim.mr[sim.boss] if fighting else 0.0
	var front := sim.mz[sim.boss] + boss_width if fighting else 0.0
	var aim_y := _boss_target_y() if fighting else 0.0
	_drawn = 0
	for i in m:
		if weights[i] > 0.0: _drawn += 1
	# Reuse both surfaces and their materials. Hysteresis avoids toggling
	# mesh detail with every burst as rounds hit a crowd.
	if _drawn >= 80 and shots.multimesh.mesh != _dense_round:
		shots.multimesh.mesh = _dense_round
	elif _drawn <= 48 and shots.multimesh.mesh != _detail_round:
		shots.multimesh.mesh = _detail_round
	_few = lerpf(_few, 1.0 - smoothstep(6.0, 26.0, float(_drawn)), blend)
	var few := _few
	var lone := lerpf(0.50, 1.75, few) * (1.0 - 0.28 * smoothstep(4.0, 12.0, float(_drawn)) if fighting else 1.0)
	_shell.set_shader_parameter("few", few)
	_wake.set_shader_parameter("few", few)      # a single shot is a fat bright bolt, a stream of them is made of slim dashes
	var covered := 0.0
	var rate_ := maxf(1.0, sim.fire_rate())
	var bursts := 1 + int(sim.stat("burst"))
	var grouped := bursts > 1 and sim.burst_groups(sim.volley_rate(), sim.side_pairs(), bursts) > 1
	var apart: float = lerpf(0.36, 0.48, few) * speed / (rate_ / ceilf(rate_ / Sim.LINES))      # more dark between two dashes than they are long
	var out := 0
	for i in m:
		var many := weights[i]
		if many <= 0.0: continue
		var b := out * 16
		out += 1
		var px := sim.sx[i]
		var depth := depths[i]
		var lane := lanes[i]
		var giant := sim.sk[i] == Sim.HIT_GIANT
		var r := sim.sr[i]
		var weight_scale := 1.0
		if many != 1.0: weight_scale = minf(1.75 - 0.5 * few, 1.0 + 0.22 * log(many) / log(2.0))
		_sbuf[b] = (0.30 + r * 1.15) * lone * weight_scale * smoothstep(Sim.REACH - 0.5, Sim.REACH + 4.0, depth + (8.0 if fighting else 0.0))                 # width
		_sbuf[b + 1] = 2.7 + r * 1.6               # length
		var slot := slots[i]
		if _launch_id[slot] != serials[slot]:
			_launch_id[slot] = serials[slot]
			_launch[slot] = Vector3(_barrel.y, _barrel.z, _fan_space)
			var profile := 2 if giant and _shape_a != 3 else (_shape_a if lane == 0.0 else _shape_b)
			if lane != 0.0 and profile == 0: profile = 11
			var paint := style + 8.0 * (dye_a if lane == 0.0 else dye_b) + 64.0 * profile
			# Two ticks between burst rounds. Keep each shell shorter than the gap.
			_finish[slot] = Vector3(paint, 1.0 if boosted else 0.0, speed / 30.0 if grouped else 0.0)
		var finish := _finish[slot]
		var shape := int(finish.x / 64.0)
		if shape > 0:
			_sbuf[b] *= WIDER[shape]
			_sbuf[b + 1] *= LONGER[shape]
			covered += minf(1.35, _sbuf[b]) * _sbuf[b + 1]
		if lane != 0.0: _sbuf[b] *= 0.85 * smoothstep(-0.5, -1.7, depth)
		_sbuf[b + 2] = sim.svx[i] / speed
		_sbuf[b + 3] = px + sim.slx[i]      # out of the barrel and straight up the hall
		_sbuf[b + 4] = lane      # signed distance from the firing lane at launch
		_sbuf[b + 5] = sim.main_lane[i]
		# A closing crowd can force a shot into its lane early. Killing the
		# nearest enemy must never pull that round back toward the gun.
		var launch := _launch[slot]
		if _fan_space < launch.z:
			launch.z = _fan_space
			_launch[slot] = launch
		_sbuf[b + 6] = launch.z
		# Recoil and dodges only affect new rounds.
		var from := Vector3(0, launch.x, launch.y)
		var progress := clampf((from.z - depth) / (16.0 + from.z), 0.0, 1.0)
		var height := lerpf(from.y, 0.85, progress * progress * (3.0 - 2.0 * progress))
		var slope := (0.85 - from.y) * 6.0 * progress * (1.0 - progress) / (16.0 + from.z)
		if fighting:
			# Blend the adjacent misses so a sidestep cannot snap a lane
			# from the floor to the chest. All colliding lanes get full lift.
			var lift := 1.0 - smoothstep(0.0, 0.85, absf(px - boss_x) - boss_width - r)
			var rise := aim_y - from.y
			var distance := maxf(0.1, from.z - front - r)
			var travel := clampf(from.z - depth, 0.0, distance)
			height = lerpf(height, from.y + rise * travel / distance, lift)
			slope = lerpf(slope, rise / distance if travel < distance else 0.0, lift)
		_sbuf[b + 7] = height
		_sbuf[b + 8] = slope
		_sbuf[b + 9] = finish.z
		_sbuf[b + 10] = 1.0
		_sbuf[b + 11] = minf(depth, from.z)
		_sbuf[b + 12] = 1.0 if giant else 0.0
		_sbuf[b + 13] = finish.y
		_sbuf[b + 14] = finish.x
		_sbuf[b + 15] = maxf(0.0, from.z - depth)
	_slim = lerpf(_slim, clampf(sqrt(85.0 / maxf(1.0, covered)), 0.50, 1.0), 1.0 - pow(0.88, dt * 60.0))
	shots.visible = out > 0
	var area := 0.0
	for i in out:
		var b := i * 16
		if _sbuf[b + 14] >= 64.0:
			_sbuf[b] *= _slim
			_sbuf[b + 1] *= _slim
			if _sbuf[b] > 1.0:
				_sbuf[b + 1] /= _sbuf[b]
				_sbuf[b] = 1.0
		_sbuf[b + 1] = clampf(_sbuf[b + 1], 0.5, maxf(0.6, apart))
		area += _sbuf[b] * _sbuf[b + 1]
	_thick = lerpf(_thick, smoothstep(50.0, 260.0, area), blend)
	var brightness := lerpf(1.0, 0.18, _thick) * (0.38 if _show > 0.0 else 1.0)
	_shell.set_shader_parameter("dim", brightness)
	_wake.set_shader_parameter("dim", brightness)
	if out > 0:
		shots.multimesh.buffer = _sbuf
		shots.multimesh.visible_instance_count = out


## The gun wears what you picked: evolved runes first, then whatever you have most of.
func look_at_build() -> void:
	var want: String = DB.keeper[sim.keeper].gun
	_dress(sim.keeper)
	hero.body_mat.set_shader_parameter("coat", Color(DB.keeper[sim.keeper].coat) if _body != sim.keeper else Color(1, 1, 1, 0))
	var best := 0
	for q in [["fan", ["side", "triple"]], ["rapid", ["crank", "wild"]], ["heavy", ["heavy", "bore", "fourth", "cannon"]], ["lens", ["ahead", "drill", "arc"]]]:
		var have := 0
		for r in q[1]: have += sim.runes.get(r, 0)
		if have > best:
			best = have
			want = q[0]
	for e in sim.evolved: want = DB.evolve[e].gun
	var all := 0
	for r in sim.runes.values(): all += r
	_look_at_shapes()
	gun_size = 1.22 + 0.06 * minf(8.0, all) + 0.12 * sim.evolved.size()
	if want != gun_kind: set_gun(want)


var _body := "bellkeeper"


## Every keeper who has a body of his own wears it: res://models/<keeper id>.glb
func _dress(id: String) -> void:
	var b := id if ResourceLoader.exists("res://models/%s.glb" % id) else "bellkeeper"
	if b == _body: return
	_body = b
	hero.hide()
	hero.queue_free()
	hero = Keeper.new()
	add_child(hero)
	hero.setup(b, "gun_" + gun_kind)


func set_gun(k: String) -> void:
	gun_kind = k
	hero.arm("gun_" + k)


const BUILD := {"glazier": Vector3(0.84, 1.10, 0.86), "sexton": Vector3(1.13, 0.93, 1.10), "cantor": Vector3(0.96, 1.06, 0.96)}      ## not everyone is built like the Bellkeeper


var _barrel := Vector3(0, 1.3, -1.4)
var _side := 0.8           ## how far right of his middle the barrel is


var fall_step := 0.0


func _draw_hero(dt: float) -> void:
	if fall_step > 0.0:
		dt = fall_step * hero._clip.die[3]
		fall_step = 0.0
	var want := clampf((sim.tx - sim.x) * 0.5, -1.0, 1.0)
	_lean = lerpf(_lean, want, minf(1.0, dt * 14.0))
	_wave.x += dt * 34.0
	if _wave.x > _wave.w: _wave.y = maxf(0.0, _wave.y - dt * 5.0)
	RenderingServer.global_shader_parameter_set("wave", _wave)
	_hurt = maxf(0.0, _hurt - dt * 2.8)
	_ring_t += dt
	_show = maxf(0.0, _show - dt)
	var glow := clampf((_hurt - 0.72) * 3.6, 0.0, 1.0) if _hurt > 0.0 else (0.35 * (0.5 + 0.5 * sin(clock * 30.0)) if sim.safe > 0.0 else 0.0)
	hero.body_mat.set_shader_parameter("hit", glow)
	var size: float = 0.92 + (sim.S.body / 0.55 - 1.0) * 0.6
	hero.gun_size = 1.42 * (0.93 + 0.07 * gun_size)
	hero.transform = Transform3D(Basis(Vector3.UP, PI).scaled(Vector3.ONE * size) * Basis.from_scale(BUILD.get(sim.keeper, Vector3.ONE) if _body != sim.keeper else Vector3.ONE), Vector3(sim.x - _side, 0, 0))      # he stands so that the barrel lies on the line the shots fly along
	hero.firing = sim.fire_rate() if sim.phase in ["walk", "rush", "boss"] and sim.t > 0.5 else 0.0
	if sim.phase == "dead": hero.fall()
	elif sim.phase == "won": hero.win()
	elif hero._full != "": hero.stand()
	var pace := (sim.dist - _was_dist) / maxf(dt, 0.001)
	_was_dist = sim.dist
	_pace = lerpf(_pace, clampf(pace, 0.0, 12.0), minf(1.0, dt * 9.0))
	hero.tick(dt, _pace / size, want)
	# his body gives way round the gun: however he leans, the barrel lies on the line the shots fly along, in this very picture
	if sim.phase in ["walk", "rush", "boss"]:      # when he cheers or falls he stays where he stood
		var off := hero.muzzle().x - sim.x
		hero.position.x -= off
		_side += off
	_barrel = hero.muzzle()
	flash.material_override.set_shader_parameter("muzzle", _barrel)


func muzzle() -> Vector3:
	return hero.muzzle()


var _blow := -9.0      ## when its last blow landed
var _swing := 0.0


func _draw_boss(dt: float) -> void:
	if sim.boss >= 0:
		var i := sim.boss
		var at := Transform3D(Basis.from_scale(Vector3.ONE * BIG), Vector3(sim.mx[i], 0, sim.mz[i]))
		boss.hit = clampf(sim.mhit[i], 0.0, 1.0) * 0.30
		_flinch = maxf(0.0, _flinch - dt)
		var jolt := maxf(0.0, sim.mhit[i]) * 0.10 + 1.1 * _flinch
		at = Transform3D(Basis(Vector3.RIGHT, -0.16 * _flinch - 0.02 * maxf(0.0, sim.mhit[i])) * at.basis, at.origin + Vector3(0, 0, -jolt))
		_worn = lerpf(_worn, [0.0, 0.05, 0.18, 0.80][clampi(sim.boss_worn, 0, 3)], minf(1.0, dt * 4.0))
		boss.mat.set_shader_parameter("worn", _worn)
		_roar = maxf(0.0, _roar - dt)
		boss._mix = minf(1.0, boss._mix + dt * 6.0)
		_enter = maxf(0.0, _enter - dt)
		var next := 99.0      # seconds to its next blow
		for z in sim.zones:
			if z.t > 0.0: next = minf(next, z.t + maxf(0.0, z.wait))
		var safe: bool = sim.boss_def.id == "paymaster"
		if safe and sim.door > 0.0:
			# with the door open he throws his whole body into every blow: back for the last half second, down as it lands
			var back_ := smoothstep(0.55, 0.12, next) if next < 9.0 else 0.0
			var down := smoothstep(0.45, 0.05, clock - _blow)
			var tilt := lerpf(-0.13 * back_, 0.26, down) if down > 0.0 else -0.13 * back_
			at = Transform3D(Basis(Vector3.RIGHT, tilt) * at.basis, at.origin + Vector3(0, 0, 1.1 * down - 0.5 * back_ * (1.0 - down)))
			# The hinge moves over frames 29–38 of roar. Hold the open pose while vulnerable.
			var hinge := lerpf(0.32, 0.43, sim.door)
			boss.pose("roar", lerpf(hinge, 0.58 + 0.10 * sin(beat * PI * 0.5), smoothstep(0.8, 1.0, sim.door)), at)
		elif _enter > 0.0 and sim.mt[i] <= 0.0:
			# The final third of the safe entrance shows gold behind a closed hitbox.
			boss.pose("enter", (0.67 if safe else 1.0) * (1.0 - _enter / 3.0), at)
		elif sim.mstun[i] > 0.0: boss.pose("stun", beat * 0.5, at)
		elif _roar > 0.0 and not safe and sim.boss_move == "": boss.pose("roar", 1.0 - _roar / 1.5, at)
		elif sim.mt[i] > 0.0 or next < 1.2 or clock - _blow < 0.35:
			# every blow has its own swing: the ladle comes down exactly when the wax lands, and goes up again for the next one
			var land_ := 0.64 if sim.boss_move != "crowd" else 0.4
			var since := clock - _blow
			var f := land_ * (1.0 - clampf(minf(next, 9.0 if next < 99.0 else sim.boss_wind) / 1.2, 0.0, 1.0))
			if since < 0.12 or since < 0.35 and next >= 1.2: f = land_ + (1.0 - land_) * since / 0.35
			elif next >= 99.0 and sim.boss_wind <= 0.0: f = land_ + (1.0 - land_) * (1.0 - clampf(sim.mt[i] / 0.35, 0.0, 1.0))
			_swing = maxf(f, _swing - dt * 5.0) if since < 0.6 else f
			boss.pose("roar" if sim.boss_move == "crowd" and not safe else ("pour" if sim.boss_move in ["pour", "pour2", "flood", "rain"] else "slam"), _swing, at)
		elif _flinch > 0.25 and not safe:
			boss.pose("hurt", (0.9 - _flinch) / 0.65, at)
		else:      # he stomps with the music and leans at you
			at.origin.z += 0.7 * pow(absf(sin(beat * PI * 0.25)), 3.0)
			at.origin.y -= 0.10 * (1.0 - absf(sin(beat * PI * 0.5)))
			boss.pose("rave" if not safe and sim.boss_mad and boss.model.clip.has("rave") else "dance", beat * 0.25, at)
	elif sim.phase in ["walk", "rush"]:
		# three tolls before it gets up
		var left := sim.length - sim.t
		if left < 3.2 and int(ceilf(left)) != _toll and left > 0.05:
			_toll = int(ceilf(left))
			shake = minf(1.0, shake + 0.4)
			heard.emit("toll", 1.0)
			ring(Vector3(0, 0.2, -16.0), 6.0 + 3.0 * (3 - _toll), 3, 0.8)
		# it waits at the end of the hall, in sight long before he gets there
		var z := sim.dist - sim.length * Sim.WALK - 20.0
		boss.visible = z > -84.0
		if boss.visible:
			boss.mat.set_shader_parameter("worn", 0.0)
			boss.hit = 0.0
			boss._mix = 1.0
			boss.pose("idle", beat * 0.25, Transform3D(Basis.from_scale(Vector3.ONE * BIG), Vector3(0, 0, z)))
	elif _boss_t >= 0.0:
		_boss_t += dt
		boss._mix = minf(1.0, boss._mix + dt * 6.0)
		boss.pose("die", minf(1.0, _boss_t / 2.2), Transform3D(Basis.from_scale(Vector3.ONE * BIG), Vector3(_boss_x, -maxf(0.0, _boss_t - 1.9) * 4.0, -15.0)))      # he hits the floor at 1.65
		if int(_boss_t * 12.0) != int((_boss_t - dt) * 12.0) and _boss_t < 2.0:
			var p := Vector3(_boss_x + randf_range(-1.8, 1.8), randf_range(0.6, 5.0), -13.8)
			burst(p, 2.6, randi() % 2)
			for q in 5: bits.add(Vector3(clock, randf_range(0.16, 0.30), 3), Vector3(randf_range(-5.0, 5.0), randf_range(5.0, 10.0), randf_range(1.0, 9.0)), Vector3(randf_range(-14.0, 14.0), scroll, 0), p)      # it was full of gold
			scatter(p, 5, 0.55, 1 + randi() % 2)
			light_up(p, 3.0)
		if _boss_t >= 1.7 and _boss_t - dt < 1.7:      # the last of him bursts: wax, gold and the whole crowd jumping
			_show = 2.5
			shake = 1.0
			var p := Vector3(_boss_x, 2.0, -14.0)
			for q in 6: burst(p + Vector3(randf_range(-2.0, 2.0), randf_range(-1.0, 2.5), 0.0), 3.6, q % 2, 0.5)
			ring(Vector3(_boss_x, 0.2, -14.0), 16.0, 1, 1.0)
			scatter(p, 26, 0.7, 1)
			for q in 40: bits.add(Vector3(clock, randf_range(0.18, 0.34), 3), Vector3(randf_range(-7.0, 7.0), randf_range(7.0, 14.0), randf_range(2.0, 13.0)), Vector3(randf_range(-14.0, 14.0), scroll, 0), p)
			light_up(p, 10.0)
			heard.emit("boom", 1.0)
			heard.emit("hey", 1.0)
		if _boss_t > 2.6: boss.visible = false


const BIG := 1.65         ## the boss fills the end of the hall
var _boss_x := 0.0
var _enter := 0.0
var _land := 0.0
var _toll := 0
var _moth := Sprite3D.new()
var _worn := 0.0
var _flinch := 0.0


func _draw_things(_dt: float) -> void:
	_moth.visible = sim.stat("moth") > 0.0 and sim.phase != "dead"
	if _moth.visible:      # it circles his head and flaps
		if _moth.texture == null:
			var r: Dictionary = DB.rune["moth"]
			_moth.texture = load("res://textures/%s.png" % r.sheet)
			var cw := _moth.texture.get_width() / 4.0
			var ch := _moth.texture.get_height() / 3.0
			_moth.region_enabled = true
			_moth.region_rect = Rect2(int(r.cell) % 4 * cw, int(r.cell) / 4 * ch, cw, ch)
			_moth.pixel_size = 0.95 / cw
			_moth.shaded = false
		_moth.position = Vector3(sim.x + sin(clock * 2.1) * 1.15, 2.5 + sin(clock * 5.0) * 0.18, -0.3 + cos(clock * 2.1) * 0.6)
		_moth.scale = Vector3(0.45 + 0.55 * absf(sin(clock * 17.0)), 1.0, 1.0)
	var first := true
	for g in sim.gates:
		var speaks: bool = first
		if not g.used or g.z < 3.0: first = false
		var id: int = g.get_or_add("node", randi())
		var tag := str(g.l) + "|" + str(g.r) + ("" if g.kind != "rune" else str(sim.evolution_with(g.l).get("id", "")) + "|" + str(sim.evolution_with(g.r).get("id", "")))
		if g.kind == "gem" and (g.l == "spread" or g.r == "spread") and g.get("spread_full", sim.spread_full()):
			tag += "|full"
		if g.kind == "gem" and not g.has("gem_values"):
			# The two offers may change when a carrier dies on approach.
			tag += str(hash(sim.gem_values(g.l))) + "|" + str(hash(sim.gem_values(g.r)))
		elif g.kind == "gem":
			tag += str(hash(g.gem_values[0])) + "|" + str(hash(g.gem_values[1]))
		if gate_nodes.has(id) and gate_nodes[id].get_meta("tag") != tag:
			gate_nodes[id].queue_free()
			gate_nodes.erase(id)
		if not gate_nodes.has(id): gate_nodes[id] = _gate(g, tag)
		var n: Node3D = gate_nodes[id]
		var at := bent(Vector3(0, 0, g.z))
		n.position = Vector3(0, 0, g.z)
		# Hand off to the fixed cards before near-camera words spill
		# off the screen or cover the keeper and the pickup text.
		var past := smoothstep(-6.0, -3.0, g.z)
		for t in n.get_meta("words"):
			t.position = Vector3(t.get_meta("x") + at.x, t.get_meta("y") + at.y, 0.06)
			var seen_ := smoothstep(-56.0, -50.0, g.z) * (1.0 - past)
			if not speaks: seen_ *= 0.5 if t.get_meta("headline") else 0.0      # the one after it keeps quiet until this one is passed
			if g.used: seen_ = 0.0
			t.visible = seen_ > 0.001
			t.modulate.a = seen_
			t.outline_modulate.a = seen_
			t.no_depth_test = speaks and not g.used and g.z < -3.0 and g.z > -56.0      # no monster hides what is on offer
		# Match the HUD arrow, including changing sides on the last step.
		# A restored crossing keeps its actual pick even if the keeper moves.
		var aim: int = g.get("took", -1) if g.used else (sim.side() if speaks else -1)
		if n.get_meta("aim", -1) != aim:
			n.set_meta("aim", aim)
			for side in 2:
				n.get_meta("cloth")[side].set_shader_parameter("aimed", 1.0 if side == aim else 0.0)
		# A gate first drawn used while frozen came from a checkpoint.
		# Its pickup already happened before the game was closed.
		if g.used and _dt == 0.0 and not n.has_meta("used"):
			n.set_meta("used", true)
			n.set_meta("gone0", 1.0)
			n.set_meta("gone1", 1.0)
		for s in 2:
			var m: ShaderMaterial = n.get_meta("cloth")[s]
			# The chosen lane flashes while the other fades.
			if g.used:
				var took: bool = g.get("took", 0) == s
				var q: float = n.get_meta("gone%d" % s, 0.0) + _dt * (2.2 if took else 3.0)
				n.set_meta("gone%d" % s, q)
				m.set_shader_parameter("gone", minf(1.0, 0.35 + q))
				m.set_shader_parameter("took", 1.0 if took else 0.0)
		if g.used and not n.has_meta("used"):
			n.set_meta("used", true)
			var px := -HALL_W * 0.5 if g.get("took", 0) == 0 else HALL_W * 0.5
			for q in 10: burst(Vector3(px + randf_range(-1.6, 1.6), randf_range(0.6, 2.6), g.z), 1.1, 1, 0.4)
			for q in 2: ring(Vector3(sim.x + Sim.BODY, 0.15, 0.0), 2.4 + 1.6 * q, 1, 0.4 + 0.15 * q)
			light_up(Vector3(px, 1.6, g.z), 3.0)
	for id in gate_nodes.keys():
		var live := false
		for g in sim.gates:
			if g.get("node", -1) == id: live = true
		if not live:
			gate_nodes[id].queue_free()
			gate_nodes.erase(id)
	# where burning wax will land
	while zone_nodes.size() < sim.zones.size():
		var m := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(1, 1)
		pm.subdivide_depth = 8
		m.mesh = pm
		var mat := ShaderMaterial.new()
		mat.shader = preload("res://view/zone.gdshader")
		mat.render_priority = 1
		m.material_override = mat
		m.custom_aabb = AABB(Vector3(-20, -5, -40), Vector3(40, 10, 60))
		add_child(m)
		zone_nodes.append(m)
	for i in zone_nodes.size():
		var m: MeshInstance3D = zone_nodes[i]
		m.visible = i < sim.zones.size() and sim.zones[i].wait <= 0.0
		if not m.visible: continue
		var z: Dictionary = sim.zones[i]
		var ball: bool = z.kind == "drop"
		var l := maxf(-Sim.HALF - 0.4, z.x - z.w * 0.5)
		var r := minf(Sim.HALF + 0.4, z.x + z.w * 0.5)
		if ball or z.kind == "clapper":
			l = z.x - z.w * 0.5
			r = z.x + z.w * 0.5
		var long := (r - l) if ball else (2.2 if z.kind == "clapper" else 16.0)
		m.position = Vector3((l + r) * 0.5, 0.06, 0.1 if long < 4.0 else -5.6)
		m.scale = Vector3(r - l, 1, long)
		m.material_override.set_shader_parameter("size", Vector2(r - l, long))
		m.material_override.set_shader_parameter("ball", 1.0 if ball or z.kind == "clapper" else 0.0)
		m.material_override.set_shader_parameter("paint", Color(DB.hall[sim.hall_id].hot))
		m.material_override.set_shader_parameter("fill", 1.0 - z.t / z.m if z.t > 0.0 else 1.0)
		m.material_override.set_shader_parameter("iron", 1.0 if z.get("iron", false) else 0.0)
		m.material_override.set_shader_parameter("hit", 0.0 if z.t > 0.0 else clampf(z.done * 2.8, 0.0, 1.0))
	_falling()
	_standing()
	# things to pick up
	var seen := {}
	for d in sim.drops:
		var id: int = d.get_or_add("node", randi())
		seen[id] = true
		if not pickup_nodes.has(id): pickup_nodes[id] = _pickup(d)
		var n: Node3D = pickup_nodes[id]
		n.position = Vector3(d.x, 0.95 + 0.18 * sin(clock * 5.0 + d.x), d.z)
		n.rotation.y = clock * 3.0
		n.scale = Vector3.ONE * (1.05 - 0.6 * smoothstep(-3.5, -0.8, d.z))
	for id in pickup_nodes.keys():
		if not seen.has(id):
			pickup_nodes[id].queue_free()
			pickup_nodes.erase(id)


## What hangs over a marked spot comes down on it: wax, ice, coins, or the clapper of the great bell.
var _tick_t := 0.0
var _wall_z := -99.0        ## the nearest banner he has not walked through. Numbers keep off its words
var _heavy: Array = []
var _props := {}
var _thorns: MultiMeshInstance3D      ## what stays standing in a lane after the blow: walls of ice, roots


func _standing() -> void:
	var what: String = {"warden": "ice", "gardeners": "roots"}.get(sim.boss_def.get("id", ""), "") if sim.boss >= 0 else ""
	if _thorns == null:
		_thorns = MultiMeshInstance3D.new()
		_thorns.multimesh = MultiMesh.new()
		_thorns.multimesh.transform_format = MultiMesh.TRANSFORM_3D
		_thorns.multimesh.instance_count = 0
		var mat := ShaderMaterial.new()
		mat.shader = preload("res://view/brass.gdshader")
		mat.set_shader_parameter("painted", 1.0)
		_thorns.material_override = mat
		_thorns.custom_aabb = AABB(Vector3(-20, -5, -40), Vector3(40, 20, 60))
		add_child(_thorns)
	var mm := _thorns.multimesh
	var k := 0
	if what != "":
		if not _props.has(what): _props[what] = Props.make(what)
		if mm.mesh != _props[what]:
			mm.instance_count = 0
			mm.mesh = _props[what]
			mm.instance_count = 60
		for z in sim.zones:
			if z.kind != "lane" or z.stay <= 0.0 or z.wait > 0.0 or z.t > 0.0: continue
			var up := smoothstep(0.0, 0.16, z.stay - maxf(0.0, z.done)) * smoothstep(0.0, 0.10, z.age)
			for q in 9:
				if k >= 60: break
				var h := fposmod(sin(q * 12.9 + z.x * 7.0) * 43.7, 1.0)
				var tall := (0.85 + 0.55 * h) * up
				var at := Vector3(z.x + (h - 0.5) * z.w * 0.35, 0.5 * tall * (1.35 if what == "ice" else 1.9) - 0.05, 0.9 - q * 1.45)
				mm.set_instance_transform(k, Transform3D(Basis.from_euler(Vector3(0.0, h * 6.0, (h - 0.5) * 0.3)).scaled(Vector3(z.w * 0.62, tall * 1.35, z.w * 0.62) if what == "ice" else Vector3(z.w * 0.95, tall * 1.9, z.w * 0.95)), at))
				k += 1
	mm.visible_instance_count = k
	_thorns.visible = k > 0



func _falling() -> void:
	var need := sim.zones.filter(func(z): return z.wait <= 0.0 and z.kind in ["drop", "clapper"] and (z.t > 0.0 or z.kind == "clapper"))
	while _heavy.size() < need.size():
		var m := MeshInstance3D.new()
		var mat := ShaderMaterial.new()
		mat.shader = preload("res://view/brass.gdshader")
		mat.set_shader_parameter("painted", 1.0)
		m.material_override = mat
		m.custom_aabb = AABB(Vector3(-20, -20, -20), Vector3(40, 40, 40))
		add_child(m)
		_heavy.append(m)
	for i in _heavy.size():
		var m: MeshInstance3D = _heavy[i]
		m.visible = i < need.size()
		if not m.visible: continue
		var z: Dictionary = need[i]
		var what: String = "clapper" if z.kind == "clapper" else {"warden": "ice", "paymaster": "sack", "gardeners": "pot"}.get(sim.boss_def.get("id", ""), "wax")
		if not _props.has(what): _props[what] = Props.make(what)
		m.mesh = _props[what]
		if z.kind == "clapper":
			var a: float = z.x / 9.0
			m.position = Vector3(z.x, 1.3 + (9.0 * maxf(0.0, z.t / z.m) if z.t > 0.0 else absf(z.x) * 0.35), 0.1)
			m.rotation = Vector3(0, 0, a)
			m.scale = Vector3.ONE * 1.85
		else:
			m.position = Vector3(z.x, 0.5 + 13.0 * pow(z.t / z.m, 0.7), 0.1)
			m.rotation = Vector3(0.35 * sin(clock * 4.0 + i * 2.0), i * 1.3 + clock * 0.8, 0.30 * cos(clock * 3.3 + i))
			m.scale = Vector3.ONE * z.w * 1.15


var _pick := {}


static func parts(path: String) -> Dictionary:
	var out := {}
	var s: Node = (load(path) as PackedScene).instantiate()
	for m in s.find_children("*", "MeshInstance3D", true, false): out[String(m.name)] = [m.mesh, (m as Node3D).transform]
	s.free()
	return out


func _pickup(d: Dictionary) -> Node3D:
	if _pick.is_empty(): _pick = {"gem": [Model.hall("drop_gem").mesh], "seal": [Model.hall("drop_seal").mesh], "ember": [Model.hall("drop_ember").mesh]}
	var m := MeshInstance3D.new()
	m.mesh = _pick[d.kind][0]
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://view/brass.gdshader")
	mat.set_shader_parameter("color", Color(DB.gem[d.id].color) if d.kind == "gem" else (Color("#c4342c") if d.kind == "seal" else Color("#ff8a2a")))
	mat.set_shader_parameter("glow", 0.25 if d.kind == "seal" else 0.7)
	mat.set_shader_parameter("cut", 1.0 if d.kind == "gem" else 0.0)
	m.material_override = mat
	m.scale = Vector3.ONE * 1.05
	add_child(m)
	return m


var _cloth: PlaneMesh


const HALL_W := 3.72       ## how wide one banner is
const TALL := 2.75
const CLEARANCE := 1.64


## Hang the lettering above the firing line. The transparent lower part
## carries the lane colors down to the crossing without another draw call.
func _gate(g: Dictionary, tag: String) -> Node3D:
	if _cloth == null:
		_cloth = PlaneMesh.new()
		_cloth.size = Vector2(HALL_W - 0.06, TALL + CLEARANCE)
		_cloth.orientation = PlaneMesh.FACE_Z
	var root := Node3D.new()
	root.set_meta("tag", tag)
	var cloths := []
	var words := []
	for side in 2:
		var o = g.l if side == 0 else g.r
		var info := offer_info(sim, g, side)
		var px := -HALL_W * 0.5 if side == 0 else HALL_W * 0.5
		var m := MeshInstance3D.new()
		m.mesh = _cloth
		var mat := ShaderMaterial.new()
		mat.shader = preload("res://view/panel.gdshader")
		mat.set_shader_parameter("color", info.color)
		mat.set_shader_parameter("size", Vector2(HALL_W, TALL))
		mat.set_shader_parameter("clearance", CLEARANCE)
		mat.render_priority = 3
		if g.kind == "rune":
			var r: Dictionary = DB.rune[o]
			mat.set_shader_parameter("sign_", load("res://textures/%s.png" % r.sheet))
			mat.set_shader_parameter("cell", Vector4(int(r.cell) % 4 / 4.0, int(r.cell) / 4 / 3.0, 0.25, 1.0 / 3.0))
			mat.set_shader_parameter("icon", 1.0)
			if not sim.evolution_with(o).is_empty(): mat.set_shader_parameter("gold", 1.0)      # finishes a pair you carry: it shines
		m.material_override = mat
		m.position = Vector3(px, 0.12 + (TALL + CLEARANCE) * 0.5, 0)
		m.custom_aabb = AABB(Vector3(-20, -8, -20), Vector3(40, 20, 40))
		root.add_child(m)
		cloths.append(mat)
		var many: Array = []      # [words, size, height]
		if g.kind == "gem":
			var but: String = info.text if DB.gem[o].get("risky", false) or o == "armor" else ""
			many = [[info.sign[0], 200 if info.sign[0].length() < 4 else 168, 2.06], [info.sign[1], 104, 1.12 if but != "" else 0.78]]
			if but != "": many.append([but, 100 if but.length() < 13 else (88 if but.length() < 16 else 78), 0.50])      # the catch, on a line of its own, in yellow
		elif g.kind == "surge" and not o.has("do"): many = [[info.title, 230, 1.95], ["gun power", 88, 0.95], ["for %s seconds" % str(snappedf(o.s, 0.1)).trim_suffix(".0"), 74, 0.48]]
		elif g.kind == "surge": many = [[info.get("sign", info.title), 120, 1.6]]
		else: many = [[info.title, 86, 0.65]]
		for q in many:
			# Share glyph pages across banners. Keep the original world
			# dimensions and distinguish headlines independently of font size.
			var fs: int = q[1]
			var t := _word(q[0], 64, px, q[2] + CLEARANCE)
			t.set_meta("headline", fs >= 120)
			var ratio := fs / 64.0
			t.pixel_size *= ratio
			t.width /= ratio
			t.outline_size = 8 if fs >= 168 else (16 if fs >= 100 else 20)
			if g.kind == "rune" or g.kind == "gem":
				# Long trade-offs and fractional gains must stay on their own cloth.
				t.autowrap_mode = TextServer.AUTOWRAP_OFF
				var width := _font.get_string_size(t.text, HORIZONTAL_ALIGNMENT_LEFT, -1, t.font_size).x
				t.pixel_size = minf(t.pixel_size, 3.32 / maxf(width, 1.0))
			if many.size() == 3 and q == many[2]:
				t.autowrap_mode = TextServer.AUTOWRAP_OFF
				if g.kind == "gem": t.modulate = Color("#ffd84a")
			root.add_child(t)
			words.append(t)
	root.set_meta("cloth", cloths)
	root.set_meta("words", words)
	add_child(root)
	return root


func _word(s: String, fs: int, px: float, y: float) -> Label3D:
	var t := Label3D.new()
	t.font = _font
	t.text = s
	t.font_size = fs
	t.pixel_size = 0.0062
	t.outline_size = 26
	t.modulate = Color("#fff3df")
	t.outline_modulate = Color(0.1, 0.02, 0.04)
	t.width = 400.0 if fs < 100 else 1200.0
	t.line_spacing = -14.0
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	t.set_meta("x", px)
	t.set_meta("y", y)
	t.render_priority = 7
	t.outline_render_priority = 6
	return t


var _brass: ShaderMaterial


func _plain() -> ShaderMaterial:
	if _brass == null:
		_brass = ShaderMaterial.new()
		_brass.shader = preload("res://view/brass.gdshader")
	return _brass


static func _signed(n: float) -> String:
	return ("+" if n > 0 else "") + str(snappedf(n, 0.01)).trim_suffix(".0")


static func gem_info(id: String, values: Dictionary) -> Dictionary:
	var info := gate_info("gem", id)
	var mods: Dictionary = DB.gem[id].mods
	var label := ""
	var amount := 0.0
	if id == "charge": info.text = "%.2f s refill" % values.recharge
	if id == "rate": info.text = "%.2f/s base" % values.rate
	if mods.has("dmg"):
		label = "damage"
		amount = values.damage
		if mods.has("hp"): info.text = _signed(values.hp) + " health"
	elif mods.has("hp"):
		label = "health"
		amount = values.hp
	elif mods.has("armor"):
		if mods.armor < 0:
			info.text = _signed(values.armor) + " armor"
			if not is_zero_approx(values.damage):
				info.text = _signed(values.damage) + " dmg" if is_zero_approx(values.armor) else "%s arm %s dmg" % [_signed(values.armor), _signed(values.damage)]
		elif is_zero_approx(values.armor):
			label = "damage"
			amount = values.damage
		else:
			label = "armor"
			amount = values.armor
			if not is_zero_approx(values.damage): info.text = _signed(values.damage) + " damage"
	if label != "":
		info.sign = [_signed(amount), label]
		info.title = info.sign[0] + " " + label
	if id == "wild_health" and values.has("weight"):
		info.terms = "health"
		if not is_zero_approx(values.damage): info.terms += "\n" + _signed(values.damage) + " damage"
		info.terms += "\n%.2f/s base" % values.rate
		info.text = "No slowdown" if values.weight == 0 else _signed(values.weight) + " weight"
		if values.steering < 0: info.text = "%d%% steering" % values.steering
	if id == "wild_rate": info.terms = "fire rate\n%.2f/s base" % values.rate
	if id == "wild_bell": info.terms = "bell speed\n%.2f s refill" % values.recharge
	return info


static func offer_info(s: Sim, g: Dictionary, side: int) -> Dictionary:
	var o = g.l if side == 0 else g.r
	if g.kind != "gem" or o == "spread":
		return gate_info(g.kind, o, g.get("spread_full", s.spread_full()))
	return gem_info(o, g.gem_values[side] if g.has("gem_values") else s.gem_values(o))


static func gate_info(kind: String, o, full := false) -> Dictionary:      # title: the banner and the card, text: one short line, sign: big on the cloth
	if kind == "surge" and o.has("do"): return {"sign": "Lamps" if o.do == "blaze" else "5 bells", "title": "Light all lamps" if o.do == "blaze" else "Five bells", "text": "the hall burns for %d seconds" % int(o.s) if o.do == "blaze" else "five free bells, one each beat", "color": Color("#d07a18") if o.do == "blaze" else Color("#1f8f8a")}
	if kind == "surge": return {"title": "x%d" % int(o.m), "text": "gun power for %s seconds" % str(snappedf(o.s, 0.1)).trim_suffix(".0"), "color": Color("#5a3fd0")}
	if kind == "gem":
		var gem: Dictionary = DB.gem[o]
		var tint := Color(gem.color).lerp(Color("#3a2030"), 0.25)
		if full and o == "spread":
			return {"sign": ["+1", "spread rank"], "title": "+1 spread rank", "text": "Stronger shots", "color": tint}
		return {"sign": gem.sign, "title": gem.name, "text": gem.get("but", ""), "color": tint}
	if full and o == "side":
		return {"title": DB.rune[o].name, "text": "+1 spread rank. Stronger side shots", "color": rune_color(o)}
	var r: Dictionary = DB.rune[o]
	return {"title": r.name, "text": r.text, "color": rune_color(o)}


const CLOTH := ["#b3202a", "#2b46b8", "#1f7f6a", "#7a2fa0", "#c2661a", "#a81f66", "#2e7fa8", "#8a7a1c"]


static func rune_color(id: String) -> Color:
	return Color(CLOTH[DB.runes.find(DB.rune[id]) % CLOTH.size()])


# ------------------------------------------------------------------ events

func burst(at: Vector3, size: float, color: int, life := 0.32) -> void:
	if at.z > -5.0: size *= 0.5
	flash.add(Vector3(clock, life, 0), Vector3(size, 0, 0), Vector3(color, scroll, randf()), at)


## Where a shot lands: small, sharp and gone in a tenth of a second.
func splinter(at: Vector3, size: float) -> void:
	flash.add(Vector3(clock, 0.11, 7), Vector3(size, 0, 0), Vector3(7, scroll, randf()), at)


func ring(at: Vector3, size: float, color: int, life := 0.5) -> void:
	flash.add(Vector3(clock, life, 1), Vector3(size, 0, 0), Vector3(color, scroll, randf()), at)


## A thin ring of light round his feet on every beat while the bell can be rung.
func pulse() -> void:
	ring(Vector3(sim.x, 0.12, 0.0), 2.3, 1, 0.34)


func scatter(at: Vector3, count: int, size: float, color: int) -> void:
	if at.z > -3.5:      # close to him only crumbs, so he is never buried
		size *= 0.6
		count = (count + 1) / 2
	for i in count:
		bits.add(Vector3(clock, size * (0.45 + 0.80 * pow(randf(), 1.6)), color if randf() < 0.80 else (8 if randf() < 0.6 else 1)),
			Vector3(randf_range(-3.4, 3.4), randf_range(2.0, 6.5), randf_range(-6.0, 1.0)), Vector3(randf_range(-14.0, 14.0), scroll, 0), at)


func _num(px: float, y: float, pz: float, v: float, color: int, size: float) -> void:
	var c := PackedFloat32Array([0, 0, 0, 0])
	_letters(c, 0, v, color)
	pops.add(Vector3(1, 0, 0), Vector3(clock, randf_range(-1.0, 1.0), size), Vector3.ZERO, Vector3(px, y, pz), Color(c[0], c[1], c[2], c[3]))


const BIT := {"cinderling": 0, "gilt": 3, "lead": 4, "censer": 2, "ramhorn": 4, "powderback": 2, "doorman": 5, "raiser": 2, "drip": 11, "sprout": 9, "rime": 10, "penny": 3, "hush": 12, "briar": 9, "lancer": 10, "singer": 11, "crankman": 4, "mimic": 5, "ringer": 4}


func _events() -> void:
	_arcs = 0
	_pops = 0
	var died := 0
	var impacts := 0
	for e in sim.events:
		match e[0]:
			"die":
				died += 1
				var d: Dictionary = DB.monsters[e[4]]
				var tall: float = d.tall
				var at := Vector3(e[1], tall * 0.5, e[2])
				var small: bool = tall < 1.6
				if _dead.size() < 46:
					var last: Array = _stood.get(e[5], [])
					_dead.append([e[1], e[2], e[4], 0.0, scroll, randf_range(-0.6, 0.6), (0.60 if d.id == "hush" else 0.42) if small else 0.75, last[3] if last else 1.0, last[5] if last else -1])
				var many := (4 if died < 5 else (2 if died < 16 else 0)) if small else 12
				scatter(at, many * 2 if small else many * 2, 0.27 + tall * 0.075, BIT.get(d.id, 0))
				if died < 5: burst(at, 0.55 + tall * 0.32, 0 if small else 1, 0.2)
				if not small:
					for q in 16:      # what is left of a big one stays behind as a low heap
						var a := randf() * TAU
						var out := sqrt(randf())
						bits.add(Vector3(clock, randf_range(0.26, 0.44), BIT.get(d.id, 0)), Vector3(cos(a) * out * 0.9, randf_range(1.0, 3.0), sin(a) * out * 0.7), Vector3(randf_range(-9.0, 9.0), scroll, 0.02 + 0.34 * (1.0 - out)), at)
					light_up(at, 1.6)
					heard.emit("die_big", 1.0)
			"num":
				# the boss: what lands within a third of a second is one gold number that jumps off its chest
				if sim.boss >= 0 and e[5] == sim.mid[sim.boss]:
					_boss_sum += e[3]
				elif sim.boss >= 0 and e[2] < -12.0:
					continue  # keep incidental hits off the boss
				elif e[4] != Sim.HIT_BELL and clock - _tick_t > (0.30 if sim.boss >= 0 else (0.14 if sim.n > 55 else 0.065)) and e[2] > -19.0 and e[2] < -2.5 and e[3] <= sim.crowd_hp() * 2.6 and not _on_words(1.6, e[2]):
					_tick_t = clock
					# hits on the same one stack upward like a tally
					var col_ := int(roundf(e[1] / 0.7))
					var up_: Array = _stack.get(col_, [-9.0, 0])
					up_ = [clock, (up_[1] + 1) % 3 if clock - up_[0] < 0.35 else 0]
					_stack[col_] = up_
					_num(e[1] + 0.52 * (1.0 if col_ % 2 == 0 else -1.0), 0.95 + 0.36 * up_[1], e[2] + 0.3, e[3], e[4] if e[4] != Sim.HIT_SHOT else 3, 0.27)
				elif clock - _num_t > 0.24 and not _on_words(2.2, e[2]) and e[2] > -15.0 and e[2] < -5.0 and e[3] > sim.crowd_hp() * 2.6 and (e[4] != Sim.HIT_BELL or randf() < 0.25):
					_pops += 1
					_num_t = clock
					if _pops <= 3: _num(e[1], 1.7, e[2], e[3], e[4], 0.5 + 0.12 * clampf(e[3] / maxf(1.0, sim.crowd_hp()) * 0.3, 0.0, 3.0))
			"spark":
				_pops += 1
				var on_boss: bool = sim.boss >= 0 and e[5] == sim.mid[sim.boss]
				if on_boss:
					# One visual impact per short interval, independent of render rate.
					if clock - _boss_spark >= 0.075:
						_boss_spark = clock
						var hit_at := Vector3(e[1], _boss_target_y(), e[2] + sim.mr[sim.boss])
						if _safe_open():
							splinter(hit_at, 0.68)
							for q in 2: bits.add(Vector3(clock, randf_range(0.22, 0.36), 13), Vector3(randf_range(-4.5, 4.5), randf_range(2.0, 7.0), randf_range(3.0, 9.0)), Vector3(randf_range(-14.0, 14.0), scroll, 0), hit_at)
							light_up(hit_at, 0.85)
						else:
							splinter(hit_at, 0.64)
							if _pops < 3: scatter(hit_at, 1, 0.3, 1)
				elif _pops < 14 - int(9.0 * _thick):
					if _thick < 0.12 and _pops < 4:      # while there are few shots every single one tells: chips fly off
						for q in 3: bits.add(Vector3(clock, randf_range(0.09, 0.17), BIT.get(DB.monsters[e[4]].id, 0) if q else 1), Vector3(randf_range(-2.4, 2.4), randf_range(2.0, 5.0), randf_range(-3.0, 1.0)), Vector3(randf_range(-14.0, 14.0), scroll, 0), Vector3(e[1], 0.9, e[2] + 0.2))
					var spot := roundi(e[1] / 0.55) * 1000 + roundi(e[2] / 1.1)      # one at a time where one monster stands, however fast the gun: more of them only made a white cloud
					if clock - float(_spots.get(spot, -9.0)) > 0.10:
						if _spots.size() > 200: _spots.clear()
						_spots[spot] = clock
						splinter(Vector3(e[1] + randf_range(-0.12, 0.12), 0.85, e[2] + 0.35), lerpf(0.62, 0.82, _few) + e[3] * 0.3)
				heard.emit("hit", 1.0)
			"arc":
				_arcs += 1
				if _arcs <= 7: flash.add(Vector3(clock, 0.14, 2), Vector3(0.45, e[3], e[4]), Vector3(2, scroll, randf()), Vector3(e[1], 0.7, e[2]))
				if _arcs == 1: heard.emit("zap", 1.0)
			"boom":
				var at := Vector3(e[1], 1.0, e[2])
				# one big blast at a time. The others that go off with it only spit sparks, so the crowd stays in sight
				var lead := clock - _boom_t > 0.30
				if lead: _boom_t = clock
				burst(at, e[3] * (0.95 if lead else 0.42), 0, 0.34 if lead else 0.2)
				scatter(at, 10 if lead else 3, 0.26, 5)
				if lead:
					ring(Vector3(e[1], 0.1, e[2]), e[3] * 1.3, 3)
					light_up(at, 3.4)
					shake = minf(1.0, shake + 0.3)
				heard.emit("boom", 1.0)
			"mark", "strike":
				burst(Vector3(e[1], 1.0, e[2]), 1.0, 6, 0.28)
				if e[0] == "strike": flash.add(Vector3(clock, 0.3, 4), Vector3(0.6, 0, 0), Vector3(6, scroll, 0.3), Vector3(e[1], 0, e[2]))
			"moth": flash.add(Vector3(clock, 0.2, 2), Vector3(0.35, e[1], e[2]), Vector3(1, scroll, randf()), _moth.position)
			"bell":
				_ring_t = 0.0
				hero.ring()
				var good: bool = e[4] == "perfect"
				_wave = Vector4(0.0, 1.0 if good else (0.62 if e[4] == "good" else 0.28), sim.x, minf(60.0 if good else 26.0, e[1] * (3.0 if good else 1.6)))
				ring(Vector3(sim.x, 0.15, 0), 7.0, 0, 0.35)
				burst(Vector3(sim.x, 1.4, -0.6), 1.9 if good else 1.2, 1, 0.22)
				light_up(Vector3(sim.x, 1.8, -4.0), 3.0 if good else 1.4)
				shake = minf(1.0, shake + (0.85 if good else 0.3))
				heard.emit("bell_perfect" if good else ("bell" if e[4] == "good" else "bell_weak"), 1.0)
				if good:
					_show = 1.6
					heard.emit("hey", 1.0)
			"crack":
				var at := Vector3(e[1], 3.4, e[2] + 1.8)
				_flinch = 0.9
				scatter(at, 12, 1.15, 5)
				scatter(at, 26, 0.55, 1)
				scatter(at, 14, 0.4, 0)
				for q in 4: burst(at + Vector3(randf_range(-1.6, 1.6), randf_range(-2.0, 1.6), 0.0), 1.9, q % 2, 0.35)
				ring(Vector3(e[1], 0.2, e[2]), 7.0, 0, 0.5)
				light_up(at, 6.0)
				shake = minf(1.0, shake + 0.7)
				heard.emit("break", 0.0)
			"land":
				ring(Vector3(0, 0.2, -18.0), 13.0, 3, 0.8)
				for q in 6: burst(Vector3(q * 1.3 - 3.2, 0.6, -18.0), 2.2, 3, 0.4)
				scatter(Vector3(0, 0.5, -17.0), 18, 0.5, 4)
				shake = 1.0
				heard.emit("boom", 1.0)
			"double":
				burst(Vector3(sim.x, 2.0, -0.6), 1.5, 1, 0.4)
				heard.emit("double", 1.0)
			"gust":
				shake = minf(1.0, shake + 0.35)
				for q in 14: flash.add(Vector3(clock + q * 0.03, 0.5, 0), Vector3(randf_range(0.5, 1.1), 0, 0), Vector3(8, scroll, randf()), Vector3(randf_range(-4.5, 4.5), randf_range(0.6, 3.6), -2.0 - q * 1.6))
				heard.emit("gust", 1.0)
			"relight":
				light_up(Vector3(sim.x, 2.4, -5.0), 5.0)
				ring(Vector3(sim.x, 0.2, -1), 12.0, 1, 0.7)
				heard.emit("relight", 1.0)
			"break":
				_num(sim.x, 3.0, -8.0, 0.0, 1, 0.01)
				scatter(Vector3(sim.mx[sim.boss], 3.5, -13.5), 14, 0.5, 3)
				light_up(Vector3(sim.mx[sim.boss], 3.5, -12.5), 6.0)
				heard.emit("break", 1.0)
			"rage":
				_roar = 1.5
				shake = 1.0
				ring(Vector3(sim.mx[sim.boss], 0.2, -12.0), 12.0, 3, 0.8)
				for q in 5: burst(Vector3(sim.mx[sim.boss] + randf_range(-1.5, 1.5), randf_range(1.0, 4.5), -12.0), 1.6, 3, 0.4)
				heard.emit("rage", 1.0)
			"captain":
				_land = 0.62
				heard.emit("captain", 1.0)
			"captain_down":
				var at := Vector3(e[1], 1.6, e[2])
				_show = 1.6
				shake = 1.0
				for q in 5: burst(at + Vector3(randf_range(-1.4, 1.4), randf_range(-0.6, 1.4), 0.0), 2.8, q % 2, 0.45)
				ring(Vector3(e[1], 0.2, e[2]), 11.0, 1, 0.9)
				scatter(at, 22, 0.6, 4)
				light_up(at, 8.0)
				heard.emit("boom", 1.0)
				heard.emit("captain_down", 1.0)
			"roar":
				shake = 1.0
				lamps_on = 0.0      # the flames duck and come back
				for q in 3: ring(Vector3(0, 0.2, -34.0 + q * 9.0), 9.0 + q * 3.0, 3, 0.7 + 0.2 * q)
				heard.emit("rage", 1.0)
				heard.emit("boom", 0.8)
			"stretch":
				shake = minf(1.0, shake + 0.6)
				ring(Vector3(0, 0.2, -10.0), 14.0, 3, 0.9)
				heard.emit("rush", 1.0)
				heard.emit("stretch", 1.0)
			"flare":
				_show = 1.5
				ring(Vector3(sim.x, 0.2, -1), 9.0, 0, 0.6)
				burst(Vector3(sim.x, 1.4, 0), 3.0, 0, 0.4)
				light_up(Vector3(sim.x, 3.0, -8.0), 4.0)
				shake = minf(1.0, shake + 0.5)
				heard.emit("flare", 1.0)
			"snuff": burst(Vector3(clampf(e[1], -3.4, 3.4), 0.5, 0.6), 0.34, 8, 0.25); heard.emit("snuff", 1.0)
			"spite": ring(Vector3(sim.x, 0.2, 0), 9.0, 6, 0.45)
			"hurt":
				if _hurt < 0.4: hero.hurt()
				_hurt = 1.0
				if e[1] >= 1.0 and e[4] != "dark": heard.emit("pain", e[1])
				shake = minf(1.0, shake + 0.3 + 1.0 * e[1] / sim.S.hp)
				heard.emit("wax" if e[4] != "dark" else "snuff", 1.0)
			"block":
				scatter(Vector3(e[1], 0.8, e[2]), 5, 0.24, 0)
				burst(Vector3(e[1], 0.9, e[2] - 0.3), 1.2, 6, 0.25)
				heard.emit("block", 1.0)
			"shield": scatter(Vector3(e[1], 1.0, e[2]), 10, 0.34, 5); heard.emit("shield", 1.0)
			"slam":
				impacts += 1
				if impacts > 2: continue
				_blow = clock
				for q in 5: burst(Vector3(clampf(e[1], -3.0, 3.0) + randf_range(-0.5, 0.5), 0.8, 0.6 - q * 2.8), 2.1, 0, 0.42)
				for q in 3: scatter(Vector3(clampf(e[1], -3.0, 3.0), 0.3, -1.0 - q * 3.0), 4, 0.26, 1)
				light_up(Vector3(e[1], 1.6, -4.0), 6.0)
				shake = minf(1.0, shake + 0.6)
				heard.emit("slam", 1.0)
			"boss":
				boss.visible = true
				boss.position = Vector3.ZERO
				_boss_t = -1.0
				_enter = 3.0
				shake = 0.9
				heard.emit("boss", 1.0)
			"won":
				_boss_t = 0.0
				_boss_x = sin(sim.t * 0.7) * 1.5
				shake = 1.0
				ring(Vector3(0, 0.2, -13.0), 14.0, 1, 0.9)
				light_up(Vector3(0, 4.0, -12.0), 10.0)
				heard.emit("won", 1.0)
			"raise": ring(Vector3(e[1], 0.1, e[2]), 1.8, 4, 0.5); heard.emit("raise", 1.0)
			"rally": ring(Vector3(e[1], 0.1, e[2]), 3.2, 8, 0.5)
			"mend": ring(Vector3(e[1], 0.1, e[2]), 4.0, 4, 0.7)
			"snort": burst(Vector3(e[1], 1.0, e[2]), 1.0, 6, 0.3); heard.emit("snort", 1.0)
			"dash": burst(Vector3(e[1], 1.0, e[2]), 0.9, 8, 0.2)
			"saved": ring(Vector3(sim.x, 0.2, 0), 12.0, 7, 0.8); heard.emit("bell", 1.0)
			"surge": burst(Vector3(sim.x, 1.3, -1), 3.0, 2, 0.5); shake = minf(1.0, shake + 0.4); heard.emit("surge", 1.0)
			"evolve":
				look_at_build()
				for q in 2: flash.add(Vector3(clock + q * 0.16, 0.5, 0), Vector3(1.7 - q * 0.6, 0, 0), Vector3(1, scroll, randf()), Vector3(sim.x + 0.4, 1.5, -0.6))
				ring(Vector3(sim.x, 0.2, 0), 6.0, 1, 0.8)
				light_up(Vector3(sim.x, 2.0, -1.5), 2.2)
				shake = minf(1.0, shake + 0.6)
				heard.emit("evolve", 1.0)
				hero.boost()
			"rune":
				look_at_build()
				burst(Vector3(sim.x + 0.4, 1.4, -0.6), 2.2, 1, 0.4)
				heard.emit("rune", 1.0)
			"gift":
				var at := Vector3(e[1], 1.5, minf(e[2], -1.0))
				_gifts.append([at, e[4], 0.0])
				burst(at, 1.8, 1, 0.3)
				ring(Vector3(at.x, 0.12, at.z), 3.0, 4 if e[4] == "g_health" else 1, 0.5)
				light_up(at, 2.6)
				heard.emit("gift", 1.0)
			"steal", "reclaim": heard.emit(e[0], float(e[1]))
			"windup": heard.emit("windup", float(e[3]))
			"met", "exile", "gem", "seal", "ember", "gold", "dice", "buy", "rush", "boon", "gate", "choice", "door", "dead", "miss", "shop", "surge_end": heard.emit(e[0], float(e[3]) if e[0] == "gold" else 1.0)
	if died > 0: heard.emit("die", float(died))
	if sim.fired > 0 and sim.phase in ["walk", "rush", "boss"]:
		_kick = 1.0
		hero.shot(clampf(9.0 / maxf(4.0, sim.fire_rate()), 0.18, 1.0))
		var m := muzzle()
		flash.add(Vector3(clock, 0.07, 6), Vector3(0.40 * gun_size + 0.10 * randf(), 0, 0), Vector3(0 if randf() < 0.5 else 1, scroll, randf()), m)
		if sim.fired_report:
			heard.emit("fire_" + gun_kind, float(sim.fired))
			if sim.fired_pairs > 0: heard.emit("spread", float(sim.fired_pairs))
			if sim.fired_burst: heard.emit("ratchet", 1.0)
	sim.fired = 0
	sim.fired_pairs = 0
	sim.fired_report = false
	sim.fired_burst = false
