class_name Audio
extends Node
## Sounds and the music clock. Everything on screen that moves in time reads `beat` from here.
## Swap a sound by replacing its file in game/sounds. Volumes are in data/sounds.json, music in data/music.json.
## In a browser the page itself plays everything (web/page.html): less delay, and one steady clock.

var beat := 0.0
var bpm := 120.0
var on := true:
	set(v):
		on = v
		if _js: _js.mute(not v)
		AudioServer.set_bus_mute(0, not v)
const ALSO := {"rage": "boss", "break": "die_big", "snuff": "flame", "spite": "flame", "gust": "windup", "toll": "bell_weak", "relight": "flare", "double": "seal", "fits": "seal", "captain": "boss", "captain_down": "won", "stretch": "boss"}
var _music_db := 0.0
var _effects_db := 0.0
var _def: Dictionary
var _music: Dictionary
var _players := {}
var _last := {}
var _cue := ""
var _bookmark := {}
var _songs := {}
var _outgoing: AudioStreamPlayer
var _entering := false
var _want := {}
var _from := 0.0
var _first_turn := 0
var _reprise := false
var _t := 0.0
var _started := false
var _note := 0
var _note_t := 0.0
var _buffer_duration := 0.0
var _track_origin := 0.0
var _output_latency := 0.0
var _duck_until := -1.0
var _tail_levels := {}
var _js: JavaScriptObject


func _ready() -> void:
	_def = JSON.parse_string(FileAccess.get_file_as_string("res://data/sounds.json"))
	_music = JSON.parse_string(FileAccess.get_file_as_string("res://data/music.json"))
	bpm = _music.bpm
	if OS.has_feature("web"):
		_js = JavaScriptBridge.get_interface("hordeAudio")
		return
	AudioServer.add_bus_effect(0, AudioEffectHardLimiter.new())
	for k in _def:
		var p := AudioStreamPlayer.new()
		p.stream = load("res://sounds/%s.wav" % k)
		p.max_polyphony = 3
		add_child(p)
		_players[k] = p


## Relative gain per group. Keep the beat running even at zero volume.
func set_mix(music: float, effects: float) -> void:
	_music_db = linear_to_db(maxf(music, 0.00001))
	_effects_db = linear_to_db(maxf(effects, 0.00001))
	if _js: _js.mix(music, effects)
	elif effects <= 0:
		for k in _players: _players[k].stop()


func begin() -> void:
	_started = true


# Store elapsed beats within this cue. A loop alone loses the alternate
# arrangement and the percussion build after the first rush.
func bookmark() -> Dictionary:
	if _cue == "": return _bookmark
	return {"cue": _cue, "elapsed": maxf(0.0, beat - _from)}


func restore_music(saved: Variant) -> void:
	restart()
	if not saved is Dictionary or not saved.get("cue") is String or not _music.cues.has(saved.cue): return
	var elapsed: Variant = saved.get("elapsed")
	if not elapsed is float or not is_finite(elapsed) or elapsed < 0 or elapsed > 1000000: return
	_bookmark = saved


