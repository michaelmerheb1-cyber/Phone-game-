extends SceneTree
## Drive the mixer in real time, including a stall, a loop and two changes of track.
## godot4 --headless --path game -s tests/beat.gd
# Record the exact mixer sample used by tick. A second read after a
# scheduling stall measures presentation delay as well as clock error.
class ClockProbe extends Audio:
	var sampled := NAN

	func mixer_position(track: AudioStreamPlayer) -> float:
		sampled = super.mixer_position(track)
		return sampled


# Emulate a frame blocked immediately after sampling the mixer, across
# the last beat of the loop. Only the second read sees the new buffer.
class SlowRead extends Audio:
	var reads := 0

	func mixer_position(_track: AudioStreamPlayer) -> float:
		reads += 1
		if reads == 1:
			OS.delay_msec(112)
			return _music.pre + _output_latency + 31.95
		return _music.pre + _output_latency + 0.062


func check_slow_read() -> void:
	var audio := SlowRead.new()
	root.add_child(audio)
	audio.begin()
	audio.cue("hall")
	audio.beat = 63.86
	audio.tick(0.02, 1.0, false)
	assert(audio.reads == 2)
	assert(is_equal_approx(audio.beat, 64.124))
	assert(is_equal_approx(audio._t, 0.02))
	assert(is_equal_approx(audio.pressed_beat(), audio.beat))
	audio.restart()
	audio.queue_free()


func _init() -> void:
	run.call_deferred()


func check_arrangements(audio: Audio) -> void:
	for hall_no in range(1, 7):
		for cue in ["rush", "boss"]:
			audio.beat = 3.25
			audio.cue(cue, hall_no)
			# Freeze the clock to inspect the mix at exact score positions.
			audio._songs[cue].stop()
			for loop in 2:
				audio.beat = 3.25 + loop * 64
				var turn := (hall_no - 1 + loop) % 2
				var alternate := 3 if cue == "rush" else 4
				for quiet in [false, true]:
					audio.tick(0, 1.0, quiet)
					assert(audio._want[0] > -59)
					assert((audio._want[1] > -59) == (turn == 0))
					assert((audio._want[alternate] > -59) == (turn == 1))
					if cue == "boss":
						assert((audio._want[3] > -59) == (turn == 0 and not quiet))
						assert((audio._want[6] > -59) == (turn == 1 and not quiet))
		audio.cue("rush", hall_no, true)
		audio._songs.rush.stop()
		audio.tick(0, 1.0, false)
		assert((audio._want[1] > -59) == (hall_no % 2 == 0))
		assert((audio._want[3] > -59) == (hall_no % 2 == 1))
		assert(audio._want[2] == -8)
		audio.tick(0, 0.4, false)
		assert(audio._want[2] == -60)
		audio.tick(0, 1.0, true)
		assert(audio._want[2] == -60)
		audio.cue("shop")
	audio.tick(0, 0.04, false)
	assert(is_equal_approx(audio._want[0], -11.0))
	for hall in DB.halls:
		audio.beat = 0
		var c: String = "hall" if hall.id == "crypt" else "hall_" + hall.id
		audio.cue(c)
		audio._songs[c].stop()
		audio.tick(0, 0.04, false)
		assert(audio._want[3] > -59)
		audio.beat = 17
		audio.tick(0, 0.04, false)
		assert(audio._want[3] > -59)
		audio.beat = 33
		audio.tick(0, 0.04, false)
		var soft: float = audio._want[3]
		assert(soft > -59 and audio._want[6] == -60)
		audio.tick(0, 1, false)
		assert(is_equal_approx(audio._want[3] - soft, 6.0))
		audio.tick(0, 1, true)
		assert(audio._want[3] == -60)
		audio.beat = 68
		audio.tick(0, 0.09, false)
		assert(audio._want[6] > -59 and audio._want[3] == -60)
		audio.tick(0, 1, false)
		assert(audio._want[3] == -60 and audio._want[6] > -59)
		audio.tick(0, 1, true)
		assert(audio._want[1] == -60 and audio._want[5] == -26)
		audio.tick(0, 1, false)
		assert(audio._want[1] == -60 and audio._want[5] == -14)
		if c == "hall":
			audio.beat = 135
			audio.tick(0, 0.15, false)
			assert(audio._want[4] > -59 and audio._want[2] == -60)
			audio.beat = 148
			audio.tick(0, 0.16, false)
			var start: float = audio._want[2]
			assert(start > -59)
			audio.beat = 170
			audio.tick(0, 0.18, false)
			assert(audio._want[2] > start and audio._want[3] > -59)
			audio.tick(0, 0.18, true)
			assert(audio._want[2] == -60 and audio._want[3] == -60)
	audio.cue("boss", 2)
	audio.tick(0.6, 1, false)
	audio.restart()
	assert(audio.beat == 0 and audio._want.is_empty())
	for cue in audio._songs:
		var player: AudioStreamPlayer = audio._songs[cue]
		assert(not player.playing)
		var mix: AudioStreamSynchronized = player.stream
		var layers: Array = audio._music.cues[cue].layers
		assert(mix.stream_count == layers.size())
		for i in layers.size():
			assert(mix.get_sync_stream_volume(i) == -60)
			assert(mix.get_sync_stream(i).resource_path.ends_with(layers[i].file + ".mp3"))
	audio.cue("hall")
	audio.tick(0, 0.04, false)
	assert(audio._from == 0 and audio._want[3] == -17 and audio._want[1] == -14)
	audio.restart()


