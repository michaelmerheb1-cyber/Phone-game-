"""Makes the gray-block models at their final sizes, one GLB for each art sheet.

python3 tools/blender/blocks.py     (needs: pip install bpy)

Sizes: the Bellkeeper is 2.0 tall. Other heights come from docs/ART-LIST.md.
Front of a model faces +Z in Godot (toward the camera) for monsters, and -Z for the hero.

Crowd models are one mesh. The crowd shader moves them, so each corner stores:
  COLOR  = block color (alpha 0 = glows)
  UV2.x  = which part it is: 0 body, 1 left arm, 2 right arm, 3 left leg, 4 right leg, 5 head, 6 flame
  UV2.y  = height of the point that part swings from
A finished model that keeps the same file name and the same UV2 drops straight in.
"""
import bpy, math, os, sys
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../game/models")
H = 2.0
BODY, ARM_L, ARM_R, LEG_L, LEG_R, HEAD, FLAME = range(7)


def hexc(s, a=1.0):
    s = s.lstrip("#")
    c = [int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [*(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c), a]


def wipe():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def put(kind, loc, size, color, part=BODY, pivot=0.0, glow=False, rot=(0, 0, 0), seg=10, bevel=0.0, taper=None):
    """Adds one simple shape. loc and size are x (right), y (toward the front), z (up)."""
    if kind == "ball":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(5, seg * 2 // 3), radius=.5, location=loc)
    elif kind == "box":
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    elif kind == "tube":
        bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=.5, depth=1, location=loc)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=.5, radius2=(taper or 0) * .5, depth=1, location=loc)
    o = bpy.context.object
    o.scale = size
    o.rotation_euler = [math.radians(r) for r in rot]
    if bevel:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        m = o.modifiers.new("b", "BEVEL"); m.width = bevel; m.segments = 1
        bpy.ops.object.modifier_apply(modifier="b")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if kind != "box": bpy.ops.object.shade_smooth()
    me = o.data
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    a, b = me.uv_layers.new(name="UVMap"), me.uv_layers.new(name="Part")
    col = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    c = hexc(color, 0.0 if glow else 1.0)
    for l in me.loops:
        a.data[l.index].uv = (0, 0)
        b.data[l.index].uv = (part, 1.0 - pivot)     # glTF flips V
        col.data[l.index].color = c
    me.color_attributes.render_color_index = 0
    return o


def join(name, origin=None):
    os_ = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.get("done")]
    bpy.ops.object.select_all(action="DESELECT")
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]
    if len(os_) > 1: bpy.ops.object.join()
    o = bpy.context.object
    o.name = o.data.name = name
    if origin:
        bpy.context.scene.cursor.location = origin
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    o["done"] = 1
    m = bpy.data.materials.get("block") or bpy.data.materials.new("block")
    o.data.materials.clear(); o.data.materials.append(m)
    return o


def save(name):
    path = os.path.join(OUT, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=True, export_active_vertex_color_when_no_material=True, export_apply=True, export_animations=False)
    print(name, sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.context.scene.objects if o.type == "MESH"), "triangles")


# Blender: +Y is away. glTF turns -Y into +Z, so a monster's front is -Y and the hero's front is +Y.
def F(y): return -y


def cinderling():
    wipe(); h = .45 * H; coal, hot = "#6a4f58", "#ff8a1e"
    put("ball", (0, 0, h * .62), (h * .62, h * .6, h * .6), coal, HEAD, h * .4, seg=10)
    put("ball", (0, 0, h * .27), (h * .5, h * .42, h * .42), coal, BODY, seg=8)
    for s, p in ((-1, ARM_L), (1, ARM_R)): put("ball", (s * h * .33, 0, h * .3), (h * .18, h * .2, h * .3), coal, p, h * .42, seg=6)
    for s, p in ((-1, LEG_L), (1, LEG_R)): put("ball", (s * h * .13, F(h * .02), h * .06), (h * .18, h * .24, h * .16), coal, p, h * .16, seg=6)
    for s in (-1, 1): put("ball", (s * h * .13, F(h * .275), h * .64), (h * .12, h * .06, h * .15), "#ffd23a", HEAD, h * .4, True, seg=6)
    put("box", (0, F(h * .2), h * .27), (h * .3, h * .04, h * .05), hot, BODY, 0, True, rot=(0, 25, 0))
    put("cone", (0, 0, h * 1.12), (h * .26, h * .26, h * .46), "#ffa726", FLAME, h * .9, True, seg=6)
    join("mesh"); save("04-cinderling")


