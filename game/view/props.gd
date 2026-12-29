class_name Props
## Heavy things that come down in the boss fights, built from turned shapes with the color painted on the points.
## Alpha of the color says how much a point glows. One size: about 1 high and 1 wide, middle at 0.
var v := PackedVector3Array()
var n := PackedVector3Array()
var c := PackedColorArray()


var facet := false      ## cut faces, for ice


## prof: [height, radius, color] from the bottom up. lump: how uneven, folds: how many folds go round
func turn(at: Transform3D, prof: Array, seg := 18, lump := 0.0, folds := 0, deep := 0.0) -> void:
	var ring := func(k: int, j: int) -> Vector3:
		var a := TAU * j / seg
		var r: float = prof[k][1]
		r *= 1.0 + lump * (sin(a * 2.0 + k * 1.7) * 0.6 + sin(a * 3.0 - k * 2.3) * 0.4) + (deep * (0.5 + 0.5 * cos(a * folds)) if folds > 0 else 0.0)
		return Vector3(cos(a) * r, prof[k][0], sin(a) * r)
	for k in prof.size() - 1:
		for j in seg:
			var p := [ring.call(k, j), ring.call(k, j + 1), ring.call(k + 1, j + 1), ring.call(k + 1, j)]
			var q := []
			for w in [[k, j], [k, j + 1], [k + 1, j + 1], [k + 1, j]]:
				var up: Vector3 = ring.call(mini(w[0] + 1, prof.size() - 1), w[1]) - ring.call(maxi(w[0] - 1, 0), w[1])
				var side: Vector3 = ring.call(w[0], w[1] + 1) - ring.call(w[0], w[1] - 1)
				var m := up.cross(side)
				if m.length() < 0.00001: m = Vector3(0, 1.0 if w[0] > 0 else -1.0, 0)
				q.append((at.basis * m).normalized())
			if facet:
				var one := ((p[2] - p[0]) as Vector3).cross(p[3] - p[1])
				if one.length() < 0.000001: one = q[0]
				one = (at.basis * one).normalized()
				if one.dot(q[0] + q[1] + q[2] + q[3]) < 0.0: one = -one
				q = [one, one, one, one]
			for t in [0, 1, 2, 0, 2, 3]:
				v.append(at * p[t]); n.append(q[t]); c.append(prof[k + (1 if t > 1 else 0)][2])


func done() -> ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_COLOR] = c
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m


static func at(p: Vector3, turned := Vector3.ZERO, k := 1.0) -> Transform3D:
	return Transform3D(Basis.from_euler(turned).scaled(Vector3.ONE * k), p)


