class_name Sim
extends RefCounted
## All the rules of a run and nothing about drawing, so a computer player can test it.
## The hall runs along z. The hero stands at z = 0 and monsters come from z = -52.
## Monsters and shots are kept in plain arrays because there can be hundreds of each.

const HALF := 3.25          ## how far left or right the hero can walk
const FAR := -52.0
const MAX_M := 380         ## most monsters at once
const MAX_S := 380         ## most shots at once
const ROW := 1.15           ## space between rows of a wave
const COL := 0.8
const WALK := 3.6          ## how fast the hall moves past
static var REACH := -21.0       ## shots burn out here
static var BASE_RATE := 4.0       ## shots a second with nothing picked up: slow, one at a time
static var BASE_DMG := 10.0
const BODY := -0.32        ## his body stands left of the line he shoots along: the gun is on his right
const LEFT := -2.8         ## furthest left the line of fire goes
static var SHOT_SPEED := 27.0
const BPM := 120.0
const PIECE := 8.0         ## the hall is laid in pieces this long
const BOSS_K := 90         ## the piece where the boss waits: 720 m from the door
const RUSH := [312.0, 372.0]      ## meters: the music kicks in for the first time, and lets go again
const STRETCH := 612.0     ## from here to the boss it does not let go any more
const GOLD := 0.12
static var RAMP := 0.9          ## how much tougher the crowd gets from the door to the boss
static var BEND := 1.4
static var BOSS := 60.0
static var BOSS2 := 16.0
static var FIRST := 1.0
static var STAMPEDE := 45.0     ## how many more come in the last stretch
static var FIRST_HURT := 0.68
static var PRESS := 1.1
static var HASTE := 2.2          ## in the rush and the last stretch they come this much faster, meters a second
static var HASTY := 0.58         ## and each of them takes this much of the usual, so the gun keeps up
static var STAND := 1.25         ## how much they take there
static var FULL := 1.0          ## how many come
static var HURT := 1.0
static var TOUGHEN := 0.008   ## how fast the crowd catches up with a gun that nothing can touch
const BASE_HP: Array[float] = [75.0, 190.0, 380.0, 800.0, 1700.0, 3400.0]      ## health of a small one in each hall. It is also what it costs to block it
static var MEAN := 0.8        ## how much harder it hits in every next hall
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
var gold := 0.0:
	set(value):
		var crossed := floori(gold / 500.0) != floori(value / 500.0)
		gold = value
		if crossed and (S.has("rich_armor") or S.has("rich_dmg") or S.has("rich_rate") or S.has("rich_regen")):
			calc()
var seals := 0
var embers := 0
var wicks := 0
var kills := 0
var runes := {}            ## id -> how many
var gems := {}
var _last_pair := []
var _spread_shown := false
var rune_gems := {}        ## special gems: rune id -> true
var items := {}            ## id -> how many
var hp := 1000.0
var dice := 1
var revived := false
var time := 0.0
var beat_now := -1.0       ## the music's beat, set by the game. Tests leave it alone.
var perks := {}            ## what the chosen keeper gives
var keeper := "bell"
var more_runes: Array = [] ## runes the tower has opened
var vows: Array = []       ## promises that make a run harder and pay more
var tally := {}            ## what this run did, for deeds
var _hot_run := 0.0      ## how much of the haste has reached them
var press := 0.0           ## how hard the crowd runs to fill an empty floor
var hot := 0.0             ## 0: they walk. 1: the music has kicked in and they dance
var clean := 0.0           ## seconds since the last hit
var S := {}                ## the numbers that come out of runes, gems and items

# ---- hall
var phase := "walk"        ## walk, rush, boss, won, spare, keep, shop, door, dead
var t := 0.0
var length := (BOSS_K * PIECE + 4.0) / WALK
var dist := 0.0            ## how far the hero has walked down this hall
var course: PackedStringArray = []   ## which hall piece lies where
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
var _leads := 0
var burst_q: Array = []
var bell := 0.0            ## 0..1
var bell_on := 0.0         ## seconds left of ringing
var bell_again := 0.0
var auto_bell := true
var light := 0.16          ## how much of the hall is lit. Kills raise it, monsters that get past put it out
var last_perfect := -9.0
var toll := 0              ## bells in a row rung right on the beat
var rung := ""             ## how well the last ring was timed: weak, good, perfect
var flare_on := 0.0
var _flare_extensions := 0
const SURGE_SECONDS := {5: 9.0, 10: 5.0, 20: 5.0, 50: 2.4}
var surge := 1.0
var surge_t := 0.0
var fire_t := 0.0
var speed_t := 0.0
var ray_t := 0.0
var evolved := {}          ## evolved runes: id -> true
var streak := 0
var debt := 0.0
var beam_t := 0.0
var trail_t := 0.0
var dark_t := 0.0
var moth_t := 0.0
var fired_burst := false   ## lead has a timed pair of follow-up sounds
var fired_report := false  ## a gun report is due on this frame
var fired_pairs := 0       ## widest volley since the last rendered flash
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
var mstun := PackedFloat32Array()
var mage := PackedFloat32Array()      ## seconds since it climbed out of the floor
var _next_id := 1
var boss := -1             ## place of the boss in the arrays
var boss_id := 0
var boss_def := {}
var boss_t := 0.0
var boss_step := 0
var boss_crowd := 2.0
var boss_wind := 0.0       ## seconds left of a swing you can still break
var boss_move := ""
var boss_mad := false
var boss_side := 0
var boss_near := 0.0       ## seconds it stays close after it marched up
var boss_worn := 0         ## how broken it looks, 0 to 3
var fight := 0.0           ## seconds this boss has been standing
var _boss_extra := 0.0      ## Bonus damage available to sustained fire and burst builds.
var _boss_room := 0.0      ## how much more it can lose right now. Beyond that the wax holds
var boss_guard := 0        ## swings that no bell can stop, after one was broken
var tolls := 0             ## free bells still to ring, one each beat
var _toll_b := 0

# ---- shots
var sn := 0
var sx := PackedFloat32Array()
var sz := PackedFloat32Array()
var svx := PackedFloat32Array()
var sd := PackedFloat32Array()
var sr := PackedFloat32Array()
var sp := PackedInt32Array()
var sl := PackedInt32Array()
var sw := PackedFloat32Array()      ## for the picture only: how many shots this one is drawn for. 0: it flies unseen beside its line
var sln := PackedFloat32Array()     ## how far beside the gun its lane runs, 0 = straight out of the barrel
var main_lane := PackedFloat32Array()  ## signed launch offset of a wide main volley
var slx := PackedFloat32Array()     ## for the picture only: how far beside its place it is drawn, so that a bundle shows as one line in its middle
var sk := PackedInt32Array()

# Give each live projectile a stable slot as the dense shot list is compacted.
# The serial distinguishes a reused slot even between two rendered frames.
var shot_slot := PackedInt32Array()
var shot_serial := PackedInt64Array()
var _next_shot := 0

var _head := PackedInt32Array()
var _nxt := PackedInt32Array()
var _val := PackedInt32Array()
var _cells := 0
var _tick := 0
var _dps_t := 0.0
var shot_cap := MAX_S


func _init(seed_no := 0, starting_vows: Array = []) -> void:
	# The first 27 rows are populated before control returns to the menu.
	vows = starting_vows.duplicate()
	if seed_no: rng.seed = seed_no
	else: rng.randomize()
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
	mpush.resize(MAX_M); mstun.resize(MAX_M); mage.resize(MAX_M); mshield.resize(MAX_M); mid.resize(MAX_M)
	sx.resize(MAX_S); sz.resize(MAX_S); svx.resize(MAX_S); sd.resize(MAX_S); sr.resize(MAX_S)
	main_lane.resize(MAX_S); sw.resize(MAX_S); slx.resize(MAX_S); sln.resize(MAX_S)
	sp.resize(MAX_S); sl.resize(MAX_S); sk.resize(MAX_S)
	shot_slot.resize(MAX_S)
	shot_serial.resize(MAX_S)
	for i in MAX_S: shot_slot[i] = i
	_head.resize(GX * GZ); _nxt.resize(MAX_M * 12); _val.resize(MAX_M * 12)


const MANY := ["die", "num", "arc", "spark", "strike", "block", "snort", "gold", "crack", "land", "moth", "mark", "double", "snuff"]
func ev(k: String, a = 0.0, b = 0.0, c = 0.0, d = 0, id := 0) -> void:
	if events.size() < 260 or not (k in MANY): events.append([k, a, b, c, d, id])      # only the small ones may be skipped in a crowd


# ------------------------------------------------------------------ numbers

static func weight_factor(weight: float) -> float:
	return 100.0 / (100.0 + maxf(0.0, weight) * 0.36)


# Cosmetic projections are shared by cards, carriers and cloth until
# the build changes. Never save this cache or interrupt the live build.
var _gem_values := {}
var _rune_values := {}


func calc() -> void:
	_gem_values.clear()
	_rune_values.clear()
	S = _stats_for(items, rune_gems, gold)


func _stats_for(gear: Dictionary, stones: Dictionary, balance: float, extra_gem := "", extra_rune := "", evolution := {}) -> Dictionary:
	var m := {}
	for id in runes:
		_add(m, DB.rune[id].mods, runes[id] + int(id == extra_rune))
	if extra_rune != "" and not runes.has(extra_rune): _add(m, DB.rune[extra_rune].mods, 1)
	for id in stones:
		if not runes.has(id) and id != extra_rune: continue
		_add(m, DB.rune[id].gem_mods, 1)
	for id in gems:
		# Preview a stack in the same order as add_gem followed by calc.
		# Adding a separate fraction can round across a barrel threshold.
		_add(m, DB.gem[id].mods, gems[id] + int(id == extra_gem))
	if extra_gem != "" and not gems.has(extra_gem): _add(m, DB.gem[extra_gem].mods, 1)
	for id in gear:
		_add(m, DB.item[id].mods, gear[id])
	for id in evolved:
		_add(m, DB.evolve[id].mods, 1)
	if not evolution.is_empty(): _add(m, evolution.mods, 1)
	for id in perks:
		_add(m, perks[id], 1)
	var g := func(k: String) -> float: return m.get(k, 0.0)
	var rich := floorf(balance / 500.0)
	var weight := maxf(0.0, g.call("weight"))
	var slow := weight_factor(weight)
	var armor: float = g.call("armor") + g.call("rich_armor") * rich
	var trade: float = maxf(0.0, armor) * minf(1.0, g.call("trade_skin"))
	armor -= trade
	m.weight_now = weight
	m.armor_now = armor
	m.hp = maxf(60.0, roundf((1000.0 + g.call("hp") + seals_ever * (10.0 + g.call("seal_hp"))) * maxf(0.2, 1.0 + g.call("hp_mul"))))
	m.regen_now = (3.0 + g.call("regen") + g.call("rich_regen") * rich) * (1.0 + g.call("regen_mul"))
	m.damage = (BASE_DMG + g.call("dmg") + g.call("rich_dmg") * rich + weight * g.call("weight_dmg") + trade) * (1.0 + g.call("dmg_mul"))
	m.firerate = BASE_RATE * (1.0 + oil(1 if extra_gem in KIN or extra_rune != "" else 0) + g.call("rate") + g.call("rich_rate") * rich) * (1.0 + g.call("rate_mul")) * slow
	m.steer = 11.8 * (1.0 + g.call("move")) * (1.0 if g.call("strong_back") > 0.0 or g.call("no_slow") > 0.0 else slow)
	m.body = 0.55 * (1.0 + 0.8 * g.call("size"))
	m.shot_r = 0.16 * (1.0 + g.call("radius"))
	m.shot_v = SHOT_SPEED * (1.0 + g.call("shot_speed")) * (0.55 if g.call("halo") > 0.0 else 1.0)
	m.scatter = maxf(0.0, g.call("noise"))
	m.bell_time_now = (3.9 if not ("still" in vows) else 7.8) / (1.0 + g.call("bell_cd"))
	m.bell_len = 2.5 + g.call("bell_time")
	m.bell_hit = (10.0 + 1.5 * m.damage) * (1.0 + g.call("bell_dmg")) * (1.0 + g.call("toll"))
	m.bell_far = 11.0 + 25.0 * minf(1.0, g.call("toll"))
	m.flare_len = 6.0 + g.call("flare_time")
	m.flare_kills = maxf(4.0, 14.0 * (1.0 - minf(0.7, g.call("flare_need"))))
	m.goldx = maxf(0.1, 1.0 + g.call("gold"))
	return m


var seals_ever := 0


func _add(m: Dictionary, mods: Dictionary, k: float) -> void:
	for s in mods:
		m[s] = m.get(s, 0.0) + mods[s] * k


func stat(k: String) -> float:
	return S.get(k, 0.0)


func add_rune(id: String, count := 1) -> void:
	runes[id] = runes.get(id, 0) + count
	_recalc_keep()


static func _gem_delta(before: Dictionary, after: Dictionary) -> Dictionary:
	return {"hp": after.hp - before.hp, "armor": after.armor_now - before.armor_now,
		"damage": after.damage - before.damage, "rate": after.firerate, "recharge": after.bell_time_now,
		"weight": after.weight_now - before.weight_now,
		"steering": roundi(100.0 * (after.steer / before.steer - 1.0)) if before.steer > 0.0 else 0}


# Freeze the permanent barrel change with the offer, including the
# shared crossing bonus. A temporary surge can mask the split in play.
func _preview_barrels(card: Dictionary, evolves := false) -> void:
	var before := strands()
	var after := strands(card.rate, int(evolves))
	if before != after:
		card.barrels = Vector2i(before, after)


func gem_values(id: String) -> Dictionary:
	if not _gem_values.has(id):
		var gain := _gem_delta(S, _stats_for(items, rune_gems, gold, id))
		# Captured with the offer so both lanes keep their original comparison
		# through the fade, even if a carrier drops another upgrade.
		match id:
			"damage": gain.prior = S.damage
			"armor": gain.prior = S.damage if is_zero_approx(gain.armor) else S.armor_now
			"healing": gain.prior = S.hp
			"rate": gain.prior = S.firerate
			"charge": gain.prior = S.bell_time_now
		_preview_barrels(gain)
		_gem_values[id] = gain
	return _gem_values[id]


func add_gem(id: String) -> void:
	gems[id] = gems.get(id, 0) + 1
	_recalc_keep()


func count(what: String) -> void:
	tally[what] = tally.get(what, 0) + 1


## Embers this run brings home for the tower.
func earned(extra_embers := 0) -> int:
	var far := (hall_no - 1) + minf(1.0, t / length)
	# Earn the opening three over the first quarter of the Crypt.
	var opening := mini(3, floori(far * 12.0))
	return int(roundf((opening + far * 15.0 + kills / 220.0 + embers + extra_embers + wins * 14.0) * (1.0 + 0.4 * vows.size())))


## Two runes that belong together turn into one new thing the moment you hold both.
func evolution_with(id: String) -> Dictionary:
	if evolved.size() >= hall_no * 2: return {}
	for e in DB.evolves:
		if evolved.has(e.id) or not (id in e.needs): continue
		var other: String = e.needs[0] if e.needs[1] == id else e.needs[1]
		if runes.has(other): return e
	return {}


func _recalc_keep() -> void:
	var was: float = S.hp
	calc()
	if S.hp > was: hp += S.hp - was
	hp = minf(hp, S.hp)


var grit := 1.0            ## rises while nothing touches him, sinks when he is in trouble: every hall stays a fight


## Health of one small monster right now, in round numbers, because it is also what it costs to stand in its way.
func crowd_hp() -> float:
	var h: float = BASE_HP[clampi(hall_no, 1, 6) - 1] * FIRST
	if hall_no > 6: h *= pow(3.0, hall_no - 6)
	h *= grit * (1.0 + RAMP * pow(minf(1.0, t / length), BEND))
	var step := 5.0 if h < 200.0 else (10.0 if h < 1000.0 else 50.0)
	return roundf(h / step) * step


# ------------------------------------------------------------------ hall

