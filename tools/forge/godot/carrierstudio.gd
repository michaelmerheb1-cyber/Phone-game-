extends SceneTree
## Crowd models one at a time: godot -s crowdstudio.gd -- model=cinderling clip=walk frames=8 views=0:0,90:0 out=... look=studio|hall which=near|far
var a := {"model": "cinderling", "out": "/root/w/tmp/cs", "views": "0:0,90:0,180:0", "clip": "", "frames": "1", "size": "560x620", "look": "studio", "h": "0.62", "fit": "1.5", "fov": "20", "bg": "616161", "which": "near", "dir": "/root/w/forge/out", "x": "0"}
func _init() -> void:
	for s in OS.get_cmdline_user_args():
		var q := s.split("=", true, 1)
		a[q[0]] = q[1]
	_go.call_deferred()

func _go() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(a.bg)
	root.add_child(env)
	var R := RenderingServer
	var studio: bool = a.look == "studio"
	R.global_shader_parameter_set("lit", 1.0 if studio else 0.6)
	R.global_shader_parameter_set("hero_at", Vector4(0, 0, 0, 0.0 if studio else 0.62))
	R.global_shader_parameter_set("hall_light", Color(0.94, 0.94, 0.94) if studio else Color("#ff9a44"))
	R.global_shader_parameter_set("hall_night", Color(0.05, 0.05, 0.05) if studio else Color("#2b2c6b"))
	var m := Model.new(a.model)
	var i := Image.load_from_file("%s/%s%s.png" % [a.dir, a.model, "_far" if a.which == "far" else ""])
	i.generate_mipmaps()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = m.mesh[a.which]
	mm.instance_count = 1
	mm.set_instance_transform(0, Transform3D())
	mm.set_instance_color(0, Color(Color(a.get("tint", "ffffff")), 0.85))
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	var mat := ShaderMaterial.new()
	mat.shader = load("res://view/crowd_plain.gdshader" if studio else ("res://view/boss.gdshader" if a.look == "boss" else "res://view/crowd.gdshader"))
	if a.look == "boss":
		var gi := Image.load_from_file("%s/%s_gloss.png" % [a.dir, a.model])
		gi.generate_mipmaps()
		mat.set_shader_parameter("detail", ImageTexture.create_from_image(gi))
		mat.set_shader_parameter("edge", 0.55)
	mat.set_shader_parameter("bones", m.bones)
	mat.set_shader_parameter("dye", 1.0)
	mat.set_shader_parameter("tall", 2.4)
	mat.set_shader_parameter("skin", ImageTexture.create_from_image(i))
	mat.set_shader_parameter("calm", 1.0 if studio else 0.72)
	mat.set_shader_parameter("thin", 0.0 if studio else (0.22 if a.look == "boss" else 0.66))
	node.material_override = mat
	node.custom_aabb = AABB(Vector3(-30, -10, -70), Vector3(60, 40, 90))
	root.add_child(node)
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.fov = float(a.fov)
	cam.current = true
	var c := Vector3(float(a.x), float(a.h), 0)
	var dist := float(a.fit) * 0.5 / tan(deg_to_rad(cam.fov * 0.5))
	var clips: PackedStringArray = a.clip.split(",", false)
	if clips.is_empty(): clips = PackedStringArray(["rest"])
	var views: PackedStringArray = a.views.split(",")
	for k in 3: await process_frame
	if clips[0] == "rest":
		var im := Image.create_empty(m.head.bones.size() * 3, 1, false, Image.FORMAT_RGBAF)
		for b in m.head.bones.size():
			im.set_pixel(b * 3, 0, Color(1, 0, 0, 0)); im.set_pixel(b * 3 + 1, 0, Color(0, 1, 0, 0)); im.set_pixel(b * 3 + 2, 0, Color(0, 0, 1, 0))
		mat.set_shader_parameter("bones", ImageTexture.create_from_image(im))
		m.clip["rest"] = [0, 1, true, 1.0]
	for cl in clips:
		var q: Array = m.clip.get(cl, m.clip.values()[0])
		var n := int(a.frames)
		for fr in n:
			var f: float = float(fr) / float(n if q[2] else maxi(1, n - 1)) * (q[1] if q[2] else q[1] - 1)
			var f0: int = q[0] + int(f)
			var f1: int = q[0] + ((int(f) + 1) % int(q[1]) if q[2] else mini(int(f) + 1, q[1] - 1))
			mm.set_instance_custom_data(0, Color(f0, f1, 0, f - int(f)))
			for k in views.size():
				var y := deg_to_rad(float(views[k].split(":")[0]))
				var e := deg_to_rad(float(views[k].split(":")[1]))
				cam.position = c + Vector3(sin(y) * cos(e), sin(e), cos(y) * cos(e)) * dist
				cam.look_at(c)
				await process_frame
				await process_frame
				root.get_texture().get_image().save_png("%s_%s%d_%03d.png" % [a.out, cl, k, fr])
	quit()
