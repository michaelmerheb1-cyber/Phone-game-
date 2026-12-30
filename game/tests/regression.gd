extends SceneTree

func encounter_health(hall: String, rate: float, evolved: bool) -> Vector2:
	var trial := Sim.new(44)
	trial.hall_no = DB.hall.keys().find(hall) + 1
	trial.start_hall(hall)
	trial.S.firerate = rate
	trial.S.damage = 20 * pow(2.0, trial.hall_no)
	# Hold the gun's stats constant while gaining a visible strand.
	if evolved: trial.evolved[DB.evolves[0].id] = true
	trial.t = trial.length
	trial.dist = trial.t * Sim.WALK
	trial._send_captain()
	var captain_hp := trial.mmax[trial.n - 1]
	trial._start_boss()
	return Vector2(captain_hp, trial.mmax[trial.boss])


func payout(path: String, part: String, modifiers: Dictionary) -> float:
	var s := Sim.new(5)
	s.n = 0
	s.items = modifiers.duplicate()
	s.items.magnet = 1
	s.calc()
	var k := DB.monsters.find_custom(func(d): return d.part == part and d.gold > 0)
	assert(k >= 0)
	s.spawn(k, 0, -2)
	match path:
		"block": s._touch(0)
		"miss": s._pass(0)
		"entrance": s._start_boss()
		"shot": s._killed(0, Sim.HIT_SHOT)
	return s.gold


func check_surge() -> void:
	var seen := {}
	for distance in [0.0, Sim.STRETCH]:
		for lane in [-2.0, 2.0]:
			var s := Sim.new(82)
			var gate := {"kind": "surge", "at": distance}
			s._fill_gate(gate)
			s.x = lane
			s._take(gate)
			seen[int(s.surge)] = s.surge_t
			assert(is_equal_approx(s.surge_fraction(), 1.0))
			s.surge_t /= 3.0
			var resumed := Sim.new(1)
			assert(resumed.restore(s.compact_checkpoint()))
			assert(is_equal_approx(resumed.surge_fraction(), 1.0 / 3.0))
	assert(seen == {5: 9.0, 10: 5.0, 20: 5.0, 50: 2.4})


func check_clapper() -> void:
	var s := Sim.new(62)
	s.items.clapper = 1
	s.calc()
	s._start_boss()
	s.bell = 1.0
	s.ring(false, 0.0)
	assert(s.bell_again > 0.0)
	s._boss_down()
	for i in 205: s.step(1.0 / 60)
	s.spare(true)
	s.keep("")
	s.leave_shop()
	s.enter(s.doors[0])
	s.events.clear()
	for i in 36: s.step(1.0 / 60)
	assert(s.bell_on == 0.0 and not s.events.any(func(e): return e[0] == "bell"))
	# It is still equipped. The first deliberate ring must sound twice.
	s.bell = 1.0
	s.ring(false, 0.0)
	for i in 36: s.step(1.0 / 60)
	assert(s.events.filter(func(e): return e[0] == "bell").size() == 2)


func check_flare() -> void:
	var s := Sim.new(555)
	s.add_rune("hot")
	var normal := s.fire_rate()
	s.light = 0.999
	s._brighten(1)
	assert(is_equal_approx(s.fire_rate(), 3 * normal))
	s._brighten(1)
	assert(s.tally.blaze == 1)
	s.rune_gems.hot = true
	s.calc()
	s.flare_on -= 0.25
	s._brighten(1)
	assert(s.flare_on == 11.75 and s.tally.blaze == 2)
	s.flare_on = 3.0
	s.cool = 0.1
	var data := s.checkpoint()
	var restored := Sim.new(556)
	assert(restored.restore(bytes_to_var(var_to_bytes(data))))
	for i in 120: restored._brighten(1)
	assert(restored.flare_on == 3 and restored.tally.blaze == 2 and restored.cool == 0.1)
	restored.flare_on = 0
	restored.light = 0.999
	for i in 10: restored._brighten(1)
	assert(restored.flare_on == 12 and restored.tally.blaze == 4)
	data.erase("_flare_extensions")
	var legacy := Sim.new(557)
	assert(legacy.restore(data))
	legacy._brighten(1)
	assert(legacy.flare_on == 3 and legacy.tally.blaze == 2)


func check_boss_revive() -> void:
	for hall in DB.hall:
		var s := Sim.new(37)
		s.start_hall(hall)
		s.plan.clear()
		s._start_boss()
		s.boss_t = 0.0
		s.boss_step = 0
		s.boss_guard = 2
		s._boss_think(1.0 / 60)
		assert(s.boss_wind > 0.0)
		s.hp = 1
		s.tx = Sim.HALF
		s.hurt(500.0)
		assert(s.phase == "dead")
		var step := s.boss_step
		s.revive()
		assert(s.boss_wind == 0 and s.zones.is_empty() and s.mt[s.boss] == 0)
		assert(s.boss_guard == 1 and s.boss_step == step and s.tx == s.x)
		s.hurt(500.0)
		assert(is_equal_approx(s.hp, 0.7 * s.S.hp))
		for tick in 200:
			s._boss_think(1.0 / 60)
			if s.boss_wind > 0: break
		assert(s.boss_wind > 0.0 and s.boss_step != step)


# The fire travels through both halves. A heavy keeper needs time to cross
# after the second strike. The next attack must not hide the final warning.
func check_rolling_fire() -> void:
	for hall in ["crypt", "treasury"]:
		for fps in [20, 60]:
			var dt: float = 1.0 / fps
			for dodge in [false, true]:
				var s := Sim.new(37)
				s.start_hall(hall)
				s.plan.clear()
				s._start_boss()
				s.boss_t = 0.0
				s.boss_mad = true
				s.boss_step = s.boss_def.angry.find("swing")
				s.boss_crowd = 10.0
				s.safe = 0.0
				s.S.steer = 4.0
				s.beat_now = 10.25
				var strikes := 0
				var reaction := 0.2
				var hp := s.hp
				for tick in 4 * fps:
					s.events.clear()
					s._hero(dt)
					s._boss_think(dt)
					s._things(dt)
					assert(s.boss_move == "swing")
					if s.events.any(func(e): return e[0] == "slam"):
						strikes += 1
						if strikes == 2: reaction = 0.2
						if strikes == 4: break
					reaction -= dt
					if dodge and reaction <= 0:
						for z in s.zones:
							if z.t > 0:
								s.tx = z.sweep_side * 1.05 - Sim.BODY
								break
				assert(strikes == 4)
				assert((s.hp == hp) == dodge)