func start_hall(id: String) -> void:
	hall_id = id
	visited.append(id)
	_last_pair = []
	_spread_shown = false
	phase = "walk"
	t = 0.0
	n = 0
	sn = 0
	boss = -1
	x = 0.0
	tx = 0.0
	_vx = 0.0
	# Combat timers freeze during victory and shopping. A delayed strike or
	# temporary boon belongs to the fight that granted it.
	cool = 0.0
	fired = 0
	fired_pairs = 0
	fired_report = false
	fired_burst = false
	_leads = 0
	boss_wind = 0.0
	boss_guard = 0
	boss_move = ""
	bell_again = 0.0
	tolls = 0
	_toll_b = -1
	rung = ""
	fire_t = 0.0
	speed_t = 0.0
	dark_t = 0.0
	# The new hall starts with a different build. Scale its opening rows
	# from the equipped gun until this crowd supplies fresh damage samples.
	_shed = 0.0
	_flow = 0.0
	_best = 0.0
	_crush = 0.0
	_taken = 0.0
	_impact = 0.0
	gates.clear(); drops.clear(); zones.clear(); pools.clear(); rows.clear(); burst_q.clear()
	bell = 0.7
	light = (0.16 + 0.18 * minf(1.0, hall_no - 1) if not ("dark" in vows) else 0.06) + stat("start_light")
	toll = 0
	dist = 0.0
	bell_on = 0.0
	flare_on = 0.0
	surge = 1.0
	surge_t = 0.0
	streak = 0
	stun = 0.0
	_die(1 + int(stat("dice")))
	hp = minf(S.hp, hp + S.hp * 0.35)
	gust_n = 0
	gust_off = [rng.randf_range(-5.0, 7.0), rng.randf_range(-8.0, 6.0)]
	gust_t = 0.0
	_lay_course()
	grit = 1.0
	hot = 0.0
	press = 0.0
	_hot_run = 0.0
	cap = 0
	cap_i = -1
	_laid = 0.0
	_wide.fill(-9)
	_lay_carriers()
	row_t = 0.0
	for i in 27:
		_spawn_row(-20.0 - i * ROW)
	# Browsing runes before the first rune banner must not advance a saved run.
	rune_pool()
	ev("hall")


const GATES := [[5, "gem"], [11, "gem"], [17, "rune"], [23, "gem"], [29, "gem"], [35, "surge"], [50, "gem"], [56, "rune"], [62, "gem"], [68, "gem"], [74, "rune"], [82, "surge"]]

## One straight walk. Two kinds of stretches take turns, and banners hang across them.
func _lay_course() -> void:
	course.resize(BOSS_K + 14)
	for k in course.size():
		var p := "nave"
		if (k >= 8 and k <= 13) or (k >= 26 and k <= 37) or (k >= 54 and k <= 68): p = "alt"
		course[k] = p
	plan = []
	for g in GATES: plan.append([maxf(0.0, (g[0] * PIECE + 4.0 - 58.0) / WALK), g[1], g[0] * PIECE + 4.0])
	for q in [[RUSH[0], "rush"], [RUSH[1], "calm"], [STRETCH, "stretch"], [length * WALK - 30.0, "roar"]]: plan.append([q[0] / WALK, q[1]])
	plan.append([length, "boss"])
	plan.sort_custom(func(u, v): return u[0] < v[0])


## Meters still to walk until the boss.
func to_boss() -> float:
	return maxf(0.0, length * WALK - dist)


## How many should be in sight at this many meters from the door. A handful first: he can look at each one.
func wanted(m: float) -> float:
	var v := 3.0 + 2.5 * smoothstep(20.0, 110.0, m) + 9.0 * smoothstep(170.0, 310.0, m) + 40.0 * smoothstep(385.0, 560.0, m)
	v = v * (1.0 + 0.30 * (mini(hall_no, 7) - 1)) + 4.0 * (mini(hall_no, 7) - 1)
	if m > RUSH[0] - 2.0 and m < RUSH[1] + 20.0: v += 80.0 + 12.0 * mini(hall_no, 6)
	elif m >= RUSH[1] + 20.0 and m < RUSH[1] + 40.0: v *= 0.45      # everyone breathes
	elif m > STRETCH - 2.0: v += 44.0 + STAMPEDE + 10.0 * mini(hall_no, 6) + 40.0 * smoothstep(STRETCH, length * WALK, m) + (14.0 if hall_no in [3, 4] else 0.0)
	return v * FULL * (1.3 if "full" in vows else 1.0)


## The same as a share, 0 to 1.
func crowding(m: float) -> float:
	return clampf(wanted(m) / 90.0, 0.0, 1.0)


## Is this row going to reach him while he reads a banner? Then nobody comes in it.
func _reading(z: float) -> bool:
	var there := dist - z * WALK / (WALK + 1.3)
	for g in GATES:
		var at: float = g[0] * PIECE + 4.0
		var before := (15.0 if at < 380.0 else 10.0) if at < STRETCH else 1.5
		if there > at - before and there < at + 2.0: return true
	return false


# ---- the ones who carry something. What they carry hangs over their heads, so he can choose whom to shoot
const CARRY := ["mender", "plater", "smith", "crankman", "ringer"]
var _carry: Array = []     ## [meters, who]
var _bag: Array = []


var _walls: Array = []     ## meters where a closed line comes


## Every run deals them in another order. A Mender is always among the first two.
func _lay_carriers() -> void:
	_carry = []
	_walls = []
	for k in GATES.size() - 1:
		var at: float = GATES[k][0] * PIECE + 4.0
		if (k % 2 == 1 or k == 4 or hall_no > 1) and at > (245.0 if hall_no == 1 else 80.0) and at < STRETCH - 30.0 and (at + 16.0 < RUSH[0] or at > RUSH[1]): _walls.append(at + (rng.randf_range(14.0, 18.0) if k != 4 else 27.0))
	# two between one gate and the next, the first soon after it: so one can be read at a time, and none hangs before a banner
	var spots: Array = [22.0]
	for g in GATES:
		var at: float = g[0] * PIECE + 4.0
		spots.append(at + 7.0)
		if at < STRETCH: spots.append(at + 23.0)
	for q in [RUSH[0] + 12.0, RUSH[0] + 32.0, RUSH[1] + 6.0]: spots.append(q)
	spots.sort()
	var last := -20.0
	for m in spots:
		if m - last < 13.0 or m > length * WALK - 24.0: continue
		last = m
		if _bag.is_empty():
			_bag = CARRY.duplicate()
			if hall_no > 1 or m > 200.0: _bag.append_array(["mender", "plater"])
			for i in range(_bag.size() - 1, 0, -1):
				var j := rng.randi() % (i + 1)
				var q = _bag[i]
				_bag[i] = _bag[j]
				_bag[j] = q
			if m < 60.0 and hall_no == 1 and _bag.find("mender") > 1:
				_bag.erase("mender")
				_bag.insert(rng.randi() % 2, "mender")
		_carry.append([m, _bag.pop_front()])


func piece_at(z: float) -> String:
	var k := int(floorf((dist - z) / PIECE))
	return course[k] if k >= 0 and k < course.size() else "nave"


## Lays the next group and the open floor behind it. Each group has a shape and keeps to its lanes.
## Big crowds come in shapes with holes in them, and something big in the middle to deal with. c small, r ram, b powderback, d door, z raiser.
const PIECES := [
	["....c....", "...ccc...", "..cc.cc..", ".cc.b.cc.", "cc.....cc", ".cc...cc.", "..cc.cc..", "...ccc...", "....c...."],
	["ccccccccc", "", "", "cc.ccc.cc", "cc.ccc.cc", "", "", "ccccccccc", "ccccccccc"],
	["c.......c", "cc.....cc", ".cc...cc.", "..cc.cc..", "...ccc...", "....r....", "c.......c", "cc.....cc", ".cc...cc.", "..cc.cc..", "...ccc..."],
	["cc.......", "ccc......", ".ccc.....", "..ccc....", "...ccc...", "....ccc..", ".....ccc.", "......ccc", ".......cc"],
	["dd.....dd", "cc.....cc", "cc..c..cc", "cc.ccc.cc", "cc..c..cc", "cc.....cc", "cc.....cc"],
	["ccccccccc", "c.......c", "c...z...c", "c.......c", "c.......c", "ccccccccc"],
	["r.......r", "...ccc...", "...ccc...", "...ccc...", "...ccc...", "...ccc...", "r.......r", "...ccc...", "...ccc..."],
	["c.c.c.c.c", ".c.c.c.c.", "c.c.c.c.c", ".c.c.c.c.", "..r...r..", "c.c.c.c.c", ".c.c.c.c.", "c.c.c.c.c"],
	["ccc...ccc", "ccc...ccc", "ccc...ccc", "", "...ddd...", "...ccc...", "...ccc...", "...ccc...", "", "ccc...ccc", "ccc...ccc"],
	["cccc.....", "cccc.....", "cccc.....", "cccc..b..", "", ".....cccc", ".....cccc", ".....cccc", "..b..cccc"],
]
var _last_piece := -1


func _queue_piece(v: float) -> void:
	var k := rng.randi() % PIECES.size()
	if k == _last_piece: k = (k + 1) % PIECES.size()
	_last_piece = k
	var turn := rng.randf() < 0.5
	var calm := _laid < RUSH[1] + 20.0      # the first rush: only small ones and rams
	var total := 0
	for row in PIECES[k]:
		var s_: String = row if row != "" else "........."
		if turn: s_ = s_.reverse()
		if calm: s_ = s_.replace("b", "r").replace("z", "r").replace("d", "c")
		elif hall_no > 1: s_ = s_.replace("r", "s")
		total += s_.count("c")
		rows.append(s_)
	for i in clampi(roundi(total / (v / 40.0)) - PIECES[k].size(), 2, 5): rows.append(".........")


func _queue_wave() -> void:
	var v := wanted(_laid)
	if hall_no == 1:
		var opening := 3.6 * (1.3 if "full" in vows else 1.0)
		v = lerpf(opening, v, smoothstep(235.0, 300.0, _laid))
	if v > 60.0: return _queue_piece(v)
	var each := maxf(0.02, v / 40.0)      # how many to a row, on average
	var out: Array = []
	var a := rng.randi() % 9
	if v < 7.5:
		match rng.randi() % 6:
			0: out = [[a]]
			1: out = [[a], [a], [a]]
			2: out = [[a, (a + 3) % 9], [], [a]]
			3: out = [[clampi(a, 1, 7) - 1, clampi(a, 1, 7) + 1], [], [clampi(a, 1, 7)]]
			4: out = [[a], [(a + 4) % 9]]
			5: out = [[2, 4, 6]] if v > 5.0 else [[a]]
	else:
		var deep := 2 + rng.randi() % (2 if v < 16.0 else 3) + int(v / 16.0)
		var many := clampi(2 + int(v / 15.0) + rng.randi() % 2, 2, 7)
		var lanes: Array = []
		var kind: String = ["columns", "columns", "side", "wedge", "wings", "checks", "middle", "full"][rng.randi() % (7 if v < 40.0 else 8)]
		match kind:
			"columns":
				var all := [0, 1, 2, 3, 4, 5, 6, 7, 8]
				for q in many: lanes.append(all.pop_at(rng.randi() % all.size()))
			"side": lanes = range(0, many) if a < 5 else range(9 - many, 9)
			"wings": lanes = [0, 1, 7, 8] if many > 3 else [0, 8]
			"middle": lanes = range(4 - many / 2, 5 + many / 2)
			"full": lanes = range(0, 9)
		for q in deep:
			if kind == "wedge": out.append(range(maxi(0, 4 - q), mini(9, 5 + q)).filter(func(l): return absi(l - 4) == q or v > 26.0))
			elif kind == "checks": out.append([1, 3, 5, 7] if q % 2 else [0, 2, 4, 6, 8])
			else: out.append(lanes)
	var total := 0
	var text: Array = []
	for row in out:
		var s_ := "........."
		for l in row:
			if l >= 0 and l < 9:
				s_[l] = "c"
				total += 1
		text.append(s_)
	# someone bigger leads the group. The further in, the more kinds
	var big: Array = []
	var m := _laid + (120.0 if hall_no > 1 else 0.0)
	if m > 120.0: big.append("r")
	if m > 215.0: big.append("d")
	if m > 300.0: big.append("b")
	if m > 430.0: big.append("z")
	if hall_no > 1: big.append_array(["s", "s"])
	if not big.is_empty() and v > 5.0 and rng.randf() < 0.22 + 0.10 * mini(hall_no, 5) + 0.15 * smoothstep(300.0, 600.0, _laid):
		var ch: String = big[rng.randi() % big.size()]
		var at := 1 + rng.randi() % 7
		var s_ := "........."
		s_[at] = ch
		if ch == "d": s_ = ["...ddd...", "dd.....dd", ".dd......", "......dd."][rng.randi() % 4]
		text.push_front(s_)
		if ch == "b": text.insert(1, ".........")
		total += 2
	elif v > 7.0 and rng.randf() < 0.07: text.append("....h....")
	rows.append_array(text)
	for i in clampi(roundi(total / each * rng.randf_range(0.75, 1.25)) - text.size(), 1, 21 if hall_no == 1 and _laid < 250.0 else 12): rows.append(".........")


const LETTER := {"c": "cinderling", "g": "gilt", "l": "lead", "p": "censer", "r": "ramhorn", "b": "powderback", "d": "doorman", "z": "raiser"}


var _odd := false
var met := {}                ## small kinds he has seen in this run
var _big := ""
var _big_t := -9.0


var _laid := 0.0             ## how far from the door the row being laid stands
var _row_no := 0
var _wide := PackedInt32Array([-9, -9, -9, -9, -9, -9, -9, -9, -9, -9, -9])      ## lanes a big one needs for itself, until which row


## How tough a monster has to be for the crowd to hold its ground against this gun, measured by what the gun really does to it.
static var MATCH := 1.75
static var WALK_MATCH := 0.8      ## the same, for the ordinary walk between the rushes
var _shed := 0.0
var _flow := 0.0            ## health shot away per second, smoothed
var _best := 0.0            ## the most of it lately
func _match(k: float) -> float:
	var come := wanted(_laid) * (WALK + 1.3) / 45.0      # this many arrive every second
	return minf(40.0, k * maxf(_best, power() * 0.45) / maxf(1.0, come * crowd_hp()))


