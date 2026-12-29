class_name Sim
extends RefCounted
## All the rules of a run and nothing about drawing, so a computer player can test it.
## The hall runs along z. The hero stands at z = 0 and monsters come from z = -52.
## Monsters and shots are kept in plain arrays because there can be hundreds of each.

const HALF := 3.6          ## how far left or right the hero can walk
const FAR := -52.0
const MAX_M := 340         ## most monsters at once
const MAX_S := 380         ## most shots at once
const ROW := 1.0           ## space between rows of a wave
const COL := 0.8
const WALK := 3.0          ## how fast the hall moves past
const BASE_RATE := 6.5
const SHOT_SPEED := 40.0
const BPM := 128.0
const GOLD := 0.28
static var RAMP := 0.85
static var FILL := 0.13
static var BOSS := 300.0
static var FIRST := 16.0
const GX := 9
const GZ := 64

enum { HIT_SHOT, HIT_GIANT, HIT_ARC, HIT_BURN, HIT_ROT, HIT_ECHO, HIT_BELL, HIT_BLAST, HIT_STRIKE, HIT_POOL }
enum { S_WALK, S_CHARGE, S_SHIELD, S_HIDE, S_RUSHED, S_BOSS }

# ---- run
var rng := RandomNumberGenerator.new()
var hall_no := 1
var hall_id := "crypt"
var visited: Array = []
var wins := 0
var endless := false
var gold := 0.0
var seals := 0
var embers := 0
var wicks := 0
var kills := 0
var runes := {}            ## id -> how many
var gems := {}
var rune_gems := {}        ## special gems: rune id -> true
var items := {}            ## id -> how many
var hp := 1000.0
var dice := 1
var revived := false
var time := 0.0
var beat_now := -1.0       ## the music's beat, set by the game. Tests leave it alone.
var S := {}                ## the numbers that come out of runes, gems and items

# ---- hall
var phase := "walk"        ## walk, rush, boss, won, spare, keep, shop, door, dead
var t := 0.0
var length := 104.0
var plan: Array = []
var rows: Array = []       ## rows of monsters still to come
var row_t := 0.0
var gates: Array = []
var drops: Array = []
var zones: Array = []
var pools: Array = []
var events: Array = []     ## things the picture and sound react to
var offers: Array = []
var doors: Array = []
var broken_left := 0

# ---- hero
var x := 0.0
var tx := 0.0
var stun := 0.0
var safe := 0.0
var cool := 0.0
var volley := 0
var burst_q: Array = []
var bell := 0.0            ## 0..1
var bell_on := 0.0         ## seconds left of ringing
var bell_again := 0.0
var auto_bell := true
var flare := 0.0           ## 0..1
var flare_on := 0.0
var surge := 1.0
var surge_t := 0.0
var fire_t := 0.0
var speed_t := 0.0
var streak := 0
var debt := 0.0
var beam_t := 0.0
var trail_t := 0.0
var moth_t := 0.0
var fired := 0             ## shots made this step, for sound and flash

# ---- monsters
var n := 0
var mx := PackedFloat32Array()
var mz := PackedFloat32Array()
var mhp := PackedFloat32Array()
var mmax := PackedFloat32Array()
var mr := PackedFloat32Array()
var mv := PackedFloat32Array()
var mk := PackedInt32Array()
var ms := PackedInt32Array()
var mt := PackedFloat32Array()
var mhit := PackedFloat32Array()
var mseed := PackedFloat32Array()
var mburn := PackedFloat32Array()
var mburnt := PackedFloat32Array()
var mrot := PackedFloat32Array()
var mrott := PackedFloat32Array()
var mmarks := PackedInt32Array()
var mecho := PackedFloat32Array()
var mechot := PackedFloat32Array()
var mpop := PackedFloat32Array()
var mpopt := PackedFloat32Array()
var mpopk := PackedInt32Array()
var mpush := PackedFloat32Array()
var mshield := PackedFloat32Array()
var mid := PackedInt32Array()
var _next_id := 1
var boss := -1             ## place of the boss in the arrays
var boss_id := 0
var boss_def := {}
var boss_t := 0.0
var boss_step := 0
var boss_crowd := 2.0

# ---- shots
var sn := 0
var sx := PackedFloat32Array()
var sz := PackedFloat32Array()
var svx := PackedFloat32Array()
var sd := PackedFloat32Array()
var sr := PackedFloat32Array()
var sp := PackedInt32Array()
var sl := PackedInt32Array()
var sk := PackedInt32Array()

var _head := PackedInt32Array()
var _nxt := PackedInt32Array()
var _val := PackedInt32Array()
var _cells := 0
var _tick := 0
var _dps_t := 0.0
var shot_cap := MAX_S      ## the picture lowers this on slow phones


func _init(seed_no := 0) -> void:
	if seed_no: rng.seed = seed_no
	else: rng.randomize()
	for a in [mx, mz, mhp, mmax, mr, mv, mt, mhit, mseed, mburn, mburnt, mrot, mrott, mecho, mechot, mpop, mpopt, mpush, mshield]:
		a.resize(MAX_M)
	for a in [mk, ms, mmarks, mpopk, mid]:
		a.resize(MAX_M)
	for a in [sx, sz, svx, sd, sr]:
		a.resize(MAX_S)
	for a in [sp, sl, sk]:
		a.resize(MAX_S)
	_resize_all()
	calc()
	hp = S.hp
	start_hall("crypt")


# Packed arrays are copied when put in a list, so size them one by one.
func _resize_all() -> void:
	mx.resize(MAX_M); mz.resize(MAX_M); mhp.resize(MAX_M); mmax.resize(MAX_M); mr.resize(MAX_M); mv.resize(MAX_M)
	mk.resize(MAX_M); ms.resize(MAX_M); mt.resize(MAX_M); mhit.resize(MAX_M); mseed.resize(MAX_M)
	mburn.resize(MAX_M); mburnt.resize(MAX_M); mrot.resize(MAX_M); mrott.resize(MAX_M); mmarks.resize(MAX_M)
	mecho.resize(MAX_M); mechot.resize(MAX_M); mpop.resize(MAX_M); mpopt.resize(MAX_M); mpopk.resize(MAX_M)
	mpush.resize(MAX_M); mshield.resize(MAX_M); mid.resize(MAX_M)
	sx.resize(MAX_S); sz.resize(MAX_S); svx.resize(MAX_S); sd.resize(MAX_S); sr.resize(MAX_S)
	sp.resize(MAX_S); sl.resize(MAX_S); sk.resize(MAX_S)
	_head.resize(GX * GZ); _nxt.resize(MAX_M * 12); _val.resize(MAX_M * 12)


func ev(k: String, a = 0.0, b = 0.0, c = 0.0, d = 0) -> void:
	if events.size() < 260:
		events.append([k, a, b, c, d])


# ------------------------------------------------------------------ numbers

