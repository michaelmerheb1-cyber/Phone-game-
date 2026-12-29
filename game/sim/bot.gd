class_name Bot
## A simple computer player. skill 0 wanders, 1 plays sensibly.

const WORTH := {"side": 9, "crank": 8, "heavy": 9, "arc": 9, "drill": 7, "triple": 8, "bore": 7, "fourth": 7, "ahead": 6, "big": 4, "echo": 9, "burn": 8}


static func steer(g: Sim, skill := 1.0) -> void:
	if skill <= 0.0:
		g.tx = sin(g.time * 1.3) * Sim.HALF * 0.9
		return
	# get out of a marked lane
	var danger := false
	for z in g.zones:
		if z.wait < 0.2 and z.t > 0.0 and absf(g.x - z.x) < z.w * 0.5 + 0.25: danger = true
	if danger:
		var best_x := g.x
		var best_v := -99.0
		var p := -Sim.HALF
		while p <= Sim.HALF:
			var v := -absf(p - g.x) * 0.15
			for z in g.zones:
				if z.t > 0.0 and z.wait < 0.5: v += minf(0.0, absf(p - z.x) - z.w * 0.5 - 0.3) * 4.0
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
	# stand where the best targets are, step around what would hurt too much
	var best := g.x
	var score := -1e9
	var p := -Sim.HALF
	var bite: float = g.hp * 0.09 + g.armor()
	while p <= Sim.HALF:
		var v := -absf(p - g.x) * 0.5
		for i in g.n:
			var z := g.mz[i]
			if z < -26.0 or z > 0.5: continue
			var dx := absf(g.mx[i] - p)
			if dx < 0.5: v += 0.4 + (2.5 if g.mk[i] in [1, 2, 3] else 0.0) + (3.0 if i == g.boss else 0.0)
			if z > -4.5 and dx < g.mr[i] + 0.8 and g.mhp[i] > bite: v -= 3.0 + g.mhp[i] / g.S.hp * 40.0
		if v > score:
			score = v
			best = p
		p += 0.45
	g.tx = best


static func _worth(g: Sim, gate: Dictionary, o) -> float:
	if gate.kind == "surge": return o.m * o.s
	if gate.kind == "gem": return {"damage": 5, "rate": 5, "armor": 3, "healing": 2, "charge": 1}.get(o, 1)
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