func check_full_volleys() -> void:
	# No targets to absorb stray rounds. Enter the boss room mid-burst
	# so shots already in flight stay in the hall eight metres longer.
	for extra in ["doors", "shadow", "halo"]:
		var s := Sim.new(51)
		s.runes = {"side": 6, "crank": 12, "triple": 1}
		s.runes[extra] = 1
		s.banners = 12
		s.calc()
		s.n = 0
		s._grid()
		var fans := s.main_shots()
		var expected := fans + 12
		if extra == "doors": expected += 6
		if extra == "shadow": expected += fans
		assert(s.volley_size(fans, 6) == expected)
		var dt := 1.0 / 60.0
		var initial := s.volley_rate()
		for tick in 300:
			if tick == 91:
				s.boss = 0
				assert(s.volley_rate() < initial)
			var before := s.sn
			var fired := s.volley
			s._gun(dt)
			assert(s.sn - before == (s.volley - fired) * expected)
			if tick < 5: assert(s.volley == [1, 1, 2, 2, 3][tick])
			s._shots(dt)
		assert(s.volley + s.burst_q.size() == 3 * s._leads)
		assert(absf(s._leads - (91 * initial + 209 * s.volley_rate()) * dt) <= 1.1)


func check_direct_damage() -> void:
	# A mirror uses armor after the pick. Door rounds ignore surge and
	# the armor contribution is flat even on the fourth volley.
	for id in ["armor", "wild_bell", "damage", "rate", "spread"]:
		for power in [1, 50]:
			var s := Sim.new(31)
			s.banners = 10
			s.gems = {"spread": 6, "armor": 2}
			s.runes = {"triple": 1, "doors": 1, "shadow": 1, "fourth": 1}
			s.rune_gems = {"shadow": true, "doors": true, "fourth": true}
			s.calc()
			if power > 1:
				s.surge = power
				s.surge_t = 3.0
			var preview := s.volley_stats(0, id)
			s._take({"kind": "gem", "l": id, "r": id})
			assert(preview == s.volley_stats())
			var total := 0.0
			for j in 4:
				s.sn = 0
				s._volley(preview.pack, preview.fans, s.side_pairs())
				var damage := 0.0
				for i in s.sn: damage += s.sd[i]
				assert(is_equal_approx(damage, preview.giant if j == 3 else preview.regular))
				total += damage
			assert(is_equal_approx(preview.dps, total * 0.25 * s.volley_rate() * 3.0))


func check_volley_stats() -> void:
	check_direct_damage()
	for id in Sim.KIN:
		for fraction in [0.49, 0.979, 0.99]:
			var trial := Sim.new(71)
			trial.perks = {"test": {"full_rate": 0.5, "low_dmg": 0.5, "full_dmg": 0.25, "trade_skin": 0.5, "weight_dmg": 0.1}}
			trial.add_gem("spread")
			trial.hp = trial.S.hp * fraction
			var before := trial.volley_stats()
			var forecast := trial.volley_stats(0, id)
			assert(before == trial.volley_stats() and trial.banners == 0)
			trial._take({"kind": "gem", "l": id, "r": id})
			assert(forecast == trial.volley_stats() and forecast.sides == trial.side_shots())
			trial._gun(0.0)
			assert(trial.sn == forecast.fans + forecast.sides)
			assert(is_equal_approx(trial.cool, 1.0 / forecast.rate))
			for i in trial.sn:
				assert(is_equal_approx(trial.sd[i], forecast.main if i < forecast.fans else forecast.side))
	var stacked := Sim.new(55)
	stacked.banners = 20
	stacked.gems = {"damage": 15, "rate": 5}
	stacked.add_rune("crank", 9)
	stacked.flare_on = 2.0
	var rate_preview := stacked.volley_stats(0, "rate")
	stacked._take({"kind": "gem", "l": "rate", "r": "rate"})
	assert(stacked.volley_stats() == rate_preview)
	# Either banner crosses the second barrel threshold after ten banners.
	# The faster trigger can also change how many volleys get combined.
	for id in ["damage", "rate"]:
		for crowded in [false, true]:
			var trial := Sim.new(52)
			trial.banners = 10
			trial.calc()
			if crowded:
				trial.add_rune("side", 6)
				trial.add_rune("triple", 3)
				trial.add_rune("crank", 9)
				trial.flare_on = 2.0
			var before := trial.volley_stats()
			var forecast := trial.volley_stats(0, id)
			assert(before == trial.volley_stats() and trial.banners == 10)
			if crowded: assert(forecast.pack > 1.0)
			else: assert(before.fans == 1 and forecast.fans == 2)
			trial._take({"kind": "gem", "l": id, "r": id})
			assert(forecast == trial.volley_stats())
			trial._gun(0.0)
			assert(is_equal_approx(trial.cool, 1.0 / forecast.rate))
			for i in trial.sn:
				assert(is_equal_approx(trial.sd[i], forecast.main if i < forecast.fans else forecast.side))

	for ranks in [0, 1, 5, 6, 9, 10, 13]:
		for power in [1, 5, 10, 50]:
			for fast in [false, true]:
				var s := Sim.new(52)
				if ranks: s.add_rune("side", ranks)
				if fast:
					s.add_rune("crank", 20)
					s.add_rune("triple", 3)
					s.add_rune("fbarrels")
					s.flare_on = 2.0
				s.surge = power
				s.surge_t = 1.0 if power > 1 else 0.0
				var stats := s.volley_stats()
				assert(is_equal_approx(stats.rate, s.volley_rate()))
				if fast and power == 50: assert(stats.pack > 1.0)
				s._gun(0.0)
				assert(is_equal_approx(s.cool, 1.0 / stats.rate))
				assert(s.sn == stats.fans + s.side_shots())
				for i in s.sn:
					assert(is_equal_approx(s.sd[i], stats.main if i < stats.fans else stats.side))
				# The panel previews one Spread rank at the current fire rate.
				var preview := s.volley_stats(1)
				s.add_gem("spread")
				assert(preview == s.volley_stats())
				s.sn = 0
				s._volley(preview.pack, preview.fans, s.side_pairs())
				assert(s.sn == preview.fans + s.side_shots())
				for i in range(preview.fans, s.sn):
					assert(is_equal_approx(s.sd[i], preview.side))
				s.stun = 0.1
				assert(s.volley_rate() == 0.0)
				s.hp = 500
				s.phase = "boss"
				s.heal(s.S.regen_now)
				assert(is_equal_approx(s.hp, 501.05))