func calc() -> void:
	var m := {}
	for id in runes:
		_add(m, DB.rune[id].mods, runes[id])
	for id in rune_gems:
		_add(m, DB.rune[id].gem_mods, 1)
	for id in gems:
		_add(m, DB.gem[id].mods, gems[id])
	for id in items:
		_add(m, DB.item[id].mods, items[id])
	var g := func(k: String) -> float: return m.get(k, 0.0)
	var rich := floorf(gold / 500.0)
	var weight := maxf(0.0, g.call("weight"))
	var slow := 100.0 / (100.0 + weight * 0.35)
	var armor: float = g.call("armor") + g.call("rich_armor") * rich
	var trade: float = armor * minf(1.0, g.call("trade_skin"))
	armor -= trade
	S = m
	S.weight_now = weight
	S.armor_now = armor
	S.hp = maxf(60.0, roundf((1000.0 + g.call("hp") + embers * 10.0 + seals_ever * (10.0 + g.call("seal_hp"))) * maxf(0.2, 1.0 + g.call("hp_mul"))))
	S.regen_now = (3.0 + g.call("regen") + g.call("rich_regen") * rich) * (1.0 + g.call("regen_mul"))
	S.damage = (15.0 + g.call("dmg") + g.call("rich_dmg") * rich + weight * g.call("weight_dmg") + trade) * (1.0 + g.call("dmg_mul"))
	S.firerate = BASE_RATE * (1.0 + g.call("rate") + g.call("rich_rate") * rich) * (1.0 + g.call("rate_mul")) * slow
	S.steer = 13.0 * (1.0 + g.call("move")) * (1.0 if g.call("strong_back") > 0.0 else slow)
	S.body = 0.55 * (1.0 + 0.8 * g.call("size"))
	S.shot_r = 0.16 * (1.0 + g.call("radius"))
	S.shot_v = SHOT_SPEED * (1.0 + g.call("shot_speed")) * (0.55 if g.call("halo") > 0.0 else 1.0)
	S.scatter = maxf(0.0, g.call("noise"))
	S.bell_time_now = 14.0 / (1.0 + g.call("bell_cd"))
	S.bell_len = 2.5 + g.call("bell_time")
	S.bell_hit = (60.0 + 5.0 * S.damage) * (1.0 + g.call("bell_dmg")) * (1.0 + g.call("toll"))
	S.bell_far = 15.0 + 25.0 * minf(1.0, g.call("toll"))
	S.flare_len = 4.0 + g.call("flare_time")
	S.flare_kills = maxf(4.0, 14.0 * (1.0 - minf(0.7, g.call("flare_need"))))
	S.goldx = maxf(0.1, 1.0 + g.call("gold"))


var seals_ever := 0


func _add(m: Dictionary, mods: Dictionary, k: float) -> void:
	for s in mods:
		m[s] = m.get(s, 0.0) + mods[s] * k


func stat(k: String) -> float:
	return S.get(k, 0.0)


func add_rune(id: String, count := 1) -> void:
	runes[id] = runes.get(id, 0) + count
	_recalc_keep()


func add_gem(id: String) -> void:
	gems[id] = gems.get(id, 0) + 1
	_recalc_keep()


func _recalc_keep() -> void:
	var was: float = S.hp
	calc()
	if S.hp > was: hp += S.hp - was
	hp = minf(hp, S.hp)


## Health of one Cinderling right now. Doubles every hall and grows inside a hall.
func crowd_hp() -> float:
	var h := FIRST * pow(2.0, mini(hall_no, 6) - 1)
	if hall_no > 6: h *= pow(3.0, hall_no - 6)
	return h * (1.0 + RAMP * minf(1.0, t / length))


# ------------------------------------------------------------------ hall

func start_hall(id: String) -> void:
	hall_id = id
	visited.append(id)
	phase = "walk"
	t = 0.0
	n = 0
	sn = 0
	boss = -1
	x = 0.0
	tx = 0.0
	gates.clear(); drops.clear(); zones.clear(); pools.clear(); rows.clear(); burst_q.clear()
	bell = 0.35
	flare = 0.0
	bell_on = 0.0
	flare_on = 0.0
	surge = 1.0
	surge_t = 0.0
	streak = 0
	stun = 0.0
	dice += 1 + int(stat("dice"))
	hp = minf(S.hp, hp + S.hp * 0.35)
	plan = [[3.0, "rune"], [17.0, "gem"], [31.0, "rune"], [45.0, "rune"], [59.0, "gem"], [73.0, "rune"], [82.0, "surge"], [89.0, "rush"], [104.0, "boss"]]
	_queue_wave()
	row_t = 0.0
	# the first rows are already on their way, so nobody waits for the game to begin
	for i in 14:
		_spawn_row(FAR + 34.0 - i * ROW)
	ev("hall")


func tier() -> int:
	var f := t / length * 2.6 + (hall_no - 1) * 0.55
	return clampi(int(f + rng.randf_range(-0.7, 0.7)), 0, 3)


func _queue_wave() -> void:
	var want := tier()
	var pick: Array = DB.waves.filter(func(w): return int(w.tier) == want)
	var w: Dictionary = pick[rng.randi() % pick.size()]
	var flip := rng.randf() < 0.5
	for r in w.rows:
		rows.append((r as String).reverse() if flip else r)
	# breathing room, less of it later on
	var gap := int(rng.randf_range(1.0, 3.5) * (1.4 - minf(1.0, t / length + (hall_no - 1) * 0.12)))
	for i in gap:
		rows.append(".........")


const LETTER := {"c": "cinderling", "g": "gilt", "l": "lead", "p": "censer", "r": "ramhorn", "b": "powderback", "d": "doorman", "z": "raiser"}


func _spawn_row(z: float) -> void:
	if rows.is_empty(): _queue_wave()
	var r: String = rows.pop_front()
	for i in 9:
		var ch := r[i]
		# empty places fill up as the hall goes on
		if ch == "." and rng.randf() < FILL * t / length + 0.05 * (hall_no - 1): ch = "c"
		if ch == ".": continue
		var id: String = LETTER.get(ch, "")
		if ch == "s":
			id = DB.hall[hall_id].special
			if id == "": id = "ramhorn"
		elif ch == "h":
			id = ["helper_die", "helper_bell", "helper_fire", "helper_speed"][rng.randi() % 4]
		elif ch == "c":
			if rng.randf() < 0.012 * (1.0 + 2.0 * stat("gilts")): id = "gilt"
			elif rng.randf() < 0.008 * (1.0 + 2.0 * stat("leads")): id = "lead"
		spawn(DB.kind[id], (i - 4) * COL + rng.randf_range(-0.07, 0.07), z + rng.randf_range(-0.1, 0.1))


