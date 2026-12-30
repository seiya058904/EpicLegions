extends SceneTree

const Battle := preload("res://game/battle.gd")
const LEVELS := [
	[1, 1, 1, 1, 1, 1],
	[2, 2, 1, 1, 1, 1],
	[2, 2, 2, 1, 1, 1],
	[3, 2, 2, 2, 1, 1],
	[3, 3, 2, 2, 1, 1],
	[3, 3, 3, 2, 2, 1],
	[4, 3, 3, 3, 2, 2],
	[4, 4, 3, 3, 2, 2],
]
const COMBINED := [0, 1, 0, 3, 1, 5, 0, 1, 4, 3, 0, 1, 2, 1]
const PLANS := {
	"mixed": [0, 1, 0, 3, 0, 4, 2, 1, 5, 0, 1, 3, 0, 2],
	"counter": COMBINED, "casual": COMBINED, "rookie": COMBINED,
	"cycle": COMBINED, "max": COMBINED,
	"random": [0, 1, 2, 3, 4, 5],
	"basic": [0, 1],
	"guard": [0],
	"bow": [1],
	"rush": [0, 2, 2, 1],
	"magic": [0, 3, 0, 4, 3, 1],
	"giant": [0, 5, 4, 3, 1, 0, 1],
	"lances": [6,7,3,6,1,8,6,4,1,6],
	"foundry": [0,1,6,9,6,7,1,9],
	"flight": [0,1,8,0,8,7,2,1],
	"nature": [6,10,8,0,7,11,6,1,10],
	"special": [6,7,6,8,9,6,10,7,6,11],
	"wait": [],
}
const STEP := 1.0 / 60.0
var errors := 0


func _check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		errors += 1


func _sanity() -> void:
	var b := Battle.new()
	b.setup(0, LEVELS[0])
	_check(b.gold == 60 and not b.summon(2), "Locked units cannot consume gold.")
	_check(not b.summon(-1) and not b.summon(6), "Out of range summon.")
	_check(b.summon(0) and not b.summon(0) and b.gold == 40, "Cooldown and cost.")
	_check(b.summon(1) and b.gold == 10, "Independent cards.")
	for frame in 90:
		b.step(STEP)
	_check(b.gold >= 25 and not b.can_summon(0), "Passive income or cooldown.")
	for frame in 3:
		b.step(STEP)
	_check(b.can_summon(0), "Card did not recharge.")
	b.setup(7, LEVELS[7])
	_check(b.units.is_empty() and b.shots.is_empty() and b.events.is_empty() and b.kills == 0,
			"Previous fight survived a reset.")
	_check(not b.summon(5), "Early Titan on credit.")
	for frame in 180:
		b.step(STEP)
	_check(b.summon(5) and b.units.size() > 1, "Titan income check.")
	var seen := {}
	var first := _play(7, "counter", 3, seen)
	var second := _play(7, "counter", 3)
	_check(first == second, "Identical input and seed produced different outcomes.")
	for event in ["spawn", "charge", "attack", "shoot", "slam", "heal", "hit", "block",
			"fire", "thunder", "death", "gold", "siege", "wave", "win"]:
		_check(event in seen, "Missing combat feedback: " + event)
	var idle := _play(0, "wait", 1)
	var paired := _play(0, "basic", 1)
	_check(idle.result == -1 and paired.result == 1 and paired.kills > 0, "Tutorial balance.")
	print("sanity errors=%d" % errors)


func _stress(samples: int) -> void:
	var b := Battle.new()
	var timings := PackedInt64Array()
	var count := 0
	var projectiles := 0
	var notifications := 0
	var warm := 0
	# Fill both sides, reset the exact same simulation object, and exercise the first volleys.
	for sample in range(samples + 1):
		b.setup(7, LEVELS[7], 0, 250 + sample)
		for i in Battle.LIMIT:
			for side in [1, -1]:
				var u := b._spawn(i % Battle.R.COUNT, side)
				u.x = 240.0 - side * (10.0 + floori(i / 6.0) * 19.0)
		b.gold = 999
		_check(not b.summon(0) and b.gold == 999, "Unit cap charged for a failed spawn.")
		for frame in 360:
			var start := Time.get_ticks_usec()
			b.step(STEP)
			var usec := Time.get_ticks_usec() - start
			if sample > 0:
				timings.append(usec)
			count = maxi(count, b.peak)
			projectiles = maxi(projectiles, b.shots.size())
			notifications = maxi(notifications, b.events.size())
			b.events.clear()
		b.setup(0, LEVELS[0])
		if sample == 0:
			warm = int(Performance.get_monitor(Performance.OBJECT_COUNT))
	timings.sort()
	print("stress %d frames actors=%d shots=%d events=%d step_us median=%d p95=%d p99=%d max=%d object_delta=%d" % [
		timings.size(), count, projectiles, notifications, timings[timings.size() >> 1],
		timings[floori(timings.size() * 0.95)], timings[floori(timings.size() * 0.99)],
		timings[-1], int(Performance.get_monitor(Performance.OBJECT_COUNT)) - warm])