def censer():
    wipe(); h = 1.2 * H; wax, dark = "#cbb894", "#6d5a48"
    put("cone", (0, 0, h * .36), (h * .4, h * .36, h * .72), wax, BODY, seg=9, taper=.45)
    put("ball", (0, 0, h * .82), (h * .27, h * .28, h * .34), wax, HEAD, h * .68, seg=9)
    put("ball", (0, F(h * .09), h * .8), (h * .17, h * .16, h * .22), "#1a1010", HEAD, h * .68, seg=7)
    for s, p in ((-1, ARM_L), (1, ARM_R)): put("tube", (s * h * .18, F(h * .06), h * .56), (h * .09, h * .09, h * .28), wax, p, h * .68, rot=(25, 0, 0), seg=6)
    put("box", (h * .2, F(h * .17), h * .34), (h * .02, h * .02, h * .24), dark, ARM_R, h * .68)
    put("tube", (h * .2, F(h * .17), h * .18), (h * .17, h * .17, h * .18), dark, ARM_R, h * .68, seg=6)
    put("ball", (h * .2, F(h * .2), h * .18), (h * .15, h * .15, h * .15), "#7dff9a", ARM_R, h * .68, True, seg=6)
    join("mesh"); save("05-censer")


def ramhorn():
    wipe(); h = .9 * H; iron, plate = "#5d5250", "#a08a78"
    put("ball", (0, F(-h * .1), h * .5), (h * .72, h * 1.05, h * .66), iron, BODY, seg=10)
    put("ball", (0, F(h * .46), h * .5), (h * .66, h * .3, h * .62), plate, HEAD, h * .5, seg=9)
    for s in (-1, 1):
        put("ball", (s * h * .36, F(h * .44), h * .56), (h * .22, h * .3, h * .42), plate, HEAD, h * .5, seg=7)
        put("ball", (s * h * .15, F(h * .62), h * .58), (h * .1, h * .06, h * .08), "#ff5a1e", HEAD, h * .5, True, seg=6)
    for s, p in ((-1, LEG_L), (1, LEG_R)):
        put("tube", (s * h * .24, F(h * .22), h * .13), (h * .18, h * .18, h * .28), iron, p, h * .28, seg=6)
        put("tube", (-s * h * .24, F(-h * .4), h * .13), (h * .18, h * .18, h * .28), iron, p, h * .28, seg=6)
    join("mesh"); save("06-ramhorn")


def powderback():
    wipe(); h = 1.7 * H; wax, wood = "#c9a27a", "#6b4326"
    put("ball", (0, 0, h * .42), (h * .62, h * .56, h * .6), wax, BODY, seg=11)
    put("ball", (0, F(h * .1), h * .76), (h * .32, h * .3, h * .28), wax, HEAD, h * .64, seg=9)
    for s in (-1, 1): put("ball", (s * h * .07, F(h * .24), h * .77), (h * .06, h * .04, h * .06), "#ffd23a", HEAD, h * .64, True, seg=6)
    for s, p in ((-1, ARM_L), (1, ARM_R)): put("ball", (s * h * .36, F(h * .03), h * .4), (h * .2, h * .22, h * .44), wax, p, h * .58, seg=7)
    for s, p in ((-1, LEG_L), (1, LEG_R)): put("tube", (s * h * .16, 0, h * .08), (h * .2, h * .22, h * .18), wax, p, h * .18, seg=7)
    for s in (-1, 1): put("tube", (s * h * .16, F(-h * .2), h * .74), (h * .22, h * .22, h * .32), wood, BODY, seg=8, rot=(0, s * 12, 0))
    put("cone", (0, F(-h * .2), h * .98), (h * .08, h * .08, h * .16), "#ffb02a", FLAME, h * .9, True, seg=6)
    join("mesh"); save("07-powderback")