func spawn(k: int, px: float, pz: float, hp_mul := 1.0) -> int:
	if n >= MAX_M: return -1
	var d: Dictionary = DB.monsters[k]
	var i := n
	n += 1
	mx[i] = px; mz[i] = pz
	mhp[i] = maxf(1.0, roundf(crowd_hp() * d.hp * hp_mul))
	mmax[i] = mhp[i]
	mr[i] = d.radius; mv[i] = d.speed
	mk[i] = k; ms[i] = S_WALK; mt[i] = 0.0; mhit[i] = 0.0
	mseed[i] = rng.randf()
	mburn[i] = 0.0; mburnt[i] = 0.0; mrot[i] = 0.0; mrott[i] = 0.0; mmarks[i] = 0
	mecho[i] = 0.0; mechot[i] = 0.0; mpop[i] = 0.0; mpopt[i] = 0.0; mpopk[i] = 0
	mpush[i] = 0.0; mshield[i] = 0.0
	mid[i] = _next_id
	_next_id += 1
	var act: String = d.get("act", "")
	if act == "shield":
		ms[i] = S_SHIELD
		mshield[i] = d.shield
	elif act == "hide":
		ms[i] = S_HIDE
		mv[i] = 0.0
	return i


func _remove(i: int) -> void:
	n -= 1
	if i == n:
		if boss == i: boss = -1
		return
	var j := n
	mx[i] = mx[j]; mz[i] = mz[j]; mhp[i] = mhp[j]; mmax[i] = mmax[j]; mr[i] = mr[j]; mv[i] = mv[j]
	mk[i] = mk[j]; ms[i] = ms[j]; mt[i] = mt[j]; mhit[i] = mhit[j]; mseed[i] = mseed[j]
	mburn[i] = mburn[j]; mburnt[i] = mburnt[j]; mrot[i] = mrot[j]; mrott[i] = mrott[j]; mmarks[i] = mmarks[j]
	mecho[i] = mecho[j]; mechot[i] = mechot[j]; mpop[i] = mpop[j]; mpopt[i] = mpopt[j]; mpopk[i] = mpopk[j]
	mpush[i] = mpush[j]; mshield[i] = mshield[j]; mid[i] = mid[j]
	if boss == j: boss = i


# ------------------------------------------------------------------ gates

func _gate(kind: String) -> void:
	var g := {"kind": kind, "z": -46.0, "used": false}
	_fill_gate(g)
	gates.append(g)
	ev("gate")


func _fill_gate(g: Dictionary) -> void:
	if g.kind == "surge":
		var o: Array = [{"m": 5.0, "s": 6.0}, {"m": 10.0, "s": 5.0}, {"m": 20.0, "s": 4.0}, {"m": 50.0, "s": 2.5}]
		var a := rng.randi() % 3
		var pair := [o[a], o[a + 1]]
		if rng.randf() < 0.5: pair.reverse()
		g.l = pair[0]
		g.r = pair[1]
		return
	var pool: Array = []
	if g.kind == "gem":
		for e in DB.gems: pool.append(e.id)
	else:
		pool = rune_pool()
	g.l = pool[rng.randi() % pool.size()]
	g.r = g.l
	while g.r == g.l:
		g.r = pool[rng.randi() % pool.size()]


## Runes join as their hall is reached.
func rune_pool() -> Array:
	var out: Array = []
	for r in DB.runes:
		if r.hall in visited: out.append(r.id)
	return out


func reroll() -> bool:
	if dice <= 0: return false
	for g in gates:
		if g.kind != "surge" and not g.used and g.z < -3.0:
			dice -= 1
			_fill_gate(g)
			ev("dice")
			return true
	return false


func _take(g: Dictionary) -> void:
	var o = g.l if x < 0.0 else g.r
	if g.kind == "surge":
		surge = o.m
		surge_t = o.s
		ev("surge", o.m)
	elif g.kind == "gem":
		add_gem(o)
		ev("gem", x, 0.0, 0.0, o)
	else:
		add_rune(o)
		ev("rune", x, 0.0, 0.0, o)


# ------------------------------------------------------------------ hurting

func _hit(i: int, dmg: float, kind: int) -> void:
	if mhp[i] <= 0.0: return
	if ms[i] == S_SHIELD and kind != HIT_BELL and kind != HIT_BLAST:
		mshield[i] -= 1.0
		mhit[i] = 1.0
		if mshield[i] <= 0.0:
			ms[i] = S_CHARGE
			ev("shield", mx[i], mz[i])
		return
	var left := mhp[i] - dmg
	mhp[i] = left
	mhit[i] = 1.0
	mpop[i] += dmg
	if kind != HIT_SHOT or mpopt[i] <= 0.0: mpopk[i] = kind
	if mpopt[i] <= 0.0: mpopt[i] = 0.14
	if left <= 0.0: _killed(i, kind)


func _killed(i: int, kind: int) -> void:
	mhp[i] = 0.0
	kills += 1
	var d: Dictionary = DB.monsters[mk[i]]
	var px := mx[i]
	var pz := mz[i]
	if i == boss:
		_boss_down()
		return
	streak += 1
	var crowd: bool = d.part == "crowd"
	var worth: float = d.gold * GOLD * (1.0 + (hall_no - 1) * 0.35)
	if d.id == "gilt":
		gilts += 1
		worth += minf(gilts, 60) * 0.1
		if stat("greedy") > 0.0: _gild_near(px, pz)
	worth *= S.goldx * streak_x() * (2.0 if phase == "rush" else 1.0)
	if stat("poor") > 0.0: worth *= 0.0 if crowd else 3.0
	gold += worth
	ev("die", px, pz, mr[i], mk[i])
	if worth >= 6.0: ev("gold", px, pz, worth)
	if pz > (-6.0 if stat("flare_reach") <= 0.0 else -11.0): _close_kill(px, pz)
	if mrot[i] > 0.0:
		for j in n:
			if j != i and mhp[j] > 0.0 and absf(mx[j] - px) < 1.6 and absf(mz[j] - pz) < 1.6:
				mrot[j] += mrot[i] * 0.6
				mrott[j] = 5.0
	match d.get("drop", ""):
		"gem":
			drops.append({"kind": "gem", "id": DB.gems[int(mseed[i] * 4.999)].id, "x": px, "z": pz})
			if stat("loud") > 0.0: _blast(px, pz, 2.4, mmax[i], i)
		"seal": drops.append({"kind": "seal", "id": "", "x": px, "z": pz})
		"ember":
			if rng.randf() < 0.25: drops.append({"kind": "ember", "id": "", "x": px, "z": pz})
	match d.get("act", ""):
		"explode":
			var r: float = 2.7 * (1.0 + stat("boom"))
			ev("boom", px, pz, r)
			_blast(px, pz, r, mmax[i] * 0.5, i)
			if stat("hungry") > 0.0: heal(S.hp * 0.12)
		"split":
			if mmax[i] > crowd_hp() * 3.0:
				for q in [-0.5, 0.5]:
					var s := spawn(mk[i], px + q, pz, 0.35)
					if s >= 0: mr[s] = 0.34
		"charge":
			if stat("safe") > 0.0: safe = maxf(safe, 1.0)
	match d.get("boon", ""):
		"die": dice += 1; ev("boon", px, pz, 0.0, "+1 die")
		"bell": bell = 1.0; ev("boon", px, pz, 0.0, "Bell full")
		"fire": fire_t = 6.0; ev("boon", px, pz, 0.0, "Fire shots")
		"speed": speed_t = 6.0; ev("boon", px, pz, 0.0, "Quick feet")