func check_wall_spread() -> void:
	var s := Sim.new(91)
	for tight in [0, 1]:
		s.S.side_tight = tight
		for rank in range(1, 12):
			for step in 122:
				s.x = lerpf(Sim.LEFT, Sim.HALF, step / 121.0)
				s.sn = 0
				s._volley(1.0, 1, rank)
				assert(s.sn == 1 + Sim.spread_count(rank) and is_equal_approx(s.sx[0], s.x))
				var total := s.sd[0]
				for i in range(1, s.sn):
					assert(absf(s.sx[i]) <= Sim.HALF and absf(s.sx[i] - s.x) > 0.14)
					assert(s.sw[i] > 0 and s.svx[i] == 0 and s.slx[i] == 0)
					if i > 1: assert(s.sx[i] - s.sx[i - 1] > 0.14)
					total += s.sd[i]
				assert(is_equal_approx(total, s.shot_damage() * (1 + rank)))
	for hall in DB.halls:
		var hits := []
		for at in [Sim.LEFT, Sim.HALF, 0.0]:
			s = Sim.new(8)
			s.start_hall(hall.id)
			s._start_boss()
			s.x = at
			s.mx[s.boss] = 0.0
			s.mz[s.boss] = -10.0
			s._grid()
			s._volley(1.0, 1, 6)
			for tick in 28: s._shots(1.0 / 60)
			hits.append(13 - s.sn)
		assert(hits[2] > hits[0] and hits[2] > hits[1])


func check_spread_rewards() -> void:
	for rank in [0, 1, 5, 6, 7, 9, 10, 16]:
		for lane in [-1.0, 1.0]:
			for take in [true, false]:
				var s := Sim.new(77)
				if rank > 0: s.gems.spread = rank
				s.add_rune("fbarrels")
				s.flare_on = 2.0
				s.x = lane
				var left: bool = (lane < 0.0) == take
				s._gate("gem", s.dist)
				var gate: Dictionary = s.gates.back()
				gate.l = "spread" if left else "armor"
				gate.r = "armor" if left else "spread"
				assert(s.side_pairs() == rank + 2 and s.spread_reward(gate) == rank + 1)
				s._things(0.0)
				assert(gate.used and s.spread_reward(gate) == rank + 1)
				var loaded := Sim.new(92)
				assert(loaded.restore(s.compact_checkpoint()))
				assert(loaded.spread_reward(loaded.gates.back()) == rank + 1)
				loaded.flare_on = 0.0
				assert(loaded.side_pairs() == rank + int(take))
				# A carrier may drop another rank while either choice fades.
				s._collect_gem("gift", "spread", lane, 0.0)
				assert(s.spread_reward(gate) == rank + 1)
				var after := Sim.new(93)
				assert(after.restore(s.compact_checkpoint()))
				assert(after.spread_reward(after.gates.back()) == rank + 1)
				assert(after.side_pairs() == rank + int(take) + 3)
				if not take: continue
				loaded.x = 0.0
				loaded._volley(1.0, 1, loaded.side_pairs())
				var last := loaded.sn - 1
				assert(last == Sim.spread_count(rank + 1))
				assert(is_equal_approx(loaded.sd[last], loaded.shot_damage() * Sim.spread_share(rank + 1)))
				assert(is_equal_approx(loaded.sx[last], loaded.spread_width(rank + 1)))
				assert((loaded.spread_width(rank + 1) > loaded.spread_width(rank)) == (rank < 10))


func check_side_barrels() -> void:
	var last := 0.0
	for rank in 21:
		var s := Sim.new(7)
		if rank > 0: s.add_rune("side", rank)
		s._gun(1.0 / 60.0)
		assert(s.sn == 1 + 2 * mini(rank, Sim.MAX_PAIRS))
		var total := 0.0
		var visible := 0
		for i in s.sn:
			total += s.sd[i]
			if s.sw[i] > 0: visible += 1
			if i > 0:
				assert(is_equal_approx(s.sx[i], -s.sx[s.sn - i]))
				assert(s.svx[i] == 0.0)
		assert(visible == s.sn)
		assert(is_equal_approx(total, s.shot_damage() * (1 + rank)))
		assert(total * s.fire_rate() > last)
		last = total * s.fire_rate()
		s.sn = 0
		s.cool = 0
		s.add_rune("fbarrels")
		s.flare_on = 2.0
		s._gun(1.0 / 60.0)
		total = 0
		for i in s.sn: total += s.sd[i]
		assert(is_equal_approx(total, s.shot_damage() * (3 + rank)))


# Delayed shots must not change the spacing of the visible lead rounds.
func check_tracers() -> void:
	# Full spread at three trigger speeds. Change speed after the lead
	# and reopen before either follow-up. All 39 collisions still exist.
	for rate in [5.2, 6.0, 6.5]:
		var gun := Sim.new(91)
		gun.add_rune("side", 6)
		gun.add_rune("triple")
		gun.S.firerate = rate
		gun._gun(0.0)
		assert(gun.fired_burst)
		var loaded := Sim.new()
		assert(loaded.restore(gun.compact_checkpoint()))
		loaded.S.firerate = 10.0
		for tick in 4: loaded._gun(1.0 / 60)
		assert(loaded.sn == 39 and not loaded.fired_report)
		for i in loaded.sn:
			assert(loaded.sw[i] == 1.0)
			assert(loaded.sd[i] == loaded.sd[i % 13])
	for triples in 4:
		var s := Sim.new(8)
		if triples: s.add_rune("triple", triples)
		s.S.firerate = 35.0
		s.S.shot_v = 75.0
		var prev := 0
		var shown := 0
		for frame in 600:
			s.sn = 0
			s._gun(1.0 / 60.0)
			for i in s.sn:
				if s.sw[i] <= 0: continue
				assert(frame - prev <= 6)
				prev = frame
				shown += 1
				break
		assert(shown == 117)
		var save := s.checkpoint()
		var loaded := Sim.new(3)
		assert(loaded.restore(save) and loaded._leads == s._leads)
		save.erase("_leads")
		assert(loaded.restore(save) and loaded._leads == 0)


func check_main_barrels() -> void:
	for fans in range(1, 10):
		for ranks in [0, 1, 6, 10]:
			var s := Sim.new(92)
			s.add_rune("shadow")
			s.surge_t = 2.0
			s.surge = 50
			s.x = -1.15
			s._volley(1.0, fans, ranks)
			assert(s.sn == 2 * fans + Sim.spread_count(ranks))
			for i in s.sn:
				assert(s.sw[i] > 0.0 and s.slx[i] == 0.0)
			for i in fans:
				var offset := (i - (fans - 1) * 0.5) * 0.36
				var twin := s.sn - fans + i
				assert(is_equal_approx(s.sx[i], s.x + offset))
				assert(is_equal_approx(s.sx[twin], -s.x + offset))
				assert(is_equal_approx(s.main_lane[i], offset if fans > 2 else 0.0))
				assert(is_equal_approx(s.main_lane[twin], offset))
			var saved := s.compact_checkpoint()
			var loaded := Sim.new(93)
			assert(loaded.restore(saved) and loaded.main_lane == s.main_lane)
			saved.erase("main_lane")
			assert(loaded.restore(saved) and loaded.main_lane.count(0.0) == Sim.MAX_S)
			var last := s.main_lane[s.sn - 1]
			s.sz[0] = -100
			s._grid()
			s._shots(0.0)
			assert(s.main_lane[0] == last)


