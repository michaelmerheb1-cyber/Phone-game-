class_name Keeper
extends Node3D
## The hero in motion. Give it the ground speed and how hard he steers; it mixes the moves so nothing ever snaps.
##   k.setup("bellkeeper", "gun_chain")
##   k.tick(dt, ground_speed, steer)      steer -1 (left on screen) .. 1 (right)
##   k.shot()   k.hurt()   k.ring()   k.fall()   k.stand()   k.cheer(true)   k.home(true)
## Faces +z like every model; turn the node by PI to look up the hall.

const UPPER := ["chest", "head", "pad_l", "uarm_l", "farm_l", "hand_l", "fing_l", "pad_r", "uarm_r", "farm_r", "gun", "bell", "clap"]
var skel: Skeleton3D
var body_mat: ShaderMaterial
var gun_mat: ShaderMaterial
var gun: Node3D
var gun_size := 1.42:
	set(v):
		gun_size = v
		if gun: gun.scale = Vector3.ONE * v
var firing := 0.0            ## shots a second, for the spin of the barrels
var _hold: BoneAttachment3D
var _gs: Skeleton3D
var _n := 0
var _clip := {}              ## name -> [frames, turns, places, seconds, loops, meters]
var _rest: Array[Vector3] = []
var _up := PackedByteArray()
var _q: Array[Quaternion] = []
var _p: Array[Vector3] = []
var _phase := 0.0
var _idle := 0.0
var _go := 0.0               ## 0 stands, 1 runs
var _steer := 0.0
var _steer_v := 0.0
var _wl := 0.0               ## how much he is leaning into a run to the left, to the right
var _wr := 0.0
var _side_x := 9999.0
var _side_v := 0.0           ## how fast he really moves across the hall
var _cad := 1.5              ## steps, in loops a second
var _over := {}              ## overlays: name -> seconds in
var _full := ""              ## a move that takes the whole body: die, cheer, home
var _full_t := 0.0
var _full_w := 0.0
var _kick := Vector2.ZERO    ## recoil: how far, how fast
var _spin := 0.0
var _spin_v := 0.0
var _belt := Vector4.ZERO
var _last_x := 0.0
var _ci := {}


func setup(who: String, gun_name: String, dir := "res://models/") -> void:
	var s: Node3D = load(dir + who + ".glb").instantiate()
	add_child(s)
	skel = s.find_children("*", "Skeleton3D", true, false)[0]
	body_mat = paint(s, who, dir)
	_n = skel.get_bone_count()
	_up.resize(_n); _q.resize(_n); _p.resize(_n); _rest.resize(_n)
	for b in _n:
		var id := skel.get_bone_name(b)
		_ci[id] = b
		if id in ["chest", "pad_r", "uarm_r", "farm_r", "gun"]: AIM[b] = 0.4 if id == "chest" else 0.12
		_up[b] = 1 if id in UPPER else 0
		_rest[b] = skel.get_bone_rest(b).origin
	var pl: AnimationPlayer = s.find_children("*", "AnimationPlayer", true, false)[0]
	for c in pl.get_animation_list(): _clip[c] = _read(pl.get_animation(c), c)
	pl.queue_free()
	_hold = BoneAttachment3D.new()
	skel.add_child(_hold)
	_hold.bone_name = "gun"
	arm(gun_name, dir)