## Which piece of music plays: menu, hall, rush, boss or shop.
func cue(c: String, hall_no := 1, final_rush := false, after_rush := false) -> void:
	if c == _cue or not _started: return
	var previous := _cue
	_cue = c
	_reprise = c.begins_with("hall") and after_rush
	# Most bosses fall in under one loop. Alternate arrangements by
	# encounter number so even short fights get both across a run.
	var combat := c in ["rush", "boss"]
	_first_turn = (hall_no - 1) % 2 if combat else 0
	# The last stretch answers the earlier rush, even in a short hall.
	if c == "rush" and final_rush: _first_turn = 1 - _first_turn
	# Combat enters partway through the current bar, already in phase.
	_from = (floorf(beat / 4.0) if combat or not _js else ceilf(beat / 4.0)) * 4.0
	# Consume only after the first gesture unlocks playback. The paused
	# screen can sit open for minutes before that gesture arrives.
	var restoring: bool = _bookmark.get("cue") == c
	if restoring:
		beat = _bookmark.elapsed
		_from = 0.0
	_bookmark = {}
	_want.clear()
	if _js:
		if restoring: _js.seekRun(beat * 60.0 / bpm)
		_js.fresh()
		_js.cue(c, _from * 60.0 / bpm)
		return
	# Keep the old cue audible while the new streams load, then
	# release it over the first fraction of a beat.
	if _outgoing: _outgoing.stop()
	_outgoing = _songs.get(previous)
	_entering = _outgoing != null and _outgoing.playing
	if not _songs.has(c):
		# One transport per cue. Independent play calls can straddle an
		# audio callback, leaving instruments a full buffer apart.
		var mix := AudioStreamSynchronized.new()
		var layers: Array = _music.cues[c].layers
		mix.stream_count = layers.size()
		for i in layers.size():
			var s: AudioStreamMP3 = load("res://sounds/%s.mp3" % layers[i].file)
			s.loop = true
			s.bpm = bpm
			s.beat_count = int(_music.beats + _music.pre * bpm / 60.0)
			s.loop_offset = _music.pre
			mix.set_sync_stream(i, s)
			mix.set_sync_stream_volume(i, -60.0)
		var player := AudioStreamPlayer.new()
		player.stream = mix
		add_child(player)
		_songs[c] = player
	var offset := fposmod(beat - _from, float(_music.beats))
	_track_origin = beat - offset
	_output_latency = AudioServer.get_output_latency()
	_buffer_duration = maxf(0.005, AudioServer.get_time_since_last_mix() + AudioServer.get_time_to_next_mix())
	_songs[c].volume_db = 0.0
	_songs[c].play(_music.pre + offset * 60.0 / bpm)


## Drop the previous fight's voices without rewinding the music or
## swallowing the tap that brought the player back.
func clear_combat() -> void:
	_last.clear()
	_tail_levels.clear()
	_duck_until = -1.0
	_note = 0
	_note_t = -1.0
	if _js:
		_js.clearCombat()
	else:
		for k in _players:
			if k != "click" and _players[k].playing: _players[k].stop()


## A new run starts its music from the first part.
func restart() -> void:
	clear_combat()
	_bookmark = {}
	_cue = ""
	_reprise = false
	beat = 0.0
	_want.clear()
	if _js:
		_js.forget()
	else:
		_outgoing = null
		_entering = false
		for player in _songs.values():
			player.stop()
			var mix: AudioStreamSynchronized = player.stream
			for i in mix.stream_count: mix.set_sync_stream_volume(i, -60.0)


## Gets the next piece ready, so it can start on time.
func soon(c: String) -> void:
	if _js: _js.soon(c)


func play(k: String, amount := 1.0) -> void:
	if not _started: return
	if k.begins_with("fire_"):
		match k:
			"fire_heavy": _one("heavy", -3.0, 0.93)
			"fire_lens":
				_one("shot", -2.5, 1.08)
				_one("laser", -9.0, 0.71)
			"fire_fan": _one("shot", -0.5, 0.80)
			"fire_rapid": _one("shot", -1.0, 1.17)
			_: _one("shot", 0.0)
		return
	if k == "spread":
		# A widening volley lowers the side ports without multiplying voices.
		var width := clampf((amount - 1.0) / 5.0, 0.0, 1.0)
		_one(k, -2.0 * (1.0 - width), lerpf(1.10, 0.78, width))
		return
	if k == "die":
		_kills(int(amount))
		return
	# A lower warning marks a guarded attack. Keep the regular warning for gusts.
	var guarded := k == "windup" and amount > 0.5
	k = ALSO.get(k, k)
	if not _def.has(k): return
	var pitch := 0.72 if guarded else 1.0
	if k == "lamp": pitch = [1.0, 1.125, 1.333, 1.5, 1.778, 2.0][int(amount) % 6]
	_one(k, minf(5.0, log(maxf(1.0, amount)) * 2.0) if k != "lamp" else 0.0, pitch)