var gilts := 0


func _gild_near(px: float, pz: float) -> void:
	for j in n:
		if mk[j] == 0 and mhp[j] > 0.0 and absf(mx[j] - px) < 2.0 and absf(mz[j] - pz) < 2.0:
			mk[j] = DB.kind["gilt"]
			return


func streak_x() -> float:
	return 1.0 + minf(4.0, floorf(streak / 50.0) * 0.5)


func _blast(px: float, pz: float, r: float, dmg: float, skip: int) -> void:
	for j in n:
		if j == skip or mhp[j] <= 0.0: continue
		var dx := mx[j] - px
		var dz := mz[j] - pz
		if dx * dx + dz * dz < (r + mr[j]) * (r + mr[j]): _hit(j, dmg, HIT_BLAST)


func _close_kill(px: float, pz: float) -> void:
	if flare_on <= 0.0 or stat("flare_stack") > 0.0:
		flare += 1.0 / S.flare_kills
		if flare >= 1.0:
			flare = 0.0
			flare_on = minf(flare_on + S.flare_len, S.flare_len * (1.0 + stat("flare_stack")))
			cool = 0.0
			ev("flare")
	if stat("pool") > 0.0 and pools.size() < 14:
		pools.append({"x": px, "z": pz, "r": 0.9, "t": 2.5, "d": 8.0 * stat("pool") + S.damage * 0.5 * stat("pool"), "fire": false})


func heal(v: float) -> void:
	hp = minf(S.hp, hp + v)


func armor() -> float:
	var a: float = S.armor_now
	if flare_on > 0.0: a += stat("flare_armor")
	if bell < 1.0: a += stat("quiet")
	return a


func hurt(raw: float, why := "") -> void:
	if safe > 0.0 or phase == "won": return
	var a := armor()
	var d := maxf(minf(raw, 1.0), raw - a)
	if stat("debt") > 0.0: debt += minf(raw, a) * 0.4 * stat("debt") * 4.0
	hp -= d
	ev("hurt", d, 0.0, 0.0, why)
	if stat("grudge") > 0.0: _strike_tough(raw * 1.5 * stat("grudge") + S.damage * 6.0, 14.0 + 10.0 * stat("grudge_reach"))
	if stat("spite") > 0.0:
		ev("spite")
		for j in n:
			if mhp[j] > 0.0 and mz[j] > -7.0 - 6.0 * stat("spite_reach"): _hit(j, raw * stat("spite") + S.damage * 3.0, HIT_STRIKE)
	if hp <= 0.0:
		if items.get("match", 0) > 0:
			items.erase("match")
			calc()
			hp = S.hp * 0.5
			safe = 2.0
			ev("saved")
			return
		hp = 0.0
		phase = "dead"
		ev("dead")


func revive() -> void:
	revived = true
	hp = S.hp * 0.7
	safe = 3.0
	zones.clear()
	phase = "boss" if boss >= 0 else ("rush" if t > 89.0 else "walk")
	for j in n:
		if j != boss and mz[j] > -14.0: mhp[j] = 0.0
	ev("saved")


func _strike_tough(dmg: float, reach: float) -> void:
	var best := -1
	var top := 0.0
	for j in n:
		if mz[j] > -reach and mhp[j] > top:
			top = mhp[j]
			best = j
	if best >= 0:
		ev("strike", mx[best], mz[best])
		_hit(best, dmg, HIT_STRIKE)


# ------------------------------------------------------------------ bell

func ring() -> void:
	if bell < 1.0 or phase in ["won", "dead"]: return
	bell = 0.0
	_ring_now()
	if stat("bell_twice") > 0.0: bell_again = 0.5


func _ring_now() -> void:
	bell_on = S.bell_len
	gold += stat("ring_gold")
	ev("bell", S.bell_far)
	var f: float = -S.bell_far
	var wide := 3.6 + 1.6 * stat("slam_wide")
	for j in n:
		if mhp[j] <= 0.0 or mz[j] < f: continue
		if j == boss and mz[j] < f: continue
		var d: float = S.bell_hit
		if stat("slam") > 0.0 and mz[j] > -wide and absf(mx[j] - x) < wide: d += S.damage * 12.0 * stat("slam")
		if j != boss: mpush[j] = 6.0 + 14.0 * stat("bell_push")
		_hit(j, d, HIT_BELL)
	if stat("loaded") > 0.0:
		_shot(x, 0.0, S.damage * 45.0 * stat("loaded"), 1.1, 6 + int(stat("loaded_pierce")) * 2, HIT_GIANT)


# ------------------------------------------------------------------ gun

func _shot(px: float, vx: float, d: float, r: float, p: int, k: int) -> void:
	if sn >= mini(shot_cap, MAX_S): return
	sx[sn] = px; sz[sn] = -0.9; svx[sn] = vx; sd[sn] = d; sr[sn] = r; sp[sn] = p; sl[sn] = 0; sk[sn] = k
	sn += 1


func fire_rate() -> float:
	var r: float = S.firerate
	if flare_on > 0.0: r *= 1.6 + stat("flare_rate")
	if bell_on > 0.0 and stat("fever") > 0.0: r *= 1.0 + 2.0 * stat("fever")
	if stat("full_rate") > 0.0 and hp >= S.hp * 0.98: r *= 1.0 + stat("full_rate")
	if stat("tide") > 0.0: r *= 1.0 + stat("tide") * (0.6 + 0.9 * sin(time * (2.5 + 2.0 * stat("tide_fast"))))
	if stun > 0.0: r = 0.0
	return maxf(0.0, r)


func shot_damage() -> float:
	var d: float = S.damage
	if hp < S.hp * 0.5: d *= 1.0 + stat("low_dmg")
	if stat("full_dmg") > 0.0 and hp >= S.hp * 0.98: d *= 1.0 + stat("full_dmg")
	if stat("wall") > 0.0:
		d *= 1.0 + 0.9 * stat("wall") * maxf(stat("wall_mid"), clampf((absf(x) - 1.2) / 2.0, 0.0, 1.0))
	return d


func _gun(dt: float) -> void:
	fired = 0
	cool -= dt
	var rate := fire_rate()
	if rate <= 0.0:
		cool = maxf(cool, 0.0)
		return
	var pairs := int(stat("side")) + (int(stat("flare_side")) if flare_on > 0.0 else 0)
	var burst := int(stat("burst"))
	var fans := 1 if surge_t <= 0.0 else mini(9, 3 + int(log(surge) / log(2.0)))
	var per := (fans + pairs * 2) * (1 + burst) * (2 if stat("shadow") > 0.0 else 1) + (6 * (1 + int(stat("doors_extra"))) if stat("doors") > 0.0 else 0)
	# A phone can only draw so many shots. Past that, shots get stronger instead of more.
	var life: float = 52.0 / S.shot_v
	var room := mini(shot_cap, MAX_S) * 0.92 / life
	var pack := 1.0
	if rate * per > room:
		pack = rate * per / room
		rate /= pack
	while cool <= 0.0:
		cool += 1.0 / rate
		_volley(pack, fans, pairs)
		for b in burst:
			burst_q.append([0.035 * (b + 1), pack, fans, pairs])
	var i := burst_q.size() - 1
	while i >= 0:
		burst_q[i][0] -= dt
		if burst_q[i][0] <= 0.0:
			_volley(burst_q[i][1], burst_q[i][2], burst_q[i][3])
			burst_q.remove_at(i)
		i -= 1


