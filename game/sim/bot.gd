class_name Bot
## A simple computer player. skill 0 wanders, 1 plays sensibly.

const WORTH := {"side": 7, "crank": 7, "heavy": 9, "arc": 7, "drill": 10, "triple": 8, "bore": 8, "fourth": 9, "ahead": 7, "big": 6, "echo": 9, "burn": 6, "marks": 8, "shadow": 7, "light": 6, "moth": 5}


static func steer(g: Sim, skill := 1.0) -> void:
	# a sensible player rings when the crowd is close, mostly on the beat
	if skill > 0.0 and g.bell >= 1.0:
		var near := 0
		for i in g.n:
			if g.mz[i] > -8.0: near += 1
		if (near >= 5 or (g.boss_wind > 0.0 and g.boss_guard <= 0) or (g.gust_t > 0.0 and g.gust_t < 4.4)) and (g.off_beat() < 0.15 if g.mseed[0] < skill * 0.9 else true): g.ring()
	if skill <= 0.0:
		g.tx = sin(g.time * 1.3) * Sim.HALF * 0.9
		return
	# half a player: looks away now and then, and only half reads the gates
	if skill < 1.0 and sin(g.time * 0.9 + g.mseed[1] * 6.0) > skill * 1.6 - 0.4: return
	# get out of a marked lane
	var danger := false
	for z in g.zones:
		if _bad(z, g.x): danger = true
	if danger:
		var best_x := g.x
		var best_v := -99.0
		var p := -Sim.HALF
		while p <= Sim.HALF:
			var v := -absf(p - g.x) * 0.15
			for z in g.zones:
				if not is_nan(z.x) and z.wait < 0.5: v += minf(0.0, absf(p - _there(z)) - z.w * 0.5 - 0.3) * (4.0 if z.t < 0.9 else 2.0)
			if v > best_v:
				best_v = v
				best_x = p
			p += 0.3
		g.tx = best_x
		return
	for gate in g.gates:
		if not gate.used and gate.z > -7.0:
			var l := _worth(g, gate, gate.l)
			var r := _worth(g, gate, gate.r)
			g.tx = clampf(g.x, -Sim.HALF, -0.6) if l >= r else clampf(g.x, 0.6, Sim.HALF)
			return
	# stand in front of what is worth shooting, and out of the way of what would hurt
	var best := g.x
	var score := -1e9
	var p := -Sim.HALF
	var arm := g.armor()
	while p <= Sim.HALF:
		var v := -absf(p - g.x) * 0.25
		for i in g.n:
			var z := g.mz[i]
			if z < -24.0 or z > 0.6: continue
			var dx := absf(g.mx[i] - p)
			if dx < 0.45: v += (0.5 + (2.5 if g.mk[i] in [1, 2, 3] else 0.0) + (4.0 if i == g.boss else 0.0)) * (1.0 + z / 30.0)
			if z > -7.0 and dx < g.mr[i] + 0.65:
				# what is left of it by the time it gets here, if I keep shooting it
				var left: float = g.mhp[i] + g.mshield[i] - g.S.damage * g.S.firerate * maxf(0.0, -z) / 5.0
				if left > 0.0: v -= maxf(0.0, left - arm) / g.S.hp * 60.0 * (1.0 + (z + 7.0) / 7.0)
		if v > score:
			score = v
			best = p
		p += 0.4
	g.tx = best


static var RANDOM := false


static func _worth(g: Sim, gate: Dictionary, o) -> float:
	if RANDOM: return float(hash([gate.at, str(o)]) % 1000)
	if gate.kind == "surge" and Sim.suits(gate, o): return 200.0
	if gate.kind == "surge": return o.m * o.s if o.m > 0.0 else 62.0
	if gate.kind == "rune":
		var fit: float = 6.0 if gate.has("next") and o in Sim.GOOD[gate.next] else 0.0
		if not g.evolution_with(o).is_empty(): return 14.0 + fit
		return WORTH.get(o, 5) + g.runes.get(o, 0) + fit
	if gate.kind == "gem": return {"damage": 5, "rate": 5, "armor": 3, "healing": 2, "charge": 1, "wild_damage": 6, "wild_rate": 5.5, "wild_health": 3, "wild_bell": 2}.get(o, 1)
	return WORTH.get(o, 5) + g.runes.get(o, 0)


## Plays the screens between halls.
static func between(g: Sim) -> void:
	match g.phase:
		"spare": g.spare(false)
		"keep":
			var best := ""
			for id in g.runes:
				if best == "" or WORTH.get(id, 5) > WORTH.get(best, 5): best = id
			g.keep(best)
		"shop":
			for i in g.offers.size(): g.buy(i)
			g.leave_shop()
		"door": g.enter(g.doors[g.rng.randi() % g.doors.size()])


static func _there(z: Dictionary) -> float:
	return 2.3 * sin((z.age + 0.3) * 2.6) if z.kind == "clapper" and z.t <= 0.0 else z.x


static func _bad(z: Dictionary, at: float) -> bool:
	return z.wait < 0.2 and not is_nan(z.x) and (z.t > 0.0 or z.stay > 0.0) and absf(at - _there(z)) < z.w * 0.5 + 0.25