func check_rush_build(audio: Audio) -> void:
	for hall in range(1, 7):
		audio.restart()
		audio.cue("rush", hall)
		audio._songs.rush.stop()
		# Even a resume halfway through the charge starts at the right level.
		for t in [9.0, 0.0, 5.0, 6.5, 8.0, 14.0, 15.25, 16.5]:
			for frame in 3: audio.tick(0, 0.4, false, t)
			var target := -10.0
			if t <= 5.0 or t >= 16.5: target = -60.0
			elif t == 6.5 or t == 15.25: target += linear_to_db(0.5)
			assert(is_equal_approx(audio._want[2], target))
			assert(audio._want[0] == -4 and audio._want[1 if hall % 2 else 3] == -11)
			audio.tick(0, 1.0, false, t)
			assert(audio._want[2] == -8)
			audio.tick(0, 0.4, false, t)
			assert(is_equal_approx(audio._want[2], target))
			audio.tick(0, 0.4, true, t)
			assert(audio._want[2] == -60)
	audio.restart()


func check_reprise(audio: Audio) -> void:
	for hall in DB.halls:
		audio.restart()
		var name: String = "hall" if hall.id == "crypt" else "hall_" + hall.id
		audio.cue("rush")
		audio.beat = 209.5
		audio.cue(name, 1, false, true)
		audio._songs[name].stop()
		assert(audio._track_origin == 208 and audio._from == 208)
		var answer_file := "m_hall_tune2" if hall.id == "crypt" else "m_tune_return_" + str(hall.id)
		var mix: AudioStreamSynchronized = audio._songs[name].stream
		assert(mix.stream_count == 8)
		assert(mix.get_sync_stream(6).resource_path == "res://sounds/%s.mp3" % answer_file)
		for time in [1.5, 4.0, 36.0, 60.0, 66.0, 96.0, 121.0, 130.0]:
			audio.beat = 208 + time
			for frame in 3: audio.tick(0, 0.28, false)
			var answer: bool = time < 64 or time >= 128
			assert((audio._want[1] == -14) != answer and (audio._want[5] == -14) == answer)
			assert((audio._want[3] > -59) != answer and (audio._want[6] > -59) == answer)
			assert((audio._want[4] > -59) != answer)
			if time < 48: assert(audio._want[2] == -23)
			elif time < 120: assert(audio._want[2] > -23 and audio._want[2] < -8)
			else: assert(audio._want[2] == -8)
			audio.tick(0, 1, true)
			for index in [2, 3, 4, 6, 7]: assert(audio._want[index] == -60)
		audio.cue("rush", 1, true, true)
		assert(not audio._reprise and audio._first_turn == 1)
		audio.restart()
		audio.cue(name)
		audio.tick(0, 0.28, false)
		assert(not audio._reprise and audio._want[3] > -59 and audio._want[6] == -60)
	audio.restart()


func check_bookmark(audio: Audio) -> void:
	for bad in [null, {}, {"cue": "hall", "elapsed": NAN}, {"cue": "boss", "elapsed": -2.0},
			{"cue": "missing", "elapsed": 1.0}, {"cue": "hall", "elapsed": "bad"}]:
		audio.restore_music(bad)
		assert(audio.bookmark().is_empty())
	for cue in ["hall", "hall_choir", "rush", "boss"]:
		audio.restart()
		audio.beat = 208.0
		audio.cue(cue, 2, false, true)
		audio._songs[cue].stop()
		audio.beat += 92.25
		audio.tick(0, 0.41, false)
		var mix := audio._want.duplicate()
		var mark := audio.bookmark()
		audio.restore_music(mark)
		audio._started = false
		audio.tick(2.0, 0, true)
		audio.cue(cue)
		assert(audio.bookmark() == mark and audio._cue.is_empty())
		audio.begin()
		audio.cue(cue, 2, false, true)
		assert(audio._track_origin == 64 and audio.beat == 92.25)
		audio._songs[cue].stop()
		audio.tick(0, 0.41, false)
		assert(audio._want == mix)
		audio.restore_music(mark)
		audio.cue("shop")
		assert(audio.beat == 0 and audio.bookmark().elapsed == 0)
	audio.restart()