func check_fourth_shot() -> void:
	for bursts in [0, 1, 2, 3]:
		var s := Sim.new(65)
		s.add_rune("fourth")
		s.add_rune("side", 3)
		if bursts: s.add_rune("triple", bursts)
		s.S.firerate = 18.0
		var stats := s.volley_stats()
		var shells := 0
		for frame in 120:
			s.sn = 0
			s._gun(1.0 / 60)
			var width := s.main_shots() + s.side_shots()
			assert(s.sn % width == 0)
			for start in range(0, s.sn, width):
				if s.sk[start] != Sim.HIT_GIANT: continue
				shells += 1
				var shown := 0
				for i in width:
					var damage: float = stats.main if i < stats.fans else stats.side
					assert(is_equal_approx(s.sd[start + i], damage * 3.5))
					assert(s.sp[start + i] == 2)
					if s.sw[start + i] > 0.0: shown += 1
				assert(shown == width)
		assert(shells == s.volley / 4 and shells > 0)
		s.rune_gems.fourth = true
		s.calc()
		assert(is_equal_approx(s.fourth_multiplier(), 6.0))


func check_hall_scaling() -> void:
	var steady := Sim.new(142)
	steady.add_gem("spread")
	var burst := Sim.new(142)
	assert(burst.restore(steady.compact_checkpoint()))
	burst._shed = 100.0
	burst._flow = 2000.0
	burst._best = 5000.0
	var resumed := Sim.new(1)
	assert(resumed.restore(burst.compact_checkpoint()))
	assert(resumed._best == 5000.0 and resumed._flow == 2000.0)
	for s in [steady, resumed]:
		s.enter("choir")
		assert(s._best == 0.0 and s._flow == 0.0 and s._shed == 0.0)
		assert(s.stat("side") == 1 and s.hall_no == 2)
	assert(steady.n > 0 and steady.n == resumed.n)
	for i in steady.n:
		assert(steady.mk[i] == resumed.mk[i] and steady.mhp[i] == resumed.mhp[i])
	resumed._shed = 80.0
	resumed.step(1.0 / 60.0)
	assert(resumed._best > 0.0)


func check_common_banners() -> void:
	var trial := Sim.new(32)
	for hall in range(1, 7):
		trial.hall_no = hall
		for run in 12:
			trial.start_hall("crypt")
			var seen := false
			var gun := false
			var last := []
			for info in Sim.GATES:
				if info[1] != "gem": continue
				var at: float = info[0] * Sim.PIECE + 4.0
				trial._gate("gem", at)
				var g: Dictionary = trial.gates.back()
				assert(g.l not in last or g.r not in last)
				assert(Sim.KIN[g.l] != Sim.KIN[g.r])
				assert(g.l in Sim.COMMON or g.r in Sim.COMMON)
				last = [g.l, g.r]
				if "rate" in last or "damage" in last: gun = true
				if info == Sim.GATES[1]: assert(gun)
				if at < Sim.RUSH[0] and "spread" in last: seen = true
			assert(seen)
	var opening := Sim.new(17)
	opening._last_pair = ["spread", "charge"]
	for other in ["spread", "wild_damage", "wild_rate", "wild_health", "wild_bell"]:
		for roll in [0, 0xffffffff]:
			var pair := {"l": "armor", "r": other}
			opening._balance_opening(pair, roll)
			assert(pair.r == other and pair.l in ["damage", "rate"])
			assert(Sim.KIN[pair.l] != Sim.KIN[pair.r])
			var prev := [pair.l, pair.r]
			pair.kind = "gem"
			pair.at = Sim.GATES[1][0] * Sim.PIECE + 4.0
			opening._fill_gate(pair, prev)
			assert(pair.l not in prev and pair.r not in prev)
	var legacy := trial.compact_checkpoint()
	assert(trial.restore(legacy) and trial._spread_shown)
	legacy._last_pair = ["unknown", "damage"]
	assert(not trial.restore(legacy))
	legacy.erase("_last_pair")
	legacy.erase("_spread_shown")
	assert(trial.restore(legacy) and trial._last_pair.is_empty() and not trial._spread_shown)

	var s := Sim.new(7)
	s.hp = 450
	s._take({"kind": "gem", "l": "healing", "r": "armor"})
	assert(s.hp == 475 and s.S.hp == 1025)
	s._gift("g_health", 0.0, 0.0)
	assert(s.hp == 495 and s.S.hp == 1045)
	s._take({"kind": "gem", "l": "wild_health", "r": "armor"})
	assert(s.hp == 555 and s.S.hp == 1105)
	for rank in 3: s._take({"kind": "gem", "l": "spread", "r": "damage"})
	s.add_rune("side")
	assert(s.stat("side") == 4)
	s.keep("")
	s.start_hall("choir")
	assert(s.stat("side") == 3 and s.S.hp == 1105)
	var fresh := Sim.new(7)
	assert(fresh.stat("side") == 0 and fresh.S.hp == 1000)
	fresh.hp = 500
	fresh.add_rune("big")
	assert(fresh.hp == 560 and fresh.S.hp == 1060 and fresh.armor() == 15)
	fresh.add_rune("wall")
	assert(fresh.hp == 585 and fresh.S.hp == 1085)
	fresh.gold = 500
	var cost := fresh.price(DB.item.heart.price, false)
	fresh.offers = [{"kind": "item", "id": "heart", "seals": false, "sold": false, "price": cost}]
	var preview := fresh.purchase_stats(fresh.offers[0])
	assert(preview.hp == 1135 and preview.regen_now == 5)
	assert(fresh.buy(0) and fresh.gold == 10 and fresh.hp == 635 and fresh.S == preview)
	var loaded := Sim.new(8)
	var save := fresh.checkpoint()
	assert(loaded.restore(save) and loaded.hp == 635)
	save.S.hp = 2145.0
	save.hp = 1072.5
	assert(loaded.restore(save) and loaded.S.hp == 1135 and loaded.hp == 567.5)


