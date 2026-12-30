extends SceneTree
## All profile objects receive the same test-only prefix. Never open a player slot.

const Profile := preload("res://game/profile.gd")
const Battle := preload("res://game/battle.gd")
const Scene := preload("res://main.tscn")
const DT := 1.0 / 60.0
var base := ""
var checks := 0
var errors := 0
var pending: Array[Node] = []


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	base = preload("res://tests/slots.gd").fresh("profile-check")
	if not DirAccess.dir_exists_absolute("res://build"):
		if DirAccess.make_dir_absolute("res://build") != OK:
			push_error("Unable to create isolated build directory")
			quit(1)
			return
	if FileAccess.file_exists(base + "0.sav") or FileAccess.file_exists(base + "1.sav"):
		push_error("Test prefix already in use")
		quit(1)
		return
	_recovery()
	_purchase()
	_settlement()
	_replay()
	_entrypoint()
	# Give the audio thread time to start and stop sounds from the real scene.
	# Fast replay can consume an entire wall-clock interval in the opening frame.
	# Let the mixer complete start and stop on separate frames before teardown.
	await process_frame
	await create_timer(0.2).timeout
	for scene in pending:
		scene.sound.stop()
	await create_timer(0.28).timeout
	for scene in pending:
		scene.free()
	pending.clear()
	await process_frame
	print("Profile checks=%d errors=%d isolated=%s" % [checks, errors, base])
	quit(1 if errors > 0 else 0)


func _check(ok: bool, note: String) -> void:
	checks += 1
	if not ok:
		errors += 1
		push_error(note)


func _write(slot: int, data: String) -> void:
	var file := FileAccess.open(base + str(slot) + ".sav", FileAccess.WRITE)
	_check(file != null, "Could not create test slot.")
	if file:
		file.store_string(data)
		file.close()


func _recovery() -> void:
	var p := Profile.new(base)
	_check(p.generation == 0 and p.unlocked() == 2 and p.seals == 0, "Unexpected initial state.")
	_check(p.stars.size() == Profile.RECORDS and p.best.size() == Profile.RECORDS, "Missing campaign records.")
	p.seals = 3
	p.full = true
	p.song = false
	_check(p.save() and p.generation == 1 and FileAccess.file_exists(base + "1.sav"), "First slot.")
	p.seals = 8
	p.shake = false
	_check(p.save() and p.generation == 2 and FileAccess.file_exists(base + "0.sav"), "Second slot.")
	p.seals = 11
	p.sounds = false
	_check(p.save() and p.generation == 3, "Generation must advance on overwrite.")
	p = Profile.new(base)
	_check(p.seals == 11 and p.generation == 3 and p.full and not p.song and not p.sounds and not p.shake,
			"Newest generation settings were not restored.")
	_write(1, "{\"version\":1,\"seals\":")
	p = Profile.new(base)
	_check(p.generation == 2 and p.seals == 8 and p.sounds and not p.shake, "Truncated JSON rollback.")
	var good: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(base + "0.sav"))
	var skipped: Array = good.stars.duplicate()
	skipped[2] = 3
	var huge := []
	huge.resize(4097)
	huge.fill(0)
	for pair in [
		["version", 9], ["generation", 13.4], ["seals", -1], ["seals", "55"],
		["tier", 4], ["tier", 3], ["stage", 8], ["full", 1], ["shake", "false"], ["song", null], ["sounds", []],
		["levels", [1, 0, 1, 1, 1, 1]], ["levels", [6, 1, 1, 1, 1, 1]],
		["stars", [1, 2]], ["best", []], ["resume", []],
		["tier", 1], ["stage", 2], ["stars", skipped], ["levels", [1, 1, 5, 1, 1, 1]],
		["resume", {"tick": 1, "input": []}],
		["resume", {"tick": 60, "seed": 0, "input": [0]}],
		["resume", {"tick": 108001, "seed": 5, "input": []}],
		["resume", {"tick": 60, "seed": 5, "input": huge}],
		["resume", {"tick": 60, "seed": 5, "input": [301, 20]}],
		["resume", {"tick": 60, "seed": 5, "input": [5]}],
		["resume", {"tick": 60, "seed": 5, "input": [1001]}],
		["resume", {"tick": 60, "seed": 5, "input": [9]}],
		["resume", {"tick": 60, "seed": 5, "input": [0.3]}],
	]:
		var corrupt := good.duplicate(true)
		corrupt.generation = 3
		corrupt[pair[0]] = pair[1]
		_write(1, JSON.stringify(corrupt))
		var recovered := Profile.new(base)
		_check(recovered.generation == 2 and recovered.seals == 8, "Invalid field accepted: " + str(pair).left(100))
	var valid := good.duplicate(true)
	valid.generation = 3
	valid.resume = {"tick": 0, "seed": 12777, "input": [1, 0]}
	_write(1, JSON.stringify(valid))
	p = Profile.new(base)
	_check(p.generation == 3 and p.resume.input.size() == 2, "Different cards can be played during the same tick.")
	var expansion:=valid.duplicate(true)
	expansion.levels=expansion.levels.slice(0,12)
	expansion.levels[1]=4
	_write(1,JSON.stringify(expansion))
	p=Profile.new(base)
	_check(p.generation==3 and p.levels.size()==Profile.R.COUNT and p.levels[1]==4 and p.levels[12]==1,"Expansion changed existing ranks")
	var earlier=expansion.duplicate(true)
	earlier.version=2
	earlier.stars=earlier.stars.slice(0,24)
	earlier.best=earlier.best.slice(0,24)
	earlier.generation=4
	_write(0,JSON.stringify(earlier))
	p=Profile.new(base)
	_check(p.generation==4 and p.stars.size()==Profile.RECORDS and p.best.size()==Profile.RECORDS and p.resume.seed==12777 and p.levels[1]==4,"Migration to the island route failed")
	var hole=good.duplicate(true)
	hole.generation=5
	hole.stars[24]=1
	_write(1,JSON.stringify(hole))
	_check(Profile.new(base).generation==4,"A locked voyage was accepted")
	for i in 8: hole.stars[i]=1
	hole.stars[26]=1
	_write(1,JSON.stringify(hole))
	_check(Profile.new(base).generation==4,"Invalid island ordering")
	hole.stars[26]=0
	hole.tier=3
	hole.stage=1
	_write(1,JSON.stringify(hole))
	p=Profile.new(base)
	_check(p.generation==5 and p.scenery()==9 and p.unlocked()==11 and p.has_route(1) and not p.has_route(2),"Route or shared unlock generation")
	_write(1, "[]")
	_write(0, "null")
	p = Profile.new(base)
	_check(p.generation == 0 and p.seals == 0 and p.song and p.sounds, "Both slots invalid.")
	_check(p.save() and p.generation == 1, "A new profile should save after a double failure.")
	# A regular test file as parent makes an unwritable path without changing permissions.
	var blocked := Profile.new(base + "0.sav/blocked-")
	_check(not blocked.save() and blocked.failed and blocked.generation == 0, "Write failure was not surfaced.")


