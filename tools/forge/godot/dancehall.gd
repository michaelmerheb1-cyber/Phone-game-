extends SceneTree
## The dance from the game's own camera, a full hall of one or more kinds. -- out= kinds=a,b hall=crypt no=1 move=1 beats=0,0.5,1 seed=3
const HALLS := {"crypt": 1}
var a := {"out": "/tmp/dh_", "kinds": "cinderling", "hall": "crypt", "no": "1", "moves": "1", "beats": "0,0.25,0.5,0.75,1,1.25,1.5,1.75", "size": "390x844", "gap": "2.4", "first": "-7", "hot": "1"}
func _init() -> void:
	for s in OS.get_cmdline_user_args():
		var q := s.split("=", true, 1)
		a[q[0]] = q[1]
	var z: PackedStringArray = a.size.split("x")
	DisplayServer.window_set_size(Vector2i(int(z[0]), int(z[1])))
	_go.call_deferred()
func _go() -> void:
	var g := Sim.new(3)
	g.hall_no = int(a.no)
	g.start_hall(a.hall)
	var v := HallView.new()
	root.add_child(v)
	v.watch(g)
	v.enter_hall()
	v.fit(Vector2(root.size))
	g.plan = []
	while g.n > 0: g.n -= 1
	g.gates.clear()
	var ks: PackedStringArray = a.kinds.split(",")
	var j := 0
	for r in 11:
		for c in 4:
			if r % 2 == 1 and c == 3: continue
			var i := g.spawn(DB.kind[ks[j % ks.size()]], -2.7 + 1.8 * c + (0.9 if r % 2 == 1 else 0.0), float(a.first) - r * float(a.gap))
			if i >= 0: g.ms[i] = Sim.S_WALK
			j += 1
	g.hot = float(a.hot)
	if a.has("rush"):      # the red light of the last stretch
		g.phase = "rush"
		for k in 90: v.draw(0.033, 16.0)
	var n := 0
	for m in a.moves.split(","):
		for b in a.beats.split(","):
			g.events.clear()
			for k in 3:
				v.draw(0.016, 16.0 * int(m) + float(b))
				await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s%03d.png" % [a.out, n])
			n += 1
	quit()