func _medals(samples: int) -> void:
	# Use the live time targets, loaded with an isolated basename. No progress is saved.
	var p := preload("res://game/profile.gd").new(preload("res://tests/slots.gd").fresh("balance-goals"))
	var attempts := 0
	var earned := 0
	for tier in range(p.RECORDS/8):
		p.tier = tier
		for stage in range(8):
			p.stage = stage
			var best := INF
			var plan := ""
			for seed_value in range(1, samples + 1):
				for mode in ["counter", "mixed", "basic", "rush", "magic", "giant", "casual", "random"]:
					var summary := _play(stage, mode, seed_value, null, tier)
					attempts += 1
					if summary.result == 1 and summary.hp >= 0.65 and summary.elapsed < best:
						best = summary.elapsed
						plan = "%s #%d" % [mode, seed_value]
						if best <= p.goal():
							break
				if best <= p.goal():
					break
			if best <= p.goal():
				earned += 1
			print("medals tier%d s%d goal=%d sample=%.2f %s" % [tier, stage + 1, p.goal(), best, plan])
	_check(earned==p.RECORDS,"No three-star route found")
	print("medals %d/%d across %d battles" % [earned, p.RECORDS, attempts])


func _layout() -> void:
	# Compare logical positions to the formation as it is drawn. One sample per second.
	var samples := 0
	var actors := 0
	var before := 0
	var after := 0
	var bows_before := 0
	var bows_after := 0
	var melee := 0
	var stretched := 0
	var longest := 0.0
	for stage in [0, 5, 7]:
		var b := Battle.new()
		b.setup(stage, LEVELS[stage], 0, 3)
		var cursor := 0
		for frame in 14400:
			if frame % 18 == 0:
				while COMBINED[cursor % COMBINED.size()] >= b.unlocked:
					cursor += 1
				if b.summon(COMBINED[cursor % COMBINED.size()]):
					cursor += 1
			b.step(STEP)
			for event in b.events:
				if event.type == "attack":
					melee += 1
					var extra := absf(event.draw_tx - event.draw_x) - absf(event.tx - event.x)
					longest = maxf(extra, longest)
					stretched += int(extra > 10.0)
			b.events.clear()
			if frame % 60 == 29 or b.result != 0:
				samples += 1
				var group := []
				for u in b.units:
					if u.hp <= 0:
						continue
					actors += 1
					var y := roundi(u.y - u.air)
					var x := roundi(u.x)
					var projected := roundi(u.draw_x)
					for other in group:
						if absi(y - other[1]) >= 17:
							continue
						var bows: bool = u.kind == 1 and other[0] == 1
						if absi(x - other[2]) <= 3:
							before += 1
							bows_before += int(bows)
						if absi(projected - other[3]) <= 3:
							after += 1
							bows_after += int(bows)
					group.append([u.kind, y, x, projected])
			if b.result != 0:
				break
	_check(after < before and bows_after < bows_before, "Display projection no longer separates units.")
	_check(stretched == 0, "Visual stagger stretched close combat by more than ten pixels.")
	print("layout %d samples %d actors near-vertical pairs %d to %d archer pairs %d to %d" % [
		samples, actors, before, after, bows_before, bows_after])
	print("layout melee %d increased separation >10px %d peak increase %.1f" % [melee, stretched, longest])


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var samples := maxi(1, int(args[0])) if args.size() else 1
	var names: Array = PLANS.keys()
	if args.size() > 1:
		names = Array(args).slice(1)
	_sanity()
	if "stress" in names:
		_stress(samples)
		names.erase("stress")
	if "medals" in names:
		_medals(samples)
		names.erase("medals")
	if "layout" in names:
		_layout()
		names.erase("layout")
	var now := Time.get_ticks_msec()
	var total := 0
	for mode in names:
		if not PLANS.has(mode):
			_check(false, "Unknown strategy: " + mode)
			continue
		for stage in range(8):
			var wins := 0
			var slow := 0.0
			var fast := INF
			var times := 0.0
			var kills := 0
			var soldiers := 0
			var peak := 0
			var damaged := 0
			var stuck := 0
			for n in range(samples):
				var summary := _play(stage, mode, n + 1)
				wins += 1 if summary.result == 1 else 0
				stuck += 1 if summary.result == 0 else 0
				slow = maxf(slow, summary.elapsed)
				fast = minf(fast, summary.elapsed)
				times += summary.elapsed
				kills += summary.kills
				soldiers += summary.soldiers
				peak = maxi(peak, summary.peak)
				damaged += 1 if summary.damaged else 0
				total += 1
			print("%s s%d %d/%d wins  %.1f..%.1f avg%.1f s  kills%.1f units%.1f peak%d dmg%d stuck%d" % [
				mode, stage + 1, wins, samples, fast, slow, times / samples, float(kills) / samples,
				float(soldiers) / samples, peak, damaged, stuck])
			_check(stuck == 0, "A battle exceeded 240 seconds in " + mode)
	if total > 0:
		print("%d battles in %.2fs" % [total, (Time.get_ticks_msec() - now) * 0.001])
	quit(1 if errors > 0 else 0)