func _volley(pack: float, fans: int, pairs: int) -> void:
	volley += 1
	fired += 1
	var d := shot_damage() * pack
	var r: float = S.shot_r * (1.0 + 0.12 * minf(8.0, pack - 1.0))
	if stat("random_big") > 0.0 and rng.randf() < 0.25: r *= 2.0
	var p := int(stat("pierce"))
	var k := HIT_SHOT
	if stat("fourth") > 0.0 and volley % 4 == 0:
		var big := 1.0 + stat("fourth_big")
		d *= 1.0 + 2.5 * stat("fourth") * big
		r += 0.28 * big
		p += 2
		k = HIT_GIANT
	if stat("halo") > 0.0: r += 0.45 * stat("halo")
	var sc: float = S.scatter * 5.0
	var many := surge if surge_t > 0.0 else 1.0
	for f in fans:
		var a := (f - (fans - 1) * 0.5)
		_shot(x + a * 0.14, a * 3.4 + rng.randf_range(-sc, sc), d * many / fans, r, p, k)
	var side_v := 1.4 if stat("side_tight") > 0.0 else 3.2
	for q in pairs:
		for s in [-1.0, 1.0]:
			_shot(x + s * (0.34 + q * 0.2), s * (q + 1) * side_v + rng.randf_range(-sc, sc), d * 0.5 * sqrt(many), S.shot_r, p, HIT_SHOT)
	if stat("shadow") > 0.0:
		for f in fans:
			_shot(-x, (f - (fans - 1) * 0.5) * 3.4 + rng.randf_range(-sc, sc), d * 0.33 * stat("shadow") * many / fans, r, p, k)
	if stat("doors") > 0.0:
		for q in 6:
			for e in 1 + int(stat("doors_extra")):
				_shot((q - 2.5) * 1.25, e * 0.6, d * 0.22 * stat("doors"), S.shot_r, p, HIT_SHOT)


# ------------------------------------------------------------------ boss

func _start_boss() -> void:
	phase = "boss"
	boss_def = DB.boss[DB.hall[hall_id].boss]
	var i := spawn(0, 0.0, -30.0)
	if i < 0:
		n -= 1
		i = spawn(0, 0.0, -30.0)
	boss = i
	boss_id = mid[i]
	mhp[i] = roundf(crowd_hp() * BOSS * float(boss_def.hp))
	mmax[i] = mhp[i]
	mr[i] = 1.5
	mv[i] = 0.0
	ms[i] = S_BOSS
	boss_t = 3.0
	boss_step = 0
	boss_crowd = 1.5
	ev("boss")


func _zone(px: float, w: float, warn: float, kind := "lane", delay := 0.0) -> void:
	zones.append({"x": px, "w": w, "t": warn, "m": warn, "kind": kind, "wait": delay, "z": 0.0, "done": 0.0})


func _boss_think(dt: float) -> void:
	var angry := mhp[boss] < mmax[boss] * 0.5
	mz[boss] = move_toward(mz[boss], -15.0, dt * 9.0)
	mx[boss] = sin(t * 0.7) * 1.3
	mt[boss] = maxf(0.0, mt[boss] - dt)
	boss_crowd -= dt
	if boss_crowd <= 0.0:
		boss_crowd = 3.4 if not angry else 2.6
		for q in 5 + hall_no:
			var side := -1.0 if q % 2 == 0 else 1.0
			var i := spawn(0, side * rng.randf_range(1.6, HALF - 0.2), -17.0 - rng.randf() * 3.0, 0.7)
			if i >= 0 and rng.randf() < 0.05: mk[i] = DB.kind["gilt"]
		if rng.randf() < 0.35: spawn(DB.kind["censer"], rng.randf_range(-2.6, 2.6), -18.0)
	boss_t -= dt
	if boss_t > 0.0: return
	var moves: Array = boss_def.moves
	var mv_: String = moves[boss_step % moves.size()]
	boss_step += 1
	boss_t = 2.5 if angry else 3.3
	mt[boss] = 1.2
	var warn := 0.95 if angry else 1.15
	ev("windup", 0.0, 0.0, 0.0, mv_)
	match mv_:
		"pour": _zone(clampf(x, -HALF + 0.9, HALF - 0.9), 2.0, warn)
		"pour2":
			_zone(clampf(x, -HALF + 0.9, HALF - 0.9), 1.9, warn)
			var o := x + (3.4 if x < 0.0 else -3.4)
			_zone(o, 1.7, warn, "lane", 0.45)
		"squeeze":
			_zone(-HALF, 4.2, warn + 0.3)
			_zone(HALF, 4.2, warn + 0.3)
		"drop":
			for q in 4: _zone(rng.randf_range(-HALF + 0.6, HALF - 0.6) if q else x, 1.5, warn, "drop", q * 0.35)
		"charge": _zone(clampf(x, -HALF + 1.1, HALF - 1.1), 2.4, warn + 0.2, "charge")
		"mend":
			mhp[boss] = minf(mmax[boss], mhp[boss] + mmax[boss] * 0.05)
			ev("mend", mx[boss], mz[boss])
			boss_crowd = 0.0
		"steal":
			gold = floorf(gold * 0.93)
			ev("steal")
			_zone(x, 1.8, warn)
		"swing":
			var s := -1.0 if rng.randf() < 0.5 else 1.0
			for q in 4: _zone(s * (-2.7 + q * 1.8), 1.8, warn, "lane", q * 0.42)
		"crowd":
			boss_crowd = 0.0
			boss_t *= 0.6


func _boss_down() -> void:
	boss = -1
	wins += 1
	phase = "won"
	t = length
	won_t = 0.0
	zones.clear()
	ev("won")
	for j in n:
		if mhp[j] > 0.0:
			ev("die", mx[j], mz[j], mr[j], mk[j])
			mhp[j] = 0.0
	n = 0
	sn = 0
	burst_q.clear()


var won_t := 0.0


# ------------------------------------------------------------------ between halls

func spare(yes: bool) -> void:
	if yes:
		wicks += 1
	else:
		gold += 250.0 * hall_no
	ev("choice")
	phase = "keep"


func keep(id: String) -> void:
	runes = {id: runes.get(id, 1)} if id != "" else {}
	# Only one of it is kept, like a fresh start with a head start.
	if id != "": runes[id] = 1
	calc()
	hp = minf(hp, S.hp)
	offers = []
	stock()
	phase = "shop"
	ev("shop")


