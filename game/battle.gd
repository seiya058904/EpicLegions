extends RefCounted
## One lane with six staggered marching files. The caller advances at 60 Hz and drains events.
## Units and projectiles never own each other. A dead target's id can simply expire.

const Stage:=preload("res://game/staging.gd")
const Revel:=preload("res://game/revel.gd")
const Court:=preload("res://game/sky.gd")
const Steam:=preload("res://game/steam.gd")
const Grove:=preload("res://game/grove.gd")
const Amber:=preload("res://game/amber.gd")
const Clouds:=preload("res://game/clouds.gd")
const Railway:=preload("res://game/railway.gd")
const Voyage:=preload("res://game/voyage.gd")
const Guardians:=preload("res://game/guardians.gd")
const Tide:=preload("res://game/tide.gd")
const R := preload("res://game/roster.gd")
const COST := R.COST
const CD := R.CD
const HP := R.HP
const POWER := R.POWER
const SPEED := R.SPEED
const REACH := R.REACH
const PERIOD := R.PERIOD
const SWING := R.SWING
const SIEGE := R.SIEGE
const WIDTH := R.WIDTH
const BOUNTY := R.BOUNTY
const FILE_OFFSET := R.FILE_OFFSET
const GATE := [48.0, 432.0]
const FILES := 6
const GIANT_DELAY := .70
const LIMIT := 48
const FORMATIONS := [
	["00", "10", "00", "01", "001"],
	["11", "011", "11", "01", "101"],
	["20", "211", "200", "10", "220"],
	["003", "011", "300", "310", "030"],
	["040", "210", "4010", "002", "413"],
	["50", "001", "310", "241", "050"],
	["211", "3000", "230", "024", "530"],
	["501", "240", "3100", "542", "123"],
]
const RESERVE := ["00", "011", "22", "003", "044", "50", "223", "540"]
const ESCORT := ["2", "4", "3", "4", "2", "1", "1", "0"]
const VANGUARD := ["3", "2", "4", "2", "1", "0", "0", "1"]
const REINFORCEMENT := ["10", "13", "02", "22", "12", "01", "02", "01"]
const REGIONAL := ["", "", "", "", "610", "701", "801", "3100"]
const GROVE := ["O1","0P","Q0","6R","S1","OP","Q6R","T"]
const AMBER := ["I1","0J","1K","L0","M00","IJ","IK","N"]
const COAST := ["C1","D1","F0","CE","G1","D7","F3","H0"]
const FOREIGN := ["61","27","68","07","6A","810","B0","A60"]
var classic := false
var _seeds: Array[Unit] = []
var _fliers := [0,0]
var _shells := [0,0]
var _depth_slots := PackedInt32Array()
var _line_tick := 0
var _block:=[false,false]
const REAR:=228
const SIDESTEP := [0,-12,12,-24,24,-36,36,-48,48,-60,60,-72,-84]
const CROSS_ROWS := [7,15,31,62,60,56]

class Unit:
	var id: int
	var kind: int
	var side: int
	var rank: int
	var x: float
	var y: float
	var spread := 1.0
	var offset := 0.0
	var destination := 0.0
	var incoming := 0
	var carapace := 0
	var beat := 0.0
	var haul := 0.0
	var reel_lock := 0.0
	var exposed := 0.0
	var aim_x := 0.0
	var aim_y := 0.0
	var mark := Vector2.ZERO
	var express_until:=0.0
	var glass_end:=0.0
	var glass_id:=0
	var glass_budget:=0
	var focus_id:=0
	var banner_until:=0.
	var thread_until:=0.
	var thread_power:=0
	var saved:=false
	var reborn:=false
	var broken_egg:=false
	var heat:=0
	var hushed_until:=0.
	var tiger_until:=0.
	var tiger_power:=0
	var tiger_id:=0
	var claws:=0
	var pearls:=0
	var raised:=false
	var dive := 0.0
	var chill := 0.0
	var pulse := 0
	var flock:=0
	var height: float:
		get:
			if kind==R.RAM and dive>0: return (19. if phase<.5 else 7.)*sin(dive*PI)
			if kind==R.POST: return 21.0+row%3*3
			if kind==R.HAWK:
				return (24.0+row%3*4.0)*(1.0-dive)+dive*(y-aim_y+6)
			return 0.0
	var floor_shift:=0.
	var fly_shift:=0.
	var hang:=1.
	var hatch_height:=1.
	var aim_dx:=0.
	var aim_dy:=0.
	var order:=0
	var dy: float:
		get:
			if fly_shift==0: return floor_shift
			var lift:=floor_shift+fly_shift*hang
			if dive>0: lift=lerpf(lift,aim_dy,dive)
			if state=="death": lift=lerpf(lift,floor_shift+height,minf(1.,phase*phase*1.92))
			return lift
	var floor_y: float:
		get: return y+floor_shift
	var line_y: float:
		get: return y-air-height
	var draw_y: float:
		get: return line_y+dy
	var dress:=0.
	var dress_to:=0
	var draw_x: float:
		get: return line_x+side*dress*spread*(1.-dive)+aim_dx*dive
	var line_x: float:
		get:
			var place: float=x+side*(FILE_OFFSET[kind][row]+offset)*spread*clampf(absf(x-GATE[team])/102.0,0.0,1.0)
			return lerpf(place,aim_x-10*side,dive) if dive>0.0 else place
	var hp: int
	var max_hp: int
	var darts:=0
	var thorn:=0
	var bound:=0.0
	var shield := 0
	var state := "idle"
	var phase := 0.0
	var flash := 0.0
	var block := 0.0
	var tilt := 0.0
	var air := 0.0
	var charged := false
	var awake := false
	var row: int
	var team: int
	var power: int
	var reach: float
	var travel := 0.0
	var push := 0.0
	var lift := 0.0
	var wait := 0.0
	var stagger := 0.0
	var mend := 0.0
	var guarded := 0
	var swings := 0
	var target := 0
	var healing := false

class Shot:
	var id: int
	var kind: int
	var side: int
	var x: float
	var y: float
	var tx: float
	var ty: float
	var angle: float
	var loft:=0.0
	var rise:=0.0
	var massed:=false
	var start_shift:=0.
	var end_shift:=0.
	var shift: float:
		get: return lerpf(start_shift,end_shift,phase)
	var draw_ox: float
	var draw_tx: float
	var draw_x: float:
		get:
			return lerpf(draw_ox, draw_tx, phase)
	var line_y: float:
		get: return y-(4.0*loft*phase+rise)*(1.0-phase)
	var draw_y: float:
		get: return line_y+shift if phase>0 else oy+start_shift-rise
	func trace(t: float) -> Vector2:
		var altitude:=lerpf(oy+start_shift,ty+end_shift,t)-(4.*(arc+loft)*t+rise)*(1.-t)
		return Vector2(lerpf(draw_ox,draw_tx,t),altitude)
	var draw_angle: float:
		get:
			return atan2(ty - oy + end_shift - start_shift + rise - 4.0 * (arc+loft) * (1.0 - 2.0 * phase), draw_tx - draw_ox)
	var phase := 0.0
	var origin: Unit
	var target: int
	var power: int
	var ox: float
	var oy: float
	var arc: float
	var duration: float
	var land_time := 0.0
	var promise := 0
	var volley := 0
	var pierced: Array[int] = []
	var returned := false
	var pulses := 0

