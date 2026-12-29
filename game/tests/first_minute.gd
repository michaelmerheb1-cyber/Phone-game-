extends SceneTree
func _init() -> void:
	for sd in [1,2,3,4,5,6]:
		var g := Sim.new(sd); var seen := 0.0; var k := 0; var mx := 0; var small := 0
		for i in 3600:
			if i % 6 == 0: Bot.steer(g)
			g.step(1.0/60.0); g.events.clear()
			if i % 30 == 0:
				var c := 0
				for j in g.n:
					if g.mz[j] < 1.0 and g.mz[j] > -45.0: c += 1
				seen += c; k += 1; mx = maxi(mx, c)
		print("seed ", sd, " in view avg ", snappedf(seen/k, .1), " most ", mx, " kills ", g.kills, " dmg ", g.S.damage, " rate ", snappedf(g.S.firerate, .1), " hp ", int(g.hp), "/", int(g.S.hp), " deck ", g.deck.size())
	quit()