func _spawn_row(z: float) -> void:
	_odd = not _odd
	_row_no += 1
	_laid = dist - z * WALK / (WALK + 1.3)      # where he will be when this row reaches him
	var opening := hall_no == 1 and _laid < 250.0
	var limit := 8 if "full" in vows else 6
	if _reading(z):
		# The clear stretch before a banner also counts as a break between groups.
		if opening and not rows.is_empty() and rows.front() == ".........":
			rows.pop_front()
		return
	if not _walls.is_empty() and _laid >= _walls[0]:      # shoulder to shoulder from wall to wall: shoot a hole or take the blow
		_walls.pop_front()
		for q in 2: rows.push_front(".........")
		for q in 1 + int(hall_no > 1) + int(_laid > 400.0): rows.push_front("ccccccccc")
	if rows.is_empty(): _queue_wave()
	var tough := 1.0
	if _laid > RUSH[0] - 4.0 and _laid < RUSH[1] + 20.0: tough = maxf(0.35, _match(0.85)) * HASTY      # many, and they fall like grass
	elif _laid > STRETCH: tough = maxf(STAND, _match(MATCH + (0.12 if hall_no == 2 else (0.05 if hall_no == 1 else 0.33 * (hall_no - 2))))) * HASTY * (0.84 if hall_no == 1 else 1.0)      # a strong gun meets a strong crowd here
	elif _laid > RUSH[1] + 40.0: tough = maxf(clampf(sqrt(power() / (crowd_hp() * PRESS)), 1.0, 2.8), minf(8.0, _match(WALK_MATCH if hall_no > 1 else 0.45)))      # they come closer, however strong the gun is
	elif hall_no > 1: tough = clampf(_match(WALK_MATCH), 1.0, 8.0)
	var r: String = rows.front()
	var c := crowding(_laid)
	if not _carry.is_empty() and _laid >= _carry[0][0]:
		if opening and n >= limit: return
		var lane := 1 + rng.randi() % 7
		var who: String = _carry.pop_front()[1]
		if spawn(DB.kind[who], (lane - 4) * COL, z) >= 0:
			for q in [lane - 1, lane, lane + 1]: _wide[q + 1] = _row_no + 2
	# Let the carrier through first, then wait for room for the whole rank.
	if opening and n + r.length() - r.count(".") > limit: return
	rows.pop_front()
	var ranks := (_laid > RUSH[0] - 4.0 and _laid < RUSH[1] + 20.0) or _laid > STRETCH      # in the rush and in the last stretch they march in ranks
	var loose := 0.12 if ranks else 1.1      # on the way there everyone walks at his own pace
	var brute := -1      # now and then a small one that never stopped growing: it takes the room of three
	if _laid > 45.0 and rng.randf() < 0.10 + 0.08 * smoothstep(60.0, 300.0, _laid) + 0.02 * mini(hall_no, 5):
		var at := rng.randi() % 9
		if r[at] == "c":
			brute = at
			for q in [at - 1, at + 1]:
				if q >= 0 and q < 9 and r[q] == "c": r[q] = "."
	for i in 9:      # a big one walks alone in its lanes
		if r[i] in "rb" or (r[i] == "s"):
			for q in [i - 1, i, i + 1]: _wide[q + 1] = _row_no + (2 if r[i] == "b" else 1)
	for i in 9:
		var ch := r[i]
		if ch == ".": continue
		if ch in "cghlpdz" and _wide[i + 1] >= _row_no: continue
		var id: String = LETTER.get(ch, "")
		if ch == "s":
			id = DB.hall[hall_id].special
			if id == "": id = "ramhorn"
		elif ch == "h":
			id = ["helper_die", "helper_bell", "helper_fire", "helper_speed"][rng.randi() % 4]
		elif ch == "c":
			if i == brute: pass
			elif rng.randf() < 0.012 * (1.0 + 2.0 * stat("gilts")): id = "gilt"
			elif rng.randf() < 0.004 * (1.0 + 2.0 * stat("leads")): id = "lead"
			elif _laid > 60.0 and hall_no > 1:
				var own: String = DB.hall[hall_id].small      # every hall has a small one of its own, and the ones you met before come back
				if own != "" and rng.randf() < 0.90: id = own
				elif visited.size() > 2 and rng.randf() < 0.5:
					var old: String = DB.hall[visited[1 + rng.randi() % (visited.size() - 2)]].small
					if old != "": id = old
				if id != "cinderling" and not met.has(id):
					met[id] = true
					ev("met", 0.0, 0.0, 0.0, DB.monsters[DB.kind[id]].tip)
		if id in ["ramhorn", "powderback"]:      # early on never both kinds at once
			if _laid < 330.0 and hall_no == 1 and _big != id and t - _big_t < 7.0: id = "cinderling"
			else:
				_big = id
				_big_t = t
		var j := spawn(DB.kind[id], (i - 4) * COL, z + rng.randf_range(-loose * 0.5, 0.12), tough * (2.6 if i == brute and ch == "c" else 1.0))
		if j >= 0 and loose > 0.2: mv[j] *= rng.randf_range(0.86, 1.22)
		if j >= 0 and i == brute and ch == "c":
			mr[j] *= 1.5
			mv[j] *= 0.8
			continue
		# deeper in, some can not wait: they break out of the row and run
		if j >= 0 and ch == "c" and id not in ["gilt", "lead"] and rng.randf() < RUNNERS * smoothstep(0.3, 0.7, c): mv[j] += rng.randf_range(2.0, 4.0)


func spawn(k: int, px: float, pz: float, hp_mul := 1.0) -> int:
	if n >= MAX_M: return -1
	var d: Dictionary = DB.monsters[k]
	var i := n
	n += 1
	mx[i] = px; mz[i] = pz
	mhp[i] = maxf(5.0, roundf(crowd_hp() * d.hp * hp_mul / 5.0) * 5.0)
	mmax[i] = mhp[i]
	mr[i] = d.radius; mv[i] = d.speed * 0.8
	mk[i] = k; ms[i] = S_WALK; mt[i] = 0.0; mhit[i] = -1.0; mstun[i] = 0.0; mage[i] = 9.0
	mseed[i] = rng.randf() * 0.49 + (0.5 if _odd else 0.0)      # the upper half dances the other way round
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
	mpush[i] = mpush[j]; mstun[i] = mstun[j]; mage[i] = mage[j]; mshield[i] = mshield[j]; mid[i] = mid[j]
	if boss == j: boss = i
	if cap_i == j: cap_i = i


# ------------------------------------------------------------------ gates

func _gate(kind: String, at: float) -> void:
	var g := {"kind": kind, "at": at, "z": dist - at, "used": false}
	_fill_gate(g)
	gates.append(g)
	ev("gate")


const COMMON := ["damage", "rate", "healing", "armor", "charge", "spread"]
const KIN := {"spread": 5, "damage": 0, "wild_damage": 0, "rate": 1, "wild_rate": 1, "healing": 2, "wild_health": 2, "armor": 3, "charge": 4, "wild_bell": 4}


# Last permanent choice before the rush, derived from the course.
static func _spread_deadline() -> float:
	var deadline := 0.0
	for gate in GATES:
		var at: float = gate[0] * PIECE + 4.0
		if at >= RUSH[0]: break
		if gate[1] == "gem": deadline = at
	return deadline


func surge_fraction() -> float:
	return clampf(surge_t / float(SURGE_SECONDS.get(int(surge), 1.0)), 0.0, 1.0)


func _fill_gate(g: Dictionary, previous: Array = []) -> void:
	if g.kind == "surge":
		var pair := []
		for power in ([5, 10] if g.at < STRETCH else [20, 50]):
			pair.append({"m": float(power), "s": SURGE_SECONDS[power]})
		if rng.randf() < 0.5: pair.reverse()
		g.l = pair[0]
		g.r = pair[1]
		return
	var pool: Array = []
	if g.kind == "gem":
		# Most banners give two permanent bonuses. Occasionally one has a cost.
		var safe_picks := COMMON.filter(func(q): return q not in previous)
		var roll := rng.randi()
		g.l = safe_picks[roll % safe_picks.size()]
		# A player may always pass on spread or reroll it away.
		if previous.is_empty() and not _spread_shown and g.at >= _spread_deadline():
			g.l = "spread"
		var risk: bool = (hall_no > 1 or g.at > 200.0) and rng.randf() < 0.28
		var other: Array = ["wild_damage", "wild_rate", "wild_bell", "wild_health"] if risk else COMMON
		other = other.filter(func(q): return q not in previous and KIN[q] != KIN[g.l])      # never the same thing twice, small and large
		# Keep repeat ranks available, but vary at least one of the choices.
		if previous.is_empty() and g.l in _last_pair:
			other = other.filter(func(q): return q not in _last_pair)
		g.r = other[rng.randi() % other.size()]
		if previous.is_empty():
			if g.at == GATES[1][0] * PIECE + 4.0:
				_balance_opening(g, roll)
			_last_pair = [g.l, g.r]
			if "spread" in _last_pair: _spread_shown = true
		if rng.randf() < 0.5:
			var q = g.l
			g.l = g.r
			g.r = q
		return
	else:
		pool = rune_pool().filter(func(q): return q not in previous)
		if previous.is_empty(): rune_gates += 1
		if hall_no == 1 and rune_gates <= 2:      # a run starts weak: nothing joins before the first rush is over
			var plain := pool.filter(func(q): return evolution_with(q).is_empty())
			if not plain.is_empty() and plain.any(func(q): return q != plain[0]): pool = plain
	g.l = pool[rng.randi() % pool.size()]
	# now and then one side finishes something you already carry
	if g.kind == "rune" and rng.randf() < (0.4 if rune_gates < 4 or (shown_evolve and rune_gates != 5) else 1.0):
		var done: Array = pool.filter(func(q): return not evolution_with(q).is_empty())
		if not done.is_empty():
			g.l = done[rng.randi() % done.size()]
			shown_evolve = true
	elif g.kind == "rune" and not (g.l in SEEN) and rune_gates % 2 == 0:
		var visible := pool.filter(func(q): return q in SEEN)
		if not visible.is_empty(): g.l = visible[rng.randi() % visible.size()]
	g.r = g.l
	while g.r == g.l:
		g.r = pool[rng.randi() % pool.size()]
	if rng.randf() < 0.5:
		var q = g.l
		g.l = g.r
		g.r = q


# Give the player a basic gun upgrade before the first rune, even when
# the first two deals both missed. Rerolls are always free to skip it.
func _balance_opening(g: Dictionary, roll: int) -> void:
	if _last_pair.is_empty(): return
	var opening := _last_pair + [g.l, g.r]
	if "damage" in opening or "rate" in opening: return
	# Keep a risky alternative if present. Otherwise preserve Spread,
	# then prefer an option that wasn't already on the first banner.
	if g.r in COMMON and g.r != "spread":
		if g.l == "spread" or (g.r in _last_pair and g.l not in _last_pair):
			g.r = g.l
	# Reuse the high bit so this adjustment consumes no extra RNG draws.
	match g.r:
		"wild_damage": g.l = "rate"
		"wild_rate": g.l = "damage"
		_: g.l = "damage" if roll < 0x80000000 else "rate"


## Runes you can see leaving the gun. Every second gate has one.
const SEEN := ["side", "triple", "bore", "arc", "fourth", "shadow", "burn", "crank"]
var rune_gates := 0
var shown_evolve := false


## Runes join as their hall is reached.
func rune_pool() -> Array:
	var out: Array = []
	if deck.is_empty() or _dealt != visited.size() + more_runes.size(): _deal()
	for id in deck:
		if id in exiled: continue
		out.append(id)
		if stat("lucky") > 0.0 and DB.rune[id].rare: out.append(id)
	if favorite in out: out.append_array([favorite, favorite])
	return out


# ---- which runes this run can offer. Every run deals another hand
var deck: Array = []
var _dealt := -1
var exiled: Array = []     ## these never show up again in this run
var exiles := 2            ## how many he may still throw out
var favorite := ""         ## this one shows up three times as often


func _deal() -> void:
	var first := deck.is_empty()
	_dealt = visited.size() + more_runes.size()
	var all: Array = DB.runes.filter(func(q): return q.hall == "crypt").map(func(q): return q.id)
	if first:
		while all.size() > 10: all.remove_at(rng.randi() % all.size())
		if not all.any(func(q): return q in SEEN): all.append(SEEN[rng.randi() % SEEN.size()])
		deck = all
	for q in DB.runes:
		if q.hall != "crypt" and (q.hall in visited or q.id in more_runes) and not (q.id in deck): deck.append(q.id)


func exile(id: String) -> bool:
	if exiles <= 0 or id in exiled or not (id in deck) or deck.size() - exiled.size() <= 4: return false
	exiles -= 1
	exiled.append(id)
	if favorite == id: favorite = ""
	for g in gates:      # it leaves the banners he can already see, too
		if g.kind == "rune" and not g.used:
			for side in ["l", "r"]:
				if g[side] == id:
					var pool: Array = rune_pool().filter(func(q): return q != g.l and q != g.r)
					g[side] = pool[rng.randi() % pool.size()]
	ev("exile", 0.0, 0.0, 0.0, id)
	return true


func favor(id: String) -> void:
	favorite = "" if favorite == id or id in exiled else id


# The opening gate is already on screen when play starts. Other gates
# fade in as the previous choice clears the player.
static func offer_alpha(g: Dictionary) -> float:
	if g.z > 3.0: return 0.0
	if g.used: return 1.0 - smoothstep(1.4, 3.0, g.z)
	if g.at == GATES[0][0] * PIECE + 4.0: return 1.0
	return smoothstep(-38.0, -36.0, g.z)


func banner_actions() -> String:
	for gate in gates:
		if offer_alpha(gate) <= 0.0: continue
		if gate.used or gate.z >= -3.0 or gate.kind == "surge" or offer_alpha(gate) < 1.0: return ""
		return gate.kind
	return ""


func reroll() -> bool:
	if dice <= 0: return false
	for g in gates:
		if g.kind != "surge" and not g.used and g.z < -3.0:
			dice -= 1
			var previous := [g.l, g.r] if g.has("l") and g.has("r") else []
			_fill_gate(g, previous)
			ev("dice")
			return true
	return false


## Which banner his body is walking under.
func side() -> int:
	return 0 if x + BODY < 0.0 else 1


func rune_preview(id: String) -> Dictionary:
	if _rune_values.has(id): return _rune_values[id]
	var evolution := evolution_with(id)
	var after := _stats_for(items, rune_gems, gold, "", id, evolution)
	var ranks := int(after.get("side", 0))
	var penalty := roundi(100.0 * (1.0 - weight_factor(after.weight_now) / weight_factor(S.weight_now)))
	var card := {"copies": int(runes.get(id, 0)) + 1, "evolution": evolution.get("name", ""),
		"penalty": penalty, "spread": ranks if ranks > int(stat("side")) else 0,
		"hp": after.hp - S.hp, "damage": after.damage - S.damage,
		"armor": after.armor_now - S.armor_now, "rate": after.firerate,
		"burst": int(after.get("burst", 0)) - int(stat("burst"))}
	# Retain the actual build deltas through the crossing fade. Include a
	# reactivated socket, evolution and banner oil in the same calculation.
	card.prior = S.firerate
	card.pair = evolution.get("id", "")
	for key in ["pierce", "arc", "ahead", "radius"]:
		card[key] = float(after.get(key, 0)) - float(S.get(key, 0))
	_preview_barrels(card, not evolution.is_empty())
	_rune_values[id] = card
	return card


func _take(g: Dictionary) -> void:
	# Freeze both choices before counting the banner. Previews already
	# include the fire-rate gain and any newly active socket or evolution.
	if g.kind == "gem": g.gem_values = [gem_values(g.l), gem_values(g.r)]
	if g.kind == "rune": g.rune_preview = [rune_preview(g.l), rune_preview(g.r)]
	banners += 1
	var o = g.l if side() == 0 else g.r
	if g.kind == "surge":
		calc() # This banner oils the gun too.
		match o.get("do", ""):
			"blaze":
				light = 1.0
				if flare_on <= 0.0: _flare_extensions = 0
				flare_on = maxf(flare_on, o.s)
				cool = 0.0
				count("blaze")
				ev("flare")
			"toll": tolls = int(o.s)
			_:
				surge = o.m
				surge_t = o.s
				ev("surge", o.m)
	elif g.kind == "gem":
		if g.l == "spread" or g.r == "spread":
			g.spread_full = spread_full()
			g.spread_rank = int(stat("side")) + 1
		_collect_gem("gem", o, x, 0.0)
	else:
		var e := evolution_with(o)
		if not e.is_empty(): evolved[e.id] = true
		add_rune(o)
		ev("rune", x, 0.0, 0.0, o)
		if not e.is_empty():
			count("evolve")
			ev("evolve", x, 0.0, 0.0, e.id)


# ------------------------------------------------------------------ hurting

## Six rerolls are all he can carry, the rest turns into gold.
func _die(k: int) -> void:
	for q in k:
		if dice < 6: dice += 1
		else: gold += 40.0 * hall_no * S.goldx


func _splash(d: float) -> float:
	d *= 1.0 + 0.22 * maxf(0.0, fight - 26.0)      # the longer it stands, the more it cracks: no fight drags on
	# Spend the normal allowance first. A second, smaller reserve lets
	# concentrated fire break through without skipping whole boss phases.
	var direct := minf(d, _boss_room)
	_boss_room -= direct
	var extra := minf((d - direct) * 0.055, _boss_extra)
	_boss_extra -= extra
	return direct + extra