var units: Array[Unit] = []
var _paint: Array[Unit] = []
var _changed:=false
var shots: Array[Shot] = []
var events: Array[Dictionary] = []
var gold: int
var elapsed: float
var result: int
var castle_hp: Array
var castle_max: Array
var cooldowns: Array[float] = []
var kills: int
var peak: int
var income: float
var unlocked: int
var relief:=0.0
var next_wave: float
var wave_kind: int
var wave_index: int

var _stage: int
var _tier: int
var _journey
var gust:=INF
var tailwind:=false
var local_only:=false
var passenger_id:=0
var arrivals:=0
var arrival:=0.0
var welcomed:=-INF
var track_until:=[0.,0.]
var track_tip:=[0.,0.]
var _levels: Array
var _rng := RandomNumberGenerator.new()
var _id: int
var _living := {}
var boss: Unit
var _front: Array[Unit] = [null, null]
var _files: Array = []
var _count := [0, 0]
var _purse: float
var _queue: String
var _gate_delay: float
var _reserves: bool
var _announced: bool


func setup(stage: int, levels: Array, tier: int = 0, seed_value: int = 1, legacy := false,old_service:=false) -> void:
	classic=legacy
	local_only=old_service and tier==Railway.ROUTE and not legacy
	relief=0.0
	_seeds.clear()
	_stage = clampi(stage, 0, FORMATIONS.size() - 1)
	_tier = clampi(tier, 0, 2 if classic else Clouds.ROUTE)
	_journey=[null,null,null,Voyage,Railway,Clouds][_tier]
	gust=Clouds.FIRST if _tier==Clouds.ROUTE else INF
	tailwind=false
	arrival=Railway.FIRST if _tier==Railway.ROUTE else INF
	passenger_id=0
	arrivals=0
	welcomed=-INF
	track_until.fill(0.)
	track_tip.fill(0.)
	_levels = levels.duplicate()
	_rng.seed = seed_value
	unlocked = mini(6, _stage + _tier*8 + 2) if classic else R.unlocks(_stage + ((_tier-2)*8 if _journey else _tier*8))
	units.clear()
	_paint.clear()
	_changed=false
	shots.clear()
	events.clear()
	_living.clear()
	boss=null
	_files.clear()
	for i in range(FILES * 2):
		_files.append([])
	_front.fill(null)
	_count.fill(0)
	_fliers.fill(0)
	_shells.fill(0)
	_depth_slots.resize(960)
	_line_tick=0
	_block.fill(false)
	_id = 0
	_purse = 0.0
	_queue = ""
	_gate_delay = 0.0
	_reserves = true
	_announced = false
	gold = mini(100, 60 + _stage * 10)
	income = 10.0 + _stage * 0.5
	elapsed = 0.0
	result = 0
	kills = 0
	peak = 0
	castle_max = [1100 + 150 * _stage, roundi((1200 + 185 * _stage) * (1.0 + 0.08 * _tier))]
	if _journey:
		gold=100
		castle_max=[_journey.DEFEND[_stage],_journey.WALL[_stage]]
		income=_journey.SUPPLY[_stage]
	castle_hp = castle_max.duplicate()
	cooldowns.resize(COST.size())
	cooldowns.fill(0.0)
	next_wave = 0.45
	wave_index = 0
	_preview()


func can_summon(kind: int) -> bool:
	return (result == 0 and kind >= 0 and kind < mini(unlocked, COST.size())
		and gold >= COST[kind] and cooldowns[kind] <= 0.0 and _count[0] < LIMIT)


func summon(kind: int) -> bool:
	if not can_summon(kind):
		return false
	gold -= COST[kind]
	cooldowns[kind] = CD[kind]
	_spawn(kind, 1)
	return true


func _event(type: String, u: Unit, tx: float, ty: float, value: int = 0, draw_tx: float = INF) -> void:
	events.append({"type": type, "kind": u.kind, "side": u.side, "id": u.id,
		"x": u.x, "y": u.draw_y, "tx": tx, "ty": ty, "value": value,
		"draw_x": u.draw_x, "draw_tx": tx if is_inf(draw_tx) else draw_tx})


func _signal_event(type: String, kind: int, side: int, x: float, value: int) -> void:
	events.append({"type": type, "kind": kind, "side": side, "id": 0,
		"x": x, "y": 178.0, "tx": x, "ty": 178.0, "value": value,
		"draw_x": x, "draw_tx": x})


func _formation() -> String:
	if local_only: return Railway.local_wave(_stage,wave_index)
	return formation(_stage,_tier,wave_index,classic)


static func formation(_stage: int,_tier: int,wave_index: int,classic:=false) -> String:
	if _tier==Clouds.ROUTE and not classic: return Clouds.formation(_stage,wave_index)
	if _tier==Railway.ROUTE and not classic: return Railway.formation(_stage,wave_index)
	if _tier==Voyage.ROUTE and not classic: return Voyage.formation(_stage,wave_index)
	var index: int = wave_index % FORMATIONS[_stage].size()
	var wave: String = FORMATIONS[_stage][index]
	if not classic:
		if _tier==0 and index==2 and not REGIONAL[_stage].is_empty(): wave=REGIONAL[_stage]
		elif _tier>0 and index==2: wave=FOREIGN[_stage]
		elif _tier==2 and index==4: wave=FOREIGN[(_stage+3)%8]
		if _tier>0 and wave_index==4 and (_tier==2 or _stage in [2,3,4,5,6]):
			wave=COAST[_stage]
		if _stage==3 and wave_index==1: wave=R.CODES[R.TURTLE]
		if _stage==6 and wave_index==1: wave=R.CODES[R.BULL]+("1" if _tier>0 else "")
		if _stage==7 and wave_index==3: wave=R.CODES[R.KING]
		if _tier==2 and wave_index==5: wave=AMBER[_stage]
		if _tier==2 and wave_index==6: wave=GROVE[_stage]
		if wave_index==7 and (_stage==7 or (_tier>0 and _stage==3)): wave="09"
	if _tier > 0 and index == 1:
		wave += ESCORT[_stage]
	if _tier == 2 and index == 3:
		wave += VANGUARD[_stage]
	# A prolonged siege brings fresh troops. The preview always includes them.
	if wave_index >= 16 and wave_index % 3 == 1:
		wave += REINFORCEMENT[_stage]
	return wave


static func scouts(stage: int,tier: int) -> Array[int]:
	# Three representative silhouettes from the actual waves, including visitors.
	var distinct: Array[int]=[]
	for i in range(8):
		for c in formation(stage,tier,i):
			var k:=R.CODES.find(c)
			if not distinct.has(k): distinct.append(k)
	distinct.sort()
	return distinct.slice(maxi(0,distinct.size()-3))

func _preview() -> void:
	wave_kind = 0
	for c in _formation():
		wave_kind = maxi(wave_kind, R.CODES.find(c))
	_announced = false