func check_warnings() -> void:
	const DT := 1.0 / 60.0
	for hall in DB.hall:
		for angry in [false, true]:
			var boss: Dictionary = DB.boss[DB.hall[hall].boss]
			var moves: Array = boss.angry if angry else boss.moves
			for index in moves.size():
				var s := Sim.new(37)
				s.start_hall(hall)
				s.plan.clear()
				s._start_boss()
				s.boss_t = 0
				s.boss_step = index
				s.boss_mad = angry
				s.boss_crowd = 10
				s.safe = 9
				s.beat_now = 10.25
				s._boss_think(DT)
				var warn := s.boss_wind
				var row := s.boss_side
				var crowd: bool = moves[index] == "crowd"
				for tick in 160:
					if tick > 0: s._boss_think(DT)
					s._things(DT)
					var landed := s.boss_side != row if crowd else s.events.any(func(e): return e[0] == "slam")
					assert(landed == (s.boss_wind <= 0.0))
					if landed:
						assert(tick * DT >= warn and tick * DT < warn + DT)
						break
				assert(s.boss_wind == 0)
				if not crowd: continue
				for guarded in [false, true]:
					s.boss_t = 0
					s.boss_step = index
					s.boss_guard = 2 if guarded else 0
					s.boss_crowd = 9
					s.mstun[s.boss] = 0
					s.events.clear()
					s._boss_think(DT)
					assert(s.events.any(func(e): return e[0] == "windup" and e[3] == float(guarded)))
					row = s.boss_side
					for tick in 30: s._boss_think(DT)
					s.bell = 1
					s.ring(false, 0)
					assert((s.boss_wind > 0) == guarded)
					for tick in 60: s._boss_think(DT)
					assert((s.boss_side > row) == guarded)


func check_impacts() -> void:
	var hall_no := 0
	for hall in DB.hall:
		hall_no += 1
		for lethal in [false, true]:
			var s := Sim.new(6)
			s.hall_no = hall_no
			s.start_hall(hall)
			s._send_captain()
			s._lead_captain(0.0)
			var i := s.cap_i
			assert(i >= 0)
			s.mz[i] = -0.3
			s.mx[i] = s.x + Sim.BODY
			s.mage[i] = 2.0
			s.cap_left = 0.0
			if lethal: s.hp = 1.0
			s.events.clear()
			s.step(1.0 / 60)
			assert(s.events.filter(func(e): return e[0] == "hurt").size() == 1)
			assert(s.events.filter(func(e): return e[0] == "dead").size() == int(lethal))
			if not lethal: assert(s.hp >= s.S.hp * 0.6666)
	var crowd := Sim.new(6)
	for i in 10: crowd.hurt(1e6)
	assert(is_equal_approx(crowd.hp, crowd.S.hp * 2.0 / 3.0))
	var before := crowd.hp
	crowd.step(1.0 / 60)
	crowd.hurt(1e6)
	assert(crowd.hp < before)
	# A lethal darkness tick must end play before a carrier can heal him.
	var dark := Sim.new(7)
	dark.vows.append("dark")
	dark.hp = 1.0
	dark.light = 0.0
	dark.dark_t = 0.0
	dark.spawn(DB.kind.mender, dark.x + Sim.BODY, -0.3)
	dark.step(1.0 / 60)
	assert(dark.phase == "dead" and dark.hp == 0.0 and not dark.gems.has("g_health"))


func check_compact_saves() -> void:
	var s := Sim.new(1000)
	for i in 150: s.step(1.0 / 60.0)
	var full := s.checkpoint()
	var compact := s.compact_checkpoint()
	assert(var_to_bytes(compact).size() < var_to_bytes(full).size() / 2)
	var resumed := Sim.new(2)
	assert(resumed.restore(bytes_to_var(var_to_bytes(compact))))
	var legacy := Sim.new(3)
	assert(legacy.restore(bytes_to_var(var_to_bytes(full))))
	for i in 60:
		for run in [s, resumed, legacy]: run.step(1.0 / 60.0)
	assert(resumed.compact_checkpoint() == s.compact_checkpoint())
	assert(legacy.compact_checkpoint() == s.compact_checkpoint())
	for bad in [{"n": -1}, {"sn": Sim.MAX_S + 1}, {"mx": PackedFloat32Array()}, {"sx": 2}]:
		var broken := compact.duplicate()
		broken.merge(bad, true)
		assert(not resumed.restore(broken))
	s.n = 0
	s.sn = 0
	assert(resumed.restore(s.compact_checkpoint()))
	for i in Sim.MAX_M: resumed.spawn(0, 0, -10)
	for i in Sim.MAX_S: resumed._shot(0, 0, 1, 0.1, 0, 0)
	assert(resumed.n == Sim.MAX_M and resumed.sn == Sim.MAX_S)
	assert(s.restore(resumed.compact_checkpoint()))
	assert(s.checkpoint() == resumed.checkpoint())


func check_rune_values() -> void:
	for copies in 3:
		for rune in DB.runes:
			var s := Sim.new(42)
			s.banners = [0, 11, 12][copies]
			s.items.trade_skin = copies
			s.runes = {"glass": copies + 1, "side": 6}
			s.seals_ever = 7
			if copies == 1: s.rune_gems[rune.id] = true
			s.calc()
			var before := s.S
			var barrels := s.strands()
			var card := s.rune_preview(rune.id)
			assert(s.S == before and not s.checkpoint().has("_rune_values"))
			s._gate("rune", s.dist)
			var gate: Dictionary = s.gates.back()
			gate.l = rune.id
			gate.r = rune.id
			s._things(0.0)
			assert(card.get("barrels", Vector2i.ZERO) == (Vector2i.ZERO if barrels == s.strands() else Vector2i(barrels, s.strands())))
			assert(gate.rune_preview[0] == card and gate.rune_preview[1] == card)
			assert(is_equal_approx(s.S.hp - before.hp, card.hp))
			assert(is_equal_approx(s.S.armor_now - before.armor_now, card.armor))
			assert(is_equal_approx(s.S.damage - before.damage, card.damage))
			assert(is_equal_approx(s.S.firerate, card.rate) and card.prior == before.firerate)
			for key in ["pierce", "arc", "ahead", "radius"]:
				assert(is_equal_approx(card[key], s.stat(key) - before.get(key, 0.0)))
			assert(int(s.stat("burst")) - int(before.get("burst", 0)) == card.burst)
			if copies == 2 and rune.id == "glass": assert(card.hp == 0)
			if copies == 2 and rune.id == "big":
				assert(card.hp == 12 and card.damage == 15 and card.armor == 0)