## How much of a shot gets through to the boss right now. The Paymaster is a safe: shut it resists shots, open it bleeds gold.
## The Silence resists damage in the dark, so the small ones have to die first to bring the light back.
var door := 0.0             ## how far the Paymaster's door stands open
var door_t := 0.0
var stolen := 0      ## Held by the Paymaster until it falls.
func soft() -> float:
	match boss_def.get("id", ""):
		"paymaster": return lerpf(0.3, 1.9, door)
		"silence": return 0.15 + 1.1 * smoothstep(0.10, 0.42, light)
	return 1.0


func _hit(i: int, dmg: float, kind: int) -> void:
	if mhp[i] <= 0.0 or dmg < 0.0: return
	if ms[i] == S_SHIELD and kind == HIT_BELL and rung != "weak":      # only a bell opens these doors at once
		mshield[i] = 0.0
		ms[i] = S_CHARGE
		mstun[i] = 1.6
		ev("shield", mx[i], mz[i])
	if ms[i] == S_SHIELD and kind != HIT_BLAST:
		mshield[i] -= 1.0
		if mhit[i] <= -1.0: mhit[i] = 1.0
		if mshield[i] <= 0.0:
			ms[i] = S_CHARGE
			ev("shield", mx[i], mz[i])
		return
	if mz[i] < -12.0 and DB.monsters[mk[i]].get("act", "") == "hush": dmg *= 0.3
	if i == boss:      # a huge gun still has to fight it: past a point most of it splashes off
		dmg = _splash(dmg * soft())
	elif i == cap_i:
		var most := dmg
		dmg = minf(dmg, _cap_room + (dmg - _cap_room) * 0.02 if dmg > _cap_room else dmg)
		_cap_room = maxf(0.0, _cap_room - most)
	var left := mhp[i] - dmg
	if i != boss and i != cap_i: _shed += minf(dmg, mhp[i] * 3.0)      # a gun that kills three times over is known to be that strong
	mhp[i] = left
	if mhit[i] <= -1.0 or left <= 0.0: mhit[i] = 1.0 if kind != HIT_BELL or mz[i] > -8.0 else 0.25      # one short flash, then its own colors again
	mpop[i] += dmg
	if kind != HIT_SHOT or mpopt[i] <= 0.0: mpopk[i] = kind
	if mpopt[i] <= 0.0: mpopt[i] = 0.14 if sn > 14 else 0.02      # one shot at a time: its number jumps off the moment it lands
	if left <= 0.0: _killed(i, kind)


# Keep encounter-specific bonuses separate from the player's gold modifiers.
func _enemy_gold(d: Dictionary) -> float:
	if stat("poor") <= 0.0: return S.goldx
	return 0.0 if d.part == "crowd" else 3.0 * S.goldx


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
	worth *= _enemy_gold(d) * streak_x() * (0.6 + 0.8 * light) * (2.0 if phase == "rush" else 1.0)
	gold += worth
	ev("die", px, pz, mr[i], mk[i], mid[i])
	if worth >= 6.0: ev("gold", px, pz, worth)
	_brighten((1.0 if crowd else 4.0) * (1.7 if pz > (-9.0 if stat("flare_reach") <= 0.0 else -16.0) else 1.0))
	if pz > -7.0: _close_kill(px, pz)
	if mrot[i] > 0.0:
		for j in n:
			if j != i and mhp[j] > 0.0 and absf(mx[j] - px) < 1.6 and absf(mz[j] - pz) < 1.6:
				mrot[j] += mrot[i] * 0.6
				mrott[j] = 5.0
	if mid[i] == cap:
		cap = 0
		cap_i = -1
		_die(1)
		seals += 1
		seals_ever += 1
		_recalc_keep()
		zones.clear()
		gold += 60.0 * hall_no * S.goldx
		for q in 3: drops.append({"kind": "gem", "id": DB.gems[rng.randi() % 5].id, "x": (q - 1) * 1.2, "z": pz})
		drops.append({"kind": "ember", "id": "", "x": 0.0, "z": pz - 1.0})
		light = maxf(light, 0.7)
		count("captain")
		ev("captain_down", px, pz)
	if d.has("gift"): _gift(d.gift, px, pz)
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
		"sprout":
			if mr[i] > 0.3:
				var s := spawn(mk[i], px, pz - 0.2, 0.45)
				if s >= 0:
					mr[s] = 0.24
					mage[s] = 0.0
		"split":
			if mmax[i] > crowd_hp() * 3.0:
				for q in [-COL, COL]:
					var s := spawn(mk[i], clampf(px + q, -HALF, HALF), pz, 0.35)
					if s >= 0: mr[s] = 0.34
		"charge":
			if stat("safe") > 0.0: safe = maxf(safe, 1.0)
	match d.get("boon", ""):
		"die": _die(1); ev("boon", px, pz, 0.0, "+1 die")
		"bell": bell = 1.0; ev("boon", px, pz, 0.0, "Bell full")
		"fire": fire_t = 6.0; ev("boon", px, pz, 0.0, "Fire shots")
		"speed": speed_t = 6.0; ev("boon", px, pz, 0.0, "Quick feet")


## What a carrier had is his at once, whether it was shot or run over.
func _gift(id: String, px: float, pz: float) -> void:
	_collect_gem("gift", id, px, pz)
	count("gifts")


func _collect_gem(kind: String, id: String, px: float, pz: float) -> void:
	# Loose gems do not oil the gun. Report the actual gain for both sources.
	var before := S
	add_gem(id)
	ev(kind, px, pz, _gem_delta(before, S), id)


var gilts := 0


func _gild_near(px: float, pz: float) -> void:
	for j in n:
		if j != boss and mid[j] != cap and mk[j] == 0 and mhp[j] > 0.0 and absf(mx[j] - px) < 2.0 and absf(mz[j] - pz) < 2.0:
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


static var GLOW := 0.003      ## light from one small kill
static var MOST := 0.35        ## no single block costs more than this share of all his health
static var DIM := 0.010        ## light lost when a small one gets past
static var LATE := 2.8         ## how much harder they hit at the end of a hall
static var RUNNERS := 0.13     ## share of the crowd that runs, late in a hall


## Kills relight the hall. When all of it burns, the crowd goes wild and so does the gun.
func _brighten(v: float) -> void:
	if gust_t > 0.0: return      # only the bell helps now
	if flare_on > 0.0 and _flare_extensions >= int(stat("flare_stack")): return
	if boss >= 0 and boss_def.id == "silence": v *= 7.0      # here light is the weapon
	light = minf(1.0, light + v * GLOW * 14.0 / S.flare_kills)
	if light >= 1.0:
		# Full light persists during a flare. Limit extensions per ignition,
		# otherwise every kill refills the timer and resets the gun.
		_flare_extensions = _flare_extensions + 1 if flare_on > 0.0 else 0
		flare_on += S.flare_len
		cool = 0.0
		count("blaze")
		ev("flare")


func _close_kill(px: float, pz: float) -> void:
	if stat("pool") > 0.0 and pools.size() < 14:
		pools.append({"x": px, "z": pz, "r": 0.9, "t": 2.5, "d": 8.0 * stat("pool") + S.damage * 0.5 * stat("pool"), "fire": false})


func healing_factor() -> float:
	return 0.35 if phase == "boss" else 1.0


func heal(v: float) -> void:
	hp = minf(S.hp, hp + v * healing_factor())


func armor(base: float = S.armor_now) -> float:
	var a := base
	if flare_on > 0.0: a += stat("flare_armor")
	if bell < 1.0: a += stat("quiet")
	return a


func after_armor(raw: float, extra_armor := 0.0) -> float:
	return maxf(raw * 0.1, raw - (armor() + extra_armor))


func hurt(raw: float, why := "") -> void:
	if safe > 0.0 or phase in ["won", "dead"]: return
	raw *= 1.0 - stat("tough")
	raw *= [FIRST_HURT, 0.78, 0.92, 1.0][mini(hall_no, 4) - 1]      # the first halls forgive more
	var d := after_armor(raw)
	# A whole simulation step is one impact, even when several lanes hit
	# together. Keep the longer crowd damage limit between steps.
	d = minf(d, minf(S.hp / 3.0 - _impact, maxf(S.hp * 0.03, S.hp * MOST_AT_ONCE - _taken)))
	if d <= 0.0: return
	_impact += d
	if stat("debt") > 0.0: debt += clampf(armor(), 0.0, raw) * 0.4 * stat("debt") * 4.0
	_taken += d
	hp -= d
	clean = 0.0
	ev("hurt", minf(d, maxf(0.0, hp + d)), 0.0, 0.0, why)      # what he really lost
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


# A canceled gesture has no destination. Braking over several frames
# can still cross a banner seam, so discard the stored velocity too.
func stop_steering() -> void:
	tx = x
	_vx = 0.0


func revive() -> void:
	revived = true
	hp = S.hp * 0.7
	safe = 3.0
	zones.clear()
	stun = 0.0
	stop_steering()
	if boss >= 0:
		# A cleared attack has nothing left to interrupt. Keep guard and
		# attack order, and give the next attack its own full warning.
		# Do not wait for the lifetime of a hazard that has disappeared.
		boss_t = minf(boss_t, 2.4 if boss_mad else 3.2)
		if boss_move == "crowd" and boss_wind > 0.0:
			boss_crowd = 0.85 if boss_mad else 1.25
		boss_wind = 0.0
		boss_move = ""
		boss_near = 0.0
		mt[boss] = 0.0
	phase = "boss" if boss >= 0 else ("rush" if dist > STRETCH or (dist > RUSH[0] and dist < RUSH[1]) else "walk")
	for j in n:
		if j != boss and mz[j] > -14.0: mhp[j] = 0.0
	ev("saved")


func _strike_tough(dmg: float, reach: float, execute := false) -> void:
	var best := -1
	var top := 0.0
	for j in n:
		if mz[j] > -reach and mhp[j] > top:
			top = mhp[j]
			best = j
	if best >= 0:
		ev("strike", mx[best], mz[best])
		if execute and best != boss and best != cap_i and top - dmg <= mmax[best] * 0.25:
			dmg = maxf(dmg, top)
		_hit(best, dmg, HIT_STRIKE)


# ------------------------------------------------------------------ bell

## How far the music is from the nearest beat, in beats: 0 is right on it.
func off_beat(at := -1.0) -> float:
	var b := at if at >= 0.0 else (beat_now if beat_now >= 0.0 else time * BPM / 60.0)
	return absf(b - roundf(b))


## Ring it right on the beat and it hits far harder, throws the crowd back and leaves it dazed.
func ring(by_itself := false, pressed_beat := -1.0) -> void:
	if bell < 1.0 or phase in ["won", "dead"]: return
	bell = 0.0
	var off := off_beat(pressed_beat)
	rung = "good" if by_itself else "weak" if off > 0.30 else ("perfect" if off <= 0.17 else "good")
	toll = toll + 1 if rung == "perfect" else (toll if rung == "good" else 0)
	tally.toll = maxi(tally.get("toll", 0), toll)
	if rung == "perfect": last_perfect = time
	_ring_now()
	if stat("bell_twice") > 0.0: bell_again = 0.5


func _ring_now() -> void:
	bell_on = S.bell_len
	gold += stat("ring_gold")
	var power: float = {"weak": 0.45, "good": 1.0, "perfect": 1.7 + 0.25 * mini(toll, 6)}[rung]
	var reach: float = S.bell_far * {"weak": 0.7, "good": 1.0, "perfect": 1.25 + 0.05 * mini(toll, 8)}[rung]
	ev("bell", reach, power, toll, rung)
	if gust_t > 0.0 and rung != "weak":
		gust_t = 0.0
		light = _gust_was + (0.25 if rung == "perfect" else 0.0)
		count("relight")
		ev("relight")
	var f := -reach
	var wide := 3.6 + 1.6 * stat("slam_wide")
	for j in n:
		if mhp[j] <= 0.0 or mz[j] < f: continue
		var d: float = S.bell_hit * power * lerpf(1.0, 0.28, smoothstep(4.5, 9.0, -mz[j]))      # the front falls, the ones behind only have to dance
		if stat("slam") > 0.0 and mz[j] > -wide and absf(mx[j] - x) < wide: d += S.damage * 12.0 * stat("slam")
		if j != boss:
			mpush[j] = ({"weak": 4.0, "good": 9.0, "perfect": 14.0}[rung] + 10.0 * stat("bell_push")) * (1.0 if DB.monsters[mk[j]].part == "crowd" else 0.55)
			if rung == "perfect": mstun[j] = maxf(mstun[j], 1.2)
		_hit(j, d, HIT_BELL)
	if rung == "perfect":
		_brighten(4.0)
		if boss >= 0 and boss_wind > 0.0 and boss_guard <= 0:       # a bell on the beat breaks its swing. Then it holds on tight for two
			if boss_move == "crowd": boss_crowd = 0.85 if boss_mad else 1.25
			boss_guard = 3
			boss_wind = 0.0
			boss_t = 2.6
			mt[boss] = 0.0
			mstun[boss] = 2.0
			zones.clear()
			count("break")
			ev("break")
	if stat("loaded") > 0.0:
		_shot(x, 0.0, S.damage * 45.0 * stat("loaded"), 1.1, 6 + int(stat("loaded_pierce")) * 2, HIT_GIANT)


# ------------------------------------------------------------------ gun

func _shot(px: float, vx: float, d: float, r: float, p: int, k: int, w := 1.0, lx := 0.0, lane := 0.0, start_z := -0.9, barrel := 0.0) -> void:
	if sn >= mini(shot_cap, MAX_S): return
	_next_shot += 1
	shot_serial[shot_slot[sn]] = _next_shot
	main_lane[sn] = barrel
	sw[sn] = w; slx[sn] = lx; sln[sn] = lane
	sx[sn] = px; sz[sn] = start_z; svx[sn] = vx; sd[sn] = d; sr[sn] = r; sp[sn] = p; sl[sn] = 0; sk[sn] = k
	sn += 1


## Every banner he walks through oils the gun a little, so a run always ends faster than it began. Most of it in the first hall.
var banners := 0
func oil(extra := 0) -> float:
	var count_ := banners + extra
	return 0.06 * mini(count_, 12) + 0.02 * maxi(0, count_ - 12)


func fire_rate(r: float = S.firerate, health: float = hp, maximum: float = S.hp) -> float:
	if flare_on > 0.0: r *= 1.6 + stat("flare_rate")
	if bell_on > 0.0 and stat("fever") > 0.0: r *= 1.0 + 2.0 * stat("fever")
	if stat("full_rate") > 0.0 and health >= maximum * 0.98: r *= 1.0 + stat("full_rate")
	if stat("tide") > 0.0: r *= 1.0 + stat("tide") * (0.6 + 0.9 * sin(time * (2.5 + 2.0 * stat("tide_fast"))))
	if stun > 0.0: r = 0.0
	return maxf(0.0, r)


func shot_damage(d: float = S.damage, health: float = hp, maximum: float = S.hp) -> float:
	if health < maximum * 0.5: d *= 1.0 + stat("low_dmg")
	if stat("full_dmg") > 0.0 and health >= maximum * 0.98: d *= 1.0 + stat("full_dmg")
	d *= 1.0 + 0.35 * smoothstep(0.3, 1.0, light)
	if stat("wall") > 0.0:
		d *= 1.0 + 0.9 * stat("wall") * maxf(stat("wall_mid"), clampf((absf(x) - 1.2) / 2.0, 0.0, 1.0))
	return d


func side_pairs() -> int:
	return int(stat("side")) + (int(stat("flare_side")) if flare_on > 0.0 else 0)


# Preview the permanent ranks, even while a flare lends extra barrels.
# The selected card lingers briefly after the bonus has been applied.
func spread_reward(g: Dictionary) -> int:
	if g.has("spread_rank"): return g.spread_rank
	# Older saves did not freeze this preview.
	var taken: bool = g.used and g.get("took", -1) in [0, 1] and (g.l if g.took == 0 else g.r) == "spread"
	return int(stat("side")) + (0 if taken else 1)


