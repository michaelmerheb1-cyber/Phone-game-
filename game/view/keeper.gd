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
var _side_x := INF
var _side_v := 0.0           ## how fast he really moves across the hall
var _cad := 1.5              ## steps, in loops a second
var _over := {}              ## overlays: name -> seconds in
var _full := ""              ## a move that takes the whole body: die, cheer, home
var _full_t := 0.0
var _full_w := 0.0
var _transition := 1.0
var _from_q: Array[Quaternion] = []
var _from_p: Array[Vector3] = []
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
	_load = PACK.get(who, 0.4)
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
	_dip.y = minf(_dip.y + 2.5, 2.9)      # his knees give, his shoulders come up round his ears, the coat flies forward
	_hunch.y += 7.5
	_cloth.w += 5.5
	_pack.w += 3.0
func ring() -> void:
	if not _over.has("ring"): _over["ring"] = 0.0
	_dip.y += 1.3
	_cloth.w -= 4.0
func boost() -> void:      ## something great was picked up: he gathers himself, leaps, and punches the air with his free hand
	if _clip.has("boost") and not _over.has("hit"): _over["boost"] = 0.0
	_dip.y += 2.1
	_air = 0.0
func fall() -> void: _play("die")
func cheer(on: bool) -> void: _play("cheer" if on else "")
func win() -> void:      ## the hall is his: he leaps round to face you and cheers. May be called every picture.
	if _full == "cheer": return
	_play("cheer")
	_about = 0.001
	_air = 0.0
	_dip.y += 2.1
func home(on: bool) -> void: _play("home" if on else "")
func stand() -> void:
	_full = ""; _full_w = 0.0; _over.clear()
	_transition = 1.0

## The next position is a spawn, not a step across the hall.
func spawn_at(x: float) -> void:
	stand()
	_full_t = 0.0
	_side_x = INF
	_last_x = x
	_side_v = 0.0
	_was_v = 0.0
	_phase = 0.0
	_idle = 0.0
	_go = 0.0
	_cad = 1.5
	_steer = 0.0
	_steer_v = 0.0
	_wl = 0.0
	_wr = 0.0
	_air = -1.0
	_about = 0.0
	_kick = Vector2.ZERO
	_sway = Vector2.ZERO
	_dip = Vector2.ZERO
	_hunch = Vector2.ZERO
	_cloth = Vector4.ZERO
	_pack = Vector4.ZERO
	_spin = 0.0
	_spin_v = 0.0
	_belt = Vector4.ZERO


func _play(id: String) -> void:
	if id == _full: return
	# At the tower both clips have full weight. Start from the last
	# displayed pose, including any unfinished transition.
	if _full in ["home", "cheer"] and id in ["home", "cheer"] and _full_w > 0.0:
		_from_q = _q.duplicate()
		_from_p = _p.duplicate()
		_transition = 0.0
	else:
		_transition = 1.0
	if id != "": _full_t = 0.0
	_full = id


var _sway := Vector2.ZERO
var _dip := Vector2.ZERO        ## how far his knees give, in metres, and how fast
var _hunch := Vector2.ZERO
var _about := 0.0        ## above zero: how long he has been turning round
var _air := -1.0        ## how long ago the leap of a big pick-up began
const LEAP := Vector3(0.20, 0.46, 0.34)      ## after how long he leaves the floor, for how long, how high
var _cloth := Vector4.ZERO      ## where the hem hangs beside its rest: across, ahead, and how fast. It comes after everything he does
var _pack := Vector4.ZERO       ## the same for the weight on his back
var _was_v := 0.0
const PACK := {"bellkeeper": 1.0, "grinder": 0.45, "sexton": 0.4, "cantor": 0.3, "glazier": 0.45}
var _load := 1.0