func check_section_gain(audio: Audio) -> void:
	for cue in ["hall", "rush", "boss"]:
		for fps in [15, 30, 60, 120]:
			audio.restart()
			audio.cue(cue)
			var player: AudioStreamPlayer = audio._songs[cue]
			player.stop()
			var mix: AudioStreamSynchronized = player.stream
			var other := 5 if cue == "hall" else 3 if cue == "rush" else 4
			var dt := 1.0 / float(fps)
			for tick in 3 * fps:
				audio.beat = 60.0 + tick * dt * 2.0
				audio.tick(dt, 1.0, false)
				if tick < fps: continue
				var a := db_to_linear(mix.get_sync_stream_volume(1))
				var b := db_to_linear(mix.get_sync_stream_volume(other))
				var target := db_to_linear(audio._music.cues[cue].layers[1].db)
				assert(absf(linear_to_db((a + b) / target)) < 0.15)
				if tick == 2 * fps: assert(b > 0.78 * target and b > a)
	audio.restart()


func check_handoff(audio: Audio) -> void:
	audio.cue("hall")
	audio.tick(0.6, 1, false)
	var hall: AudioStreamPlayer = audio._songs.hall
	audio.cue("rush")
	audio.tick(0.016, 1, false)
	var rush: AudioStreamPlayer = audio._songs.rush
	assert(hall.playing and hall.volume_db < 0 and hall.volume_db > -60)
	assert(rush.playing and rush.stream.get_sync_stream_volume(0) == -4)
	audio.cue("hall")
	audio.tick(0.016, 1, false)
	assert(hall.playing and hall.volume_db == 0 and rush.volume_db < 0)
	audio.tick(0.25, 1, false)
	assert(not rush.playing and not audio._outgoing)
	audio.cue("boss")
	audio.tick(0.016, 1, false)
	audio.restart()
	assert(not audio._outgoing and not hall.playing and not audio._songs.boss.playing)


func check_warning_mix(audio: Audio) -> void:
	audio.clear_combat()
	audio.play("boom")
	var blast: AudioStreamPlayer = audio._players.boom
	var first: float = audio._def.boom.db
	assert(is_equal_approx(blast.volume_db, first))
	audio.play("windup", 0)
	assert(is_equal_approx(blast.volume_db, first - 8.0))
	var until: float = audio._duck_until
	audio._t += 0.12
	audio.play("windup", 0)
	assert(audio._duck_until == until)
	audio.play("boom")
	assert(is_equal_approx(blast.volume_db, first - 18.0))
	audio._t += 1.0
	audio.play("boom")
	assert(is_equal_approx(blast.volume_db, first))
	audio._t += 0.12
	audio.play("boom")
	assert(is_equal_approx(blast.volume_db, first - 10.0))
	audio.play("bell_perfect")
	assert(is_equal_approx(blast.volume_db, first - 10.0))
	audio.clear_combat()
	var ports: AudioStreamPlayer = audio._players.spread
	audio._t += 1.0
	audio.play("spread", 1)
	var narrow := ports.volume_db
	assert(ports.pitch_scale > 1.0)
	audio._t += 0.04
	audio.play("spread", 6)
	assert(ports.pitch_scale > 1.0)
	audio._t += 0.04
	audio.play("spread", 6)
	assert(ports.pitch_scale < 0.85 and ports.volume_db < narrow - 8.0)
	audio._t += 1.0
	audio.play("spread", 20)
	assert(is_equal_approx(ports.volume_db, narrow + 2.0))
	for key in ["ratchet", "spread", "shot", "hit", "heavy", "kill1", "masskill"]:
		audio._t += 1.0
		audio._one(key, 0.0)
		var base: float = audio._players[key].volume_db
		audio.play("windup", 0)
		assert(is_equal_approx(audio._players[key].volume_db, base - 8.0))
		audio.play("bell")
		assert(is_equal_approx(audio._players[key].volume_db, base - 8.0))
		audio._t += 0.3
		audio._one(key, 0.0)
		assert(is_equal_approx(audio._players[key].volume_db, base - 8.0))
		audio._t += 0.325
		audio._one(key, 0.0)
		assert(is_equal_approx(audio._players[key].volume_db, base - 4.0))
		audio._t += 0.3
		audio._one(key, 0.0)
		assert(is_equal_approx(audio._players[key].volume_db, base))
		audio._players[key].stop()
	audio.play("slam")
	audio.play("bell_perfect")
	assert(is_equal_approx(audio._players.bell_perfect.volume_db, audio._def.bell_perfect.db))
	for key in ["windup", "bell_perfect", "slam"]: audio._players[key].stop()