func _economy(dt: float) -> void:
	income = (_journey.SUPPLY[_stage] if _journey else 10.0+_stage*.5) + minf(6.0, elapsed * 0.10)
	if castle_hp[0] * 2 < castle_max[0]:
		income += 3.0
	_purse += income * dt
	# At exactly 60 Hz a full coin can be a few trillionths short after summing fractions.
	var earned := floori(_purse + 1.0e-8)
	gold += earned
	_purse = maxf(0.0, _purse - earned)
	for i in range(COST.size()):
		cooldowns[i] = 0.0 if cooldowns[i] <= dt + 1.0e-8 else cooldowns[i] - dt
	if relief>0 and _queue.is_empty(): relief=maxf(0,relief-dt)
	next_wave -= dt
	if not _announced and next_wave < 2.2:
		_announced = true
		_signal_event("wave", wave_kind, -1, GATE[1], wave_index + 1)
	if next_wave <= 0.0:
		var reinforcements:=_formation()
		_queue += reinforcements
		wave_index += 1
		next_wave = 6.6 - minf(1.5, elapsed * 0.025) + _rng.randf_range(-0.3, 0.3)
		# Heavy companies need regrouping time. A lull is a window to get past the gate.
		if _journey:
			next_wave+=_journey.TEMPO[_stage][(wave_index-1)%6]-6.6
		elif _stage >= 5 and wave_index % 3 == 0:
			next_wave += 1.55
		if not classic and _stage==7 and _tier==0 and (reinforcements.contains(R.CODES[R.TITAN]) or reinforcements.contains(R.CODES[R.KING])):
			next_wave+=GIANT_DELAY
		# In an extended siege let the defenders regroup every third wave.
		# Never remove troops, apply free damage or lengthen an idle defeat.
		if not classic and elapsed>100 and wave_index%3==0 and _count[0]>=6:
			relief=clampf((elapsed-88)*.105,1.6,6.5)
			next_wave+=relief
		_preview()
	if _reserves and castle_hp[1] * 2 < castle_max[1]:
		_reserves = false
		_queue += _journey.RESERVE[_stage] if _journey else RESERVE[_stage]
	_gate_delay -= dt
	if not _queue.is_empty() and _gate_delay <= 0.0 and _count[1] < LIMIT:
		_spawn(R.CODES.find(_queue[0]), -1)
		_queue = _queue.substr(1)
		_gate_delay = _rng.randf_range(0.28, 0.56)


func _spawn(kind: int, side: int, parent: Unit=null, min_rank:=1) -> Unit:
	var u := Unit.new()
	_id += 1
	u.id = _id
	u.kind = kind
	u.side = side
	u.team = 0 if side == 1 else 1
	u.rank = clampi(int(_levels[kind]), min_rank, 5) if side == 1 and kind < _levels.size() else min_rank
	if parent: u.rank=parent.rank
	var scale := 1.0 + 0.10 * (u.rank - 1)
	if side < 0:
		scale = _journey.SCALE[_stage] if _journey else 0.81 + _stage * 0.052 + 0.067 * _tier
	u.max_hp = roundi(HP[kind] * scale)
	u.hp = u.max_hp
	u.power = roundi(POWER[kind] * scale)
	u.x = GATE[u.team]
	if parent:
		var lead: Unit=_front[1-u.team]
		var gap:=absf((lead.x if lead else parent.aim_x)-parent.x)
		u.x=clampf(parent.x+side*clampf(gap-21.0,0.0,60.0),GATE[0],GATE[1])
		u.shield=parent.power
	# Prefer empty files, then give priority to free space immediately outside the gate.
	var best := INF
	for i in range(FILES):
		var row: Array = _files[u.team * FILES + i]
		var score := _rng.randf() * 0.75
		for other: Unit in row:
			score += 1.5 if other.kind == kind else 0.24
			if absf(other.x - u.x) < 24.0:
				score += 5.0
		if score < best:
			best = score
			u.row = i
	u.y = 163.0 + u.row * 6.0 + _rng.randi_range(-1, 0)
	u.reach = REACH[kind] + (u.row % 2) * 4.0 + _rng.randf_range(-1.0, 1.0)
	u.phase = _rng.randf()
	_files[u.team * FILES + u.row].append(u)
	_living[u.id] = u
	_count[u.team] += 1
	if R.guardian(kind): boss=u
	if R.soaring(kind): _fliers[u.team]+=1
	if kind==R.CRAB:
		u.carapace=3
		_shells[u.team]+=1
	var index := units.size()
	while index > 0 and units[index - 1].y > u.y:
		index -= 1
	if not classic: Stage.place(u)
	_changed=true
	units.insert(index, u)
	peak = maxi(peak, units.size())
	_event("spawn", u, u.x, u.y)
	if u.kind==R.WELDER: Steam.repair(self,u)
	return u


func step(dt: float) -> void:
	if result != 0:
		for i in range(units.size() - 1, -1, -1):
			var u := units[i]
			if u.hp <= 0:
				_act(u, dt)
				if u.phase >= 1.0:
					units.remove_at(i)
			elif u.state!="egg":
				u.phase = fmod(u.phase + dt * 1.4, 1.0)
		return
	elapsed += dt
	_economy(dt)
	if _tier==Railway.ROUTE: Railway.board(self,dt)
	elif _tier==Clouds.ROUTE: Clouds.breeze(self)
	# The front is shared by all files. This keeps foot soldiers between archers and attackers.
	_front.fill(null)
	for u in units:
		if u.hp <= 0 or R.soaring(u.kind):
			continue
		var lead := _front[u.team]
		if lead == null or (lead.x - u.x) * u.side < 0.0:
			_front[u.team] = u
	if not classic:
		if _line_tick==0:
			_arrange()
			Stage.spread(self)
		_line_tick=(_line_tick+1)%6
	for i in range(units.size() - 1, -1, -1):
		var u := units[i]
		_act(u, dt)
		if u.hp <= 0 and u.phase >= 1.0:
			units.remove_at(i)
		if result != 0:
			return
	for i in range(shots.size() - 1, -1, -1):
		var s := shots[i]
		_fly(s, dt)
		if result != 0:
			return
		if s.phase >= 1.0 and s.land_time<=0:
			shots.remove_at(i)
	# Companions join only after all current units and projectiles have acted.
	# Inserting into the depth-sorted array mid-step would repeat or skip turns.
	for parent in _seeds:
		if _count[parent.team]<LIMIT: _spawn(R.SPROUT,parent.side,parent)
	_seeds.clear()


func painted() -> Array[Unit]:
	if classic: return units
	if _changed or _paint.size()!=units.size():
		_paint.assign(units)
		_paint.sort_custom(Stage.before)
		_changed=false
	return _paint

func massed(u: Unit) -> bool:
	return _block[u.team] and u.reach>=60.0 and not R.airborne(u.kind) and not R.guardian(u.kind)

