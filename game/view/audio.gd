class_name Audio
extends Node
## Sounds and the music clock. Everything on screen that moves in time reads `beat` from here.
## Swap a sound by replacing its file in game/sounds. Volumes are in data/sounds.json, music in data/music.json.

var beat := 0.0
var bpm := 128.0
var on := true:
	set(v):
		on = v
		if _js: _js.mute(not v)
		AudioServer.set_bus_mute(0, not v)
var _def: Dictionary
var _music: Dictionary
var _players := {}
var _last := {}
var _layers: Array = []
var _want := {}
var _t := 0.0
var _started := false
var _js: JavaScriptObject          ## in a browser the page itself plays the sounds (web/page.html): less delay, and one steady clock


func _ready() -> void:
	_def = JSON.parse_string(FileAccess.get_file_as_string("res://data/sounds.json"))
	_music = JSON.parse_string(FileAccess.get_file_as_string("res://data/music.json"))
	bpm = _music.bpm
	if OS.has_feature("web"): _js = JavaScriptBridge.get_interface("hordeAudio")
	if OS.has_feature("web"):
		if _js: _js.setup(60.0 / bpm * _music.beats)
		return
	for k in _def:
		var p := AudioStreamPlayer.new()
		p.stream = load("res://sounds/%s.wav" % k)
		p.volume_db = _def[k].db
		p.max_polyphony = 3
		add_child(p)
		_players[k] = p
	for l in _music.layers:
		var p := AudioStreamPlayer.new()
		var s: AudioStreamWAV = load("res://sounds/%s.wav" % l.file)
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_begin = 0
		s.loop_end = int(round(s.mix_rate * 60.0 / bpm * _music.beats))
		p.stream = s
		p.volume_db = -60.0
		add_child(p)
		_layers.append(p)


## Phones only allow sound after a touch, so this is called from the first button.
func begin() -> void:
	if _started: return
	_started = true
	for p in _layers: p.play()
	beat = 0.0


func play(k: String, amount := 1.0) -> void:
	if not _started or not _def.has(k): return
	var d: Dictionary = _def[k]
	if _t - _last.get(k, -9.0) < d.gap: return
	_last[k] = _t
	if _js:
		_js.play(k, d.db + minf(5.0, log(maxf(1.0, amount)) * 2.0), 1.0 + randf_range(-d.jitter, d.jitter))
		return
	if not _players.has(k): return
	var p: AudioStreamPlayer = _players[k]
	p.pitch_scale = 1.0 + randf_range(-d.jitter, d.jitter)
	p.volume_db = d.db + minf(5.0, log(maxf(1.0, amount)) * 2.0)
	p.play()


## level 0..1 decides how many layers of the music play. quiet turns it down behind menus.
func tick(dt: float, level: float, quiet: bool) -> void:
	_t += dt
	beat += dt * bpm / 60.0
	var at := -1.0
	if _js: at = float(_js.at())
	elif _started and _layers.size() and _layers[0].playing: at = _layers[0].get_playback_position()
	if at >= 0.0:
		var heard: float = at * bpm / 60.0
		var len_: float = _music.beats
		var off := fposmod(heard - beat + len_ * 0.5, len_) - len_ * 0.5
		if absf(off) > 0.5: beat += off
		else: beat += off * minf(1.0, dt * 1.5)
	for i in _music.layers.size():
		var l: Dictionary = _music.layers[i]
		var want: float = l.db if level >= l.from else -60.0
		if quiet: want = -22.0 if i <= 1 else -60.0
		if _js:
			if _want.get(i) != want:
				_want[i] = want
				_js.layer(i, want)
			continue
		var p: AudioStreamPlayer = _layers[i]
		p.volume_db = move_toward(p.volume_db, want, dt * (60.0 if want > p.volume_db else 30.0))
