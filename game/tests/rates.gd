extends SceneTree
## Shots a second through the first hall over many runs. godot --headless --path game -s tests/rates.gd
func _init() -> void:
	var cols := [[], [], [], [], []]
	var dm := [[], [], [], [], []]
	for sd in 24:
		var g := Sim.new(sd + 1)
		var at := [8, 60, 110, 150, 195]
		var k := 0
		for i in 195 * 60 + 2:
			if i % 6 == 0: Bot.steer(g)
			g.step(1.0 / 60.0); g.events.clear()
			if g.phase == "dead": g.revive()
			if k < 5 and i == at[k] * 60: cols[k].append(g.S.firerate * g.S.get("strands_now", 1.0)); dm[k].append(g.S.damage); k += 1
	for k in 5:
		cols[k].sort(); dm[k].sort()
		print(["  8 s", " 60 s", "110 s", "150 s", "195 s"][k], "  shots/s low ", snappedf(cols[k][2], .1), " middle ", snappedf(cols[k][12], .1), " high ", snappedf(cols[k][21], .1), "   damage low ", int(dm[k][2]), " middle ", int(dm[k][12]), " high ", int(dm[k][21]))
	quit()
