extends SceneTree
## Exercise all keeper rigs after a sustained turn and a burst of recoil.
func _init() -> void:
	run.call_deferred()


func run() -> void:
	for who in DB.keepers:
		for fps in [60, 30, 20, 15, 12, 10]:
			var keeper := Keeper.new()
			root.add_child(keeper)
			keeper.setup("bellkeeper" if who.id == "bell" else who.id, "gun_" + who.gun)
			for j in fps * 4:
				var turning: bool = j < fps
				keeper.position.x = 3.0 * minf(j / float(fps), 1.0)
				if turning: keeper.shot()
				keeper.tick(1.0 / fps, 3.6, 1.0 if turning else 0.0)
				if j < fps * 3: continue
				assert(absf(keeper._steer) < 0.001 and absf(keeper._steer_v) < 0.001)
				assert(keeper._sway.length() < 0.001 and keeper._kick.length() < 0.001)
				assert(keeper.muzzle().is_finite())
			keeper.home(true)
			for frame in fps: keeper.tick(1.0 / fps, 0.0, 0.0)
			# Sweep into the cheer, lower the gun, then interrupt a second cheer.
			for index in 4:
				var move := "cheer" if index % 2 == 0 else "home"
				var prev := keeper.muzzle()
				keeper._play(move)
				for frame in (fps if index != 2 else ceili(fps * 0.2)):
					keeper.tick(1.0 / fps, 0.0, 0.0)
					assert(keeper.muzzle().distance_to(prev) < 17.0 / fps)
					prev = keeper.muzzle()
			keeper.queue_free()
			await process_frame
	print("PASS keeper recovery at six frame rates")
	quit()