func _purchase() -> void:
	var p := Profile.new(base)
	p.seals = 2
	var gen := p.generation
	_check(not p.buy(-1) and not p.buy(2) and not p.buy(6), "Negative, locked or out-of-range purchase.")
	p.resume = {"seed": 123, "tick": 1, "input": [0]}
	_check(not p.buy(0) and p.seals == 2 and p.generation == gen, "Upgrade during a suspended battle.")
	p.resume = {}
	_check(p.buy(0) and p.levels[0] == 2 and p.seals == 0, "Exact balance purchase.")
	_check(not p.buy(0) and p.levels[0] == 2 and p.seals == 0 and p.generation == gen + 1,
			"Second click with no balance must have no side effects.")
	p = Profile.new(base)
	_check(p.levels[0] == 2 and p.seals == 0, "Purchase did not persist.")
	p.seals = 2
	_check(not p.buy(0) and p.seals == 2, "Rising price ignored.")
	p.seals = 20
	_check(p.buy(0) and p.buy(0) and p.buy(0) and p.seals == 8, "Upgrade costs beyond rank two.")
	_check(not p.buy(0) and p.levels[0] == 5 and p.seals == 8, "Rank cap.")


func _settlement() -> void:
	var p := Profile.new(base)
	p.resume = {"seed": 99, "tick": 0, "input": []}
	var result := p.finish(false, 0.0, 0, 34)
	_check(result.stars == 0 and result.reward == 0 and p.seals == 8 and p.resume.is_empty(),
			"Idle loss or pending save retained.")
	result = p.finish(false, 0.0, 2, 59)
	_check(result.reward == 1 and p.seals == 9 and p.cleared(0) == 0, "Loss reward.")
	result = p.finish(true, 0.64, 11, p.goal() + 4)
	_check(result.stars == 1 and result.reward == 4 and result.fresh and result.new_unit == 2,
			"First victory or cavalry unlock.")
	result = p.finish(true, 0.65, 12, p.goal() + 1)
	_check(result.stars == 2 and result.reward == 3 and not result.fresh and result.new_unit == -1,
			"Star improvement should add one seal exactly once.")
	result = p.finish(true, 0.65, 15, p.goal())
	_check(result.stars == 3 and result.reward == 3 and p.best[0] == p.goal(), "Boundary of three stars.")
	result = p.finish(true, 0.10, 13, p.goal() + 43)
	_check(result.stars == 1 and result.reward == 2 and p.stars[0] == 3 and p.best[0] == p.goal(),
			"Replay replaced best stars or time.")
	var expected := p.seals
	for t in 3:
		p.tier = t
		for stage in range(1 if t == 0 else 0, 8):
			p.stage = stage
			expected += 4 + (stage >> 1) + t
			result = p.finish(true, 1.0, 19, p.goal())
			_check(result.fresh and result.stars == 3 and p.seals == expected, "Campaign reward mismatch.")
		_check(p.cleared(t) == 8 and p.unlocked() == Profile.R.unlocks((t+1)*8), "Campaign completion or unlock count.")
	p = Profile.new(base)
	_check(p.stars.count(3) == 24 and p.tier == 2 and p.stage == 7 and p.seals == expected,
			"Full campaign did not persist.")