# Repeated sounds compete for the same space as the beat. Keep isolated
# hits at their original level, especially the first shots of a new run.
const RAPID_DB := {"ratchet": 8.0, "spread": 11.0, "shot": 8.0, "hit": 7.0, "die": 7.0, "heavy": 4.0, "laser": 4.0, "zap": 9.0, "block": 5.0, "lamp": 3.0}


func _one(k: String, louder: float, pitch := 1.0) -> void:
	var d: Dictionary = _def[k]
	if _t - _last.get(k, -9.0) < d.gap: return
	# A suppressed duplicate must not prolong the dip. Lower any blast
	# already ringing, including one triggered earlier in the same frame.
	if k in ["bell_perfect", "bell", "snort", "windup", "slam"] and _effects_db > -99.0 and on:
		_duck_until = _t + 0.5
		if _js:
			_js.duck()
		else:
			for key in _tail_levels:
				var active: AudioStreamPlayer = _players[key]
				if active.playing: active.volume_db = minf(active.volume_db, _tail_levels[key])
	# Leave room for the riff while keeping warnings and bell feedback prominent.
	if k in ["shot", "hit", "die", "heavy", "zap", "laser", "masskill"] or k.begins_with("kill"):
		louder -= 4.0
	# Keep rapid volleys under the music without thinning the opening shots.
	# Blast tails last 740 ms. A rapid Hammer Hour volley can start
	# four more explosions before the first one finishes.
	if k == "boom":
		louder -= 10.0 * (1.0 - smoothstep(0.14, 0.55, _t - _last.get(k, -9.0)))
	elif RAPID_DB.has(k):
		var density := 1.0 - smoothstep(0.07, 0.24, _t - _last.get(k, -9.0))
		louder = minf(louder, 1.0) - density * RAPID_DB[k]
	# Leave the pulse intact and clear space around the warning or bell.
	# New volleys fade back up over the next half beat on both platforms.
	# Save the absolute target before applying any current warning.
	# A second warning during recovery should only take back the fade.
	var yields := RAPID_DB.has(k) or k.begins_with("kill") or k in ["masskill", "boom"]
	var tail_db: float = d.db + (0.0 if k == "boom" else louder) - 8.0
	if _t < _duck_until + 0.25 and yields:
		louder -= 8.0 * (1.0 - smoothstep(0.0, 0.25, _t - _duck_until))
	_last[k] = _t
	pitch *= 1.0 + randf_range(-d.jitter, d.jitter)
	if _js:
		_js.play(k, d.db + louder, pitch, d.has("first"), tail_db if yields else null)
		return
	if _effects_db <= -99.0 or not _players.has(k): return
	var p: AudioStreamPlayer = _players[k]
	if yields: _tail_levels[k] = tail_db + _effects_db
	p.pitch_scale = pitch
	p.volume_db = d.db + louder + _effects_db
	p.play()


## Kills play a little tune: each one close after the last goes a note up.
func _kills(n: int) -> void:
	if n >= 7: _one("masskill", 0.0)
	if _t - _note_t > 0.9: _note = 0
	if _t - _note_t > 0.20:
		_note_t = _t
		var up: Array = [1, 2, 3, 4, 5, 4, 3, 5]
		_one("kill%d" % up[_note % 8], -3.5, 1.0 if _note < 8 else 2.0 if _note % 16 < 4 else 1.0)
		_note += 1
	else: _one("die", -3.0, 1.0 + minf(0.4, _note * 0.02))