def doorman():
    wipe(); h = .9 * H; wax, wood, iron = "#cbb894", "#7a4c2a", "#4b4746"
    put("ball", (0, 0, h * .4), (h * .5, h * .42, h * .6), wax, BODY, seg=8)
    put("ball", (0, 0, h * .78), (h * .36, h * .34, h * .34), wax, HEAD, h * .62, seg=8)
    for s, p in ((-1, LEG_L), (1, LEG_R)): put("ball", (s * h * .14, 0, h * .07), (h * .2, h * .26, h * .18), wax, p, h * .18, seg=6)
    put("box", (0, F(h * .32), h * .52), (h * .72, h * .09, h * .98), wood, ARM_L, h * .5, bevel=.03)
    for z in (.2, .84): put("box", (0, F(h * .37), h * z), (h * .74, h * .04, h * .08), iron, ARM_L, h * .5)
    put("box", (0, F(h * .37), h * .64), (h * .3, h * .03, h * .14), "#120a0a", ARM_L, h * .5)
    for s in (-1, 1): put("ball", (s * h * .07, F(h * .395), h * .64), (h * .07, h * .03, h * .07), "#ffd23a", ARM_L, h * .5, True, seg=6)
    join("mesh"); save("08-doorman")


def raiser():
    wipe(); h = 1.3 * H; coat, skin = "#514238", "#bfae93"
    put("cone", (0, 0, h * .36), (h * .42, h * .36, h * .72), coat, BODY, seg=9, taper=.5)
    put("ball", (0, F(h * .1), h * .78), (h * .26, h * .26, h * .26), skin, HEAD, h * .66, seg=8)
    for s in (-1, 1): put("ball", (s * h * .05, F(h * .22), h * .79), (h * .05, h * .03, h * .05), "#7dff7a", HEAD, h * .66, True, seg=6)
    for i in range(6):
        a = i * 1.05 - 2.6
        put("tube", (math.cos(a) * h * .17, F(-math.sin(a) * h * .15), h * (.3 + .1 * (i % 3))), (h * .05, h * .05, h * .1), "#e8dcc0", BODY, seg=5)
    put("tube", (h * .27, F(h * .1), h * .6), (h * .035, h * .035, h * 1.2), "#7a5a34", ARM_R, h * .6, seg=5)
    put("ball", (h * .24, F(h * .08), h * .56), (h * .12, h * .12, h * .14), skin, ARM_R, h * .6, seg=6)
    put("cone", (h * .27, F(h * .1), h * 1.28), (h * .11, h * .11, h * .2), "#5dff6a", ARM_R, h * .6, True, seg=6)
    join("mesh"); save("09-raiser")


