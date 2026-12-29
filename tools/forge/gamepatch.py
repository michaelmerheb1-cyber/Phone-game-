"""Small changes my test copy of the game needs for the new models. The same ones are written out in MANIFEST.md for the game's own thread."""
import sys; p=sys.argv[1]; s=open(p).read()
def sub(a,b,what):
    global s
    if b in s: return
    if a not in s: print("not patched:",what); return
    s=s.replace(a,b)
sub('		mat.shader = preload("res://view/crowd.gdshader")\n		mat.set_shader_parameter("deep", float(model.head.get("deep", 0.25)))','''		var gloss := "res://textures/%s_gloss.png" % name      # metal, wax and ice that shine
		mat.shader = preload("res://view/boss.gdshader") if ResourceLoader.exists(gloss) else preload("res://view/crowd.gdshader")
		if ResourceLoader.exists(gloss): mat.set_shader_parameter("detail", load(gloss))
		mat.set_shader_parameter("deep", float(model.head.get("deep", 0.25)))''',"shine")
sub('		if into >= 1.0: id = move\n','		if into >= 1.0: id = move\n		if clips.has("mend") and not one and sim.mstun[i] <= 0.0:      # the thin gardener waters its brother\n			id = "mend"; into = 0.0\n',"mend")
open(p,'w').write(s)