# Reading across an audio callback can pair the previous buffer's
# position with the new buffer's timestamp. Retry that sample.
func mixer_position(track: AudioStreamPlayer) -> float:
	var elapsed := AudioServer.get_time_since_last_mix()
	var position := track.get_playback_position()
	var after := AudioServer.get_time_since_last_mix()
	if after < elapsed: position = track.get_playback_position()
	# A stalled mixer cannot play beyond the end of its current buffer.
	return position + minf(after, _buffer_duration)


# Keep the visible ring valid for up to one 20 fps frame. After a
# longer stall the audible beat takes priority over the frozen image.
static func grade_beat(displayed: float, heard: float, tempo: float) -> float:
	if heard < 0.0: return displayed
	if absf(heard - displayed) <= tempo * 0.05 / 60.0 + 0.000001:
		if absf(displayed - roundf(displayed)) < absf(heard - roundf(heard)): return displayed
	return heard


## Read at input dispatch without advancing the simulation or the HUD.
func pressed_beat() -> float:
	if _cue == "": return beat
	if _js:
		return grade_beat(beat, float(_js.at()) * bpm / 60.0, bpm)
	var drive: AudioStreamPlayer = _songs[_cue]
	if not drive.playing: return beat
	var seconds: float = mixer_position(drive) - _music.pre - _output_latency
	var heard := _track_origin + seconds * bpm / 60.0
	var half: float = _music.beats * 0.5
	return grade_beat(beat, beat + wrapf(heard - beat, -half, half), bpm)


func _follow_mixer(drive: AudioStreamPlayer, previous: float, blend: float) -> void:
	var position := mixer_position(drive)
	var heard: float = _track_origin + (position - _music.pre - _output_latency) * bpm / 60.0
	var half: float = _music.beats * 0.5
	var delta := wrapf(heard - beat, -half, half)
	beat = maxf(previous, beat + delta * (1.0 if absf(delta) > 0.065 else blend))


# Paired tracks trade places 175 ms before the downbeat. Fading each
# in dB left a deep hole right on that beat. Blend amplitudes with
# the same time constant in both directions, independent of frame rate.
static func section_gain(current: float, target: float, dt: float) -> float:
	if dt <= 0.0: return current
	var gain := lerpf(db_to_linear(current), db_to_linear(target), 1.0 - exp(-dt / 0.105))
	var db := linear_to_db(gain)
	return target if absf(target - db) < 0.01 else db