def hero():
    """Parts are separate meshes so the game can move them. Front is +Y (up the hall)."""
    wipe(); h = H; br, coat, boot, br2 = "#a8733c", "#34324f", "#7a4f2c", "#8a5a2c"
    put("ball", (0, 0, h * .5), (h * .6, h * .5, h * .5), br, seg=12)
    put("cone", (0, 0, h * .27), (h * .62, h * .52, h * .26), coat, seg=12, taper=.8)
    for s in (-1, 1): put("ball", (s * h * .3, 0, h * .66), (h * .27, h * .3, h * .2), br, seg=9)
    join("body", (0, 0, h * .3))
    put("ball", (0, h * .03, h * .86), (h * .32, h * .34, h * .32), br, seg=12)
    put("box", (0, h * .02, h * .9), (h * .05, h * .35, h * .27), br2, bevel=.02)
    put("ball", (0, h * .18, h * .87), (h * .18, h * .08, h * .18), "#ffc23a", glow=True, seg=10)
    join("head", (0, 0, h * .74))
    put("cone", (0, -h * .27, h * .47), (h * .46, h * .46, h * .4), "#c08a44", seg=14, taper=.45, rot=(-10, 0, 0))
    put("ball", (0, -h * .31, h * .27), (h * .15, h * .15, h * .15), "#d8a04c", seg=8)
    put("box", (0, -h * .23, h * .7), (h * .16, h * .07, h * .12), br2, bevel=.02)
    join("bell", (0, -h * .2, h * .68))
    put("ball", (-h * .37, h * .02, h * .46), (h * .18, h * .2, h * .34), coat, seg=8)
    put("ball", (-h * .39, h * .1, h * .32), (h * .16, h * .18, h * .16), "#59382a", seg=7)
    join("arm", (-h * .34, 0, h * .62))
    put("ball", (h * .37, h * .04, h * .5), (h * .2, h * .24, h * .26), coat, seg=8)
    put("tube", (h * .4, h * .2, h * .44), (h * .26, h * .26, h * .3), br, rot=(90, 0, 0), seg=10)
    join("gun", (h * .36, 0, h * .6))
    for a in range(4):
        x, z = math.cos(a * math.pi / 2 + .78) * h * .068, math.sin(a * math.pi / 2 + .78) * h * .068
        put("tube", (h * .4 + x, h * .44, h * .44 + z), (h * .1, h * .1, h * .3), br2, rot=(90, 0, 0), seg=8)
    join("barrels", (h * .4, h * .3, h * .44))
    for s, n in ((-1, "leg_l"), (1, "leg_r")):
        put("ball", (s * h * .15, h * .02, h * .07), (h * .22, h * .32, h * .17), boot, seg=8)
        put("tube", (s * h * .15, 0, h * .16), (h * .18, h * .18, h * .16), boot, seg=8)
        join(n, (s * h * .15, 0, h * .24))
    save("02-bellkeeper")


def candlemaker():
    wipe(); h = 4 * H * .8; iron, apron, wax = "#4a3d3a", "#6e4426", "#e6cfa0"
    put("tube", (0, 0, h * .42), (h * .5, h * .5, h * .52), iron, seg=14)
    put("ball", (0, 0, h * .66), (h * .52, h * .52, h * .26), iron, seg=12)
    put("box", (0, F(h * .25), h * .36), (h * .34, h * .04, h * .4), apron, bevel=.05)
    put("box", (0, F(h * .25), h * .6), (h * .26, h * .04, h * .07), "#ff8a2a", glow=True)
    for s in (-1, 1): put("tube", (s * h * .14, 0, h * .09), (h * .15, h * .17, h * .2), iron, seg=9)
    join("body", (0, 0, 0))
    put("ball", (0, F(h * .08), h * .82), (h * .26, h * .25, h * .24), wax, seg=11)
    for s in (-1, 1): put("ball", (s * h * .055, F(h * .195), h * .83), (h * .05, h * .03, h * .06), "#ff7a1e", glow=True, seg=7)
    for i in range(7):
        a = i * math.tau / 7
        put("tube", (math.cos(a) * h * .1, F(h * .08) + math.sin(a) * h * .1, h * .95), (h * .035, h * .035, h * .1), "#f3e6c8", seg=6)
        put("cone", (math.cos(a) * h * .1, F(h * .08) + math.sin(a) * h * .1, h * 1.03), (h * .035, h * .035, h * .07), "#ffb02a", glow=True, seg=5)
    join("head", (0, 0, h * .72))
    put("ball", (-h * .34, F(h * .03), h * .5), (h * .15, h * .17, h * .4), iron, seg=8)
    join("arm_l", (-h * .3, 0, h * .66))
    put("ball", (h * .34, F(h * .03), h * .5), (h * .15, h * .17, h * .4), iron, seg=8)
    put("tube", (h * .36, F(h * .24), h * .34), (h * .035, h * .035, h * .5), "#7a5a34", rot=(70, 0, 0), seg=6)
    put("ball", (h * .36, F(h * .5), h * .27), (h * .24, h * .24, h * .16), "#2f2826", seg=9)
    put("ball", (h * .36, F(h * .5), h * .31), (h * .2, h * .2, h * .1), "#ffa52e", glow=True, seg=8)
    join("arm_r", (h * .3, 0, h * .66))
    save("11-candlemaker")