func tick(dt: float, speed: float, steer: float) -> void:
	# steering is a weight on a spring, so he leans in and rolls out of it. How fast he really slides sideways sets his step
	var x := global_position.x
	_side_v = lerpf(_side_v, clampf((x - _side_x) / maxf(dt, 0.001), -14.0, 14.0) if is_finite(_side_x) else 0.0, 1.0 - exp(-dt * 14.0))
	_side_x = x
	# Large frame times destabilize these springs. Substep the dynamics,
	# then sample and upload the skeleton just once per rendered frame.
	var steps := maxi(1, ceili(dt * 60.0))
	var h := dt / steps
	for i in steps:
		_steer_v += ((steer - _steer) * 150.0 - _steer_v * 21.0) * h
		_steer = clampf(_steer + _steer_v * h, -1.25, 1.25)
		_sway.y += ((_side_v * 0.030 - _sway.x) * 190.0 - _sway.y * 17.0) * h
		_sway.x = clampf(_sway.x + _sway.y * h, -0.24, 0.24)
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
	if _transition < 1.0:
		_transition = minf(1.0, _transition + dt / 0.43)
		var blend := smoothstep(0.0, 1.0, _transition)
		for b in _n:
			_q[b] = _from_q[b].slerp(_q[b], blend)
			_p[b] = _from_p[b].lerp(_p[b], blend)
	# recoil: a stiff spring through the gun, the arm and the chest
	var k := _kick
	for i in 3 * steps:
		k.y += (-k.x * 900.0 - k.y * 46.0) * h / 3.0
		k.x += k.y * h / 3.0
	_kick = Vector2(clampf(k.x, -0.04, 0.16), k.y)
	var kx := _kick.x
	for b in _n:
		skel.set_bone_pose_position(b, _p[b])
		skel.set_bone_pose_rotation(b, _q[b])
	if _about > 0.0 and _full != "cheer": _about = 0.0
	if _about > 0.0: _about += dt
	skel.rotation.y = 2.72 * smoothstep(LEAP.x - 0.05, LEAP.x + LEAP.y + 0.05, _about)
	_loose(dt)
	# his chest comes a little after his feet, and his head stays level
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


func _swing(id: String, axis: Vector3, by: float) -> void:
	var b: int = _ci.get(id, -1)
	if b >= 0 and absf(by) > 0.002: skel.set_bone_pose_rotation(b, Quaternion(axis, by) * skel.get_bone_pose_rotation(b))