func spread_width(ranks: int) -> float:
	return FAN_W[mini(ranks, FAN_W.size() - 1)] * (0.6 if stat("side_tight") > 0.0 else 1.0)


# The keeper aims straight ahead. Redirect blocked barrels to the open side.
func spread_split(lanes: int, gap: float) -> Vector2i:
	var left := mini(lanes, floori((HALF + x) / gap + 0.33))
	var right := mini(lanes, floori((HALF - x) / gap + 0.33))
	if x > 0.0: left = 2 * lanes - right
	else: right = 2 * lanes - left
	return Vector2i(left, right)


# Each displaced barrel extends the opposite side by one third of a lane.
static func spread_reach(lanes: int, slots: int, gap: float) -> float:
	return gap * (mini(slots, lanes) + maxi(0, slots - lanes) / 3.0)


func spread_full() -> bool:
	return stat("side") >= MAX_PAIRS


static func spread_count(ranks: int) -> int:
	return 2 * mini(ranks, MAX_PAIRS)


static func spread_share(ranks: int) -> float:
	return float(ranks) / maxi(1, spread_count(ranks))


func side_shots() -> int:
	return spread_count(side_pairs())


func main_shots(base_rate: float = S.firerate) -> int:
	var count_ := strands(base_rate)
	return count_ if surge_t <= 0.0 else mini(9, count_ + 2 + int(log(surge) / log(2.0)))


func _shot_limit() -> float:
	return REACH - 6.0 * stat("halo_far") if boss < 0 else REACH - 8.0


func volley_size(fans: int, pairs: int) -> int:
	# The shadow copies only the main barrels. Doors fire on every burst.
	var copies := fans if stat("shadow") > 0.0 else 0
	var doors := 6 * (1 + int(stat("doors_extra"))) if stat("doors") > 0.0 else 0
	return fans + spread_count(pairs) + copies + doors


func volley_pack(rate: float, fans: int, pairs: int, burst: int) -> float:
	# Reserve complete volleys, including follow-ups. A partial volley cuts
	# off one side of the fan. The gun fires before old rounds leave the hall.
	var slots := mini(shot_cap, MAX_S)
	var volleys := floori(float(slots) / volley_size(fans, pairs))
	var life: float = -_shot_limit() / S.shot_v + 1.0 / 60.0
	var groups := maxi(1, floori(float(volleys) / (1 + burst)))
	var room := minf(groups, 0.92 * volleys / (1 + burst)) / life
	return maxf(1.0, rate / maxf(0.001, room))


func volley_rate() -> float:
	var rate := fire_rate()
	return rate / volley_pack(rate, main_shots(), side_pairs(), int(stat("burst")))


func _shadow_damage(damage: float, defense: float, power: float) -> float:
	return (damage * 0.33 + maxf(0.0, defense) * stat("shadow_armor") * 0.25) * stat("shadow") * power


func _door_damage(damage: float) -> float:
	return damage * 0.22 * stat("doors")


## Direct projectiles only. Average the four-volley cycle before impact
## effects and defenses. The armor part of a mirror shot never goes giant.
func volley_stats(extra_spread := 0, banner := "") -> Dictionary:
	assert(banner == "" or banner in KIN)
	var base := S if banner == "" else _stats_for(items, rune_gems, gold, banner)
	var fans := main_shots(base.firerate)
	var pairs := side_pairs() + extra_spread + int(banner == "spread")
	# Match _recalc_keep before evaluating low and full health bonuses.
	var health := minf(base.hp, hp + maxf(0.0, base.hp - S.hp))
	var rate := fire_rate(base.firerate, health, base.hp)
	var pack := volley_pack(rate, fans, pairs, int(stat("burst")))
	var power := surge if surge_t > 0.0 else 1.0
	var damage := shot_damage(base.damage, health, base.hp) * pack
	var sides := spread_count(pairs)
	var main := damage * power / fans
	var side := damage * spread_share(pairs) * sqrt(power)
	var defense := armor(base.armor_now)
	var doors := 6 * (1 + int(stat("doors_extra"))) if stat("doors") > 0.0 else 0
	var shadow := _shadow_damage(damage, defense, power)
	var door := _door_damage(damage) * doors
	var regular := main * fans + side * sides + door + shadow
	var mult := fourth_multiplier()
	var giant := (regular - shadow) * mult + _shadow_damage(damage * mult, defense, power)
	var dps := (3.0 * regular + giant) * 0.25 * rate / pack * (1 + int(stat("burst")))
	return {"sides": sides, "fans": fans, "main": main, "side": side, "shadow": shadow,
		"door": door, "regular": regular, "giant": giant, "dps": dps, "rate": rate / pack, "pack": pack}


func _gun(dt: float) -> void:
	cool -= dt
	var rate := fire_rate()
	if rate <= 0.0:
		cool = maxf(cool, 0.0)
		return
	var pairs := side_pairs()
	var burst := int(stat("burst"))
	var fans := main_shots()
	var pack := volley_pack(rate, fans, pairs, burst)
	rate /= pack
	# Entering a boss room extends the range of rounds already in flight.
	# Let pending bursts finish before admitting a new trigger. Keep the
	# elapsed cooldown so the gun catches up when complete fans fit again.
	var slots := mini(shot_cap, MAX_S)
	_bursts(dt, slots)
	var need := mini(slots, volley_size(fans, pairs))
	while cool <= 0.0 and sn + need <= slots:
		cool += 1.0 / rate
		_volley(pack, fans, pairs)
		# The first two repeats share a single timed audio clip. Keep
		# their flashes, collisions and visible projectiles independent.
		var groups := burst_groups(rate, pairs, burst + 1)
		var timed := burst >= 2 and groups > 1
		fired_burst = fired_burst or timed
		for b in burst:
			# Keep the trigger's grouping across a pickup or mid-burst save.
			var weight := 1.0 if groups == burst + 1 else 0.0
			if groups == 2 and b == burst - 1: weight = (burst + 1) * 0.5
			burst_q.append([BURST_DELAY * (b + 1), pack, fans, pairs, timed and b < 2, weight])


func _bursts(dt: float, slots: int) -> void:
	var i := 0
	while i < burst_q.size():
		var pending: Array = burst_q[i]
		pending[0] -= dt
		# Round 35 ms spacing to the nearest physics tick.
		if pending[0] <= dt * 0.5 and sn + mini(slots, volley_size(pending[2], pending[3])) <= slots:
			# Older saves have only the original four fields.
			var timed := pending.size() > 4 and bool(pending[4])
			var weight := float(pending[5]) if pending.size() > 5 else -1.0
			_volley(pending[1], pending[2], pending[3], false, timed, weight)
			burst_q.remove_at(i)
		else:
			i += 1


## One straight line of shots at first. A faster gun, an evolved one or a surge lays more lines right beside it.
func strands(r: float = S.firerate, extra_evolutions := 0) -> int:
	return mini(5, 1 + evolved.size() + extra_evolutions + int(r > 6.5) + int(r > 10.0) + int(r > 16.0))


# Additional pairs share the same projectiles instead of consuming more slots.
const MAX_PAIRS := 6
const FAN_W: Array[float] = [0.0, 0.65, 1.02, 1.34, 1.62, 1.93, 2.25, 2.42, 2.58, 2.73, 2.9]    ## how far beside the gun the outermost lane runs. All of them run straight up the hall


## Wild aim sways whole streams, each to its own slow beat. Shot by shot at random they would be a cloud, like this every stream stays a line.
func _sway(stream: int, much: float) -> float:
	return 0.55 * much * sin(time * 5.2 + stream * 2.4) * (0.75 + 0.25 * sin(time * 1.9 + stream))


const LINES := 15.0        ## so many dashes a second are drawn in one line at most: as much dark between two as they are long

func fourth_multiplier() -> float:
	return 1.0 + 2.5 * stat("fourth") * (1.0 + stat("fourth_big"))


const BURST_DELAY := 0.035


# Limit both rows per second and the number of visible fan shells.
static func tracer_limit(pairs: int) -> float:
	return minf(18.0, 216.0 / (1 + spread_count(pairs)))


# Keep the last volley distinct while there is a two-tick gap before
# the next trigger. Fourth Shot uses its own cadence to preserve giants.
func burst_groups(rate: float, pairs: int, count_: int) -> int:
	if count_ == 1: return 1
	# Triple Tap launches at ticks 0, 2 and 4. Draw the complete
	# sequence while the next trigger leaves two more ticks clear.
	if count_ == 3 and stat("fourth") <= 0.0 and rate * (2.0 * BURST_DELAY + 2.0 / 60.0) <= 1.0:
		return 3
	var limit := tracer_limit(pairs)
	if rate * count_ <= limit: return count_
	if count_ >= 3 and rate * 2.0 <= limit and stat("fourth") <= 0.0:
		if rate * (BURST_DELAY * (count_ - 1) + 2.0 / 60.0) <= 1.0: return 2
	return 1


func _volley(pack: float, fans: int, pairs: int, lead := true, timed := false, repeat_weight := -1.0) -> void:
	volley += 1
	var fourth := stat("fourth") > 0.0
	var giant := fourth and volley % 4 == 0
	var bursts := 1 + int(stat("burst"))
	var rate := fire_rate() / pack
	var each := maxi(1, ceili(rate / LINES))
	# Sample normal leads separately from giant volleys. Otherwise a stride
	# of two can hide every fourth shot, including an entire burst upgrade.
	var seen := 0.0
	if lead:
		if _leads % each == 0: seen = each * bursts
		_leads += 1
	# Give each follow-up its own shell while the lanes have room.
	# Faster builds keep a steady lead rhythm, including during flares.
	if not lead and repeat_weight >= 0.0:
		seen = repeat_weight
	elif bursts > 1:
		var groups := burst_groups(rate, pairs, bursts)
		if groups == bursts:
			seen = 1.0
		elif groups == 2:
			seen = bursts * 0.5 if lead else 0.0
	if fourth:
		# Always show the opening lead. Thin ordinary rounds first and
		# leave space for the giant shell even if it falls inside a burst.
		var limit := tracer_limit(pairs)
		var density := rate * bursts / limit
		if giant:
			var stride := maxi(1, ceili(density / 4.0))
			seen = float(stride) if (volley - 4) % (4 * stride) == 0 else 0.0
		elif density > 1.0 and _leads > 1:
			seen = 2.0 if density <= 2.0 and volley % 4 == 2 else 0.0
	fired += 1
	fired_report = fired_report or not timed
	fired_pairs = maxi(fired_pairs, pairs)
	var d := shot_damage() * pack
	var r: float = S.shot_r * (1.0 + 0.12 * minf(8.0, pack - 1.0))
	if stat("random_big") > 0.0 and rng.randf() < 0.25: r *= 2.0
	var p := int(stat("pierce"))
	var k := HIT_SHOT
	if giant:
		d *= fourth_multiplier()
		r += 0.28 * (1.0 + stat("fourth_big"))
		p += 2
		k = HIT_GIANT
	if stat("halo") > 0.0: r += 0.45 * stat("halo")
	var sc: float = S.scatter * 5.0
	var many := surge if surge_t > 0.0 else 1.0
	# Keep each barrel aligned with its own collision path. The renderer
	# opens wide volleys from the muzzle, above the side-shot plane.
	for f in fans:
		var a := f - (fans - 1) * 0.5
		var offset := a * (0.40 if surge_t <= 0.0 else 0.36)
		var start := -0.9 + absf(a) * 0.42 + (f % 2) * 0.12
		_shot(x + offset, 0.4 * _sway(0, sc), d * many / fans, r, p, k, seen,
				0.0, 0.0, start, offset if fans > 2 else 0.0)
	var lanes := mini(MAX_PAIRS, pairs)
	if lanes > 0:
		var share := spread_share(pairs)
		var gap := spread_width(pairs) / lanes
		var split := spread_split(lanes, gap)
		var drift := 0.4 * _sway(0, sc)
		for direction in [-1, 1]:
			var slots := split.x if direction < 0 else split.y
			if slots == 0: continue
			var reach := spread_reach(lanes, slots, gap)
			for q in slots:
				var slot := slots - q if direction < 0 else q + 1
				var offset: float = direction * reach * slot / slots
				var px := clampf(x + offset, -HALF, HALF)
				_shot(px, drift, d * share * sqrt(many), r * 0.85, p, k, seen * pairs / lanes, 0.0, px - x, -0.9 + 0.6 * slot / slots)
	if stat("shadow") > 0.0:
		var mirror := clampf(-x, -2.4, 2.4)
		var copy := _shadow_damage(d, armor(), many) / fans
		for f in fans:
			var offset := (f - (fans - 1) * 0.5) * 0.36
			_shot(mirror + offset, _sway(20, sc), copy, r, p, k, seen, 0.0, 0.0, -0.9, offset)
	if stat("doors") > 0.0:
		for q in 6:
			for e in 1 + int(stat("doors_extra")):
				_shot((q - 2.5) * 1.25, e * 0.6, _door_damage(d), S.shot_r, p, HIT_SHOT, seen if e == 0 else 0.0)


# ------------------------------------------------------------------ boss

var _run_t := 0.0         ## seconds left in which the whole crowd runs


func _start_boss() -> void:
	_run_t = 0.0
	phase = "boss"
	boss_def = DB.boss[DB.hall[hall_id].boss]
	for j in n:      # it lands so hard that nothing in front of it stays standing
		if mhp[j] > 0.0:
			ev("die", mx[j], mz[j], mr[j], mk[j], mid[j])
			var enemy: Dictionary = DB.monsters[mk[j]]
			gold += enemy.gold * GOLD * _enemy_gold(enemy)
	kills += n
	n = 0
	rows.clear()
	ev("land")
	var i := spawn(0, 0.0, -20.0)
	if i < 0:
		n -= 1
		i = spawn(0, 0.0, -20.0)
	boss = i
	boss_id = mid[i]
	# Hall health plus a smaller relative adjustment as the gun gets stronger.
	mhp[i] = roundf((crowd_hp() * BOSS + boss_power() * BOSS2) * float(boss_def.hp) * (1.25 if hall_no == 1 else 1.0))
	mmax[i] = mhp[i]
	mr[i] = float(boss_def.wide)      # as wide as its body, claws and arms left out
	mv[i] = 0.0
	ms[i] = S_BOSS
	boss_t = 3.0
	boss_step = 0
	boss_mad = false
	boss_guard = 0
	boss_move = ""
	boss_wind = 0.0
	zones.clear()
	boss_near = 0.0
	boss_worn = 0
	door = 0.0
	door_t = 0.0
	stolen = 0
	_boss_room = mmax[i] / 12.0
	_boss_extra = mmax[i] * 0.035
	fight = 0.0
	boss_crowd = 1.5
	mate_t = 0.4      # he walks in right behind the big one
	ev("boss")


# ---- the captain: a lesser boss half way, right after the rush. It walks ahead of him and swings
var cap := 0               ## its number, 0 = none
var cap_i := -1            ## where it is in the lists right now
var cap_t := 0.0
var cap_left := 0.0        ## seconds until it gives up on him and runs him down
var cap_wind := 0.0
var _cap_room := 0.0       ## how much more it can lose right now


func captain() -> Dictionary:
	return DB.hall[hall_id].captain


func _send_captain() -> void:
	# it drops out of the dark right in front of him and flattens whoever stands there
	for j in n:
		if absf(mx[j]) < 2.6 and mz[j] > -15.5 and mz[j] < -8.5: mhp[j] = 0.0
	var i := spawn(DB.kind[captain().kind], 0.0, -12.0)
	if i < 0: return
	mage[i] = 0.0
	cap = mid[i]
	mr[i] = 1.15
	mhp[i] = roundf(crowd_hp() * 13.0 + boss_power() * 5.5)
	mmax[i] = mhp[i]
	ms[i] = S_WALK
	mshield[i] = 0.0
	cap_t = 3.4
	_cap_room = mmax[i] / 8.0
	cap_left = 24.0
	ev("captain")