func _arrange():
	# Small detachments keep their previous seats. A sustained massed rank
	# opens into a regular stagger. Different entry/exit counts avoid thrash.
	for team in 2:
		var side:=1 if team==0 else -1
		var origin: float=GATE[team]*side
		var front:=origin
		var width:=1
		var strength:=0
		for row in FILES:
			var size:=0
			for u: Unit in _files[team*FILES+row]:
				if u.reach<60.0 or R.airborne(u.kind) or R.guardian(u.kind): continue
				size+=1
				front=maxf(front,u.x*side)
			width=maxi(width,size)
			strength+=size
		_block[team]=strength>=(9 if _block[team] else 12)
		if not _block[team]: continue
		var spacing:=clampi(floori(minf(REAR+10,front-origin+3)/(3*width-1)),4,12)
		for row in FILES:
			var last: float=INF
			var phase:=spacing*(1-row%3)
			for u: Unit in _files[team*FILES+row]:
				if u.reach<60.0 or R.airborne(u.kind) or R.guardian(u.kind): continue
				var x:=u.x*side
				var low:=maxf(x-REAR,origin+5)
				var p:=minf(x+phase,last-spacing*3)
				last=maxf(low,p)
				u.destination=last-x-FILE_OFFSET[u.kind][row]
	if _block[0] and _block[1]: return
	_depth_slots.fill(0)
	for u in units:
		if _block[u.team] or u.hp<=0 or u.reach<60.0 or R.airborne(u.kind) or R.guardian(u.kind): continue
		var home: int=FILE_OFFSET[u.kind][u.row]
		var origin:=roundi(u.x)
		var index:=u.team*480+origin+home*u.side
		var low:=maxi(-mini(78,int(u.reach*.68)),-int(absf(u.x-GATE[u.team]))+5)
		var upper:=mini(12,int(absf(GATE[1-u.team]-u.x))-6)
		var next:=0
		var previous:=int(u.destination)
		var flag:=1<<u.row
		# Keep occupied positions when earlier ranks advance to avoid a jittery line.
		if home+previous>=low and home+previous<=upper and _depth_slots[index+previous*u.side]&flag==0:
			next=previous
		else:
			for step: int in SIDESTEP:
				if home+step<low or home+step>upper: continue
				if _depth_slots[index+step*u.side]&flag==0:
					next=step
					break
		u.destination=next
		var seat:=index+next*u.side
		var radius:=14 if u.kind==R.ENGINE else 11
		for cell in range(maxi(0,seat-radius),mini(960,seat+radius+1)):
			_depth_slots[cell]|=CROSS_ROWS[u.row]


func _act(u: Unit, dt: float) -> void:
	u.flash = maxf(0.0, u.flash - dt * 7.2)
	u.block = maxf(0.0, u.block - dt * 4.3)
	u.tilt = move_toward(u.tilt, 0.0, dt * 4.0)
	if u.push > 0.0:
		u.x = clampf(u.x - u.push * u.side * dt, GATE[0], GATE[1])
		u.push = maxf(0.0, u.push - 415.0 * dt)
	if u.air > 0.0 or u.lift > 0.0:
		u.air = maxf(0.0, u.air + u.lift * dt)
		u.lift -= 380.0 * dt
	if u.hp <= 0:
		if u.kind in [R.HAWK,R.MOLE,R.LION,R.RAM,R.PARASOL]:
			u.dive=move_toward(u.dive,0,dt*2.8)
		u.phase = minf(1.0, u.phase + dt / 0.52)
		return
	if u.state=="egg":
		Court.hatch(self,u,dt)
		return
	if u.bound>0: u.bound=maxf(0,u.bound-dt)
	if u.exposed>0: u.exposed=maxf(0,u.exposed-dt)
	if u.beat>0 or u.reel_lock>0:
		dt=Tide.clock(u,dt)
	if u.chill>0:
		u.chill=maxf(0,u.chill-dt)
		dt*=.8 if R.heavy(u.kind) else .56
	u.wait = maxf(0.0, u.wait - dt)
	u.stagger = maxf(0.0, u.stagger - dt)
	u.mend = maxf(0.0, u.mend - dt)
	var enemy := _front[1 - u.team]
	if u.kind==R.ROOK and enemy and not Guardians.High.ground_target(enemy):
		enemy=Guardians.High.lead(self,u)
	# The ground column can pass under a falcon. Acquire the next hostile ahead
	# rather than swinging forever at the back of a column that already passed.
	if R.soaring(u.kind) and enemy!=null and (enemy.x-u.x)*u.side< -12:
		enemy=null
		for v in units:
			if v.side==u.side or v.hp<=0 or (v.x-u.x)*u.side< -12: continue
			if enemy==null or (v.x-enemy.x)*u.side<0: enemy=v
	if u.reach>52:
		# Pull the displayed rear line back to actual contact as an enemy closes in.
		var fan := 1.0 if enemy == null else smoothstep(30.0, 84.0, absf(enemy.x - u.x))
		u.spread = move_toward(u.spread, fan, dt * (2.4 if fan < u.spread else 0.90))
		if u.offset!=u.destination:
			var last:=u.offset
			u.offset=move_toward(u.offset,u.destination,dt*(54.0 if _block[u.team] else 39.0))
			if not _block[u.team] and u.state in ["idle","attack","cast"] and not (boss and boss.kind>=R.ASTRAL and u.team==0):
				# Carry the previous screen position across a change of ranks.
				u.dress+=(last-u.offset)*clampf(absf(u.x-GATE[u.team])/102.,0.,1.)
	if u.fly_shift!=0 and not R.soaring(u.kind):
		# Close to blade height when the ground line reaches a hovering unit.
		var lift:=1. if not enemy else lerpf(.16,1.,smoothstep(22.,60.,absf(enemy.x-u.x)))
		u.hang=move_toward(u.hang,lift,dt*(1.9 if lift>u.hang else 3.8))
	if u.dress!=u.dress_to:
		var moving:=u.state=="walk" or u.state=="charge" or u.state=="hit"
		var speed:=47. if moving or _block[u.team] else (10. if u.fly_shift!=0 else 8.)
		u.dress=move_toward(u.dress,u.dress_to,dt*speed)
	if u.state == "attack" or u.state == "cast":
		var before := u.phase
		u.phase += dt / SWING[u.kind]
		if u.kind==R.HAWK:
			var chosen: Unit=_living.get(u.target)
			if u.phase<.42 and chosen:
				u.aim_x=chosen.line_x
				u.aim_y=chosen.y
				u.aim_dx=chosen.draw_x-u.aim_x
				u.aim_dy=chosen.draw_y-u.aim_y
			u.dive=smoothstep(.16,.42,u.phase)*(1.0-smoothstep(.5,.93,u.phase))
		if u.kind==R.MOLE or u.kind==R.LION: Amber.animate(u)
		if u.kind==R.RAM: Court.jump(u)
		if u.kind==R.PARASOL: Revel.tumble(u)
		if u.kind==R.BULL and u.phase>=.24 and before<.42:
			Guardians.advance(self,u,dt)
			if u.hp<=0: return
		if before < 0.42 and u.phase >= 0.42:
			_release(u)
			if result!=0: return
		if u.pulse>0 and R.guardian(u.kind):
			Guardians.followup(self,u)
			if result!=0: return
		if u.kind==R.DRAGON and u.pulse>0 and u.pulse<4 and u.phase>=.42+u.pulse*.09:
			_breathe(u)
			if result!=0: return
		if u.kind==R.WHALE and u.pulse>0 and u.pulse<3 and u.phase>=.42+u.pulse*.10:
			Tide.cannon(self,u)
		if u.phase >= 1.0:
			if R.guardian(u.kind): u.charged=false
			if u.kind in [R.MOLE,R.LION,R.RAM,R.PARASOL]: u.dive=0
			u.state = "idle"
			u.phase = 0.0
		return
	if u.state == "hit":
		u.dive=move_toward(u.dive,0,dt*5)
		u.phase += dt / 0.23
		if u.phase < 1.0:
			return
		u.phase = 0.0
		u.state = "idle"
	if u.kind == 4 and u.wait <= 0.0 and u.mend <= 0.0:
		var patient := _wounded(u)
		if patient != null:
			_prepare(u, patient, true)
			return
	var gap: float = (GATE[1 - u.team] - u.x) * u.side
	if u.kind==R.MILL and gap<=Court.SIEGE_REACH:
		if u.wait<=0: _prepare(u,null,false)
		else: u.state="idle"
		return
	if enemy != null and enemy.hp > 0:
		gap = (enemy.x - u.x) * u.side - _radius(enemy)
	elif enemy != null:
		return
	# The falcon closes to midrange before reaching past the screen of infantry.
	if u.kind==R.HAWK and enemy!=null and gap>51 and enemy.reach<52:
		_walk(u,dt,gap-51)
		return
	if u.kind==R.BOAR and u.charged and enemy!=null and enemy.kind==R.PIKE and gap<=36.0:
		_event("brace",enemy,u.x,u.draw_y,0,u.draw_x)
		u.charged=false
		u.travel=0.0
		_damage(enemy,u,roundi(enemy.power*1.85),2)
		return
	if _fliers[1-u.team]>0 and u.reach>52 and gap>u.reach and u.kind not in [R.BULL,R.MOLE,R.SNOW,R.RAM]:
		var bird:=_target(u)
		if bird and R.soaring(bird.kind):
			if u.wait<=0.0: _prepare(u,bird,false)
			else: u.state="idle"
			return
	if gap <= u.reach + 0.1:
		if u.wait <= 0.0:
			_prepare(u, _target(u), false)
		else:
			u.state = "idle"
			u.phase = fmod(u.phase + dt * 1.7, 1.0)
		return
	_walk(u, dt, gap - u.reach)