func _replay() -> void:
	var p := Profile.new(base)
	p.stage = 7
	p.tier = 0
	p.resume = {"tick": 840, "seed": 12777, "input": []}
	var plan := [0, 1, 0, 3, 1, 5, 0, 1, 4, 3]
	var b := Battle.new()
	b.setup(p.stage, p.levels, p.tier, p.resume.seed)
	var cursor := 0
	for tick in p.resume.tick:
		var kind: int = plan[cursor % plan.size()]
		if tick % 18 == 0 and b.summon(kind):
			p.resume.input.append(tick * Profile.STRIDE + kind)
			cursor += 1
		b.step(DT)
		b.events.clear()
	_check(cursor > 4 and p.save(), "Battle suspending.")
	var original := _snapshot(b)
	p = Profile.new(base)
	_check(not p.resume.is_empty() and not p.buy(1), "Pending battle did not block purchases.")
	if p.resume.is_empty():
		return
	var replay := Battle.new()
	replay.setup(p.stage, p.levels, p.tier, int(p.resume.seed))
	cursor = 0
	for tick in int(p.resume.tick):
		while cursor < p.resume.input.size() and int(p.resume.input[cursor]) / Profile.STRIDE == tick:
			_check(replay.summon(int(p.resume.input[cursor]) % Profile.STRIDE), "Replay rejected recorded input.")
			cursor += 1
		replay.step(DT)
		replay.events.clear()
	_check(cursor == p.resume.input.size() and _snapshot(replay) == original,
			"Reloaded battle diverged from the uninterrupted run.")
	var scene = _launch()
	_check(scene.screen == "pause" and scene.ticks == 840 and _snapshot(scene.sim) == original,
			"Actual game scene did not restore the suspended battle.")
	scene._process(0.15)
	_check(scene.ticks == 840 and _snapshot(scene.sim) == original, "Pause advanced combat.")
	scene.activate("resume")
	scene._tick()
	replay.step(DT)
	_check(scene.ticks == 841 and _snapshot(scene.sim) == _snapshot(replay), "Unpausing lost determinism.")
	scene.activate("pause")
	_check(Profile.new(base).resume.tick == 841, "Pause did not persist a fresh checkpoint.")
	scene.activate("abandon")
	scene.activate("map")
	_check(Profile.new(base).resume.is_empty(), "Abandoned battle survived the map transition.")
	_close(scene)


func _launch():
	var scene = Scene.instantiate()
	scene.test_mode = true
	scene.save_path = base
	root.add_child(scene)
	scene.set_process(false)
	return scene


func _close(scene) -> void:
	scene.visible = false
	scene.set_process_input(false)
	pending.append(scene)


func _entrypoint() -> void:
	var p := Profile.new(base)
	p.stage = 0
	p.resume = {"tick": 0, "seed": 44, "input": [1, 0]}
	_check(p.save(), "Valid zero-tick checkpoint.")
	var scene = _launch()
	_check(scene.screen == "pause" and scene.sim.gold == 10 and scene.orders.size() == 2,
			"Two different cards within one tick should survive reload.")
	_close(scene)
	var seals: int = p.seals
	for invalid in [
		{"tick": 0, "seed": 3, "input": [0, 0]},
		{"tick": 0, "seed": 3, "input": [5]},
		{"tick": 2400, "seed": 1, "input": []},
	]:
		p.resume = invalid
		_check(p.save(), "Unable to prepare stale checkpoint.")
		scene = _launch()
		_check(scene.screen == "title" and not scene.running and scene.profile.resume.is_empty(),
				"Impossible cooldown, unaffordable spawn, or completed checkpoint was replayed.")
		_check(scene.profile.seals == seals and scene.profile.stars.count(3) == 24, "Stale replay changed progress.")
		_close(scene)


func _snapshot(b) -> Array:
	var data := [b.gold, b.kills, b.elapsed, b.wave_index, b.castle_hp.duplicate(), b.cooldowns.duplicate()]
	for u in b.units:
		data.append([u.id, u.side, u.kind, u.x, u.y, u.draw_x, u.hp, u.shield, u.state, u.phase])
	for s in b.shots:
		data.append([s.id, s.kind, s.side, s.x, s.y, s.angle, s.phase, s.draw_x, s.draw_angle])
	return data