## Everything on him that has a weight of its own: knees, shoulders, the hem of the coat, what he carries on his back.
func _loose(dt: float) -> void:
	var steps := maxi(2, ceili(dt * 60.0))
	var h := dt / steps
	var side := -_side_v      # his own left and right, he looks up the hall
	var jerk := clampf((side - _was_v) / maxf(dt, 0.004), -60.0, 60.0)
	_was_v = side
	for i in steps:
		_dip.y += (-_dip.x * 210.0 - _dip.y * 17.0) * h
		_dip.x = clampf(_dip.x + _dip.y * h, -0.03, 0.12)
		_hunch.y += (-_hunch.x * 170.0 - _hunch.y * 17.0) * h
		_hunch.x = clampf(_hunch.x + _hunch.y * h, -0.1, 0.5)
		_cloth.z += ((-side * 0.075 - _cloth.x) * 95.0 - _cloth.z * 8.5 - jerk * 0.10) * h
		_cloth.w += (-_cloth.y * 95.0 - _cloth.w * 8.5 - _dip.y * 6.0) * h
		_cloth.x = clampf(_cloth.x + _cloth.z * h, -0.62, 0.62)
		_cloth.y = clampf(_cloth.y + _cloth.w * h, -0.45, 0.45)
		_pack.z += ((-side * 0.034 - _pack.x) * 60.0 - _pack.z * 5.0 - jerk * 0.07) * h
		_pack.w += (-_pack.y * 70.0 - _pack.w * 6.0 + _dip.y * 5.0) * h
		_pack.x = clampf(_pack.x + _pack.z * h, -0.34, 0.34)
		_pack.y = clampf(_pack.y + _pack.w * h, -0.22, 0.22)
	var on := 1.0 - _full_w
	if _air >= 0.0:      # up, the hem of the coat stays behind and then falls over him, and down on bent knees
		var a := (_air - LEAP.x) / LEAP.y
		_air += dt
		if a > 0.0 and a < 1.0:
			var up := 4.0 * a * (1.0 - a)
			skel.set_bone_pose_position(_ci.hips, skel.get_bone_pose_position(_ci.hips) + Vector3(0, up * LEAP.z * (0.0 if _full == "die" else 1.0), 0))
			_cloth.w -= (0.5 - a) * 90.0 * dt
			_swing("thigh_l", Vector3.RIGHT, -0.5 * up * on)
			_swing("shin_l", Vector3.RIGHT, 0.9 * up * on)
			_swing("shin_r", Vector3.RIGHT, 0.5 * up * on)
		elif a >= 1.0:
			_air = -1.0
			_dip.y = 2.2
			_cloth.w -= 3.0
			_pack.w += 2.0
	var low := maxf(0.0, _dip.x) * on
	if low > 0.001:      # hips go down, knees go out in front, the feet stay where they are
		var b := sqrt(low / 0.22)
		skel.set_bone_pose_position(_ci.hips, skel.get_bone_pose_position(_ci.hips) + Vector3(0, -low, 0))
		for s in ["l", "r"]:
			_swing("thigh_" + s, Vector3.RIGHT, -b * 0.87)
			_swing("shin_" + s, Vector3.RIGHT, b * 1.87)
			_swing("foot_" + s, Vector3.RIGHT, -b)
	_swing("pad_l", Vector3.BACK, _hunch.x * 0.9 * on)
	_swing("pad_r", Vector3.BACK, -_hunch.x * 0.5 * on)
	_swing("head", Vector3.RIGHT, _hunch.x * 0.75 * on)
	if absf(_hunch.x) > 0.004:      # he folds over the blow, the arm with the gun does not
		var up_ := skel.get_bone_global_pose(skel.get_bone_parent(_ci.uarm_r)).basis.get_rotation_quaternion()
		var was := up_ * skel.get_bone_pose_rotation(_ci.uarm_r)
		_swing("chest", Vector3.RIGHT, _hunch.x * 0.8 * on)
		up_ = skel.get_bone_global_pose(skel.get_bone_parent(_ci.uarm_r)).basis.get_rotation_quaternion()
		skel.set_bone_pose_rotation(_ci.uarm_r, up_.inverse() * was)
	for id in HEM:      # a panel flies out freely, but it can hardly go in, his legs are there
		var o: Vector3 = HEM[id]
		var d := (o.x * _cloth.x + o.z * _cloth.y) * on
		_swing(id, Vector3.DOWN.cross(o).normalized(), d if d > 0.0 else d * 0.12)
	_swing("bell", Vector3.DOWN.cross(Vector3.RIGHT), _pack.x * _load * on)
	_swing("bell", Vector3.DOWN.cross(Vector3.BACK), minf(0.0, _pack.y) * _load * on)
	_swing("clap", Vector3.DOWN.cross(Vector3.RIGHT), (_pack.x * 1.5 - _pack.z * 0.09) * _load * on)


const HEM := {"sk_fl": Vector3(0.5, 0, 0.86), "sk_l": Vector3(1, 0, 0), "sk_bl": Vector3(0.5, 0, -0.86), "sk_br": Vector3(-0.5, 0, -0.86), "sk_r": Vector3(-1, 0, 0), "sk_fr": Vector3(-0.5, 0, 0.86)}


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
	var steps := maxi(1, ceili(dt * 60.0))
	var h := dt / steps
	for i in steps:
		_belt.z += (-_belt.x * 130.0 - _belt.z * 9.0 + ax * 9.0) * h
		_belt.w += (-_belt.y * 130.0 - _belt.w * 9.0 - _kick.y * 5.0 + sin(_phase * TAU * 2.0) * 14.0 * _go) * h
		_belt.x = clampf(_belt.x + _belt.z * h, -0.7, 0.7)
		_belt.y = clampf(_belt.y + _belt.w * h, -0.5, 0.5)
	for i in 3:
		b = _gs.find_bone("belt%d" % (i + 1))
		if b >= 0: _gs.set_bone_pose_rotation(b, Quaternion(Vector3.BACK, _belt.x * (0.5 + 0.2 * i)) * Quaternion(Vector3.RIGHT, _belt.y * 0.6))


## Where the shots leave the gun.
func muzzle() -> Vector3: return skel.global_transform * skel.get_bone_global_pose(_ci.gun) * gun.transform * Vector3(0, 0, 1.02)      # from the bones as they stand now, the hand itself follows one picture later


## Where the left (0) or right (1) boot is, in the hall.
func foot(k: int) -> Vector3: return skel.global_transform * skel.get_bone_global_pose(_ci["foot_l" if k == 0 else "foot_r"]).origin