func _lead_captain(dt: float) -> void:
	cap_i = -1
	if cap == 0: return
	for i in n:
		if mid[i] == cap: cap_i = i
	if cap_i < 0:
		cap = 0
		return
	cap_wind = maxf(0.0, cap_wind - dt)
	_cap_room = minf(mmax[cap_i] / 8.0, _cap_room + mmax[cap_i] / 9.0 * dt)
	if mz[cap_i] < -9.6 or phase == "boss": return
	cap_left -= dt
	if cap_left <= 0.0 or dist > STRETCH - 14.0: return
	cap_t -= dt
	if mage[cap_i] < 0.9: cap_wind = 0.0
	if cap_t > 0.0 or mstun[cap_i] > 0.0: return
	cap_t = 2.5
	cap_wind = 1.0
	_zone(clampf(x + BODY, -HALF + 0.8, HALF - 0.8), 2.0, 1.0, "lane")
	ev("snort", mx[cap_i], mz[cap_i])


const MATE := 0.13         ## how much of the big one's health the thin gardener has
var mate_t := 0.0          ## until the second gardener comes back


## The thin gardener stands beside the big one and mends it. Shoot it first.
func _mate(dt: float) -> void:
	var at := -1
	for i in n:
		if mk[i] == DB.kind["thin"]: at = i
	if at < 0:
		mate_t -= dt
		if mate_t <= 0.0:
			var j := spawn(DB.kind["thin"], 2.8, -19.0)
			if j >= 0:
				mhp[j] = mmax[boss] * MATE
				mmax[j] = mhp[j]
				mage[j] = 0.0
			mate_t = 8.0
		return
	mz[at] = move_toward(mz[at], -12.5, dt * 3.2)
	mt[at] += dt
	if mt[at] > 1.5:
		mt[at] = 0.0
		mhp[boss] = minf(mmax[boss], mhp[boss] + mmax[boss] * 0.004)
		ev("mend", mx[boss], mz[boss])


## The central volley splits a fixed amount of damage between its strands.
## Discount that visual spread so crossing a fire-rate threshold cannot
## instantly multiply the life of the next boss.
func boss_power() -> float:
	# Sublinear scaling preserves the benefit of an extra point of damage.
	var nominal := power() / strands()
	var reference := crowd_hp() * 4.0
	return 2.0 * sqrt(reference * nominal)


## Pressure estimate for the whole crowd, including lane coverage.
func power() -> float:
	return S.damage * S.firerate * strands() * (1.0 + 0.7 * stat("side")) * (1.0 + 0.8 * stat("burst")) * (1.0 + 0.6 * stat("fourth"))


## A marked place on the floor. It hits when the mark is full. stay: how long it goes on hurting after that.
func _zone(px: float, w: float, warn: float, kind := "lane", delay := 0.0, stay := 0.0) -> void:
	if is_nan(px) and delay <= 0.0: px = clampf(x + BODY, -HALF + 0.4, HALF - 0.4)
	zones.append({"fresh": true, "x": px, "w": w, "t": warn, "m": warn, "kind": kind, "iron": boss_guard > 0, "wait": delay, "z": 0.0, "done": 0.0, "stay": stay, "bite": 0.0, "age": 0.0})


func _boss_think(dt: float) -> void:
	var angry := boss_mad or mhp[boss] < mmax[boss] * 0.5
	boss_near = maxf(0.0, boss_near - dt)
	mz[boss] = move_toward(mz[boss], -15.0 if boss_near <= 0.0 else -9.2, dt * (9.0 if mz[boss] < -15.1 else 4.6))
	fight += dt
	door_t = maxf(0.0, door_t - dt)
	if boss_def.id == "silence": light = minf(0.5, light + 0.03 * dt) if light < 0.5 else light      # never dark for good
	door = move_toward(door, 1.0 if door_t > 0.0 or mstun[boss] > 0.0 else 0.0, dt * 4.0)
	var pace := mmax[boss] / (24.0 + 2.0 * mini(hall_no, 6))
	_boss_room = minf(mmax[boss] / 12.0, _boss_room + pace * dt)
	_boss_extra = minf(mmax[boss] * 0.035, _boss_extra + pace * 0.55 * dt)
	if t > length + 75.0: mhp[boss] = maxf(1.0, mhp[boss] - mmax[boss] * 0.012 * dt)      # its candles burn down: no fight lasts forever
	var third := 3 - int(clampf(mhp[boss] / mmax[boss] * 4.0, 0.0, 3.99))
	if third > boss_worn:
		boss_worn = third
		ev("crack", mx[boss], mz[boss], third)
	mt[boss] = maxf(0.0, mt[boss] - dt)
	boss_wind = maxf(0.0, boss_wind - dt)
	if mstun[boss] > 0.0:
		mstun[boss] -= dt
		return
	mx[boss] += clampf(sin(t * 0.7) * (1.5 if boss_def.id != "gardeners" else 0.5) - (0.0 if boss_def.id != "gardeners" else 1.7) - mx[boss], -dt * 1.6, dt * 1.6)
	if boss_def.id == "gardeners": _mate(dt)
	boss_crowd -= dt
	if boss_crowd <= 0.0:
		# they keep coming in rows, faster once it is furious
		boss_crowd = 1.25 if not angry else 0.85
		_odd = not _odd
		boss_side += 1
		for q in 9:
			if absi(q - 4) < (2 if boss_side % 3 else 1) or rng.randf() > 0.55 + 0.05 * hall_no: continue      # it stands in the middle, they come past it on both sides
			var home: String = DB.hall[hall_id].small
			var i := spawn(DB.kind[home] if home != "" and rng.randf() < 0.85 else 0, (q - 4) * COL, -19.0 - rng.randf() * 0.3, 0.8)
			if i >= 0 and rng.randf() < 0.05: mk[i] = DB.kind["gilt"]
		if rng.randf() < 0.22: spawn(DB.kind[["censer", "doorman", "ramhorn"][rng.randi() % 3]], (-1.0 if rng.randf() < 0.5 else 1.0) * COL * 3.0, -20.5)
	boss_t -= dt
	if boss_t > 0.0: return
	var moves: Array = boss_def.moves if not angry else boss_def.get("angry", boss_def.moves)
	if angry and not boss_mad:      # half its health gone: the second half is another fight
		boss_mad = true
		boss_step = 0
		# Three beats for the phase change before the next attack starts counting down.
		boss_t = 3.0 * 60.0 / BPM
		boss_move = ""
		ev("rage")
		return
	boss_guard = maxi(0, boss_guard - 1)
	var mv_: String = moves[boss_step % moves.size()]
	boss_step += 1
	boss_t = 2.4 if angry else 3.2
	# it always lands on a beat, so you can hear and see it coming
	var bt := beat_now if beat_now >= 0.0 else time * BPM / 60.0
	var warn := (ceilf(bt + (1.7 if angry else 2.2)) - bt) * 60.0 / BPM
	mt[boss] = warn + 0.35
	boss_move = mv_
	# Match the interrupt window to the first actual impact.
	boss_wind = warn + float({"charge": 0.1, "sweep": 0.4, "flood": 0.3, "hush": 0.8}.get(mv_, 0.0))
	ev("windup", 0.0, 0.0, float(boss_guard > 0), mv_)
	match mv_:
		"pour": _zone(clampf(x + BODY, -HALF + 0.9, HALF - 0.9), 2.0, warn)
		"pour2":
			_zone(clampf(x + BODY, -HALF + 0.9, HALF - 0.9), 1.9, warn)
			var o := clampf(x + BODY + (3.4 if x + BODY < 0.0 else -3.4), -2.5, 2.5)
			_zone(o, 1.7, warn, "lane", 0.45)
		"march":      # it comes right up to him, then the floor in front of it burns
			boss_near = warn + 1.3
			_zone(clampf(x + BODY, -HALF + 1.3, HALF - 1.3), 2.9, warn)
		"sweep":      # the whole floor burns but for one gap
			var gap := (rng.randf_range(0.9, 2.6)) * (-1.0 if x > 0.0 else 1.0)
			_but_for(gap, 1.0, warn + 0.4)
		"flood":      # the water comes up from both walls and stays a while
			_zone(-HALF, 4.4, warn + 0.3, "lane", 0.0, 2.4)
			_zone(HALF, 4.4, warn + 0.3, "lane", 0.0, 2.4)
			boss_t += 1.6
		"keys":      # the organ plays: every second lane, then the ones between, on the beat
			for q in 3:
				for l in 5: _zone(-3.2 + 1.6 * l + (0.8 if q % 2 else 0.0), 0.70, warn, "lane", q * 1.0)
			boss_t += 1.4
		"drop":
			for q in 4: _zone(rng.randf_range(-HALF + 0.6, HALF - 0.6) if q else x + BODY, 1.5, warn, "drop", q * 0.35)
		"rain":      # it keeps throwing at where he is
			for q in 6: _zone(NAN, 1.35, warn, "drop", q * 0.50)
			_open(3.0)
			boss_t = maxf(boss_t + 1.6, warn + 2.9)
		"cage":      # two walls of ice, and then a block into the gap between them
			var c := clampf(x + BODY, -HALF + 1.7, HALF - 1.7)
			_zone(c - 2.1, 1.7, warn, "lane", 0.0, 2.6)
			_zone(c + 2.1, 1.7, warn, "lane", 0.0, 2.6)
			_zone(NAN, 1.1, 1.2, "drop", warn + 0.5)
			_zone(NAN, 1.1, 1.1, "drop", warn + 1.5)
			boss_t += 1.8
		"charge":      # straight at him, and thorns grow where it ran
			boss_near = warn + 0.9
			_zone(clampf(x + BODY, -HALF + 1.1, HALF - 1.1), 2.3, warn + 0.1, "lane", 0.0, 3.2)
		"roots":
			for q in 3: _zone(-2.4 + 2.4 * q + rng.randf_range(-0.6, 0.6), 1.2, warn, "lane", 0.3 * q, 2.2)
			boss_t += 0.8
		"clapper":      # a huge clapper swings across the middle. The walls are out of its reach, but not safe for long
			_zone(0.0, 1.65, warn, "clapper", 0.0, 6.5)
			for q in 3: _zone((HALF - 0.6) * (1.0 if q % 2 else -1.0), 1.7, 1.5, "lane", warn + 0.6 + 1.9 * q)
			boss_t += 5.6
		"hush":      # every light goes out
			ev("hush")
			light = 0.04
			_but_for(rng.randf_range(-2.4, 2.4), 1.1, warn + 0.8)
		"mend":
			mhp[boss] = minf(mmax[boss], mhp[boss] + mmax[boss] * 0.05)
			ev("mend", mx[boss], mz[boss])
			boss_crowd = 0.0
		"steal":
			_open(warn + 0.6)
			for q in 2: spawn(DB.kind["mimic"], (-1.0 if q else 1.0) * COL * 3.0, -18.0, 0.6)
			_zone(clampf(x + BODY, -HALF + 0.9, HALF - 0.9), 1.8, warn)
			zones.back()["theft"] = true
		"swing":      # fire rolls across the floor. One lane stays safe: run through behind it
			var s := -1.0 if rng.randf() < 0.5 else 1.0
			# Leave a full beat to react and another to cross behind the fire.
			for q in 4:
				_zone(s * (-2.7 + q * 1.8), 1.8, warn, "lane", [0.0, 0.5, 1.5, 2.0][q])
				zones.back()["sweep_side"] = s if q < 2 else -s
			boss_t = warn + 2.4
		"crowd":
			# Give a perfect bell the entire warning to cancel the incoming row.
			boss_crowd = boss_wind
			boss_t *= 0.6
			_open(1.6)


func _open(secs: float) -> void:
	if boss_def.id != "paymaster": return
	door_t = secs
	ev("door")


## The whole floor but for one gap.
func _but_for(gap: float, half: float, warn: float) -> void:
	var a0 := -HALF - 0.4
	var b1 := HALF + 0.4
	if gap - half > a0 + 0.2: _zone((a0 + gap - half) * 0.5, gap - half - a0, warn)
	if gap + half < b1 - 0.2: _zone((gap + half + b1) * 0.5, b1 - gap - half, warn)


func _boss_down() -> void:
	boss = -1
	wins += 1
	exiles += 1
	if not vows.is_empty(): count("vowwin")
	phase = "won"
	t = length
	won_t = 0.0
	zones.clear()
	if stolen > 0:
		gold += stolen
		ev("reclaim", stolen)
		stolen = 0
	ev("won")
	for j in n:
		if mhp[j] > 0.0:
			ev("die", mx[j], mz[j], mr[j], mk[j], mid[j])
			mhp[j] = 0.0
	n = 0
	sn = 0
	burst_q.clear()


var won_t := 0.0


# ------------------------------------------------------------------ between halls

const ENDLESS_EMBERS := 5


func snuff_gold() -> int:
	return 250 * hall_no


func spare(yes: bool) -> void:
	if yes and endless:
		embers += ENDLESS_EMBERS
	elif yes:
		wicks += 1
	else:
		gold += snuff_gold()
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


# Only offer another copy if it can still change the build.
const UNIQUE_ITEMS := ["match", "clapper", "plugs", "hot_boots", "mask", "strong_back",
	"clean", "greedy", "safe", "loud", "poor", "hungry", "lucky"]


func can_stack(id: String) -> bool:
	if id in UNIQUE_ITEMS and items.has(id): return false
	match id:
		"strong_back": return stat("no_slow") == 0.0
		"clean": return stat("no_stun") == 0.0 or stat("strong_back") == 0.0
		"trade_skin": return stat("trade_skin") < 1.0
		"fuse": return stat("flare_need") < 0.7
	return true


func stock() -> void:
	offers.clear()
	var shop: String = DB.hall[hall_id].shop
	var pool: Array = DB.items.filter(func(i): return (i.shop == shop or i.shop == "tallow") and can_stack(i.id))
	while offers.size() < 3 and not pool.is_empty():
		var it: Dictionary = pool.pop_at(rng.randi() % pool.size())
		offers.append({"kind": "item", "id": it.id, "price": price(it.price, it.shop == "seal"), "seals": it.shop == "seal", "sold": false})
	var ids := runes.keys().filter(func(r): return not rune_gems.has(r))      # only for what he carries
	if not ids.is_empty():
		offers.append({"kind": "gem", "id": ids[rng.randi() % ids.size()], "price": price(900, false), "seals": false, "sold": false})


func price(p: float, in_seals: bool) -> int:
	# Halve the posted price, after the shop rounds gold to tens.
	var posted := int(p) if in_seals else roundi(p * 1.4 * (1.0 + MEAN * (hall_no - 1)) / 10.0) * 10
	return ceili(posted * 0.5) if stat("half_once") > 0.0 else posted


func purchase_stats(o: Dictionary) -> Dictionary:
	var gear := items.duplicate()
	var stones := rune_gems.duplicate()
	var balance := _apply_offer(o, gear, stones)
	return _stats_for(gear, stones, balance)


func _apply_offer(o: Dictionary, gear: Dictionary, stones: Dictionary) -> float:
	var balance := gold - (0.0 if o.seals else float(o.price))
	if o.price > 0 and stat("half_once") > 0.0:
		gear.broken -= 1
		if gear.broken == 0: gear.erase("broken")
	if o.kind == "gem":
		stones[o.id] = true
	else:
		gear[o.id] = gear.get(o.id, 0) + 1
		balance += DB.item[o.id].mods.get("gold_now", 0.0)
	return balance


func buy(i: int) -> bool:
	var o: Dictionary = offers[i]
	if o.sold or (seals if o.seals else gold) < o.price: return false
	if o.kind == "item" and not can_stack(o.id): return false
	if o.seals: seals -= o.price
	o.sold = true
	# Crossing a wealth threshold recalculates stats. Settle the wallet
	# before equipping the item so its increase to max HP also heals.
	var gear := items.duplicate()
	var stones := rune_gems.duplicate()
	gold = _apply_offer(o, gear, stones)
	items = gear
	rune_gems = stones
	_recalc_keep()
	for offer in offers:
		if not offer.sold:
			offer.price = price(900 if offer.kind == "gem" else DB.item[offer.id].price, offer.seals)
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