static func make(what: String) -> ArrayMesh:
	var s := Props.new()
	match what:
		"sack":      # a sack of wages, tied with rope, so full that coins look out
			var hide := Color(0.62, 0.40, 0.20, 0.0)
			var dark := Color(0.34, 0.19, 0.09, 0.0)
			var gold := Color(1.0, 0.72, 0.16, 0.25)
			s.turn(at(Vector3.ZERO), [[-0.50, 0.0, dark], [-0.50, 0.26, dark], [-0.44, 0.42, hide.darkened(0.3)], [-0.22, 0.52, hide], [0.02, 0.48, hide.lightened(0.08)], [0.20, 0.32, hide], [0.30, 0.17, dark], [0.36, 0.17, dark], [0.46, 0.27, hide], [0.52, 0.30, hide.lightened(0.15)], [0.47, 0.20, dark], [0.40, 0.0, dark]], 26, 0.05, 7, 0.10)
			for q in 2: s.turn(at(Vector3(0, 0.31 + q * 0.05, 0)), [[-0.03, 0.20, Color("#7a5a2c00")], [0.0, 0.25, Color("#d8b06a00")], [0.03, 0.20, Color("#7a5a2c00")]], 14)
			for q in 6:
				var a := q * 1.05
				s.turn(at(Vector3(cos(a) * 0.13, 0.50 + 0.03 * (q % 3), sin(a) * 0.13), Vector3(0.9 * cos(a * 2.0), a, 0.7)), [[-0.025, 0.0, gold], [-0.025, 0.13, gold.darkened(0.3)], [0.025, 0.13, gold], [0.03, 0.10, gold.darkened(0.25)], [0.03, 0.0, gold.lightened(0.2)]], 12)
			s.turn(at(Vector3(0, -0.12, 0.50), Vector3(PI * 0.5 - 0.1, 0, 0)), [[0.0, 0.21, dark], [0.05, 0.21, gold], [0.06, 0.16, gold.darkened(0.35)], [0.05, 0.15, gold], [0.07, 0.0, gold.lightened(0.15)]], 18)      # his seal on the front
		"ice":      # a block torn out of the vault wall: a frosted boulder with crystals breaking out of it
			s.facet = true
			var deep_ := Color(0.16, 0.36, 0.72, 0.08)
			var blue := Color(0.34, 0.62, 0.95, 0.14)
			var pale := Color(0.74, 0.94, 1.0, 0.30)
			var snow := Color(0.94, 0.98, 1.0, 0.18)
			s.turn(at(Vector3(0, -0.18, 0), Vector3(0.1, 0.3, -0.12)), [[-0.40, 0.0, deep_], [-0.34, 0.24, deep_], [-0.20, 0.40, blue], [-0.16, 0.42, pale], [-0.12, 0.42, deep_], [0.02, 0.46, blue], [0.06, 0.45, snow], [0.10, 0.42, blue], [0.22, 0.32, pale], [0.27, 0.22, snow], [0.30, 0.0, snow]], 9, 0.13)
			for q in 17:
				var a := q * 2.4
				var ring := q % 3
				var out := 0.0 if q == 0 else 0.16 + 0.12 * ring
				var tall := 1.15 if q == 0 else 0.48 + 0.13 * ((q * 7) % 5)
				var fat := 0.20 if q == 0 else 0.075 + 0.028 * ((q * 5) % 4)
				var lean := 0.0 if q == 0 else 0.30 + 0.32 * ring
				var up := 0.12 if ring < 2 else -0.08
				var dim := deep_ if q % 2 == 0 else blue
				s.turn(at(Vector3(cos(a) * out, up, sin(a) * out), Vector3(sin(a) * lean, a * 0.7, -cos(a) * lean)), [[-0.30 * tall, fat * 0.7, dim], [0.02 * tall, fat * 1.02, dim], [0.05 * tall, fat * 1.06, pale], [0.08 * tall, fat * 1.0, dim], [0.30 * tall, fat * 0.92, blue], [0.33 * tall, fat * 0.95, pale], [0.36 * tall, fat * 0.86, blue], [0.50 * tall, fat * 0.62, pale], [0.66 * tall, 0.0, snow]], 6, 0.06)
		"roots":      # thorns that broke through the floor
			for q in 11:
				var a := q * 2.4
				var out := 0.10 + 0.045 * q
				var bark := Color(0.26, 0.17, 0.10, 0.0)
				var lean := 0.25 + 0.5 * out
				var base := at(Vector3(cos(a) * out, -0.5, sin(a) * out), Vector3(sin(a) * lean, 0, -cos(a) * lean))
				var tall := 0.95 - 0.05 * q
				s.turn(base, [[0.0, 0.12, bark.darkened(0.4)], [0.35 * tall, 0.085, bark], [0.7 * tall, 0.05, Color(0.30, 0.42, 0.12, 0)], [tall, 0.0, Color(0.80, 0.95, 0.35, 0.5)]], 7, 0.12)
				for w in 3: s.turn(base * at(Vector3(0, (0.25 + 0.2 * w) * tall, 0), Vector3(1.2, q + w * 2.1, 0)), [[0.0, 0.035, bark.lightened(0.1)], [0.17, 0.0, Color(0.95, 0.75, 0.45, 0.1)]], 5)
		"wax":      # the stump of a great candle, still burning
			var wax := Color(0.97, 0.80, 0.52, 0.12)
			var warm := Color(1.0, 0.56, 0.18, 0.45)
			s.turn(at(Vector3.ZERO), [[-0.50, 0.0, wax.darkened(0.45)], [-0.50, 0.40, wax.darkened(0.4)], [-0.36, 0.46, wax.darkened(0.2)], [0.05, 0.37, wax], [0.22, 0.40, wax.lightened(0.1)], [0.30, 0.38, warm], [0.24, 0.26, warm], [0.20, 0.0, warm.lightened(0.2)]], 24, 0.05)
			for q in 9:
				var a := q * 0.7
				var l := 0.24 + 0.13 * ((q * 5) % 4)
				s.turn(at(Vector3(cos(a) * 0.39, 0.26 - l * 0.5, sin(a) * 0.39)), [[-l * 0.55, 0.0, wax], [-l * 0.42, 0.075, wax.lightened(0.15)], [-l * 0.2, 0.06, wax], [l * 0.4, 0.05, wax], [l * 0.55, 0.0, warm]], 8)
			s.turn(at(Vector3(0, 0.30, 0)), [[-0.1, 0.03, Color(0.1, 0.05, 0.03, 0)], [0.1, 0.025, Color(0.2, 0.08, 0.03, 0.4)]], 6)
			s.turn(at(Vector3(0, 0.34, 0)), [[0.0, 0.0, Color(1.0, 0.35, 0.05, 1)], [0.10, 0.12, Color(1.0, 0.55, 0.08, 1)], [0.26, 0.09, Color(1.0, 0.80, 0.25, 1)], [0.50, 0.0, Color(1.0, 0.95, 0.6, 1)]], 10)
		"pot":      # a flower pot with something growing in it
			var clay := Color(0.74, 0.32, 0.17, 0.0)
			s.turn(at(Vector3.ZERO), [[-0.50, 0.0, clay.darkened(0.5)], [-0.50, 0.27, clay.darkened(0.4)], [0.02, 0.41, clay], [0.03, 0.49, clay.darkened(0.25)], [0.20, 0.51, clay.lightened(0.12)], [0.22, 0.45, clay.lightened(0.2)], [0.12, 0.42, clay.darkened(0.5)], [0.14, 0.0, Color(0.16, 0.09, 0.06, 0)]], 24, 0.015)
			for q in 9:
				var a := q * 2.4
				s.turn(at(Vector3(cos(a) * 0.17, 0.30, sin(a) * 0.17), Vector3(sin(a) * 0.8, 0, -cos(a) * 0.8)), [[-0.18, 0.02, Color(0.14, 0.30, 0.08, 0)], [0.05, 0.10, Color(0.24, 0.55, 0.12, 0)], [0.20, 0.08, Color(0.45, 0.78, 0.18, 0.1)], [0.36, 0.0, Color(0.75, 0.95, 0.35, 0.2)]], 6)
		"clapper":      # the tongue of the great bell on its rope
			var iron := Color(0.34, 0.36, 0.44, 0.0)
			var brass := Color(0.86, 0.58, 0.24, 0.05)
			s.turn(at(Vector3(0, -0.16, 0)), [[-0.42, 0.0, iron.darkened(0.3)], [-0.40, 0.14, iron.darkened(0.2)], [-0.30, 0.30, iron], [-0.12, 0.40, iron.lightened(0.12)], [0.06, 0.36, iron.lightened(0.05)], [0.20, 0.22, iron], [0.30, 0.13, iron.darkened(0.2)], [1.1, 0.08, iron.darkened(0.1)], [1.12, 0.0, iron]], 24)
			s.turn(at(Vector3(0, -0.28, 0)), [[-0.05, 0.38, brass.darkened(0.4)], [-0.03, 0.43, brass], [0.03, 0.43, brass.lightened(0.15)], [0.05, 0.38, brass.darkened(0.4)]], 24)
			s.turn(at(Vector3(0, 0.16, 0)), [[-0.05, 0.14, brass.darkened(0.4)], [0.0, 0.19, brass], [0.05, 0.12, brass.darkened(0.4)]], 18)
			for q in 26: s.turn(at(Vector3(0, 0.95 + q * 0.13, 0)), [[-0.07, 0.075, Color("#5a3a1c00")], [0.0, 0.11, Color("#c89a5a00")], [0.07, 0.075, Color("#5a3a1c00")]], 7)
	return s.done()