func stock() -> void:
	offers.clear()
	var shop: String = DB.hall[hall_id].shop
	var pool: Array = DB.items.filter(func(i): return (i.shop == shop or i.shop == "tallow") and not (i.id == "match" and items.has("match")))
	while offers.size() < 3 and not pool.is_empty():
		var it: Dictionary = pool.pop_at(rng.randi() % pool.size())
		offers.append({"kind": "item", "id": it.id, "price": price(it.price, it.shop == "seal"), "seals": it.shop == "seal", "sold": false})
	var ids := rune_pool().filter(func(r): return not rune_gems.has(r))
	if not ids.is_empty():
		offers.append({"kind": "gem", "id": ids[rng.randi() % ids.size()], "price": price(900, false), "seals": false, "sold": false})


func price(p: float, in_seals: bool) -> int:
	if in_seals: return int(p)
	return int(roundf(p * (1.0 + 0.45 * (hall_no - 1)) / 10.0) * 10.0)


func buy(i: int) -> bool:
	var o: Dictionary = offers[i]
	if o.sold or (seals if o.seals else gold) < o.price: return false
	if o.seals: seals -= o.price
	else: gold -= o.price
	o.sold = true
	if o.kind == "gem":
		rune_gems[o.id] = true
	else:
		items[o.id] = items.get(o.id, 0) + 1
		gold += DB.item[o.id].mods.get("gold_now", 0.0)
	_recalc_keep()
	ev("buy")
	return true


func restock() -> bool:
	if dice <= 0: return false
	dice -= 1
	stock()
	ev("dice")
	return true


func leave_shop() -> void:
	doors.clear()
	if wins >= 5 and not endless and not ("belfry" in visited):
		doors = ["belfry"]
	else:
		var all: Array = ["choir", "orangery", "vault", "treasury", "crypt"]
		if wins > 5:
			endless = true
			all.append("belfry")
		var fresh: Array = all.filter(func(h): return not (h in visited))
		var from: Array = fresh if fresh.size() >= 1 else all.filter(func(h): return h != hall_id)
		while doors.size() < 2 and not from.is_empty():
			doors.append(from.pop_at(rng.randi() % from.size()) if endless else from.pop_front())
	phase = "door"


func enter(id: String) -> void:
	hall_no += 1
	start_hall(id)


# ------------------------------------------------------------------ one step

## How far into the dance the crowd is, 0 to 1.
func dance() -> float:
	return clampf((hall_no - 1) * 0.3 + t / length * 0.55 + (0.35 if phase == "rush" else 0.0), 0.0, 1.0)


func step(dt: float) -> void:
	if phase in ["dead", "spare", "keep", "shop", "door"]: return
	time += dt
	_tick += 1
	safe = maxf(0.0, safe - dt)
	stun = maxf(0.0, stun - dt)
	heal(S.regen_now * dt)
	if phase == "won":
		won_t += dt
		_hero(dt)
		if won_t > 2.4: phase = "spare" if hall_id != "belfry" else "keep"
		return
	t += dt
	while not plan.is_empty() and t >= plan[0][0]:
		var what: String = plan.pop_front()[1]
		if what == "rush":
			phase = "rush"
			rows.clear()
			ev("rush")
		elif what == "boss": _start_boss()
		else: _gate(what)
	_hero(dt)
	_timers(dt)
	_rows(dt)
	_grid()
	_gun(dt)
	_shots(dt)
	_monsters(dt)
	if phase == "dead": return
	if boss >= 0: _boss_think(dt)
	_things(dt)


func _hero(dt: float) -> void:
	var v: float = S.steer * (1.35 if speed_t > 0.0 else 1.0)
	if stun <= 0.0: x = move_toward(x, clampf(tx, -HALF, HALF), v * dt)


func _timers(dt: float) -> void:
	bell = minf(1.0, bell + dt / S.bell_time_now)
	bell_on = maxf(0.0, bell_on - dt)
	flare_on = maxf(0.0, flare_on - dt)
	fire_t = maxf(0.0, fire_t - dt)
	speed_t = maxf(0.0, speed_t - dt)
	if surge_t > 0.0:
		surge_t -= dt
		if surge_t <= 0.0: ev("surge_end")
	if bell_again > 0.0:
		bell_again -= dt
		if bell_again <= 0.0: _ring_now()
	if auto_bell and bell >= 1.0:
		var near := 0
		for i in n:
			if mz[i] > -9.0: near += 1
		if near >= 6 or boss >= 0: ring()
	if stat("debt") > 0.0 and debt > S.damage * 10.0:
		_strike_tough(debt + S.damage * 10.0, 30.0)
		debt = 0.0
	if stat("moth") > 0.0:
		moth_t -= dt
		if moth_t <= 0.0:
			moth_t = 0.35
			var best := -1
			var top := 0.0
			for i in n:
				if mz[i] > -20.0 and mhp[i] > top:
					top = mhp[i]
					best = i
			if best >= 0:
				var d: float = (10.0 + S.damage * 0.5) * stat("moth")
				ev("moth", mx[best], mz[best])
				_hit(best, d, HIT_STRIKE)
				heal(minf(d * 0.05, S.hp * 0.01))
	if stat("trail") > 0.0:
		trail_t -= dt
		if trail_t <= 0.0:
			trail_t = 0.4
			pools.append({"x": x, "z": -1.2, "r": 0.8, "t": 2.0, "d": S.damage * 1.5, "fire": true})
	if bell_on > 0.0 and stat("beam") > 0.0:
		beam_t -= dt
		if beam_t <= 0.0:
			beam_t = 0.1
			var lanes := [x]
			for q in int(stat("beam_pairs")): lanes.append_array([x - 1.0 - q, x + 1.0 + q])
			for i in n:
				for l in lanes:
					if absf(mx[i] - l) < 0.4 + mr[i]:
						_hit(i, S.damage * 0.8 * stat("beam"), HIT_BELL)
						break


func _rows(dt: float) -> void:
	if phase == "boss": return
	if t > length - 5.0: return
	row_t -= dt
	if row_t > 0.0: return
	row_t += ROW / (WALK + 2.2)
	if phase == "rush":
		var r := ""
		for i in 9: r += "c" if rng.randf() < 0.86 else ("g" if rng.randf() < 0.06 else ("b" if rng.randf() < 0.05 else "."))
		rows.append(r)
	_spawn_row(FAR)


func _grid() -> void:
	_head.fill(-1)
	_cells = 0
	for i in n:
		var r := mr[i]
		var x0 := clampi(int(mx[i] - r + 4.5), 0, GX - 1)
		var x1 := clampi(int(mx[i] + r + 4.5), 0, GX - 1)
		var z0 := clampi(int(mz[i] - r + 56.0), 0, GZ - 1)
		var z1 := clampi(int(mz[i] + r + 56.0), 0, GZ - 1)
		for cz in range(z0, z1 + 1):
			var base := cz * GX
			for cx in range(x0, x1 + 1):
				if _cells >= _val.size(): return
				_val[_cells] = i
				_nxt[_cells] = _head[base + cx]
				_head[base + cx] = _cells
				_cells += 1


