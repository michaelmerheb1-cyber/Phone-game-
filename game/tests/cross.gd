extends SceneTree
## How late can he still change sides before a banner? godot --headless --path game -s tests/cross.gd
func _init() -> void:
	for who in DB.keeper:
		for rune in ["", "heavy", "triple", "grudge"]:
			var g := Sim.new(1)
			g.keeper = who
			g.perks = {"keeper": DB.keeper[who].mods}
			if rune != "": g.runes = {rune: 3}
			g.calc()
			var worst := 0
			for start in [-Sim.HALF, -1.6]:
				g.x = start
				g._vx = 0.0
				g.tx = 1.6
				var k := 0
				while g.x <= 0.05 and k < 300:
					g._hero(1.0 / 60.0)
					k += 1
				worst = maxi(worst, k)
			print("%-9s %-7s top speed %.1f m/s: from the far wall over the middle in %.2f s" % [who, rune, g.S.steer, worst / 60.0])
	quit()
