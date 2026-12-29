extends SceneTree
## How full the hall is, every 10 seconds of the first hall, average of 6 runs. godot --headless --path game -s tests/pace.gd
func _init() -> void:
	var no := 1
	var id := "crypt"
	for s in OS.get_cmdline_user_args():
		if s.begins_with("no="): no = int(s.substr(3))
		if s.begins_with("hall="): id = s.substr(5)
	for s in OS.get_cmdline_user_args():
		var q := s.split("=")
		match q[0]:
			"stampede": Sim.STAMPEDE = float(q[1])
			"press": Sim.PRESS = float(q[1])
			"stand": Sim.STAND = float(q[1])
			"ramp": Sim.RAMP = float(q[1])
	var see := []; var kill := []; var dps := []; var hit := []; var loss := []; var front := []; var near := []
	for i in 24: see.append(0.0); kill.append(0.0); dps.append(0.0); hit.append(0); loss.append(0.0); front.append(0.0); near.append(0.0)
	for sd in 6:
		var g := Sim.new(sd + 1)
		if no > 1: g.hall_no = no; g.start_hall(id)
		var k := 0; var hp := g.hp
		for i in 24 * 600:
			if i % 6 == 0: Bot.steer(g)
			g.step(1.0 / 60.0); g.events.clear()
			if g.phase == "dead": g.revive()
			if not g.phase in ["walk", "rush", "boss"]: break
			var b := i / 600
			if g.hp < hp: loss[b] += hp - g.hp
			hp = g.hp
			if i % 30 == 0:
				hit[b] += 1
				var fr := -45.0
				for j in g.n:
					if g.mz[j] < 1.0: fr = maxf(fr, g.mz[j]); near[b] += 1.0 if g.mz[j] > -12.0 else 0.0
					if g.mz[j] < 1.0 and g.mz[j] > -45.0: see[b] += 1
				front[b] += fr
				dps[b] += g.shot_damage() * g.fire_rate() * g.strands()
			kill[b] += g.kills - k; k = g.kills
	print("sec  in sight  kills  dps  health lost  nearest  within 12")
	for b in 24:
		if hit[b]: print("%3d  %5.1f  %5.1f  %6d  %5d  %6.1f  %5.1f" % [b * 10, see[b] / hit[b], kill[b] / 6.0, dps[b] / hit[b], loss[b] / 6.0, front[b] / hit[b], near[b] / hit[b]])
	quit()