func check_gem_values() -> void:
	for gear in [{"light_bones": 1}, {"strong_back": 1}, {}]:
		var trial := Sim.new(7)
		trial.items = gear
		trial.items.heavy_heart = 1
		trial.add_rune("glass", 3)
		var gain := trial.gem_values("wild_health")
		assert(gain.hp == 12)
		assert(gain.weight == (0 if gear.has("light_bones") else 20))
		assert(gain.damage == gain.weight * 0.1)
		assert(gain.steering == (0 if gear.has("light_bones") or gear.has("strong_back") else -7))
		trial._gate("gem", trial.dist)
		var gate: Dictionary = trial.gates.back()
		gate.l = "wild_health"
		gate.r = "wild_health"
		trial._things(0.0)
		var snapshot := trial.checkpoint().duplicate(true)
		assert(trial.restore(snapshot))
		var old: Dictionary = snapshot.gates.back().gem_values[0]
		old.erase("steering")
		assert(not Sim.new(1).restore(snapshot))
		old.erase("weight")
		assert(Sim.new(1).restore(snapshot))
		assert(trial.S.firerate == gain.rate and trial.S.weight_now == gain.weight)
		trial._collect_gem("gem", "rate", 0, 0)
		assert(trial.events.back()[3].rate == trial.S.firerate and trial.banners == 1)
	for keeper in DB.keepers:
		for copies in 3:
			for gem in DB.gems:
				var s := Sim.new(42)
				s.perks.keeper = keeper.mods
				s.items = {"trade_skin": copies, "plate": 1, "glass_bones": 1}
				s.banners = [0, 11, 12][copies]
				s.calc()
				var before := s.S
				var barrels := s.strands()
				var values := s.gem_values(gem.id)
				assert(s.S == before and s.gems.is_empty() and not s.checkpoint().has("_gem_values"))
				if gem.id in Sim.KIN:
					s._gate("gem", s.dist)
					var g: Dictionary = s.gates.back()
					g.l = gem.id
					g.r = gem.id
					s._things(0.0)
					assert(g.gem_values[0] == values)
				else:
					s._gift(gem.id, 0.0, -3.0)
				assert(values.get("barrels", Vector2i.ZERO) == (Vector2i.ZERO if barrels == s.strands() else Vector2i(barrels, s.strands())))
				assert(is_equal_approx(s.S.hp - before.hp, values.hp))
				assert(is_equal_approx(s.S.damage - before.damage, values.damage))
				assert(is_equal_approx(s.S.armor_now - before.armor_now, values.armor))
				assert(is_equal_approx(s.S.firerate, values.rate))
				assert(is_equal_approx(s.S.bell_time_now, values.recharge))
	var s := Sim.new(1)
	s.items.trade_skin = 2
	s.add_gem("wild_bell")
	assert(s.armor() == -12 and s.S.damage == Sim.BASE_DMG)
	s.add_rune("shadow")
	s.rune_gems.shadow = true
	s.calc()
	s._gun(0.0)
	assert(s.sd[1] > 0)
	var save := s.compact_checkpoint()
	save.S.damage = -2.0
	assert(s.restore(save) and s.S.damage == Sim.BASE_DMG)
	var i := s.spawn(0, 0, -6)
	var health := s.mhp[i]
	s._hit(i, -2.0, Sim.HIT_SHOT)
	assert(s.mhp[i] == health)
	s._hit(i, s.shot_damage(), Sim.HIT_SHOT)
	assert(s.mhp[i] < health)


func check_offers() -> void:
	var s := Sim.new(99)
	for entry in DB.items + DB.runes:
		var stone: bool = entry.has("gem_mods")
		s.items = {"rich_rounds": 1, "rich_armor": 1, "broken": 1}
		s.runes = {entry.id: 1} if stone else {}
		s.rune_gems.clear()
		s.gold = 2040
		s.seals = 10
		s.calc()
		s.hp = s.S.hp - 40.0
		var previous_hp: float = s.S.hp
		var seal: bool = entry.get("shop", "") == "seal"
		var o := {"kind": "gem" if stone else "item", "id": entry.id, "price": 5 if seal else 570, "seals": seal, "sold": false}
		s.offers = [o]
		var snapshot := var_to_bytes(s.checkpoint())
		var preview := s.purchase_stats(o)
		assert(var_to_bytes(s.checkpoint()) == snapshot)
		assert(s.buy(0) and s.S == preview)
		if preview.hp > previous_hp: assert(s.hp == preview.hp - 40.0)
		if entry.id in Sim.UNIQUE_ITEMS:
			o.sold = false
			assert(not s.buy(0))
	s.items = {"clean": 1, "trade_skin": 2, "fuse": 3}
	s.calc()
	for id in ["strong_back", "trade_skin", "fuse"]: assert(not s.can_stack(id))
	for hall in DB.hall:
		s.hall_id = hall
		for id in Sim.UNIQUE_ITEMS: s.items[id] = 1
		s.calc()
		for roll in 30:
			s.stock()
			for o in s.offers: assert(o.kind != "item" or s.can_stack(o.id))