func _walk(u: Unit, dt: float, space: float) -> void:
	if u.bound>0:
		u.state="idle"
		u.phase=fmod(u.phase+dt*1.4,1)
		return
	if u.kind == 2 and not u.charged and u.travel >= 46.0:
		u.charged = true
		_event("charge", u, u.x + 25 * u.side, u.y, 0, u.draw_x + 25 * u.side)
	var speed: float=68.0 if u.charged else SPEED[u.kind]
	if track_until[u.team]>elapsed and not R.airborne(u.kind) and (track_tip[u.team]-u.x)*u.side>0:
		speed*=1.44
	if tailwind and u.team==0: speed*=Clouds.PACE
	var distance := minf(space,dt*speed)
	# Same-file spacing keeps the second line back. Riders and melee can pass ranged allies.
	for v: Unit in _files[u.team * FILES + u.row]:
		if R.soaring(u.kind)!=R.soaring(v.kind): continue
		if v == u or v.reach > u.reach + 12.0 or u.charged and not v.charged:
			continue
		var ahead := (v.x - u.x) * u.side
		if ahead > 0.0 or (ahead == 0.0 and v.id < u.id):
			distance = minf(distance, ahead - (WIDTH[u.kind] + WIDTH[v.kind]) * 0.5)
	if distance <= 0.0:
		u.state = "idle"
		u.phase = fmod(u.phase + dt * 1.4, 1.0)
		return
	if u.kind==R.MILL: u.heat=0
	u.state = "charge" if u.charged else "walk"
	u.x += u.side * distance
	u.travel += distance
	u.phase = fmod(u.phase + distance / 11.0, 1.0)


func _radius(u: Unit) -> float:
	return 8.0 if R.heavy(u.kind) else (3.0 if u.kind in [R.BOAR,R.ENGINE] else 0.0)


func _target(u: Unit, extra: float = 0.0) -> Unit:
	var best: Unit
	var score := INF
	for v in units:
		if v.side == u.side or v.hp <= 0:
			continue
		if u.kind==R.ROOK and not Guardians.High.ground_target(v): continue
		var dx := (v.x - u.x) * u.side - _radius(v)
		if R.soaring(v.kind):
			if u.kind in [R.BULL,R.MOLE,R.SNOW,R.RAM] or u.reach<52 or dx< -12: continue
		if dx > u.reach + 0.5 + extra + (53.0 if u.kind==R.HAWK else 0.0):
			continue
		var weight := dx + absf(v.y - u.y) * 0.49
		if u.kind==R.HAWK:
			if dx< -12: continue
			weight=-dx*.76-(50 if v.reach>65 else 0)
		elif u.kind==R.BOW and R.soaring(v.kind):
			weight-=90
		elif u.kind == 1 and R.heavy(v.kind):
			weight -= 25.0
		# A bow may redirect before the string releases. A shaft already
		# airborne stays on its original path when its intended target dies.
		if u.kind==R.BOW and v.incoming>=v.hp+v.shield: weight+=240.0
		if u.kind in [R.FROG,R.DART,R.ROCKET]: weight=Grove.priority(u,v,weight)
		if u.kind==R.SCOPE: weight=Steam.priority(v,dx)
		if u.kind==R.PUPPET:
			if R.heavy(v.kind): weight-=96
			if v.tiger_until>elapsed or v.state=="egg": weight+=123
		if u.kind==R.MOLE: weight=-dx*.62-(45 if v.kind==R.ENGINE else 0)
		if u.kind==R.HOOK or u.kind==R.BOMB: weight=Tide.priority(u,v,dx,weight)
		if weight < score:
			score = weight
			best = v
	return best


func _wounded(u: Unit) -> Unit:
	var best: Unit
	var score := 0.0
	for v in units:
		if v.side != u.side or v.hp <= 0 or v == u or v.state=="egg" or absf(u.x - v.x) > 102.0:
			continue
		var missing := v.max_hp - v.hp
		var weight := float(missing) / v.max_hp + minf(missing, 30.0) * 0.009 - v.shield * 0.012
		if missing >= 8 and weight > score:
			score = weight
			best = v
	return best


func _prepare(u: Unit, target: Unit, healing: bool) -> void:
	u.state = "cast" if u.kind in [R.MAGE,R.PRIEST,R.OWL,R.STAG,R.DRAGON,R.HARP,R.BELL,R.HIVE,R.SAND,R.ROCKET,R.FAN,R.MIRAGE] else "attack"
	u.phase = 0.0
	u.target = target.id if target != null else 0
	u.healing = healing
	u.pulse=0
	u.aim_x=target.line_x if target else GATE[1-u.team]
	u.aim_y=target.y if target else 178
	if u.kind in [R.HAWK,R.PARASOL,R.LION]:
		u.aim_dx=target.draw_x-target.line_x if target else 0.
		u.aim_dy=target.draw_y-target.y if target else 0.
	u.raised=not classic and u.kind==R.BOW and ((_block[u.team] and absf(u.aim_x-u.line_x)>64) or (target!=null and R.soaring(target.kind)))
	u.wait = PERIOD[u.kind]
	if R.guardian(u.kind): Guardians.prepare(self,u,target)
	if u.kind==R.RAM: Court.line_up(self,u,target)
	if u.kind==R.DANCE: u.pearls=Revel.company(self,u)
	if u.kind==R.MOLE or u.kind==R.LION: Amber.prepare(self,u,target)


