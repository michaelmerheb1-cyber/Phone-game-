extends SceneTree
## What makes up the fire rate, one seed. -- seed=8 till=110
func _init() -> void:
	var a := {"seed": "8", "till": "110", "hall": "crypt"}
	for s in OS.get_cmdline_user_args():
		var q := s.split("=")
		a[q[0]] = q[1]
	var g := Sim.new(int(a.seed))
	for i in int(a.till) * 60:
		if i % 5 == 0: Bot.steer(g)
		g.step(1.0 / 60.0); g.events.clear()
		if g.phase == "dead": g.revive()
		if i % 600 == 0: print("%3d s  gun %.1f  now %.1f  flare %.1f  banners %d  weight %d  runes %s gems %s evolved %s" % [i / 60, g.S.firerate, g.fire_rate(), g.flare_on, g.banners, int(g.S.get("weight", 0)), g.runes, g.gems, g.evolved.keys()])
	quit()