func _init() -> void:
	check_full_volleys()
	check_gem_values()
	check_rune_values()
	check_offers()
	check_compact_saves()
	check_impacts()
	for seed_no in [1, 3, 11, 27]:
		var first := Sim.new(seed_no)
		var carriers := first._carry.size()
		for frame in 3600:
			if frame % 6 == 0: Bot.steer(first)
			first.step(1.0 / 60)
			first.events.clear()
			assert(first.n <= 6 and first.dance() == 0)
		assert(first._carry.size() <= carriers - 7)
	# The larger crowd must be present before the opening tutorial ends.
	var sworn_run := Sim.new(11, ["full", "dark", "still"])
	assert(is_equal_approx(sworn_run.light, 0.06) and is_equal_approx(sworn_run.S.bell_time_now, 7.8))
	assert(sworn_run.earned(100) == 220)
	var sworn_peak := sworn_run.n
	for frame in 1800:
		if frame % 6 == 0: Bot.steer(sworn_run)
		sworn_run.step(1.0 / 60)
		sworn_run.events.clear()
		sworn_peak = maxi(sworn_peak, sworn_run.n)
	assert(sworn_peak == 8)
	var opening := Sim.new(1)
	for vows in [[], ["dark"], ["dark", "full", "still"]]:
		opening.vows = vows
		var last := 0
		for percent in 101:
			opening.t = opening.length * percent / 100.0
			var earned := opening.earned()
			assert(earned >= last)
			if percent == 0: assert(earned == 0)
			if percent >= 25:
				assert(earned == roundi((3.0 + 15.0 * percent / 100.0) * (1.0 + 0.4 * vows.size())))
			last = earned
	check_warnings()
	check_hall_scaling()
	check_common_banners()
	check_tracers()
	check_main_barrels()
	check_fourth_shot()
	check_volley_stats()
	check_spread_rewards()
	check_side_barrels()
	check_wall_spread()
	check_rolling_fire()
	check_boss_revive()
	check_surge()
	check_clapper()
	check_flare()
	for path in ["block", "miss", "entrance", "shot"]:
		for part in ["crowd", "bonus"]:
			var base := payout(path, part, {})
			assert(base > 0)
			assert(is_equal_approx(payout(path, part, {"purse": 1}), base * 1.4))
			var sealed := base * (0 if part == "crowd" else 3)
			assert(is_equal_approx(payout(path, part, {"poor": 1}), sealed))
			assert(is_equal_approx(payout(path, part, {"poor": 1, "purse": 1}), sealed * 1.4))

	for hall in DB.hall:
		for rate in [6.5, 10.0, 16.0]:
			var before := encounter_health(hall, rate - 0.01, false)
			var after := encounter_health(hall, rate + 0.01, false)
			assert(before == encounter_health(hall, rate - 0.01, true))
			assert(after.x >= before.x and after.x < before.x * 1.01)
			assert(after.y >= before.y and after.y < before.y * 1.01)
	var money := Sim.new(77)
	for id in ["rich_armor", "rich_rounds", "rich_crank", "rich_blood", "gold_rope", "rib"]:
		money.items[id] = 1
	money.gold = 455
	money.calc()
	money.bell = 1
	money.ring()
	assert(money.gold == 515 and money.S.armor_now == 8 and money.S.regen_now == 7)
	assert(money.S.damage == Sim.BASE_DMG + 2 and is_equal_approx(money.S.firerate, Sim.BASE_RATE * 1.05))
	money.gold = 499
	assert(money.S.armor_now == 0 and money.S.regen_now == 3)
	assert(money.S.damage == Sim.BASE_DMG and money.S.firerate == Sim.BASE_RATE)
	money._send_captain()
	money._killed(money.n - 1, 0)
	assert(money.S.hp == 1015 and money.hp == 1015)
	for rune in DB.runes:
		var trial := Sim.new(8)
		trial.add_rune(rune.id)
		trial.rune_gems[rune.id] = true
		trial.calc()
		var original := trial.S
		trial.keep("")
		assert(trial.S == Sim.new(8).S)
		trial.add_rune(rune.id)
		assert(trial.S == original)
	# A rejected projectile must never reposition the previous one.
	for capacity in [1, 3, 5, Sim.MAX_S]:
		var full := Sim.new(7)
		full.shot_cap = capacity
		for j in capacity: full._shot(0.0, 0.0, 1.0, 0.1, 0, 0)
		full.sz[capacity - 1] = -12.0
		var positions := full.sz.duplicate()
		full._volley(1.0, 3, 3)
		assert(full.sn == capacity and full.sz == positions)
	var samples := []
	for i in 19: samples.append(0.016)
	samples.append(0.096)
	var report: Array = preload("res://main.gd").frame_stats(samples)
	assert(is_equal_approx(report[0], 50.0))
	assert(is_equal_approx(report[1], 16.0) and report[2] == 1 and is_equal_approx(report[3], 96.0))
	var s := Sim.new(5)
	s.hurt(1e6)
	assert(s.hp >= s.S.hp * 0.6666)
	s = Sim.new(5)
	s.add_rune("shadow")
	s.add_rune("debt")
	s._volley(1.0, 1, 0)
	var plain := s.sd[1]
	s.rune_gems.shadow = true
	s.items.clean = 1
	s.items.lucky = 1
	s.calc()
	s._volley(1.0, 1, 0)
	assert(is_equal_approx(s.sd[3] - plain, s.armor() * 0.25))
	s._touch(s.spawn(DB.kind.rime, 0, -1))
	assert(s.stun == 0)
	var i := s.spawn(0, 0, -2)
	s._strike_tough(s.mhp[i] * 0.8, 15, true)
	assert(s.mhp[i] <= 0)
	s.rune_pool()
	if "shadow" not in s.deck: s.deck.append("shadow")
	assert(s.rune_pool().count("shadow") == 2)
	assert(s.exile("shadow"))
	var gate := {"kind":"rune", "used":false, "z":-10.0}
	s.gates = [gate]
	s.dice = 500
	for j in 500:
		assert(s.reroll())
		assert("shadow" not in [gate.l, gate.r])
	assert(s.rune_gates == 1)
	for kind in ["rune", "gem"]:
		for distance in [120.0, 300.0]:
			var trial := Sim.new(3)
			trial._gate(kind, distance)
			var offer: Dictionary = trial.gates[0]
			offer.z = -10.0
			trial.dice = 100
			for roll in 100:
				var previous := [offer.l, offer.r]
				assert(trial.reroll())
				assert(offer.l != offer.r and offer.l not in previous and offer.r not in previous)
			assert(trial.rune_gates == (1 if kind == "rune" else 0))
	s = Sim.new(5) # Start the discount test without the Lucky Seal used above.
	s.seals = 20
	s.offers = []
	for id in ["broken", "lucky", "clean"]:
		s.offers.append({"kind":"item","id":id,"sold":false,"seals":id != "clean","price":DB.item[id].price})
	assert(s.buy(0) and s.offers[1].price == 4)
	assert(s.buy(1) and s.offers[2].price == s.price(400, false) and s.stat("half_once") == 0)
	# A free Loan preserves the seal. One paid purchase spends it.
	var shop := Sim.new(47)
	shop.items.broken = 1
	shop.calc()
	assert(shop.price(5, true) == 3)
	shop.gold = 0
	for id in ["loan", "die", "clean"]:
		shop.offers.append({"kind":"item", "id":id, "sold":false, "seals":false, "price":shop.price(DB.item[id].price, false)})
	assert(not shop.buy(1) and shop.buy(0))
	assert(shop.offers[1].price == 315 and shop.buy(1) and shop.gold == 485)
	assert(shop.offers[2].price == 560 and shop.stat("half_once") == 0)
	# All twelve pairs must trigger regardless of which banner came first.
	for pair in DB.evolves:
		for first in 2:
			s = Sim.new(9)
			s.add_rune(pair.needs[first])
			var id: String = pair.needs[1-first]
			var preview := s.rune_preview(id)
			assert(preview.evolution == pair.name and preview.pair == pair.id)
			var prior := s.S
			var barrels := s.strands()
			var pair_gate := {"kind":"rune", "l":id, "r":id}
			s._take(pair_gate)
			assert(preview.get("barrels", Vector2i.ZERO) == (Vector2i.ZERO if barrels == s.strands() else Vector2i(barrels, s.strands())))
			assert(s.evolved.has(pair.id) and pair_gate.rune_preview[0] == preview)
			assert(preview.prior == prior.firerate and is_equal_approx(preview.rate, s.S.firerate))
			assert(is_equal_approx(preview.damage, s.S.damage - prior.damage))
			for key in ["pierce", "arc", "ahead", "radius"]:
				assert(is_equal_approx(preview[key], s.stat(key) - prior.get(key, 0.0)))
			if preview.spread > 0: assert(preview.spread == s.side_pairs())
			if pair.id == "tower2": assert(s.S.hp == 1060 and is_equal_approx(s.stat("tough"), 0.45))
	# Crossing can immediately unlock a different evolution on the same rune.
	s = Sim.new(7)
	s.add_rune("side", 5)
	s.add_rune("crank")
	s.add_rune("triple")
	s._gate("rune", s.dist)
	s.gates[0].l = "side"
	s.gates[0].r = "debt"
	var original := s.rune_preview("side")
	assert(original.copies == 6 and original.spread == 8 and original.evolution == "Organ Grinder")
	s._things(0.0)
	assert(s.rune_preview("side").evolution == "Carillon")
	assert(s.gates[0].rune_preview[0] == original)
	var restored := Sim.new(8)
	assert(restored.restore(s.checkpoint()) and restored.gates[0].rune_preview[0] == original)
	s._gun(1.0 / 60.0)
	assert(s.side_shots() == 12 and is_equal_approx(s.sd[s.strands()], s.shot_damage() * Sim.spread_share(original.spread)))
	var legacy := s.checkpoint().duplicate(true)
	for card in legacy.gates[0].rune_preview:
		for key in ["rate", "damage", "armor", "burst", "hp"]: card.erase(key)
	assert(restored.restore(legacy))
	var incomplete := s.checkpoint().duplicate(true)
	incomplete.gates[0].rune_preview[0].erase("armor")
	assert(not restored.restore(incomplete))
	var bogus := s.checkpoint().duplicate(true)
	bogus.gates[0].rune_preview[0].prior = NAN
	assert(not restored.restore(bogus))
	var broken_card := s.checkpoint()
	broken_card.gates[0].rune_preview = []
	assert(not restored.restore(broken_card))
	s = Sim.new(7)
	s.items.light_bones = 1
	s.calc()
	assert(s.rune_preview("side").penalty == 0)
	# Danger is evaluated at the keeper's feet, not the barrel.
	s = Sim.new(4)
	s._zone(0, 1, 1)
	s.x = 0.7
	s._scorch(s.zones[0], 1)
	assert(s.hp < s.S.hp)
	# One enormous volley and the same damage split across many pellets
	# share the same ceiling. A better sustained build still earns damage.
	var wall := Sim.new(3)
	wall._start_boss()
	var life_cap := wall.mmax[wall.boss]
	var limited := wall._splash(life_cap * 10)
	assert(limited < life_cap * 0.12 and limited > life_cap * 0.10)
	assert(wall._splash(life_cap) == 0.0)
	var pellet := Sim.new(3)
	pellet._start_boss()
	var total := 0.0
	for j in 120: total += pellet._splash(life_cap / 12)
	assert(is_equal_approx(total, limited))
	for j in 60: pellet._boss_think(1.0/60)
	var normal := life_cap / 26
	assert(pellet._splash(normal * 4) > normal * 1.1)
	var previous := pellet.checkpoint()
	previous.erase("_boss_extra")
	assert(wall.restore(previous) and wall._boss_extra == 0)
	# A theft is a dodgeable strike. Only gold taken on impact is returned.
	for choice in ["dodge", "bell", "safe", "hit"]:
		var trial := Sim.new(27)
		trial.start_hall("treasury")
		trial._start_boss()
		trial.gold = 1000
		trial.boss_t = 0.0
		trial.boss_step = trial.boss_def.moves.find("steal")
		trial._boss_think(1.0/60)
		assert(trial.gold == 1000 and trial.zones[0].theft)
		match choice:
			"dodge": trial.x = Sim.HALF
			"bell":
				trial.bell = 1
				trial.ring(false, 0)
				assert(trial.zones.is_empty())
			"safe": trial.safe = 3
		for frame in 120: trial._things(1.0/60)
		assert(trial.stolen == (70 if choice == "hit" else 0))
		assert(trial.gold + trial.stolen == 1000)
		var copy := Sim.new(1)
		assert(copy.restore(bytes_to_var(var_to_bytes(trial.checkpoint()))))
		assert(copy.stolen == trial.stolen)
		copy._boss_down()
		assert(copy.gold == 1000 and copy.stolen == 0)
		var old := trial.checkpoint()
		old.erase("stolen")
		assert(copy.restore(old) and copy.stolen == 0)
	for h in DB.hall:
		s = Sim.new(5)
		s.start_hall(h)
		s.plan.clear()
		s._start_boss()
		s.mpop[s.boss] = 25.0
		s._pop(s.boss)
		var pop: Array = s.events.back()
		s.mx[s.boss] += 0.1
		assert(pop[0] == "num" and pop[5] == s.mid[s.boss] and pop[1] != s.mx[s.boss])
		s.mx[s.boss] -= 0.1
		var life := s.mmax[s.boss]
		s.surge_t = 0.001
		s._timers(1.0 / 60)
		s._gild_near(s.mx[s.boss], s.mz[s.boss])
		assert(s.mmax[s.boss] == life and s.mhp[s.boss] == life and s.mk[s.boss] == 0)
		var wave := Sim.new(7)
		wave.start_hall(h)
		wave._send_captain()
		var captain := wave.n - 1
		var small := wave.spawn(0, 0, -4)
		wave.mhp[small] = 1e7
		wave.mhp[captain] = 1e7
		wave._calm_storm()
		assert(wave.mhp[captain] == 1e7 and wave.mhp[small] < 1e7)
		s.boss_t = 0
		s.mhp[s.boss] = s.mmax[s.boss] * 0.49
		s._boss_think(1.0/60)
		assert(s.boss_mad and s.boss_move == "" and s.boss_step == 0)
		# Healing from the second gardener must not reverse the transition.
		s.mhp[s.boss] = s.mmax[s.boss] * 0.51
		for frame in 89:
			s._boss_think(1.0/60)
			assert(s.boss_wind == 0 and s.zones.is_empty())
		for frame in 2: s._boss_think(1.0/60)
		assert(s.boss_move == s.boss_def.angry[0] and s.boss_wind > 0)
		for angry in [false, true]:
			var moves: Array = s.boss_def.angry if angry else s.boss_def.moves
			for index in moves.size():
				s.zones.clear()
				s.boss_mad = angry
				s.mhp[s.boss] = s.mmax[s.boss] * (0.35 if angry else 0.9)
				s.boss_t = 0
				s.boss_step = index
				s._boss_think(1.0/60)
				assert(s.boss_move == moves[index])
				if s.zones.is_empty():
					assert(s.boss_move == "crowd")
					continue
				var first_hit := 99.0
				for z in s.zones:
					first_hit = minf(first_hit, z.wait + z.t)
					if z.kind == "clapper":
						assert(Sim.SWING_RANGE + z.w * 0.5 + 0.1 < minf(Sim.HALF + Sim.BODY, -Sim.LEFT - Sim.BODY))
				assert(is_equal_approx(first_hit, s.boss_wind))
		s.zones.clear()
		s.boss_t = 0
		var resumed := Sim.new()
		assert(resumed.restore(bytes_to_var(var_to_bytes(s.checkpoint()))))
		for j in 180:
			s.step(1.0/60)
			resumed.step(1.0/60)
		assert(s.mhp == resumed.mhp and s.rng.state == resumed.rng.state and s.hp == resumed.hp)
	print("PASS effects, exile, hits and boss checkpoints")
	quit()