func _release(u: Unit) -> void:
	if R.guardian(u.kind):
		Guardians.release(self,u)
		return
	if u.kind==R.RAM:
		u.swings+=1
		Court.stomp(self,u)
		return
	if u.kind==R.MILL and u.target==0 and absf(GATE[1-u.team]-u.x)<=Court.SIEGE_REACH+3.:
		u.swings+=1
		Court.release(self,u,null,GATE[1-u.team],178.,GATE[1-u.team])
		return
	if u.kind==R.MOLE:
		u.swings+=1
		Amber.release(self,u,null,u.aim_x,u.aim_y,u.aim_x)
		return
	if u.healing:
		var patient := _wounded(u)
		if patient != null:
			var amount := mini(patient.max_hp - patient.hp, roundi(1.65 * u.power))
			patient.hp += amount
			patient.thorn=0
			patient.shield = mini(u.power * 2, patient.shield + u.power)
			u.mend = 2.30
			u.aim_x=patient.draw_x
			u.aim_y=patient.draw_y
			u.pulse=1
			_event("heal", u, patient.x, patient.draw_y, amount, patient.draw_x)
			return
	var v: Unit = _living.get(u.target)
	if v == null or v.side == u.side or absf(v.x - u.x) > u.reach + _radius(v) + (62.0 if u.kind==R.HAWK else 9.0) or (u.kind==R.BOW and v.incoming>=v.hp+v.shield):
		v = _target(u, 9.0)
	var gate: float = GATE[1 - u.team]
	if v == null and absf(gate - u.x) > u.reach + 3.0:
		u.wait = minf(u.wait, 0.23)
		return
	var tx := v.x if v != null else gate
	var draw_tx := v.draw_x if v != null else gate
	var ty := v.y-v.height if v != null else 178.0
	var draw_ty:=v.draw_y if v else ty
	u.swings += 1
	match u.kind:
		0, 2:
			_event("attack", u, tx, draw_ty, 1 if u.charged else 0, draw_tx)
			var amount := u.power
			if u.charged:
				amount = roundi(u.power * 2.6)
				if v != null and v.kind in [1, 3, 4]:
					amount = roundi(u.power * 3.15)
			elif u.kind == 0 and v != null and v.kind == 2:
				amount = roundi(u.power * 1.45)
			if v == null:
				_siege(u, amount)
			else:
				_damage(u, v, amount, 2 if u.charged else 0)
				if u.charged:
					for other in units:
						if (other != v and other.side != u.side and other.hp > 0
								and absf(other.x - tx) < 23.0 and absf(other.y - ty) < 13.0):
							_damage(u, other, u.power, 1)
							break
			u.charged = false
			u.travel = 0.0
		1, 3, 4:
			_launch(u, v, u.power, 0)
			if u.kind == 1 and u.swings % 4 == 0:
				var count := 0
				for other in units:
					if other.incoming>=other.hp+other.shield or (not classic and (other.x-u.x)*u.side< -12): continue
					if other != v and other.side != u.side and other.hp > 0 and absf(u.x - other.x) <= u.reach + 13.0:
						count += 1
						_launch(u, other, roundi(u.power * 0.63), count)
						if count == 2:
							break
				for volley in range(count + 1, 3):
					var spare:=v
					if v!=null and v.incoming>=v.hp+v.shield: spare=_target(u,9.0)
					_launch(u, spare if spare else v, roundi(u.power * 0.63), volley)
		5:
			var thunder := u.swings % 2 == 1
			_event("slam", u, tx, draw_ty, 0, draw_tx)
			if thunder:
				_event("thunder", u, tx, draw_ty, 0, draw_tx)
			_blast(u, tx, ty, u.power, 48.0 if thunder else 30.0, 2 if thunder else 1)
		R.PIKE, R.HAWK, R.SPROUT:
			var move: String = "thrust" if u.kind==R.PIKE else ("dive" if u.kind==R.HAWK else "bud")
			_event(move,u,tx,draw_ty,0,draw_tx)
			if v==null:
				_siege(u,u.power)
				return
			var dive_hit:=u.kind==R.HAWK and v.reach>65
			_damage(u,v,roundi(u.power*1.35) if dive_hit else u.power,0)
			if u.kind==R.PIKE:
				for other in units:
					if other==v or other.side==u.side or other.hp<=0 or R.soaring(other.kind): continue
					var behind: float=(other.x-tx)*u.side
					if behind>=-3 and behind<=17 and absf(ty-other.y)<13:
						_damage(u,other,roundi(u.power*.68),0)
						break
		R.OWL, R.ENGINE:
			_launch(u,v,u.power,0)
		R.STAG:
			if u.swings%2==1 and _count[u.team]<LIMIT:
				u.aim_x=tx
				_seeds.append(u)
				_event("seed",u,tx,ty,0,draw_tx)
			else: _launch(u,v,u.power,0)
		R.DRAGON:
			_breathe(u)
		R.CRAB,R.BOMB,R.HARP,R.HOOK,R.BELL,R.WHALE:
			if v: u.target=v.id
			Tide.release(self,u,v,tx,draw_ty,draw_tx)
		R.SCARAB,R.FOX,R.HIVE,R.SAND,R.LION:
			Amber.release(self,u,v,tx,ty,draw_tx)
		R.FROG,R.BAT,R.DART,R.FAN,R.ROCKET,R.ENT:
			Grove.release(self,u,v,tx,ty,draw_tx)
		R.LAYER,R.POST,R.MIRAGE,R.WELDER,R.SCOPE,R.MAMMOTH:
			Steam.release(self,u,v,tx,draw_ty,draw_tx)
		R.GONG,R.PLATE,R.PARASOL,R.PUPPET,R.KOI,R.DANCE:
			Revel.release(self,u,v,tx,draw_ty,draw_tx)
		R.BANNER,R.SNOW,R.SHEARS,R.MILL,R.PHOENIX:
			Court.release(self,u,v,tx,draw_ty,draw_tx)


func _breathe(u: Unit):
	var end:=clampf(u.x+u.side*79,GATE[0],GATE[1])
	var focus: Unit=_living.get(u.target)
	_event("breath",u,end,focus.draw_y if focus else 177.,u.pulse,focus.draw_x if focus else end)
	u.pulse+=1
	for v in units:
		if v.hp<=0 or v.side==u.side: continue
		var dx: float=(v.x-u.x)*u.side
		if dx>=-3 and dx<=79 and absf(u.y-v.y)<13+dx*.26:
			_damage(u,v,u.power,0)
	if absf(u.x-GATE[1-u.team])<=73: _siege(u,u.power)