func _shots(dt: float) -> void:
	var vz: float = S.shot_v * dt
	var far := FAR if stat("halo") <= 0.0 or stat("halo_far") > 0.0 else -34.0
	var ahead := stat("ahead")
	var burn := stat("burn") + (1.0 if fire_t > 0.0 else 0.0)
	var arc := int(stat("arc"))
	var rot := stat("rot")
	var marks := stat("marks")
	var echo := stat("echo")
	var over := stat("overkill") > 0.0
	var i := 0
	while i < sn:
		var pz := sz[i] - vz
		var px := sx[i] + svx[i] * dt
		sz[i] = pz
		sx[i] = px
		var dead := pz < far or px < -4.3 or px > 4.3
		if not dead:
			var r := sr[i]
			var x0 := clampi(int(px - r + 4.5), 0, GX - 1)
			var x1 := clampi(int(px + r + 4.5), 0, GX - 1)
			var z0 := clampi(int(pz - r + 56.0), 0, GZ - 1)
			var z1 := clampi(int(pz + vz + r + 56.0), 0, GZ - 1)
			var cz := z1
			while cz >= z0 and not dead:
				var cx := x0
				while cx <= x1 and not dead:
					var c := _head[cz * GX + cx]
					while c >= 0:
						var m := _val[c]
						c = _nxt[c]
						if mhp[m] <= 0.0 or mid[m] <= 0: continue
						if mid[m] == sl[i]: continue
						if absf(mx[m] - px) > r + mr[m]: continue
						if mz[m] < pz - r - mr[m] or mz[m] > pz + vz + r + mr[m]: continue
						var d := sd[i]
						if ahead > 0.0 and absf(mx[m] - x) < 0.6: d += ahead
						var had := mhp[m]
						if had > d * 0.5 and randf() < 0.35: ev("spark", px, mz[m], r)
						if echo > 0.0:
							mecho[m] += d * echo
							if mechot[m] <= 0.0: mechot[m] = 0.8 if stat("echo_fast") <= 0.0 else 0.4
						if burn > 0.0:
							mburn[m] += d * 0.5 * burn
							mburnt[m] = 3.0
						if rot > 0.0:
							mrot[m] += (2.0 + d * 0.12) * rot
							mrott[m] = 5.0
						if marks > 0.0:
							mmarks[m] += 1
							if mmarks[m] >= 4:
								mmarks[m] = 0
								ev("mark", mx[m], mz[m])
								_hit(m, (60.0 + d * 3.0) * marks * (1.0 + 1.5 * stat("marks_big")), HIT_STRIKE)
						_hit(m, d, sk[i])
						if arc > 0 and mhp[m] >= 0.0: _arc(m, d * 0.5 * (1.0 + stat("arc_dmg")), arc)
						sl[i] = mid[m]
						if over and d > had: sd[i] = d - had
						else: sp[i] -= 1
						if sp[i] < 0:
							dead = true
							break
					cx += 1
				cz -= 1
		if dead:
			sn -= 1
			sx[i] = sx[sn]; sz[i] = sz[sn]; svx[i] = svx[sn]; sd[i] = sd[sn]; sr[i] = sr[sn]; sp[i] = sp[sn]; sl[i] = sl[sn]; sk[i] = sk[sn]
		else:
			i += 1


func _arc(from: int, d: float, jumps: int) -> void:
	var px := mx[from]
	var pz := mz[from]
	var left := jumps
	for q in 7:
		if left <= 0: return
		var cx := clampi(int(px + 4.5) + (q % 3) - 1, 0, GX - 1)
		var cz := clampi(int(pz + 56.0) - 1 + q / 3, 0, GZ - 1)
		var c := _head[cz * GX + cx]
		while c >= 0 and left > 0:
			var m := _val[c]
			c = _nxt[c]
			if m == from or mhp[m] <= 0.0: continue
			ev("arc", px, pz, mx[m], mz[m])
			_hit(m, d, HIT_ARC)
			px = mx[m]
			pz = mz[m]
			left -= 1


func _monsters(dt: float) -> void:
	# the crowd steps on the beat once it starts to dance
	var beat := beat_now if beat_now >= 0.0 else time * BPM / 60.0
	var dn := dance()
	var pulse := 1.0 + dn * 0.9 * (maxf(0.0, cos(beat * TAU)) * 2.0 - 0.64)
	var walk := WALK if phase != "boss" else 0.0
	var body: float = S.body
	var i := 0
	while i < n:
		if mhp[i] <= 0.0:
			_pop(i)
			_remove(i)
			continue
		if mhit[i] > 0.0: mhit[i] -= dt * 8.0
		if mpopt[i] > 0.0:
			mpopt[i] -= dt
			if mpopt[i] <= 0.0: _pop(i)
		if mburnt[i] > 0.0:
			mburnt[i] -= dt
			var b := mburn[i] * dt / 3.0
			if stat("burn_kill") > 0.0 and mburn[i] * mburnt[i] / 3.0 > mhp[i] and i != boss: b = mhp[i]
			mhp[i] -= b
			mpop[i] += b
			if mpopt[i] <= 0.0:
				mpopt[i] = 0.4
				mpopk[i] = HIT_BURN
			if mburnt[i] <= 0.0: mburn[i] = 0.0
			if mhp[i] <= 0.0:
				_killed(i, HIT_BURN)
				if i >= n or phase == "won": return
				continue
		if mrott[i] > 0.0:
			mrott[i] -= dt
			var q := mrot[i] * dt
			mhp[i] -= q
			mpop[i] += q
			if stat("rot_heal") > 0.0: heal(q * 0.01)
			if mpopt[i] <= 0.0:
				mpopt[i] = 0.5
				mpopk[i] = HIT_ROT
			if mrott[i] <= 0.0: mrot[i] = 0.0
			if mhp[i] <= 0.0:
				_killed(i, HIT_ROT)
				if i >= n or phase == "won": return
				continue
		if mechot[i] > 0.0:
			mechot[i] -= dt
			if mechot[i] <= 0.0:
				var e := mecho[i]
				mecho[i] = 0.0
				_hit(i, e, HIT_ECHO)
				if phase == "won": return
				if mhp[i] <= 0.0: continue
		if i == boss:
			i += 1
			continue
		var kind := mk[i]
		var v := mv[i] * (pulse if ms[i] == S_WALK else 1.0) + walk
		if kind > 2: v = _act(i, v, dt)
		if mpush[i] > 0.0:
			v -= mpush[i]
			mpush[i] = maxf(0.0, mpush[i] - dt * 26.0)
		var pz := mz[i] + v * dt
		mz[i] = pz
		# close monsters lean toward the hero
		if pz > -8.0 and pz < 0.3 and ms[i] != S_HIDE:
			mx[i] += clampf(x - mx[i], -1.0, 1.0) * dt * 0.9
		if pz > -mr[i] - 0.45 and pz < 0.7 and absf(mx[i] - x) < mr[i] + body:
			_touch(i)
			if phase == "dead": return
			continue
		if pz > 2.4:
			_pass(i)
			continue
		i += 1
	_spread()