## 0 while they only walk, 1 once the music has kicked in. Then they dance.
func dance() -> float:
	return hot


func _heat() -> float:
	if phase == "rush" or phase == "won" or flare_on > 0.0 or cap_i >= 0: return 1.0
	if boss >= 0: return 1.0 if boss_mad else 0.0
	return 1.0 if hall_no >= 4 and dist > RUSH[0] else 0.0


func step(dt: float) -> void:
	if phase in ["dead", "spare", "keep", "shop", "door"]: return
	time += dt
	_tick += 1
	_impact = 0.0
	safe = maxf(0.0, safe - dt)
	stun = maxf(0.0, stun - dt)
	clean += dt
	hot = move_toward(hot, _heat(), dt * (1.1 if _heat() > hot else 0.7))
	if clean > tally.get("clean", 0.0): tally.clean = clean
	heal(S.regen_now * dt)
	if phase == "won":
		won_t += dt
		_hero(dt)
		if won_t > 3.3: phase = "spare" if endless or hall_id != "belfry" else "keep"
		return
	t += dt
	if phase != "boss":
		dist += WALK * dt
		if hp < S.hp * 0.5: grit = maxf(0.75, grit * exp(-dt * 0.15))
		elif clean > 1.5 and hp > S.hp * 0.75: grit = minf(2.5, grit * exp(dt * TOUGHEN * hall_no * smoothstep(60.0, 300.0, dist)))
	while not plan.is_empty() and t >= plan[0][0]:
		var next: Array = plan.pop_front()
		var what: String = next[1]
		if what in ["rush", "stretch"]:
			phase = "rush"
			ev(what)
		elif what == "calm":
			phase = "walk"
			ev("calm")
			_send_captain()
		elif what == "roar":      # it has seen him. Everyone still standing runs
			ev("roar")
			_run_t = 2.2
		elif what == "boss": _start_boss()
		else: _gate(what, next[2])
	if surge_t <= 0.0: _flow = lerpf(_flow, _shed / dt, minf(1.0, dt * 0.6))      # what a banner lends the gun does not count
	_shed = 0.0
	_best = maxf(_flow, _best * (1.0 - 0.03 * dt))
	_hero(dt)
	_timers(dt)
	if phase == "dead": return
	_rows(dt)
	_grid()
	_gun(dt)
	_shots(dt)
	_lead_captain(dt)
	_monsters(dt)
	if phase == "dead": return
	if boss >= 0: _boss_think(dt)
	_things(dt)


const QUICK := 200.0      ## how fast he gets going sideways, meters a second a second
var _vx := 0.0


func _hero(dt: float) -> void:
	var v: float = S.steer * (1.35 if speed_t > 0.0 else 1.0)
	var to := clampf(tx, LEFT, HALF) - x
	# three or four pictures to reach full speed and as many to stop: too short to feel, long enough that he never jerks
	var want := signf(to) * minf(minf(v, sqrt(2.0 * QUICK * absf(to))), absf(to) / dt) if stun <= 0.0 else 0.0
	_vx = move_toward(_vx, want, QUICK * dt)
	if absf(to) < 0.004 and absf(_vx) < 0.5: _vx = 0.0
	x = clampf(x + _vx * dt, LEFT, HALF)


func _timers(dt: float) -> void:
	_run_t = maxf(0.0, _run_t - dt)
	_crush = maxf(0.0, _crush - dt * 1.2)
	_taken = maxf(0.0, _taken - dt * S.hp * 0.35)
	bell = minf(1.0, bell + dt / S.bell_time_now)
	bell_on = maxf(0.0, bell_on - dt)
	if tolls > 0:
		var b := int(floorf(beat_now if beat_now >= 0.0 else time * BPM / 60.0))
		if b != _toll_b:
			_toll_b = b
			tolls -= 1
			rung = "perfect"
			_ring_now()
	if flare_on > 0.0:
		flare_on = maxf(0.0, flare_on - dt)
		light = 1.0 if flare_on > 0.0 else 0.6
	else:
		light = maxf(0.0, light - dt * (0.012 if not ("dark" in vows) else 0.026))
		if phase == "rush" and gust_t <= 0.0:      # a packed hall heats up by itself, so a weak gun gets its music too
			var pack := 0
			for i in n:
				if mz[i] > -26.0: pack += 1
			light = minf(1.0, light + dt * 0.045 * smoothstep(4.0, 26.0, pack))
			if light >= 1.0: _brighten(0.01)
	if not ("dark" in vows) and dist < (STRETCH if hall_no == 1 else RUSH[0] * 0.5): light = maxf(light, 0.13)      # nobody loses to the dark before knowing about it
	if light <= 0.0 and phase != "won":       # in the dark, the dark bites
		dark_t -= dt
		if dark_t <= 0.0:
			dark_t = 0.5
			hurt(S.hp * 0.02 / (1.0 - minf(0.9, stat("tough"))), "dark")
			if phase == "dead": return
	_gusts(dt)
	fire_t = maxf(0.0, fire_t - dt)
	speed_t = maxf(0.0, speed_t - dt)
	if surge_t > 0.0:
		surge_t -= dt
		if surge_t <= 0.0:
			ev("surge_end")
			_calm_storm()
	if bell_again > 0.0:
		bell_again -= dt
		if bell_again <= 0.0: _ring_now()
	if auto_bell and bell >= 1.0:
		var near := 0
		for i in n:
			if mz[i] > -9.0: near += 1
		if near >= 6 or boss >= 0: ring(true)
	if stat("ray") > 0.0:
		ray_t -= dt
		if ray_t <= 0.0:
			ray_t += 0.1
			var burnt := shot_damage() * fire_rate() * 0.085 * stat("ray")
			for i in n:
				if mhp[i] > 0.0 and absf(mx[i] - x) < 0.42 + mr[i] and mz[i] > REACH: _hit(i, burnt, HIT_BURN)
			if phase == "won": return
	if stat("debt") > 0.0 and debt > S.damage * 10.0:
		_strike_tough(debt + S.damage * 10.0, 30.0, stat("debt_kill") > 0.0)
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


## Twice in every hall a cold wind blows the lamps out. A bell on time brings the light back at once.
const GUSTS: Array[float] = [47.0, 142.0]
var gust_n := 0
var gust_off := [0.0, 0.0]          ## never at the same second twice
var gust_t := 0.0          ## seconds left to answer it
var _gust_was := 0.0


func _gusts(dt: float) -> void:
	gust_t = maxf(0.0, gust_t - dt)
	if gust_n < (0 if hall_no == 1 else GUSTS.size()) and t > GUSTS[gust_n] + gust_off[gust_n] and phase == "walk":
		gust_n += 1
		gust_t = 5.0
		_gust_was = maxf(light, 0.45)
		flare_on = 0.0
		light = 0.05
		dark_t = 2.0
		bell = clampf(bell, 0.35, 0.55)      # it takes a moment before he can answer
		ev("gust")


## The big banner before the boss calls a wall of them. It charges out of the dark and keeps coming for as long as the gun is huge.
static var STORM := 2.5
var storm := 0.0            ## the gun power this wall was made for, 0 when there is none
var _storm_t := 0.0
func _call_storm(dt: float) -> void:
	var was := storm
	storm = 0.0
	if dist > STRETCH - 60.0 and phase != "boss" and phase != "won" and t < length - 5.0:
		if surge_t > 0.3: storm = surge
		for g in gates:
			if g.kind == "surge" and not g.used and g.z > -13.0: storm = minf(g.l.m, g.r.m)
	if was > 0.0 and storm <= 0.0 and surge_t <= 0.0: _calm_storm()
	if storm <= 0.0: return
	_storm_t -= dt
	if _storm_t > 0.0: return
	_storm_t += 0.16
	var many := 6.5 / 0.16
	var tough := clampf(STORM * [0.35, 0.6, 0.8, 1.0][mini(hall_no, 4) - 1] * maxf(_best, power() * 0.45) * storm / (many * crowd_hp()), 1.0, 60.0)
	var small: int = DB.kind[DB.hall[hall_id].small] if DB.hall[hall_id].small != "" else 0
	for q in 9:
		if rng.randf() > 0.72: continue
		var j := spawn(small if hall_no > 1 else 0, (q - 4) * COL, FAR + 8.0 + rng.randf_range(-0.1, 0.1), tough)
		if j >= 0: mv[j] += 6.5


## The gun is itself again: whoever is left of the wall is an ordinary one.
func _calm_storm() -> void:
	var most := crowd_hp() * maxf(STAND, _match(MATCH))
	for i in n:
		# Bosses use the first crowd model as a simulation slot. Their health
		# and the captain’s belong to the encounter, even after a surge ends.
		if i == boss or mid[i] == cap: continue
		if DB.monsters[mk[i]].part == "crowd" and mhp[i] > most:
			mhp[i] = most
			mmax[i] = most
			mv[i] = minf(mv[i], 4.5)


func _rows(dt: float) -> void:
	if phase == "boss": return
	_call_storm(dt)
	if t > length - 4.0: return
	row_t -= dt
	if row_t > 0.0: return
	row_t += ROW / (WALK + 1.3)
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
	var far := _shot_limit()
	var ahead := stat("ahead")
	var burn := stat("burn") + (1.0 if fire_t > 0.0 else 0.0)
	var arc := int(stat("arc"))
	var rot := stat("rot")
	var marks := stat("marks")
	var echo := stat("echo")
	var over := stat("overkill") > 0.0
	var knock := stat("knock")
	var boomer := stat("fourth_boom") > 0.0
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
						if door > 0.5 and boss >= 0 and m != boss and pz < -6.5 and absf(px - mx[boss]) < 1.8 and boss_def.id == "paymaster": continue      # the safe is open: over their heads and in
						if absf(mx[m] - px) > r + mr[m]: continue
						if mz[m] < pz - r - mr[m] or mz[m] > pz + vz + r + mr[m]: continue
						var d := sd[i]
						if ahead > 0.0 and absf(mx[m] - x) < 0.6: d += ahead
						var had := mhp[m]
						if had > d * 0.5 and (sn < 14 or randf() < 0.35 or (m == boss and door > 0.5)): ev("spark", px, mz[m], r, mk[m], mid[m])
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
						if knock > 0.0 and m != boss: mpush[m] = maxf(mpush[m], 5.0 * knock)
						var bang := boomer and sk[i] == HIT_GIANT
						if m != boss and ms[m] != S_SHIELD: mpush[m] = maxf(mpush[m], 3.2)
						_hit(m, d, sk[i])
						if bang:
							ev("boom", px, mz[m], 1.9)
							_blast(px, mz[m], 1.9, d * 0.6, m)
						if arc > 0 and mhp[m] >= 0.0: _arc(m, d * 0.5 * (1.0 + stat("arc_dmg")), arc)
						sl[i] = mid[m]
						if over and d > had: sd[i] = d - had
						else: sp[i] -= 1
						if sp[i] < 0:
							dead = true
							break
					cx += 1
				cz -= 1
		if sn <= 0: return      # that one ended the fight and swept the shots away
		if dead:
			sn -= 1
			var retired := shot_slot[i]
			shot_slot[i] = shot_slot[sn]
			shot_slot[sn] = retired
			main_lane[i] = main_lane[sn]
			sx[i] = sx[sn]; sz[i] = sz[sn]; svx[i] = svx[sn]; sd[i] = sd[sn]; sr[i] = sr[sn]; sw[i] = sw[sn]; slx[i] = slx[sn]; sln[i] = sln[sn]; sp[i] = sp[sn]; sl[i] = sl[sn]; sk[i] = sk[sn]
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
	var walk := WALK if phase != "boss" else 0.0
	var lead := -52.0
	var front := 0
	for j in n:
		if mz[j] > -11.0 and mz[j] < 0.0 and j != boss: front += 1
		elif mz[j] > lead and mz[j] < 0.0 and j != boss: lead = mz[j]
	if front >= 9: lead = -5.5      # enough of them near already
	_hot_run = move_toward(_hot_run, 1.0 if phase == "rush" else 0.0, dt * 0.8)
	press = move_toward(press, clampf((-lead - 7.0) * 0.6, 0.0, 6.0) * smoothstep(0.30, 0.65, crowding(dist)) if phase in ["walk", "rush"] else 0.0, dt * 16.0)
	var gloom := 2.2 * (1.0 - smoothstep(0.08, 0.26, light)) * (0.0 if hall_no == 1 and dist < STRETCH else 1.0)
	var body: float = S.body
	var i := 0
	while i < n:
		if mhp[i] <= 0.0:
			_pop(i)
			_remove(i)
			continue
		if mhit[i] > -1.0: mhit[i] -= dt * (11.0 if mhit[i] > 0.0 else 5.0)
		if mpopt[i] > 0.0:
			mpopt[i] -= dt
			if mpopt[i] <= 0.0: _pop(i)
		if mburnt[i] > 0.0:
			mburnt[i] -= dt
			var b := mburn[i] * dt / 3.0
			if stat("burn_kill") > 0.0 and mburn[i] * mburnt[i] / 3.0 > mhp[i] and i != boss: b = mhp[i]
			if i == boss: b = _splash(b)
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
			if i == boss: q = _splash(q)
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
		var v := (mv[i] if phase != "boss" else mv[i] * 1.6) + walk
		if ms[i] == S_WALK:
			v += gloom       # in the dark they run
			if phase == "rush": v += HASTE * _hot_run
		if mz[i] < -5.5: v += press * smoothstep(-5.5, -12.0, mz[i])      # nobody in front of them: they come running
		if _run_t > 0.0 and mz[i] < -3.0 and mage[i] > 0.6: v += 1.5 if hall_no == 1 else 4.0
		if i == cap_i:      # it keeps its distance and walks before him, until it has had enough
			if mage[i] < 1.5: v = walk      # it lands and shakes itself
			else: v = 0.0 if cap_left > 0.0 and mz[i] > -8.4 and dist < STRETCH - 14.0 else (walk + (9.0 if mz[i] < -10.0 else 3.0))
		elif kind > 2: v = _act(i, v, dt)
		mage[i] += dt
		if mage[i] < 0.6: v = walk
		if mstun[i] > 0.0:
			mstun[i] -= dt
			v = walk
		if mpush[i] > 0.0:
			v -= mpush[i]
			mpush[i] = maxf(0.0, mpush[i] - dt * 26.0)
		var pz := mz[i] + v * dt
		# everyone keeps to his own lane from the far end to the door. Whoever is slower ahead holds up the rest
		if pz > -40.0 and mage[i] >= 0.6: pz = _queue(i, pz)
		mz[i] = pz
		if pz > -mr[i] - 0.45 and pz < 0.7 and absf(mx[i] - x - BODY) < mr[i] + body:
			_touch(i)
			if phase == "dead": return
			continue
		if pz > 2.4:
			_pass(i)
			continue
		i += 1


func _pop(i: int) -> void:
	if mpop[i] >= 1.0: ev("num", mx[i], mz[i], mpop[i], mpopk[i], mid[i])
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
		"stand": return 0.0
		"bolt":
			if mhp[i] < mmax[i] and ms[i] == S_WALK:
				ms[i] = S_CHARGE
				mv[i] += 3.5
		"shield":
			if ms[i] == S_CHARGE: return 9.5
		"raise":
			mt[i] += dt
			if mt[i] > 2.2 and mz[i] < -6.0 and n < MAX_M - 40:
				mt[i] = 0.0
				ev("raise", mx[i], mz[i])
				for q in 3:
					var j := spawn(0, clampf(mx[i] + (q - 1) * COL, -HALF, HALF), mz[i] + 1.3, 0.8)
					if j >= 0: mage[j] = 0.0
		"rally":
			mt[i] += dt
			if mt[i] > 2.0:
				mt[i] = 0.0
				ev("rally", mx[i], mz[i])
				for j in n:
					if DB.monsters[mk[j]].part == "crowd" and absf(mz[j] - mz[i]) < 3.0: mv[j] = minf(7.0, mv[j] + 1.6)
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
				ev("dash", mx[i], mz[i])
			if mt[i] > 0.6 and mz[i] < -1.6: v += 8.0      # hit it and it darts at him
	return v