func _launch(u: Unit, v: Unit, power: int, volley: int) -> void:
	var s := Shot.new()
	_id += 1
	s.id = _id
	s.kind = u.kind
	s.side = u.side
	s.origin = u
	s.target = v.id if v != null else 0
	s.power = power
	s.volley=volley
	if v and u.kind==R.DART: v.darts+=1
	if not classic and v and u.kind==R.BOW:
		s.promise=_arrow_damage(v,power)
		if v.kind==R.GUARD and v.guarded%3==0: s.promise=roundi(s.promise*.42)
		v.incoming+=s.promise
	s.tx = v.x if v != null else GATE[1 - u.team]
	# Bow, staff and crozier tips in the release frame. Keep close shots facing forward.
	var offset := 9.0 if u.kind == 1 else (16.0 if u.kind == 3 else 11.0)
	if u.kind==R.ENGINE: offset=17.0
	elif u.kind==R.OWL: offset=14.0
	elif u.kind==R.POST: offset=18.0
	elif u.kind==R.MILL: offset=20.
	elif u.kind==R.SNOW: offset=13.
	s.ox = u.x + minf(offset, absf(s.tx - u.x) - 1.0) * u.side
	# Freeze the release point. If the recipient dies mid-flight, keep its last position.
	s.draw_tx = v.draw_x if v != null else s.tx
	s.draw_ox = u.draw_x + minf(offset, maxf(0.0, (s.draw_tx - u.draw_x) * u.side - 1.0)) * u.side
	s.oy = u.y - (8.0 if u.kind == R.BOW else (16.0 if u.kind == R.MAGE else 19.0))
	if not classic and u.kind in [R.BOW,R.MAGE,R.PRIEST]:
		s.oy-=u.air+float(u.kind==R.BOW)
	if u.kind==R.ENGINE: s.oy=u.y-11
	elif u.kind==R.OWL: s.oy=u.y-14
	elif u.kind==R.STAG: s.oy=u.y-10
	elif u.kind==R.POST: s.oy=u.line_y-19
	s.x = s.ox
	s.y = s.oy
	var foot := v.y if v != null else 178.0
	s.ty = foot - (18.0 if v == null or R.heavy(v.kind) else 9.0)
	if v: s.ty-=v.height
	# Travel time uses the same body radius for every weapon, independent of artwork.
	var distance := absf(s.tx - (u.x + 9.0 * u.side))
	s.arc = minf(30.0, distance * (0.21 if u.kind == 1 else 0.105)) + 8.0 * volley
	s.duration = maxf(0.12, distance / (208.0 if u.kind == 1 else 152.0)) + volley * 0.085
	if s.kind==R.BOW and u.raised: s.rise=5
	if s.kind==R.BOW and _block[u.team]:
		# Only the projection lengthens when a deep rank is shown farther
		# back. Interceptions and impact ticks still use simulation space.
		s.massed=true
		var length:=absf(s.draw_tx-s.draw_ox)
		var depth:=maxf(0,length-distance)
		s.loft=clampf(depth*.23+(u.row%3)*4+(u.id%5-2)*1.4,0,minf(53,length*.31))
	if s.kind==R.ENGINE:
		s.tx=clampf(u.x+(u.reach+40)*u.side,GATE[0],GATE[1])
		s.draw_tx=s.tx
		if v: s.ty=lerpf(s.oy,s.ty,minf(2.4,absf(s.tx-s.ox)/maxf(1,absf(v.x-s.ox))))
		s.arc=0
		s.duration=maxf(.08,absf(s.tx-s.ox)/295)
	if s.kind==R.RAVEN: Guardians.High.flight(s,u)
	if s.kind==R.OWL: s.arc=minf(distance*.12,9)
	if s.kind==R.POST: s.arc=9.+distance*.06
	if s.kind==R.BOMB or s.kind==R.WHALE: Tide.lob(s,u,v,self)
	if s.kind==R.HIVE or s.kind==R.FOX: Amber.launch(self,s,u)
	if s.kind==R.DART or s.kind==R.ROCKET: Grove.launch(s,u)
	if s.kind in [R.MILL,R.SNOW,R.PHOENIX]: Court.launch(self,s,u,v)
	if s.kind in Revel.PROJECTILES: Revel.launch(s,u)
	s.start_shift=u.dy
	if s.kind==R.SNOW: s.end_shift=u.floor_shift
	elif v and s.kind==R.ENGINE:
		var along:=clampf((v.draw_x-s.draw_ox)/(s.draw_tx-s.draw_ox) if absf(s.draw_tx-s.draw_ox)>.5 else 1.,.35,1.)
		s.end_shift=clampf((v.draw_y-(18 if R.heavy(v.kind) else 9)-lerpf(s.oy,s.ty,along)-u.dy*(1.-along))/along,-116.,42.)
	elif v and s.kind not in [R.BOMB,R.WHALE,R.FOX] and volley>=0: s.end_shift=v.dy
	shots.append(s)
	_event("shoot", u, s.tx, foot, volley, s.draw_tx)


func _arrow_damage(v: Unit,power: int) -> int:
	if R.heavy(v.kind): return roundi(power*1.65)
	if R.soaring(v.kind): return roundi(power*1.38)
	return power


func _fly(s: Shot, dt: float) -> void:
	var prev:=s.x
	s.phase = minf(1.0, s.phase + dt / s.duration)
	var v: Unit = _living.get(s.target)
	var lobbed:=s.kind==R.BOMB or s.kind==R.WHALE
	if s.kind==R.FOX:
		if s.returned:
			s.tx=s.origin.x+8*s.side
			s.draw_tx=s.origin.draw_x+8*s.side
			s.ty=s.origin.line_y-10
			s.end_shift=s.origin.dy
	elif v != null and s.kind not in [R.ENGINE,R.SNOW,R.PHOENIX] and not lobbed and s.volley>=0:
		s.tx = v.x
		s.draw_tx = v.draw_x
		s.end_shift=v.dy
		s.ty = v.line_y - (18.0 if R.heavy(v.kind) else 9.0)
	s.x = lerpf(s.ox, s.tx, s.phase)
	s.y = lerpf(s.oy, s.ty, s.phase) - 4.0 * s.arc * s.phase * (1.0 - s.phase)
	s.angle = atan2(s.ty - s.oy - 4.0 * s.arc * (1.0 - 2.0 * s.phase), s.tx - s.ox)
	if s.kind==R.SNOW:
		Court.roll(self,s,prev)
		return
	if s.kind==R.PHOENIX or s.kind==R.MILL:
		Court.impact(self,s,v,dt)
		return
	if s.kind==R.FOX:
		Amber.crescent(self,s,prev)
		return
	if s.kind==R.DART or s.kind==R.ROCKET:
		Grove.impact(self,s,v,dt)
		return
	if s.kind==R.HIVE:
		Amber.sting(self,s,v,dt)
		return
	if lobbed:
		Tide.impact(self,s,dt)
		return
	if s.kind==R.ENGINE:
		_pierce(s,prev)
		return
	if s.phase < 1.0:
		return
	if s.kind in Revel.PROJECTILES:
		Revel.impact(self,s,v)
		return
	var u := s.origin
	if v and Amber.burrowed(v) and s.kind==R.BOW:
		v.incoming-=s.promise
		_event("shaft",u,s.tx,v.y,s.side,s.draw_tx)
		return
	if s.kind == 3:
		var ty := v.y if v != null else clampf(s.ty + 9.0, 162.0, 193.0)
		_event("fire", u, s.tx, s.draw_y+9 if s.target else ty, 0, s.draw_tx)
		_blast(u, s.tx, ty, s.power, 36.0, 0)
	elif s.kind==R.OWL:
		_event("freeze",u,s.tx,s.draw_y+7,0,s.draw_tx)
		for victim in units:
			if victim.hp<=0 or victim.side==s.side or absf(victim.x-s.tx)>24: continue
			if victim!=v and absf(victim.line_y-s.ty-9)>18: continue
			victim.chill=2.05
			_damage(u,victim,s.power if victim==v else roundi(s.power*.41),0)
	elif v != null:
		v.incoming-=s.promise
		var power := _arrow_damage(v,s.power) if u.kind==R.BOW else s.power
		if s.kind==R.BOW and v.kind==R.GUARD and v.guarded%3==0:
			_event("deflect",v,s.tx,s.draw_y,s.side,s.draw_tx)
		_damage(u, v, power, 0)
	elif s.kind==R.BOW and s.target>0:
		_event("shaft",u,s.tx,clampf(s.ty+9,162,193),s.side,s.draw_tx)
	if s.target == 0 and s.kind != 3:
		_siege(u, s.power)


