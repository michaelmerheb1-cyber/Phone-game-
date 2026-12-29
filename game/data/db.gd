class_name DB
## Loads every data file once. The rest of the game reads from here.
## To add a rune, item, monster, hall or wave, add an entry in game/data/*.json.

static var runes: Array = _load("runes")
static var gems: Array = _load("gems")
static var items: Array = _load("items")
static var monsters: Array = _load("monsters")
static var halls: Array = _load("halls")
static var bosses: Array = _load("bosses")
static var waves: Array = _load("waves")
static var evolves: Array = _load("evolve")
static var keepers: Array = _load("keepers")
static var keeper: Dictionary = _index(keepers)
static var tower: Array = _load("tower")
static var vows: Array = _load("vows")
static var deeds: Array = _load("deeds")
static var evolve: Dictionary = _index(evolves)
static var rune: Dictionary = _index(runes)
static var item: Dictionary = _index(items)
static var hall: Dictionary = _index(halls)
static var boss: Dictionary = _index(bosses)
static var gem: Dictionary = _index(gems)
static var kind: Dictionary = _kinds()  # monster id -> number used in the sim


static func _load(n: String) -> Array:
	return JSON.parse_string(FileAccess.get_file_as_string("res://data/%s.json" % n))


static func _index(a: Array) -> Dictionary:
	var d := {}
	for e in a:
		d[e.id] = e
	return d


static func _kinds() -> Dictionary:
	var d := {}
	for i in monsters.size():
		d[monsters[i].id] = i
	return d


## 1234 -> "1.2K"
static func short(v: float) -> String:
	if v < 1000.0:
		return str(roundi(v))
	for u in [[1e12, "T"], [1e9, "B"], [1e6, "M"], [1e3, "K"]]:
		if v >= u[0]:
			var q: float = v / u[0]
			return ("%.1f" % q if q < 10.0 else str(int(q))) + u[1]
	return str(int(v))