func run() -> void:
	# The music and the last rendered bell can straddle a grade boundary.
	assert(Audio.grade_beat(9.80, 9.85, 120) == 9.85)
	assert(Audio.grade_beat(10.15, 10.25, 120) == 10.15)
	assert(Audio.grade_beat(10.15, 10.40, 120) == 10.40)
	assert(Audio.grade_beat(9.90, -1.0, 120) == 9.90)
	assert(Audio.grade_beat(63.81, 63.88, 120) == 63.88)
	check_slow_read()
	var audio := ClockProbe.new()
	root.add_child(audio)
	audio.begin()
	for signal_name in ["windup", "windup", "gust"]:
		var guarded: bool = signal_name == "windup" and audio._last.has("windup")
		audio._t += 1
		audio.play(signal_name, 1 if guarded or signal_name == "gust" else 0)
		assert(is_equal_approx(audio._players.windup.pitch_scale, 0.72 if guarded else 1.0))
	audio._players.windup.stop()
	check_warning_mix(audio)
	check_arrangements(audio)
	check_rush_build(audio)
	check_reprise(audio)
	check_bookmark(audio)
	check_section_gain(audio)
	check_handoff(audio)
	for key in ["click", "dead", "bell_perfect", "windup"]: audio.play(key)
	audio.clear_combat()
	assert(audio._players.click.playing and audio._last.is_empty())
	assert(not audio._players.dead.playing and not audio._players.bell_perfect.playing)
	assert(not audio._players.windup.playing and audio._t > audio._duck_until)
	audio.play("windup")
	assert(audio._players.windup.playing)
	audio.restart()
	assert(not audio._players.windup.playing)
	audio.cue("rush")
	audio.beat = 60.0
	audio._songs.rush.seek(31.0)
	var previous := Time.get_ticks_usec()
	var start := previous
	var stalled := false
	var errors: Array[float] = []
	var clock_errors: Array[float] = []
	var longest_read := 0
	var count := 0
	while Time.get_ticks_usec() - start < 8500000:
		await process_frame
		var now := Time.get_ticks_usec()
		var t := (now - start) * 0.000001
		if t > 1.0 and not stalled:
			stalled = true
			OS.delay_msec(360)
			continue
		if t >= 6.0: audio.cue("hall")
		elif t >= 4.0: audio.cue("boss")
		var before := audio.beat
		audio.sampled = NAN
		var read_start := Time.get_ticks_usec()
		audio.tick(minf(0.1, (now - previous) * 0.000001), 1.0, false)
		previous = now
		assert(audio.beat >= before)
		if t < 0.6 or absf(t - 4.0) < 0.5 or absf(t - 6.0) < 0.5: continue
		var track: AudioStreamPlayer = audio._songs[audio._cue]
		assert(is_finite(audio.sampled))
		var sampled: float = audio.sampled - audio._music.pre - audio._output_latency
		var position := audio.mixer_position(track)
		longest_read = maxi(longest_read, Time.get_ticks_usec() - read_start)
		clock_errors.append(absf(wrapf(audio.beat * 60.0 / audio.bpm - sampled, -1.0, 1.0)))
		var heard: float = position - audio._music.pre - audio._output_latency
		var offset := wrapf(audio.beat * 60.0 / audio.bpm - heard, -1.0, 1.0)
		errors.append(absf(offset))
		count += 1
	if count < 60:
		quit(1)
		return
	errors.sort()
	clock_errors.sort()
	print("Clock at tick p99 %.1f ms, worst %.1f ms, longest paired read %.1f ms" % [
		clock_errors[int(count * 0.99)] * 1000, clock_errors[-1] * 1000, longest_read * 0.001])
	var p99 := errors[int(count * 0.99)]
	var worst := errors[-1]
	print("Samples %d, p99 %.1f ms, worst %.1f ms" % [count, p99 * 1000, worst * 1000])
	var passed := audio.beat >= 72 and p99 <= 0.04 and worst <= 0.08
	passed = passed and clock_errors[int(count * 0.99)] <= 0.04 and clock_errors[-1] <= 0.08
	for song in audio._songs.values():
		song.stop()
	audio.queue_free()
	await create_timer(0.35).timeout
	if not passed:
		quit(1)
		return
	print("PASS %d music clock samples, worst error %.1f ms" % [count, worst * 1000])
	quit()
