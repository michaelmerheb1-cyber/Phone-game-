extends SceneTree
## Does the gun shoot straight? Steers hard left and right for ten seconds and follows every shot as it is drawn:
## how far from the barrel it appears, and how far off the straight line up the hall from there it is after 20 meters.
## Only shots that are meant to fly straight count: the spread of the side barrels and of wild aim is a pick of the player.
## godot --headless --path game -s tests/straight.gd            ends with 1 if any shot is more than 5 cm off
const WHAT := ["", "speed", "drill", "ahead", "bore", "loaded", "cannon", "halo", "burn", "hot", "arc", "marks", "glass", "rot", "triple", "side", "heavy", "crank", "fourth"]
const MOST := 0.05


func _init() -> void: _go.call_deferred()


func _go() -> void:
	var main = load("res://main.tscn").instantiate()
	root.add_child(main)
	for i in 8: await process_frame
	main.set_process(false)
	var bad := 0
	print("%-22s %6s  %22s  %22s" % ["what", "shots", "from the barrel, cm", "off after 20 m, cm"] + "   gun turned, degrees")
	print("%-22s %6s  %10s %11s  %10s %11s" % ["", "", "middle", "worst", "middle", "worst"])
	var runs: Array = WHAT.map(func(q): return [q, ""])
	for k in DB.keeper: for q in ["", "drill", "heavy"]: runs.append([q, k])      # every keeper, with his own body and gun
	for one in runs:
		var what: String = one[0]
		main.save.runs = 9
		if one[1] != "": main.save.keeper = one[1]
		main._start()
		var g: Sim = main.sim
		var v: HallView = main.view
		if what != "" and DB.rune.has(what): g.add_rune(what, 1)
		g.calc()
		v.look_at_build()
		var t := 0.0
		var known := {}
		var turn := 0.0      # how far the gun itself points to the side, degrees
		var start := []
		var end := []
		while t < 11.0:
			g.gates.clear()
			g.n = 0
			g.hp = g.S.hp
			g.tx = 3.0 * signf(sin(t * TAU / 1.3))      # from wall to wall, as fast as he goes
			g.step(1.0 / 60.0)
			t += 1.0 / 60.0
			if int(t * 60.0) % 50 == 0: v.hero.hurt()      # he is hit and rings the bell all the while
			if int(t * 60.0) % 170 == 90: v.hero.ring()
			v.draw(1.0 / 60.0, t * 2.0)
			var f: Vector3 = v.hero.skel.global_basis * v.hero.skel.get_bone_global_pose(v.hero._ci.gun).basis.z
			turn = maxf(turn, absf(rad_to_deg(atan2(f.x, -f.z))))
			g.events.clear()
			if t < 1.0: continue
			var out := -1
			for i in g.sn:
				if g.sw[i] <= 0.0: continue      # not drawn: another dash stands for it
				out += 1
				if absf(g.svx[i]) > 0.02: continue
				var x: float = v._sbuf[out * 16 + 3]
				var z: float = g.sz[i]
				var id := "%d %d" % [roundi((z + g.S.shot_v * t) * 50.0), roundi(g.sx[i] * 500.0)]
				if not known.has(id):
					if z < -1.0 - g.S.shot_v / 60.0: continue      # not a new one
					known[id] = x
					var by := x - v._barrel.x
					if g.strands() > 1.5: by -= clampf(roundf(by / 0.2), -2.0, 2.0) * 0.2      # two lines side by side, 20 cm left and right of the barrel: made that way
					start.append(absf(by) if g.sln[i] == 0.0 else 0.0)      # the lanes of the side barrels start beside the gun, that is their place
				elif z < -19.5 and known[id] < 90.0:
					end.append(absf(x - known[id]))
					known[id] = 99.0
		start.sort(); end.sort()
		if start.is_empty() or end.is_empty(): print("%-22s no straight shots" % what); continue
		var worst := maxf(start[-1], end[-1])
		if turn > 2.0: worst = 9.0
		if worst > MOST: bad += 1
		print("%-22s %6d  %10.1f %11.1f  %10.1f %11.1f  %8.1f%s" % [(what if what != "" else "plain gun") + ("" if one[1] == "" else ", " + one[1]), start.size(), start[start.size() / 2] * 100.0, start[-1] * 100.0, end[end.size() / 2] * 100.0, end[-1] * 100.0, turn, "   OFF" if worst > MOST else ""])
	print("ALL STRAIGHT" if bad == 0 else "%d OFF" % bad)
	quit(1 if bad else 0)