static func paint(s: Node3D, id: String, dir: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://view/figure.gdshader")
	m.set_shader_parameter("skin", load(dir + id + ".png"))
	m.set_shader_parameter("detail", load(dir + id + "_n.png"))
	m.set_shader_parameter("away_", 1.0)
	for q in s.find_children("*", "MeshInstance3D", true, false):
		q.material_override = m
		q.custom_aabb = AABB(Vector3(-30, -10, -70), Vector3(60, 40, 90))      # the hall bends, so never cull by the straight box
	return m


const TINT := {"gun_fan": Color(0.10, 0.42, 0.40, 0.2), "gun_rapid": Color(0.75, 0.16, 0.10, 0.22), "gun_heavy": Color(0.16, 0.18, 0.30, 0.28), "gun_lens": Color(0.30, 0.55, 0.95, 0.2)}


func arm(gun_name: String, dir := "res://models/") -> void:
	var tint := Color(1, 1, 1, 0)
	if not ResourceLoader.exists(dir + gun_name + ".glb"):      # not remade yet: the chain gun in its color
		tint = TINT.get(gun_name, tint)
		gun_name = "gun_chain"
	if gun: gun.queue_free()
	gun = load(dir + gun_name + ".glb").instantiate()
	_hold.add_child(gun)
	gun.scale = Vector3.ONE * gun_size
	_gs = gun.find_children("*", "Skeleton3D", true, false)[0]
	gun_mat = paint(gun, gun_name, dir)
	gun_mat.set_shader_parameter("coat", tint)


func _read(a: Animation, id: String) -> Array:
	var f := maxi(1, int(round(a.length * 60.0)) + 1)
	var qs: Array[Quaternion] = []
	var ps: Array[Vector3] = []
	qs.resize(f * _n); ps.resize(f * _n)
	for b in _n:
		for i in f: ps[i * _n + b] = _rest[b]
	for t in a.get_track_count():
		var b := skel.find_bone(a.track_get_path(t).get_concatenated_subnames())
		if b < 0: continue
		for i in f:
			var at := minf(i / 60.0, a.length)
			if a.track_get_type(t) == Animation.TYPE_ROTATION_3D: qs[i * _n + b] = a.rotation_track_interpolate(t, at)
			elif a.track_get_type(t) == Animation.TYPE_POSITION_3D: ps[i * _n + b] = a.position_track_interpolate(t, at)
	return [f, qs, ps, (f - 1) / 60.0, id in ["walk", "run", "run_l", "run_r", "side_l", "side_r", "idle", "home", "cheer"], {"walk": 0.794, "run": 2.315, "run_l": 2.28, "run_r": 2.28, "side_l": 1.235, "side_r": 1.235}.get(id, 0.0)]


## Mixes one move into the pose. at = 0..1 through it, w = share, upper = only above the belt
## A blow or the bell never takes the gun off its line: his chest gives a little, the arm that holds it hardly
var AIM := {}


func _mix(id: String, at: float, w: float, upper := false) -> void:
	if w < 0.002: return
	var c: Array = _clip[id]
	var x: float = (fposmod(at, 1.0) if c[4] else clampf(at, 0.0, 1.0)) * (c[0] - 1)
	var i: int = mini(int(x), c[0] - 2)
	var t: float = x - i
	var qs: Array[Quaternion] = c[1]
	var ps: Array[Vector3] = c[2]
	var a := i * _n
	var e := a + _n
	for b in _n:
		if upper and _up[b] == 0: continue
		var part: float = w * float(AIM.get(b, 1.0)) if upper else w
		var q := qs[a + b].slerp(qs[e + b], t)
		var p := ps[a + b].lerp(ps[e + b], t)
		_q[b] = _q[b].slerp(q, part) if part < 0.998 else q
		_p[b] = _p[b].lerp(p, w)


func shot(strength := 1.0) -> void: _kick.y += 5.2 * strength
func hurt() -> void:
	if not _over.has("hit"): _over["hit"] = 0.0      # never started over half way, that would make him jump
func ring() -> void:
	if not _over.has("ring"): _over["ring"] = 0.0
func fall() -> void: _play("die")
func cheer(on: bool) -> void: _play("cheer" if on else "")
func home(on: bool) -> void: _play("home" if on else "")
func stand() -> void:
	_full = ""; _full_w = 0.0; _over.clear()
func _play(id: String) -> void:
	if id == _full: return
	if id != "": _full_t = 0.0
	_full = id


var _sway := Vector2.ZERO


func tick(dt: float, speed: float, steer: float) -> void:
	# steering is a weight on a spring, so he leans in and rolls out of it. How fast he really slides sideways sets his step
	var x := global_position.x
	_side_v = lerpf(_side_v, clampf((x - _side_x) / maxf(dt, 0.001), -14.0, 14.0) if _side_x < 1000.0 else 0.0, 1.0 - exp(-dt * 14.0))
	_side_x = x
	_steer_v += ((steer - _steer) * 150.0 - _steer_v * 21.0) * dt
	_steer = clampf(_steer + _steer_v * dt, -1.25, 1.25)
	var ease_ := 1.0 - exp(-dt * 11.0)
	var want := maxf(absf(_steer), minf(1.0, absf(_side_v) / 2.5)) * signf(_steer if absf(_steer) > 0.08 else _side_v)
	_wl = lerpf(_wl, smoothstep(0.05, 0.9, -want), ease_)
	_wr = lerpf(_wr, smoothstep(0.05, 0.9, want), ease_)
	_go = lerpf(_go, clampf(speed / 4.2, 0.0, 1.0), 1.0 - exp(-dt * 7.0))
	var walkish := 1.0 - smoothstep(0.30, 0.72, _go)
	var still := 1.0 - smoothstep(0.02, 0.45, _go)
	var across := absf(_side_v)
	var slant := smoothstep(0.6, 2.6, across / maxf(speed, 0.6)) * (1.0 - still)      # more sideways than forward: his feet cross the hall, not run up it
	var stride := lerpf(lerpf(2.315, 0.794, walkish * (1.0 - minf(1.0, across / 3.0))), 1.235, maxf(slant, still))
	var pace := sqrt(speed * speed + across * across)
	var beat_ := lerpf(maxf(speed, 1.2) / lerpf(2.315, 0.794, walkish), clampf(pace / stride, 1.2, 2.9), smoothstep(0.3, 1.6, across))
	_cad = lerpf(_cad, lerpf(beat_, clampf(across / 1.235, 1.6, 3.3), still), 1.0 - exp(-dt * 10.0))
	_phase = fposmod(_phase + dt * _cad, 1.0)
	_idle = fposmod(_idle + dt / 2.2, 1.0)
	_mix("run", _phase, 1.0)
	_mix("walk", _phase, walkish * (1.0 - minf(1.0, across / 3.0)))
	_mix("run_l", _phase, _wl * 0.9)
	_mix("run_r", _phase, _wr * 0.9)
	_mix("side_l", _phase, slant * _wl * 0.75)
	_mix("side_r", _phase, slant * _wr * 0.75)
	if still > 0.0:
		_mix("idle", _idle, still)
		_mix("side_l", _phase, sqrt(_wl) * still)
		_mix("side_r", _phase, sqrt(_wr) * still)
	for id in _over.keys():
		_over[id] += dt
		var L: float = _clip[id][3]
		var t: float = _over[id] / L
		if t >= 1.0:
			_over.erase(id)
			continue
		_mix(id, t, smoothstep(0.0, 0.16, t) * (1.0 - smoothstep(0.72, 1.0, t)), true)
	_full_w = move_toward(_full_w, 1.0 if _full != "" else 0.0, dt * (9.0 if _full == "die" else 4.5))
	if _full != "": _full_t += dt
	if _full_w > 0.0 and _full != "": _mix(_full, _full_t / _clip[_full][3], smoothstep(0.0, 1.0, _full_w))
	# recoil: a stiff spring through the gun, the arm and the chest
	var k := _kick
	for i in 3:
		k.y += (-k.x * 900.0 - k.y * 46.0) * dt / 3.0
		k.x += k.y * dt / 3.0
	_kick = Vector2(clampf(k.x, -0.04, 0.16), k.y)
	var kx := _kick.x
	for b in _n:
		skel.set_bone_pose_position(b, _p[b])
		skel.set_bone_pose_rotation(b, _q[b])
	# his chest comes a little after his feet, and his head stays level
	_sway.y += ((_side_v * 0.030 - _sway.x) * 190.0 - _sway.y * 17.0) * dt
	_sway.x = clampf(_sway.x + _sway.y * dt, -0.24, 0.24)
	if absf(_sway.x) > 0.002:
		_turn("chest", Vector3.BACK, _sway.x)
		_turn("head", Vector3.BACK, -_sway.x * 0.7)
	if absf(kx) > 0.0005:
		_turn("chest", Vector3.RIGHT, -kx * 0.55)
		_turn("head", Vector3.RIGHT, kx * 0.35)
		_turn("uarm_r", Vector3.RIGHT, kx * 1.1)
		_turn("gun", Vector3.RIGHT, -kx * 1.5)
		skel.set_bone_pose_position(_ci.gun, _p[_ci.gun] + _q[_ci.gun] * Vector3(0, 0, -kx))
	if _full_w < 0.5: _straight(1.0 - 2.0 * _full_w)
	_weapon(dt)


## Turns the arm at the shoulder so that the barrel points straight up the hall, whatever the rest of him is doing.
func _straight(w: float) -> void:
	var f := skel.get_bone_global_pose(_ci.gun).basis.z
	var off := atan2(f.x, f.z)
	var up := skel.get_bone_global_pose(skel.get_bone_parent(_ci.uarm_r)).basis.get_rotation_quaternion()
	var q := skel.get_bone_pose_rotation(_ci.uarm_r)
	skel.set_bone_pose_rotation(_ci.uarm_r, up.inverse() * Quaternion(Vector3.UP, -off * w) * up * q)


func _turn(id: String, axis: Vector3, by: float) -> void:
	var b: int = _ci[id]
	skel.set_bone_pose_rotation(b, skel.get_bone_pose_rotation(b) * Quaternion(axis, by))


func _weapon(dt: float) -> void:
	_spin_v = lerpf(_spin_v, minf(30.0, firing * 1.6 + (4.0 if firing > 0.0 else 0.0)), 1.0 - exp(-dt * 5.0))
	_spin = fposmod(_spin + dt * _spin_v, TAU * 8.0)
	var b := _gs.find_bone("barrels")
	if b >= 0: _gs.set_bone_pose_rotation(b, Quaternion(Vector3.BACK, _spin))
	b = _gs.find_bone("crank")
	if b >= 0: _gs.set_bone_pose_rotation(b, Quaternion(Vector3.RIGHT, _spin * 0.5))
	# the belt swings behind every move
	var x := global_position.x
	var ax := clampf((x - _last_x) / maxf(dt, 0.001), -12.0, 12.0)
	_last_x = x
	_belt.z += (-_belt.x * 130.0 - _belt.z * 9.0 + ax * 9.0) * dt
	_belt.w += (-_belt.y * 130.0 - _belt.w * 9.0 - _kick.y * 5.0 + sin(_phase * TAU * 2.0) * 14.0 * _go) * dt
	_belt.x = clampf(_belt.x + _belt.z * dt, -0.7, 0.7)
	_belt.y = clampf(_belt.y + _belt.w * dt, -0.5, 0.5)
	for i in 3:
		b = _gs.find_bone("belt%d" % (i + 1))
		if b >= 0: _gs.set_bone_pose_rotation(b, Quaternion(Vector3.BACK, _belt.x * (0.5 + 0.2 * i)) * Quaternion(Vector3.RIGHT, _belt.y * 0.6))


## Where the shots leave the gun.
func muzzle() -> Vector3: return skel.global_transform * skel.get_bone_global_pose(_ci.gun) * gun.transform * Vector3(0, 0, 1.02)      # from the bones as they stand now, the hand itself follows one picture later