func _pop(i: int) -> void:
	if mpop[i] >= 1.0: ev("num", mx[i], mz[i], mpop[i], mpopk[i])
	mpop[i] = 0.0
	mpopt[i] = 0.0


func _act(i: int, v: float, dt: float) -> float:
	match DB.monsters[mk[i]].get("act", ""):
		"charge":
			if ms[i] == S_WALK and mz[i] > -24.0 and mz[i] < -8.0 and absf(mx[i] - x) < 0.9:
				ms[i] = S_CHARGE
				mt[i] = 0.55
				ev("snort", mx[i], mz[i])
			elif ms[i] == S_CHARGE:
				mt[i] -= dt
				return 0.4 if mt[i] > 0.0 else 15.0
		"shield":
			if ms[i] == S_CHARGE: return 9.5
		"raise":
			mt[i] += dt
			if mt[i] > 2.2 and mz[i] < -6.0 and n < MAX_M - 40:
				mt[i] = 0.0
				ev("raise", mx[i], mz[i])
				for q in 3:
					var j := spawn(0, clampf(mx[i] + (q - 1) * 0.9, -HALF, HALF), mz[i] + 1.3, 0.8)
					if j >= 0: mhit[j] = 1.0
		"rally":
			mt[i] += dt
			if mt[i] > 2.0:
				mt[i] = 0.0
				ev("rally", mx[i], mz[i])
				for j in n:
					if mk[j] == 0 and absf(mz[j] - mz[i]) < 3.0: mv[j] = minf(7.0, mv[j] + 1.6)
		"hide":
			if ms[i] == S_HIDE:
				if mz[i] > -9.0:
					ms[i] = S_CHARGE
					ev("snort", mx[i], mz[i])
			else: return 9.0
		"dash":
			mt[i] -= dt
			if mhit[i] > 0.6 and mt[i] <= 0.0:
				mt[i] = 0.9
				mx[i] = clampf(mx[i] + (2.0 if mseed[i] > 0.5 else -2.0), -HALF, HALF)
				mseed[i] = 1.0 - mseed[i]
				ev("dash", mx[i], mz[i])
	return v


func _touch(i: int) -> void:
	var d: Dictionary = DB.monsters[mk[i]]
	var dmg := minf(mhp[i], S.hp * 0.6)
	ev("die", mx[i], mz[i], mr[i], mk[i])
	ev("block", mx[i], mz[i], dmg)
	if d.get("act", "") == "stun" and stat("no_stun") <= 0.0: stun = 0.7
	kills += 1
	# blocking still counts as stopping it, so the streak and the gold are yours
	streak += 1
	gold += d.gold * GOLD * S.goldx * streak_x()
	if d.get("drop", "") == "gem": drops.append({"kind": "gem", "id": DB.gems[int(mseed[i] * 4.999)].id, "x": mx[i], "z": -1.0})
	elif d.get("drop", "") == "seal": drops.append({"kind": "seal", "id": "", "x": mx[i], "z": -1.0})
	mpop[i] = 0.0
	_close_kill(mx[i], mz[i])
	_remove(i)
	hurt(dmg, d.id)


func _pass(i: int) -> void:
	if DB.monsters[mk[i]].part != "helper":
		if streak >= 40: ev("miss", mx[i], mz[i])
		streak = maxi(0, streak - 12)
		if stat("magnet") > 0.0: gold += DB.monsters[mk[i]].gold * GOLD * stat("magnet")
	_remove(i)


## Keeps the crowd from standing inside each other. Half of it each step.
func _spread() -> void:
	var i := _tick & 1
	while i < n:
		var pz := mz[i]
		if pz > -30.0 and i != boss:
			var px := mx[i]
			var c := _head[clampi(int(pz + 56.0), 0, GZ - 1) * GX + clampi(int(px + 4.5), 0, GX - 1)]
			var tries := 0
			while c >= 0 and tries < 6:
				var m := _val[c]
				c = _nxt[c]
				tries += 1
				if m == i or m >= n: continue
				var dx := mx[m] - px
				var dz := mz[m] - pz
				var want := (mr[i] + mr[m]) * 1.0
				var q := dx * dx + dz * dz
				if q < want * want and q > 0.0001:
					var l := sqrt(q)
					var k := (want - l) / l * 0.22
					if m != boss:
						mx[m] = clampf(mx[m] + dx * k, -HALF, HALF)
						mz[m] += dz * k * 0.5
					px -= dx * k
			mx[i] = clampf(px, -HALF, HALF)
		i += 2


func _things(dt: float) -> void:
	var walk := WALK if phase != "boss" else 0.0
	var i := gates.size() - 1
	while i >= 0:
		var g: Dictionary = gates[i]
		g.z += (walk + 4.2) * dt
		if not g.used and g.z > -0.3:
			g.used = true
			_take(g)
		if g.z > 3.0: gates.remove_at(i)
		i -= 1
	i = drops.size() - 1
	while i >= 0:
		var d: Dictionary = drops[i]
		d.z += (walk + 2.6) * dt
		if d.z > -9.0: d.x = move_toward(d.x, x, dt * 7.0)
		if d.z > -0.6 and absf(d.x - x) < 1.4:
			drops.remove_at(i)
			match d.kind:
				"gem":
					add_gem(d.id)
					ev("gem", x, 0.0, 0.0, d.id)
				"seal":
					seals += 1
					seals_ever += 1
					_recalc_keep()
					ev("seal")
				"ember":
					embers = mini(30, embers + 1)
					_recalc_keep()
					ev("ember")
		elif d.z > 3.0: drops.remove_at(i)
		i -= 1
	i = pools.size() - 1
	while i >= 0:
		var p: Dictionary = pools[i]
		p.t -= dt
		p.z += walk * dt
		if _tick % 12 == 0:
			for j in n:
				if mhp[j] > 0.0 and absf(mx[j] - p.x) < p.r + mr[j] and absf(mz[j] - p.z) < p.r + mr[j]: _hit(j, p.d * 0.4, HIT_POOL)
			if stat("pool_heal") > 0.0 and absf(p.x - x) < 1.4 and p.z > -2.5: heal(S.hp * 0.01)
		if p.t <= 0.0: pools.remove_at(i)
		i -= 1
	i = zones.size() - 1
	while i >= 0:
		var z: Dictionary = zones[i]
		if z.wait > 0.0:
			z.wait -= dt
		elif z.t > 0.0:
			z.t -= dt
			if z.t <= 0.0:
				z.done = 0.35
				ev("slam", z.x, z.w, 0.0, z.kind)
				if absf(x - z.x) < z.w * 0.5 + 0.1 and not (stat("no_burn") > 0.0 and z.kind == "lane" and boss_def.id == "candlemaker"):
					hurt(S.hp * 0.2 + crowd_hp() * 1.6, boss_def.id)
					if phase == "dead": return
		else:
			z.done -= dt
			if z.done <= 0.0: zones.remove_at(i)
		i -= 1