func _play(stage: int, mode: String, seed_value: int, seen: Variant = null, maxed_tier: int = -1) -> Dictionary:
	var b := Battle.new()
	var levels: Array = LEVELS[stage]
	if mode == "rookie":
		levels = LEVELS[0]
	if mode == "cycle":
		levels = [4, 4, 3, 3, 3, 2] if stage < 4 else [5, 4, 4, 4, 3, 3]
	elif mode == "max":
		levels = [5, 5, 5, 5, 5, 5]
	var tier := 1 if mode == "cycle" else (2 if mode == "max" else 0)
	if maxed_tier >= 0:
		tier = maxed_tier
		levels = [5, 5, 5, 5, 5, 5]
	b.setup(stage, levels, tier, seed_value)
	if maxed_tier >= 0:
		b.unlocked = Battle.R.COUNT
	var plan := []
	for kind in PLANS[mode]:
		if kind < b.unlocked:
			plan.append(kind)
	if plan.is_empty() and mode!="wait": plan=[0,1]
	var cursor := 0
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value * 100 + stage
	var pause := 0
	var purse := float(b.gold)
	for frame in range(60 * 240):
		if frame >= pause and not plan.is_empty():
			pause = frame + 18
			var next: int = plan[cursor % plan.size()]
			if mode == "random":
				next = rng.randi_range(0, b.unlocked - 1)
				pause = frame + rng.randi_range(36, 85)
			elif mode == "casual":
				pause = frame + rng.randi_range(55, 108)
			if b.summon(next):
				cursor += 1
				purse -= b.COST[next]
		b.step(STEP)
		if seen != null:
			purse += b.income * STEP
			for event in b.events:
				seen[event.type] = true
				_check(is_finite(event.draw_x) and is_finite(event.draw_tx), "Missing event position.")
				if event.type in ["spawn", "wave", "gold", "win", "siege"]:
					_check(event.draw_tx == event.tx, "Gate or world target was incorrectly nudged.")
				if event.type == "gold":
					purse += event.value
			for shot in b.shots:
				_check(is_finite(shot.draw_x) and is_finite(shot.draw_angle), "Invalid projectile projection.")
			_check(b.gold == floori(purse + 0.000001), "Income, summon cost or bounty drifted.")
			var last_y := 0.0
			for u in b.units:
				_check(u.phase >= 0.0 and u.phase <= 1.0 and u.hp >= 0 and u.hp <= u.max_hp,
						"Unit state out of bounds.")
				_check(u.y >= last_y and u.y >= 162.0 and u.y <= 193.0 and u.x >= 48.0 and u.x <= 432.0,
						"Feet out of bounds or draw order changed.")
				last_y = u.y
		b.events.clear()
		if b.result != 0:
			var balance := b.gold
			_check(not b.summon(0) and b.gold == balance, "Summoned after the result.")
			break
	return {"result": b.result, "elapsed": b.elapsed, "kills": b.kills, "soldiers": cursor,
		"peak": b.peak, "damaged": b.castle_hp[0] < b.castle_max[0],
		"hp": float(b.castle_hp[0]) / b.castle_max[0]}