static var MOST_AT_ONCE := 0.45
var _impact := 0.0         ## damage this step, reset before simulation resumes
var _taken := 0.0          ## what he lost just now
var _crush := 0.0          ## how many ran into him just now
func _touch(i: int) -> void:
	var captain_hit := i == cap_i
	if captain_hit:
		cap = 0
		cap_i = -1
		mr[i] = 0.6
	var d: Dictionary = DB.monsters[mk[i]]
	# whoever he blocks costs him exactly the health it has left, less his armor
	var dmg := minf(mhp[i] + mshield[i] * 0.2, S.hp * MOST) * HURT / (1.0 + 0.6 * _crush)
	if captain_hit: dmg += S.hp * 0.25 + 90.0 * (1.0 + MEAN * (hall_no - 1))
	_crush += 1.0      # a whole group at once hurts, but never ends a healthy run in two seconds
	if d.has("gift"): _gift(d.gift, mx[i], -1.0)
	ev("die", mx[i], mz[i], mr[i], mk[i], mid[i])
	ev("block", mx[i], mz[i], dmg)
	if d.get("act", "") == "rime" and stat("no_slow") <= 0.0 and stat("no_stun") <= 0.0: stun = maxf(stun, 0.35)
	if d.get("act", "") == "stun" and stat("no_stun") <= 0.0: stun = 0.7
	kills += 1
	streak = maxi(0, streak - 5)
	_brighten(0.5)
	gold += d.gold * GOLD * _enemy_gold(d) * streak_x()
	if d.get("drop", "") == "gem": drops.append({"kind": "gem", "id": DB.gems[int(mseed[i] * 4.999)].id, "x": mx[i], "z": -1.0})
	elif d.get("drop", "") == "seal": drops.append({"kind": "seal", "id": "", "x": mx[i], "z": -1.0})
	mpop[i] = 0.0
	_close_kill(mx[i], mz[i])
	_remove(i)
	hurt(dmg, "captain" if captain_hit else d.id)


func _pass(i: int) -> void:
	if DB.monsters[mk[i]].part != "helper":
		if streak >= 40: ev("miss", mx[i], mz[i])
		streak = maxi(0, streak - 12)
		if flare_on <= 0.0: light = maxf(0.0, light - DIM * (0.2 if phase == "rush" else 1.0) * (3.0 if DB.monsters[mk[i]].get("act", "") == "soak" else 1.0 if DB.monsters[mk[i]].part in ["crowd", "bonus"] else 3.0) * (1.0 - minf(0.8, stat("keep_light"))))
		ev("snuff", mx[i], mz[i])
		if stat("magnet") > 0.0:
			var enemy: Dictionary = DB.monsters[mk[i]]
			gold += enemy.gold * GOLD * stat("magnet") * _enemy_gold(enemy)
	_remove(i)


## Nobody walks into the back of the one ahead. A charging one does: what is small goes flying.
func _queue(i: int, pz: float) -> float:
	var px := mx[i]
	var charging := ms[i] == S_CHARGE and mt[i] <= 0.0 and mr[i] > 0.45
	var cx := clampi(int(px + 4.5), 0, GX - 1)
	var c0 := clampi(int(pz + 56.0), 0, GZ - 1)
	for cz in [c0, mini(c0 + 1, GZ - 1)]:
		var c := _head[cz * GX + cx]
		while c >= 0:
			var m := _val[c]
			c = _nxt[c]
			if m == i or m >= n or m == boss or mhp[m] <= 0.0: continue
			var dz := mz[m] - pz
			if dz <= 0.0 or absf(mx[m] - px) > mr[i] + mr[m] - 0.12: continue
			var want := (mr[i] + mr[m]) * (1.18 if pz > -7.0 else 0.92)      # near him they leave each other room
			if dz >= want: continue
			if charging and mr[m] < 0.4:
				mhp[m] = 0.0
				ev("die", mx[m], mz[m], mr[m], mk[m], mid[m])
			elif not charging: pz = maxf(mz[i], mz[m] - want)
	return pz


const SWING_RANGE := 1.78
const SWING_SPEED := 2.25


static func clapper_x(age: float) -> float:
	return SWING_RANGE * sin(age * SWING_SPEED)


func blocks_floor(z: Dictionary) -> bool:
	return z.kind == "lane" and boss >= 0 and boss_def.id == "candlemaker" and stat("no_burn") > 0.0


func in_strike(z: Dictionary) -> bool:
	return absf(x + BODY - z.x) < z.w * 0.5 + 0.1 and not blocks_floor(z)


func _scorch(z: Dictionary, part: float) -> void:
	if not in_strike(z): return
	if z.get("theft", false) and safe <= 0.0 and phase == "boss":
		z.theft = false
		var taken := mini(int(gold), ceili(gold * 7.0 / 100.0))
		if taken > 0:
			stolen += taken
			gold -= taken
			ev("steal", taken)
	z.bite = 0.5 if z.kind != "clapper" else 1.0
	hurt((S.hp * 0.13 + 170.0 * HURT * (1.0 + MEAN * (hall_no - 1))) * part * (1.0 if boss >= 0 else 0.6), boss_def.id if boss >= 0 else "captain")


func _things(dt: float) -> void:
	var walk := WALK if phase != "boss" else 0.0
	var i := gates.size() - 1
	while i >= 0:
		var g: Dictionary = gates[i]
		g.z = dist - g.at
		if not g.used and g.z > -0.3:
			g.used = true
			g.took = side()
			_take(g)
		if g.z > 3.0: gates.remove_at(i)
		i -= 1
	i = drops.size() - 1
	while i >= 0:
		var d: Dictionary = drops[i]
		d.z += (walk + 1.6) * dt
		if d.z > -9.0: d.x = move_toward(d.x, x, dt * 7.0)
		if d.z > -0.6 and absf(d.x - x) < 1.4:
			drops.remove_at(i)
			match d.kind:
				"gem":
					_collect_gem("gem", d.id, x, 0.0)
				"seal":
					seals += 1
					seals_ever += 1
					_recalc_keep()
					ev("seal")
				"ember":
					embers += 1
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
		# The warning and the floor marker are created in this same step.
		# Start both countdowns on the following step.
		if z.erase("fresh"):
			i -= 1
			continue
		if z.wait > 0.0:
			z.wait -= dt
			if z.wait <= 0.0 and is_nan(z.x): z.x = clampf(x + BODY, -HALF + 0.4, HALF - 0.4)
		elif z.t > 0.0:
			z.t -= dt
			if z.t <= 0.0:
				z.done = maxf(0.35, z.stay)
				ev("slam", z.x, z.w, 0.0, z.kind)
				if z.kind != "clapper": _scorch(z, 1.0)
				if phase == "dead": return
		else:
			z.done -= dt
			z.age += dt
			z.bite -= dt
			if z.kind == "clapper": z.x = clapper_x(z.age)
			if z.stay > 0.0 and z.bite <= 0.0: _scorch(z, 0.8 if z.kind == "clapper" else 0.35)
			if phase == "dead": return
			if z.done <= 0.0: zones.remove_at(i)
		i -= 1


# Checkpoints contain only simulation data. Scratch grids rebuild on the next step.
# Slots beyond n and sn are overwritten on spawn. Keep the full in-memory
# snapshot for diagnostics and legacy saves, but omit idle slots on disk.
const MONSTER_FIELDS := ["mx", "mz", "mhp", "mmax", "mr", "mv", "mk", "ms", "mt", "mhit",
	"mseed", "mburn", "mburnt", "mrot", "mrott", "mmarks", "mecho", "mechot", "mpop",
	"mpopt", "mpopk", "mpush", "mshield", "mid", "mstun", "mage"]
const SHOT_FIELDS := ["sx", "sz", "svx", "sd", "sr", "sp", "sl", "sw", "sln", "slx", "sk", "main_lane"]


func compact_checkpoint() -> Dictionary:
	var data := checkpoint()
	data.active_only = true
	for key in MONSTER_FIELDS: data[key] = data[key].slice(0, n)
	for key in SHOT_FIELDS: data[key] = data[key].slice(0, sn)
	return data


func checkpoint() -> Dictionary:
	var data := {"random_state": rng.state}
	for p in get_property_list():
		if not (p.usage & PROPERTY_USAGE_SCRIPT_VARIABLE): continue
		if p.name in ["rng", "events", "fired_pairs", "fired_burst", "fired_report", "shot_slot", "shot_serial", "_next_shot", "_head", "_nxt", "_val", "_impact", "_gem_values", "_rune_values"]: continue
		data[p.name] = get(p.name)
	return data


static func valid_vows(list: Array) -> bool:
	var seen := {}
	for id in list:
		if not id is String or seen.has(id) or not DB.vows.any(func(v): return v.id == id): return false
		seen[id] = true
	return true


# Reject incomplete records before replacing the last usable checkpoint.
func _valid_build(data: Dictionary) -> bool:
	if data._last_pair.size() not in [0, 2]: return false
	for pick in data._last_pair:
		if not pick is String or pick not in KIN: return false
	if data.hall_no < 1 or not DB.keeper.has(data.keeper) or not valid_vows(data.vows): return false
	for value in data.values():
		if value is float and not is_finite(value): return false
	for pair in [[data.runes, DB.rune], [data.gems, DB.gem], [data.items, DB.item]]:
		for id in pair[0]:
			if not pair[1].has(id) or not pair[0][id] is int or pair[0][id] < 0: return false
	for id in data.rune_gems:
		if not DB.rune.has(id): return false
	for id in data.evolved:
		if not DB.evolve.has(id): return false
	for mods in [data.S] + data.perks.values():
		if not mods is Dictionary: return false
		for value in mods.values():
			if typeof(value) not in [TYPE_INT, TYPE_FLOAT] or not is_finite(value): return false
	if not data.S.has_all(["weight_now", "armor_now", "hp", "regen_now", "damage", "firerate", "steer", "body", "shot_r", "shot_v", "scatter", "bell_time_now", "bell_len", "bell_hit", "bell_far", "flare_len", "flare_kills", "goldx"]) or data.S.hp <= 0 or data.S.bell_time_now <= 0: return false
	for gate in data.gates:
		if not gate is Dictionary or not gate.has_all(["kind", "at", "z", "used", "l", "r"]): return false
		if gate.has("spread_rank") and (not gate.spread_rank is int or gate.spread_rank < 1): return false
		if gate.has("gem_values"):
			if not gate.gem_values is Array or gate.gem_values.size() != 2: return false
			for values in gate.gem_values:
				if not values is Dictionary: return false
				if values.has("barrels") and not values.barrels is Vector2i: return false
				for key in ["hp", "armor", "damage", "rate", "recharge"]:
					if not values.get(key) is float or not is_finite(values[key]): return false
				if values.has("prior") and (not values.prior is float or not is_finite(values.prior)): return false
				# Older previews lack both fields.
				if values.has("weight") or values.has("steering"):
					if not values.get("weight") is float or not is_finite(values.weight): return false
					if not values.get("steering") is int: return false
		if gate.has("rune_preview"):
			if not gate.rune_preview is Array or gate.rune_preview.size() != 2: return false
			for card in gate.rune_preview:
				if not card is Dictionary or not card.get("evolution") is String: return false
				if card.has("barrels") and not card.barrels is Vector2i: return false
				if card.has("pair"):
					if not card.get("pair") is String or (card.pair != "" and not DB.evolve.has(card.pair)): return false
					for key in ["prior", "pierce", "arc", "ahead", "radius"]:
						if not card.get(key) is float or not is_finite(card[key]): return false
				# Older checkpoints stored only the rank and evolution.
				if card.has("rate"):
					for key in ["rate", "hp", "armor", "damage"]:
						if not card.get(key) is float or not is_finite(card[key]): return false
					if not card.get("burst") is int: return false
				for key in ["copies", "penalty", "spread"]:
					if not card.get(key) is int: return false
		for option in [gate.l, gate.r]:
			match gate.kind:
				"rune":
					if not DB.rune.has(option): return false
				"gem":
					if not DB.gem.has(option): return false
				"surge":
					if not option is Dictionary or not option.has_all(["s", "m"]): return false
				_: return false
	if data.phase == "door" and data.doors.is_empty(): return false
	for id in data.doors:
		if not DB.hall.has(id): return false
	if data.phase == "shop":
		for offer in data.offers:
			if not offer is Dictionary or not offer.has_all(["kind", "id", "price", "sold", "seals"]): return false
			if offer.kind not in ["item", "gem"]: return false
			if not (DB.item if offer.kind == "item" else DB.rune).has(offer.id): return false
	return true


func restore(data: Dictionary) -> bool:
	_gem_values.clear()
	_rune_values.clear()
	if not data.has("_last_pair"):
		data = data.duplicate()
		data._last_pair = []
		data._spread_shown = false
	if not data.has("_leads"):
		data = data.duplicate()
		data._leads = 0
	# Earlier runs already paid for any theft at windup.
	if not data.has("stolen"):
		data = data.duplicate()
		data.stolen = 0
	if typeof(data.stolen) != TYPE_INT or data.stolen < 0: return false
	if not data.has("_boss_extra"):
		data = data.duplicate()
		data._boss_extra = 0.0
	if not data.has("_flare_extensions"):
		data = data.duplicate()
		# Legacy saves cannot prove which extensions were spent.
		data._flare_extensions = 1 if data.get("flare_on", 0.0) is float and data.get("flare_on", 0.0) > 0.0 else 0
	# Legacy saves used slx to draw grouped main rounds.
	if not data.has("main_lane"):
		data = data.duplicate()
		var lanes := PackedFloat32Array()
		lanes.resize(data.sx.size() if data.get("sx") is PackedFloat32Array and data.sx.size() <= MAX_S else 0)
		data.main_lane = lanes
	var fields := checkpoint()
	if data.has("active_only"):
		if not data.active_only is bool or not data.active_only: return false
		if not data.get("n") is int or not data.get("sn") is int: return false
		if data.n < 0 or data.n > MAX_M or data.sn < 0 or data.sn > MAX_S: return false
		# Resizing shared packed arrays would invalidate the saved record on a second restore.
		data = data.duplicate(true)
		for group in [MONSTER_FIELDS, SHOT_FIELDS]:
			var count: int = data.n if group == MONSTER_FIELDS else data.sn
			for key in group:
				if typeof(data.get(key)) != typeof(fields[key]) or data[key].size() != count: return false
				data[key].resize(fields[key].size())
	for key in fields:
		if not data.has(key) or typeof(data[key]) != typeof(fields[key]): return false
		if typeof(fields[key]) in [TYPE_PACKED_INT32_ARRAY, TYPE_PACKED_FLOAT32_ARRAY] and fields[key].size() != data[key].size(): return false
	if not _valid_build(data): return false
	if data.n < 0 or data.n > MAX_M or data.sn < 0 or data.sn > MAX_S or not DB.hall.has(data.hall_id): return false
	if data.phase not in ["walk", "rush", "boss", "won", "spare", "keep", "shop", "door", "dead"]: return false
	if data.boss < -1 or data.boss >= data.n or (data.phase == "boss" and data.boss < 0): return false
	for i in data.n:
		if data.mk[i] < 0 or data.mk[i] >= DB.monsters.size(): return false
	for key in fields:
		if key != "random_state": set(key, data[key])
	rng.state = data.random_state
	fired_pairs = 0
	fired_report = false
	fired_burst = false
	# Cosmetic identities are local to this session, including legacy runs.
	for i in sn:
		_next_shot += 1
		shot_serial[shot_slot[i]] = _next_shot
	# Runs saved before the health rebalance have cached stats. Preserve
	# the health fraction without rounding a wounded keeper down to zero.
	if items.has("trade_skin") or items.has("heart") or runes.has("big") or runes.has("wall") or evolved.has("tower2"):
		var old_max: float = S.hp
		calc()
		if old_max != S.hp: hp = minf(S.hp, hp * S.hp / old_max)
	return true
