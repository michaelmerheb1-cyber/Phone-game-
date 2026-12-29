extends SceneTree
## godot -s studio.gd -- models=a,b out=dir shots=f,b,g clip=run frames=24 size=600x600 look=studio|hall
var a := {"models": "bellkeeper", "dir": "/root/w/forge/out", "out": "/root/w/tmp/st", "views": "0:0,90:0,180:0", "clip": "", "frames": "1", "size": "560x620", "look": "studio", "h": "1.0", "fit": "2.35", "at": "", "fov": "20", "play": "loop", "attach": "", "bg": "616161", "relief": "1"}
var figs: Array = []
func _init() -> void:
	for s in OS.get_cmdline_user_args():
		var q := s.split("=", true, 1)
		a[q[0]] = q[1]
	_go.call_deferred()

static func tex(p: String) -> ImageTexture:
	var i := Image.load_from_file(p)
	i.generate_mipmaps()
	return ImageTexture.create_from_image(i)

func figure(name: String) -> Node3D:
	var d := GLTFDocument.new()
	var s := GLTFState.new()
	d.append_from_file("%s/%s.glb" % [a.dir, name], s, 0, a.dir)
	var n: Node3D = d.generate_scene(s, 60.0)
	var m := ShaderMaterial.new()
	m.shader = load("res://view/figure.gdshader")
	m.set_shader_parameter("skin", tex("%s/%s.png" % [a.dir, name]))
	m.set_shader_parameter("detail", tex("%s/%s_n.png" % [a.dir, name]))
	n.set_meta("x", 1)
	m.set_shader_parameter("studio", 1.0 if a.look == "studio" else 0.0)
	m.set_shader_parameter("relief", float(a.relief))
	for q in n.find_children("*", "MeshInstance3D", true, false): (q as MeshInstance3D).material_override = m
	n.set_meta("mat", m)
	return n

func _go() -> void:
	var z: PackedStringArray = a.size.split("x")
	DisplayServer.window_set_size(Vector2i(int(z[0]), int(z[1])))
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(a.bg)
	root.add_child(env)
	var R := RenderingServer
	if a.look != "studio":
		R.global_shader_parameter_set("lit", 0.6)
		R.global_shader_parameter_set("hero_at", Vector4(0, 0, 0, 0.62))
		R.global_shader_parameter_set("hall_light", Color("#ff9a44"))
		R.global_shader_parameter_set("hall_night", Color("#2b2c6b"))
	for n in a.models.split(","):
		var f := figure(n)
		root.add_child(f)
		figs.append(f)
	if figs.size() > 1 and a.attach != "":      # the gun rides on a bone
		var sk: Skeleton3D = figs[0].find_children("*", "Skeleton3D", true, false)[0]
		var b := BoneAttachment3D.new()
		sk.add_child(b)
		b.bone_name = a.attach
		figs[1].reparent(b, false)
		figs[1].scale = Vector3.ONE * float(a.get("gun", "1.42"))
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.fov = float(a.fov)
	cam.current = true
	var fit := float(a.fit)
	var c := Vector3(0, float(a.h), 0)
	if a.at != "":
		var v: PackedStringArray = a.at.split(",")
		c = Vector3(float(v[0]), float(v[1]), float(v[2]))
	var dist := fit * 0.5 / tan(deg_to_rad(cam.fov * 0.5))
	var players: Array = []
	for f in figs:
		var p: Array = f.find_children("*", "AnimationPlayer", true, false)
		if p.size() > 0: players.append(p[0])
	var clips: PackedStringArray = a.clip.split(",", false)
	if clips.is_empty(): clips = PackedStringArray([""])
	var views: PackedStringArray = a.views.split(",")
	var n := int(a.frames)
	for i in 3: await process_frame
	for cl in clips:
		for fr in n:
			for p in players:
				if cl != "" and p.has_animation(cl):
					p.play(cl); p.pause()
					var L: float = p.get_animation(cl).length
					p.seek(L * float(fr) / float(n if a.play == "loop" else maxi(1, n - 1)), true)
			for k in views.size():
				var y := deg_to_rad(float(views[k].split(":")[0]))
				var e := deg_to_rad(float(views[k].split(":")[1]))
				cam.position = c + Vector3(sin(y) * cos(e), sin(e), cos(y) * cos(e)) * dist
				cam.look_at(c)
				await process_frame
				await process_frame
				root.get_texture().get_image().save_png("%s_%s%d_%03d.png" % [a.out, cl, k, fr])
	quit()