## level 0..1 decides how many layers of the music play. quiet turns it down behind menus.
func tick(dt: float, level: float, quiet: bool, rush_seconds := 0.0) -> void:
	_t += dt
	var previous := beat
	beat += dt * bpm / 60.0
	if _js:
		var at := float(_js.at())
		if at >= 0.0:
			var off := at * bpm / 60.0 - beat
			beat += off if absf(off) > 0.25 else off * minf(1.0, dt * 12.0)
	if _cue == "": return
	var drive: AudioStreamPlayer
	var sampled_at := 0
	if not _js:
		# Follow the mixer through stalls and slow motion. Unwrap the track
		# around our predicted beat so crossing a loop never resets the dance.
		if _outgoing:
			_outgoing.volume_db = move_toward(_outgoing.volume_db, -60.0, dt * 260.0)
			if _outgoing.volume_db <= -60.0 or not _outgoing.playing:
				_outgoing.stop()
				_outgoing = null
		drive = _songs[_cue]
		if drive.playing:
			sampled_at = Time.get_ticks_usec()
			_follow_mixer(drive, previous, minf(1.0, dt * 20.0))
	var layers: Array = _music.cues[_cue].layers
	var elapsed := beat - _from
	var section := int(maxf(0.0, floorf((elapsed + 0.35) / 32.0))) % 8
	# Return from the first rush with the bowed answer, then bring the
	# hall's theme back. Swap complete 64-beat loops so the bass, choir
	# and melody follow the same chords without moving the bell clock.
	if _reprise: section = (section + 2) % 4
	for i in layers.size():
		var l: Dictionary = layers[i]
		# a layer that plays stays until things get clearly quieter, so it never flickers
		var had: bool = _want.get(i, -60.0) > -59.0
		# A quiet backing part is not a crowd-triggered accent. Otherwise
		# the first soft clap trips hysteresis and jumps to full volume.
		if _reprise and l.file in ["m_hall_clap", "m_hall_choir"]:
			had = _want.get(i, -60.0) >= l.db
		var want: float = l.db if level >= l.from - (0.08 if had else 0.0) else -60.0
		# First charge. The toms answer the opening four bars, then
		# fall away for the return. Flares and the final charge own full gain.
		if l.file == "m_rush_high" and level < l.from and not quiet and rush_seconds > 0.0:
			var lift := smoothstep(5.0, 8.0, rush_seconds) * (1.0 - smoothstep(14.0, 16.5, rush_seconds))
			want = maxf(-60.0, l.db - 2.0 + linear_to_db(lift)) if lift > 0.0 else -60.0
		# Sixteen bars for the opening groove, then trade lead phrases with
		# the alternate bass. The first rush can arrive without a flare.
		if l.file.begins_with("m_tune_") or l.file in ["m_hall_tune", "m_hall_tune2"]:
			want = l.db + 3.0 - 6.0 * (1.0 - smoothstep(0.12, 0.32, level))
		# The lead rests in section five. Let the choir take its place,
		# with a rising backbeat across the last eight bars of the build.
		if not _reprise and _cue == "hall" and l.file == "m_hall_choir" and elapsed >= 128.0 and elapsed < 160.0:
			want = l.db
		# Keep the bass line belonging to this section under the pause screen.
		if quiet: want = l.db - 12.0 if i == 0 or l.file.begins_with("m_hall_bass") else -60.0
		if l.has("plays"):      # which of the eight 16 s parts it is heard in
			if l.plays[section] == "0": want = -60.0
		if not quiet and not _reprise and _cue == "hall" and l.file == "m_hall_clap" and elapsed >= 144.0 and elapsed < 176.0:
			want = maxf(want, l.db - 10.0 * (1.0 - smoothstep(144.0, 172.0, elapsed)))
		if _reprise and not quiet:
			# Let the rush breathe out. Bring the backbeat up under the
			# returning theme as the last charge approaches.
			if l.file == "m_hall_clap":
				want = maxf(want, l.db - 15.0 * (1.0 - smoothstep(48.0, 120.0, elapsed)))
			if l.file == "m_hall_choir" and section in [0, 1]:
				want = maxf(want, l.db - 6.0 * (1.0 - smoothstep(64.0, 112.0, elapsed)))
		if l.has("turn") and not l.has("plays"):
			var turn := (_first_turn + int(maxf(0.0, floorf((beat - _from + 0.35) / _music.beats)))) % 2
			if quiet: want = l.db - 12.0 if l.from <= 0.0 else -60.0
			if turn != int(l.turn): want = -60.0
		if _js:
			if _want.get(i) != want:
				_want[i] = want
				_js.layer(i, want)
			continue
		var mix: AudioStreamSynchronized = _songs[_cue].stream
		_want[i] = want
		var target := want + _music_db - (4.0 if _t < _duck_until else 0.0)
		var current := mix.get_sync_stream_volume(i)
		if _entering:
			mix.set_sync_stream_volume(i, target)
		elif current != target and l.has("turn"):
			mix.set_sync_stream_volume(i, section_gain(current, target, dt))
		elif current != target:
			mix.set_sync_stream_volume(i, move_toward(current, target, dt * (120.0 if target > current else 80.0)))
	_entering = false
	# Mixer locks and layer changes can consume a whole frame. Refresh once
	# before drawing the bell, without applying dt or the fades a second time.
	if sampled_at > 0 and Time.get_ticks_usec() - sampled_at >= 16000 and drive.playing:
		_follow_mixer(drive, previous, 1.0)