def hall():
    """One bay, 6 long. The game repeats it down the hall and tints it for each hall."""
    wipe(); L, W, T = 6.0, 4.55, 14.0
    a, b, c = "#b8b0a8", "#8f8780", "#a09890"
    n = 0
    for r in range(4):
        for q in range(5):
            n += 1
            put("box", (-W + (q + .5) * 2 * W / 5 + (.45 if r % 2 else -.45), -L / 2 + (r + .5) * L / 4, -.1), (2 * W / 5 - .07, L / 4 - .07, .2), [a, b, c][(n * 7 + r) % 3])
    put("box", (0, 0, -.16), (2 * W, L, .16), "#57504c")
    join("floor", (0, 0, 0))
    for s in (-1, 1):
        for r in range(9):
            for q in range(3):
                n += 1
                off = (r % 2) * 1.0
                y = -L / 2 + (q + .5) * 2 + off
                if y > L / 2: y -= L
                put("box", (s * (W + .3), y, (r + .5) * 1.5), (.6, 1.94, 1.44), [a, b, c][(n * 5 + q) % 3])
        put("box", (s * (W + .1), -L / 2, T / 2), (.9, 1.0, T), b, bevel=.08)
        put("box", (s * (W - .05), -L / 2, .35), (1.2, 1.3, .7), a, bevel=.08)
        put("box", (s * (W - .05), -L / 2, T * .84), (1.2, 1.3, .5), a, bevel=.08)
    join("walls", (0, 0, 0))
    for i in range(9):
        t = math.pi * i / 8
        put("box", (-math.cos(t) * (W - .1), -L / 2, T * .84 + math.sin(t) * 2.2), (1.0, .9, 1.0), b, rot=(0, math.degrees(t) - 90, 0), bevel=.06)
    join("arch", (0, 0, 0))
    for s in (-1, 1):
        put("box", (s * (W - .35), -L / 2, 1.0), (.8, .8, .7), b, bevel=.06)
        put("tube", (s * (W - .35), -L / 2, 1.65), (.45, .45, .7), "#efe2c4", seg=8)
        put("cone", (s * (W - .35), -L / 2, 2.35), (.24, .24, .7), "#ffc24a", glow=True, seg=6)
    join("lights", (0, 0, 0))
    save("10-ember-crypt")


def gates():
    wipe()
    put("box", (0, 0, 1.75), (3.5, .06, 2.6), "#ffffff", bevel=.02)
    put("box", (0, 0, 3.12), (3.8, .16, .16), "#b07a3a")
    join("banner")
    put("tube", (0, 0, 1.7), (.3, .3, 3.4), "#b07a3a", seg=8)
    put("ball", (0, 0, 3.5), (.46, .46, .46), "#d8a04c", seg=8)
    join("post")
    save("gates")


def pickups():
    wipe()
    put("ball", (0, 0, 0), (.42, .3, .56), "#ffffff", glow=True, seg=5); join("gem")
    put("tube", (0, 0, 0), (.44, .44, .12), "#aab2c0", rot=(90, 0, 0), seg=10); join("seal")
    put("ball", (0, 0, 0), (.3, .3, .3), "#ff7a1e", glow=True, seg=6); join("ember")
    save("pickups")


if __name__ == "__main__":
    only = sys.argv[1:]
    for f in (cinderling, censer, ramhorn, powderback, doorman, raiser, hero, candlemaker, hall, gates, pickups):
        if not only or f.__name__ in only: f()
