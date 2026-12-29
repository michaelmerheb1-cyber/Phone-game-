"""Small changes my test copy of the game needs for the new models. The same ones are written out in MANIFEST.md for the game's own thread."""
import sys; p=sys.argv[1]; s=open(p).read()
if '"stride"' not in s: s=s.replace('(STRIDE * tall)','(float(c.model.head.get("stride", STRIDE)) * tall)')
a='mat.set_shader_parameter("deep", {1.8: 0.85, 3.4: 0.8, 2.6: 0.3, 2.4: 0.3}.get(tall, 0.0))'
if a in s: s=s.replace(a,'mat.set_shader_parameter("deep", float(model.head.get("deep", {1.8: 0.85, 3.4: 0.8, 2.6: 0.3, 2.4: 0.3}.get(tall, 0.0))))')
s=s.replace('boss.mat.set_shader_parameter("deep", 0.25)','boss.mat.set_shader_parameter("deep", float(boss.model.head.get("deep", 0.25)))')
o='''		clip = id
		frame = c[0] + a
		multimesh.set_instance_transform(0, at)
		multimesh.set_instance_custom_data(0, Color(c[0] + a, c[0] + b, clampf(hit, 0.0, 1.0) + state * 2.0, f - a))
'''
if o in s: s=s.replace(o,'''		if id != clip:      # one move melts into the next
			_from = frame
			_when = Time.get_ticks_msec()
		clip = id
		frame = c[0] + a
		multimesh.set_instance_transform(0, at)
		var k := (Time.get_ticks_msec() - _when) / 170.0
		if k < 1.0 and _from >= 0: multimesh.set_instance_custom_data(0, Color(_from, c[0] + (a if f - a < 0.5 else b), clampf(hit, 0.0, 1.0) + state * 2.0, smoothstep(0.0, 1.0, k)))
		else: multimesh.set_instance_custom_data(0, Color(c[0] + a, c[0] + b, clampf(hit, 0.0, 1.0) + state * 2.0, f - a))
''').replace('	func pose(id: String, q: float, at: Transform3D) -> void:','	var _from := -1\n	var _when := -1000\n\n	func pose(id: String, q: float, at: Transform3D) -> void:',1)
else: print("pose not patched")
open(p,'w').write(s)