func _pierce(s: Shot,prev: float) -> void:
	# A bolt follows its release vector. Test the whole segment so a fast
	# projectile cannot tunnel through a target or strike the same body twice.
	for v in units:
		if v.hp<=0 or v.side==s.side or v.id in s.pierced: continue
		var r:=_radius(v)+3
		if (v.x-prev)*s.side< -r or (v.x-s.x)*s.side>r: continue
		var h:=18 if R.heavy(v.kind) else 9
		if v.id!=s.target and absf(v.line_y-h-s.y)>h+4: continue
		var amount:=roundi(s.power*pow(.69,s.pierced.size()))
		s.pierced.append(v.id)
		_damage(s.origin,v,amount,1 if s.pierced.size()==1 else 0)
		if s.pierced.size()>=3:
			s.phase=1
			return
	if s.phase>=1 and s.target==0:
		_siege(s.origin,roundi(s.power*pow(.69,s.pierced.size())))


func _blast(u: Unit, tx: float, ty: float, power: int, radius: float, force: int) -> void:
	for v in units:
		if v.side == u.side or v.hp <= 0:
			continue
		if R.soaring(v.kind) and u.kind==R.TITAN and force<2 and v.dive<.5: continue
		var distance := absf(v.x - tx) + absf(v.y-v.height-ty) * 0.42
		if distance <= radius:
			_damage(u, v, roundi(power * (1.0 - 0.54 * distance / radius)), force)
	var gate_distance := absf(GATE[1 - u.team] - tx)
	if gate_distance <= radius:
		_siege(u, roundi(power * (1.0 - 0.72 * gate_distance / radius)))


func _damage(u: Unit, v: Unit, power: int, force: int, echo:=false) -> void:
	# A mirror may have finished an earlier target in the same splash.
	if v.hp<=0: return
	var blocked := false
	if not echo and power>0:
		if v.kind==R.PARASOL and Revel.dodge(self,u,v): return
		if u.hushed_until>elapsed:
			power=Revel.soften(self,u,power)
			force=0
		if v.tiger_until>elapsed: power+=Revel.rake(self,u,v)
	if tailwind and u.team==0 and not echo and R.airborne(u.kind): power=roundi(power*Clouds.LIFT)
	if v.chill>0 and not echo and (u.kind==R.MAGE or u.kind==R.DRAGON or u.kind==R.WELDER or u.kind==R.PHOENIX):
		power=roundi(power*1.56)
		v.chill=0
		_event("shatter",u,v.x,v.draw_y,power,v.draw_x)
	if _shells[v.team]>0 and u.kind==R.BOW and not echo:
		power=Tide.intercept(self,u,v,power)
	if v.exposed>0: power=roundi(power*1.36)
	if u.kind==R.MOLE and R.heavy(v.kind) and not echo: power=roundi(power*1.56)
	if v.kind==R.SCARAB:
		power=Amber.deflect(self,v,power)
	if v.kind==R.CRAB:
		if force>0 and v.carapace>0:
			v.carapace-=1
			v.block=1
			_event("shell",v,v.x,v.draw_y,power,v.draw_x)
			power=roundi(power*.54)
		force=0
	if v.kind == 0 and u.kind <= 2 and not echo:
		blocked = v.guarded % 3 == 0 or u.charged
		v.guarded += 1
		if blocked:
			power = roundi(power * 0.42)
			force = 0
			v.block = 1.0
	var absorb := mini(power, v.shield)
	v.shield -= absorb
	power -= absorb
	var suffered:=mini(power,v.hp)
	v.hp = maxi(0, v.hp - power)
	if suffered>0:
		if v.kind==R.RAVEN and not echo and u.kind in Guardians.High.ARCHERS: Guardians.High.scatter(self,v)
		if v.kind==R.MAMMOTH: v.heat=mini(3,v.heat+1)
		if not echo and v.glass_end>elapsed and v.glass_budget>0:
			Steam.transfer(self,u,v,suffered)
	v.flash = 1.0
	v.tilt = 0.18 if blocked else 0.45
	_event("block" if blocked or power == 0 else "hit", v, u.x, u.y, power, u.draw_x)
	if v.hp<=0 and (v.kind==R.PHOENIX or v.thread_until>elapsed) and Court.hold(self,v): return
	if v.banner_until>elapsed and force>0:
		force=0
		_event("hold",v,v.x,v.draw_y,0,v.draw_x)
	if force > 0 and not R.heavy(v.kind) and v.stagger <= 0.0 and power > 0:
		v.state = "hit"
		v.phase = 0.0
		v.push = 67.0 if force == 1 else 102.0
		v.lift = 46.0 if force == 1 else 73.0
		v.tilt = 1.0
		v.stagger = 0.84
	elif power * 5 >= v.max_hp and v.stagger <= 0.0 and v.state in ["idle", "walk"]:
		v.state = "hit"
		v.phase = 0.32
		v.stagger = 0.75
	if v.hp > 0:
		if not v.awake and v==boss and v.hp*2<=v.max_hp: Guardians.awaken(self,v)
		return
	if v==boss: boss=null
	v.broken_egg=v.state=="egg"
	v.state = "death"
	v.phase = 0.0
	v.push = maxf(v.push, 62.0)
	v.lift = maxf(v.lift, 52.0)
	_living.erase(v.id)
	_files[v.team * FILES + v.row].erase(v)
	_count[v.team] -= 1
	if R.soaring(v.kind): _fliers[v.team]-=1
	if v.kind==R.CRAB: _shells[v.team]-=1
	_event("death", v, u.x, u.y, 0, u.draw_x)
	if v.side == -1 and BOUNTY[v.kind]>0:
		kills += 1
		gold += BOUNTY[v.kind]
		_event("gold", v, GATE[0], 178.0, BOUNTY[v.kind])


func regrouping() -> bool:
	return relief>0 and _queue.is_empty() and result==0

func siege_bonus() -> float:
	return 0.0 if classic else clampf((elapsed-108.0)/45.0,0,1.8)


func _siege(u: Unit, power: int) -> void:
	var team := 1 - u.team
	if u.hushed_until>elapsed: power=Revel.soften(self,u,power)
	var rally:=1.22 if u.banner_until>elapsed else 1.
	if tailwind and u.team==0 and R.airborne(u.kind): rally*=Clouds.LIFT
	var amount := roundi(power * SIEGE[u.kind]*(1.0+siege_bonus())*rally)
	castle_hp[team] = maxi(0, castle_hp[team] - amount)
	_event("siege", u, GATE[team], 178.0, amount)
	if castle_hp[team] > 0:
		return
	result = u.side
	shots.clear()
	for v in units:
		if v.hp > 0:
			# A protected nest stays a nest when the battle clock stops.
			if v.state!="egg":
				v.state = "victory" if v.side == result else "idle"
				v.phase = _rng.randf()
			v.air = 0.0
			v.dive = 0.0
			v.chill = 0.0
			v.bound=0
			v.thorn=0
			v.glass_end=0
			v.express_until=0
			v.thread_until=0
			v.banner_until=0
			v.hushed_until=0
			v.tiger_until=0
			v.claws=0
			v.pearls=0
			v.darts=0
			v.incoming = 0
			v.beat = 0
			v.exposed = 0
			v.haul = 0
			v.tilt = 0.0
			v.flash = 0.0
			v.block = 0.0
	_signal_event("win", u.kind, result, GATE[team], kills)
