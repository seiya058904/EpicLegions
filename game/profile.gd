extends RefCounted
## Alternating generation files keep the last complete campaign if a write is interrupted.
const PRICES := [0,2,3,4,5]
const R = preload("res://game/roster.gd")
const STRIDE := 256
const VOYAGE := preload("res://game/voyage.gd").ROUTE
const Railway=preload("res://game/railway.gd")
const RAIL:=Railway.ROUTE
const Clouds=preload("res://game/clouds.gd")
const SKY:=Clouds.ROUTE
const MAIN_COUNT := 24
const RECORDS := (SKY+1)*8
# Timed stars reward efficient counters. First wins, training and combat
# are independent of these targets. Imported battles retain their old clock.
const GOALS=[
	[49,46,48,55,54,61,57,78], [46,54,46,51,54,58,60,76],
	[46,55,48,55,54,63,60,78], [47,49,57,51,56,65,60,70],
	[47,48,49,57,56,52,65,61], [46,47,52,60,54,65,57,61]]
const DEFAULT := "user://legions3-"
const SECOND := "user://legions2-"
const MAX_SLOT := 1048576
const OLD := "user://legions"
var levels := R.ranks([])
var squad := []
var stars := []
var best := []
var seals := 0
var tier := 0
var stage := 0
var song := true
var sounds := true
var song_level := 5
var sfx_level := 5
var shake := true
var full := false
var resume := {}
var generation := 0
var base := DEFAULT
var failed := false
# A checkpoint must replay with its original ranks, even after another pause.
var training_from:=-1
var refunded:=0

var _initial:=[null,null]
var _damaged:=[false,false]
var _latest:=-1
var _future:=false
var conflict:=false
var recovered:=false
var migrated:=false

func _init(path := DEFAULT, sources: Array=[]):
	base = path
	for i in RECORDS:
		stars.append(0)
		best.append(0)
	_read_pair(path)
	recovered=_damaged.has(true)
	# Never write to a previous edition, even while replaying its checkpoint.
	for previous in ([SECOND,OLD] if path==DEFAULT else sources):
		if generation!=0: break
		_read_pair(previous)
		migrated=generation!=0
	train_veterans()

func _contents(file: String):
	if not FileAccess.file_exists(file): return null
	var stream:=FileAccess.open(file,FileAccess.READ)
	if not stream or stream.get_length()>MAX_SLOT: return false
	var bytes:=stream.get_buffer(stream.get_length())
	if bytes.size()!=stream.get_length(): return false
	return bytes

func _read_pair(prefix: String):
	for slot in 2:
		var file := prefix+str(slot)+".sav"
		var bytes=_contents(file)
		if prefix==base:
			_initial[slot]=bytes
			_damaged[slot]=bytes!=null
		if not bytes is PackedByteArray or bytes.is_empty(): continue
		var parser := JSON.new()
		if parser.parse(bytes.get_string_from_utf8())!=OK: continue
		var raw = parser.data
		if prefix==base and raw is Dictionary and _integer(raw.get("version"),8,2147483647):
			_future=true
		if not _valid(raw) or int(raw.generation)==0: continue
		if prefix==base: _damaged[slot]=false
		if int(raw.generation)<=generation: continue
		if prefix==base: _latest=slot
		for key in ["tier","stage","seals","generation"]:
			set(key,int(raw[key]))
		for key in ["levels","stars","best"]:
			set(key,raw[key].map(func(x):return int(x)))
		for key in ["song","sounds","shake","full","resume"]:
			set(key,raw[key])
		for key in ["song_level","sfx_level"]:
			set(key,int(raw[key]) if _integer(raw.get(key),1,5) else 5)
		levels=R.ranks(levels)
		while stars.size()<RECORDS:
			stars.append(0)
			best.append(0)
		# Keep unfinished campaigns on their original page count. Inserting
		# another company must not shift the player's saved shortcut page.
		if not resume.is_empty() and raw.levels.size()<unlocked() and not resume.has("roster"):
			resume.roster=raw.levels.size()
		training_from=int(raw.get("trained",0)) if raw.version>=4 else 0
		# A stale convenience preset never invalidates a completed campaign.
		squad=decode_squad(raw.get("squad",[]))
		if raw.version<7 and not resume.is_empty(): resume.old_clock=true
		if raw.version==1 and not resume.is_empty():
			resume.rules=1
			for i in resume.input.size():
				var v:=int(resume.input[i])
				resume.input[i]=v/10*STRIDE+v%10

func train_veterans():
	if not resume.is_empty() or training_from<0: return
	# Reimburse training already paid for on an earlier version. Rank never
	# goes down, and recording the trained prefix makes this idempotent.
	for kind in range(training_from,unlocked()):
		var floor_level:=R.join_level(kind)
		for rank in range(1,mini(floor_level,levels[kind])):
			refunded+=PRICES[rank]
			seals+=PRICES[rank]
		levels[kind]=maxi(levels[kind],floor_level)
	training_from=-1

func decode_squad(value) -> Array:
	var permitted:=mini(unlocked(),int(resume.get("roster",R.COUNT)))
	if permitted<=R.PAGE or not value is Array or value.size()!=R.PAGE: return []
	var slots: Array=[]
	for k in value:
		if not _integer(k,0,permitted-1) or slots.has(int(k)): return []
		slots.append(int(k))
	return [] if slots==range(R.PAGE) else slots

func save_squad(slots: Array) -> bool:
	if not resume.is_empty() or unlocked()<=R.PAGE: return false
	var updated:=decode_squad(slots)
	if updated.is_empty() and slots!=range(R.PAGE): return false
	var prev:=squad
	squad=updated
	if save(): return true
	squad=prev
	return false

func _integer(n,lo: int,hi: int) -> bool:
	return (n is int or n is float) and n >= lo and n <= hi and int(n)==n

func _valid(d) -> bool:
	if not d is Dictionary or not _integer(d.get("version"),1,7): return false
	var legacy: bool=d.version==1
	# Preserve earlier army expansions when new companies are added to the end.
	var count:=6 if legacy else R.COUNT
	if not legacy and d.get("levels") is Array and d.levels.size() in [12,18,24,30,36,42]:
		count=d.levels.size()
	for k in ["generation","seals","stage","tier"]:
		if not _integer(d.get(k),0,2000000000): return false
	var records:=MAIN_COUNT if d.version<=2 else (32 if d.version<=4 else (40 if d.version==5 else RECORDS))
	if d.tier*8>=records or d.stage>7: return false
	for k in ["song","sounds","shake","full"]:
		if not d.get(k) is bool: return false
	for k in ["levels","stars","best"]:
		if not d.get(k) is Array or d[k].size()!=(count if k=="levels" else records): return false
		for n in d[k]:
			if not _integer(n,1 if k=="levels" else 0,5 if k=="levels" else (3 if k=="stars" else 1000000)): return false
	var done := 0
	for i in MAIN_COUNT:
		if d.stars[i]==0: continue
		if i!=done: return false
		done+=1
	var charted:=0
	for i in range(MAIN_COUNT,records):
		if d.stars[i]==0: continue
		if done<8 or i!=MAIN_COUNT+charted: return false
		charted+=1
	if d.tier>=VOYAGE:
		# The side routes form a second branch, independent of elite and crown.
		if done<8 or (d.tier-VOYAGE)*8+d.stage>charted: return false
	elif d.tier*8+d.stage>done: return false
	var allowed := mini(count,R.unlocks(done+charted))
	if d.version>=4 and not _integer(d.get("trained"),0,allowed): return false
	for i in range(allowed,count):
		if d.levels[i]!=1: return false
	if not d.get("resume") is Dictionary: return false
	var r: Dictionary = d.resume
	if not r.is_empty():
		if not r.get("old_clock",false) is bool: return false
		if not _integer(r.get("rules",2),1,3): return false
		var stride:=10 if legacy else STRIDE
		if r.get("rules",2)==1: allowed=mini(6,allowed)
		if r.has("roster"):
			if not _integer(r.roster,6,allowed) or int(r.roster)%R.PAGE: return false
			allowed=int(r.roster)
		if not _integer(r.get("tick"),0,108000) or not _integer(r.get("seed"),1,2000000000): return false
		if not r.get("input") is Array or r.input.size()>4096: return false
		var last := 0
		for event in r.input:
			if not _integer(event,0,int(r.tick)*stride+allowed-1) or int(event)%stride>=allowed or int(event)/stride<last: return false
			last=int(event)/stride
	return true

# Archive damaged bytes before this slot is needed again. Never overwrite
# an undecodable file without first verifying its recovery copy.
func _preserve(slot: int) -> bool:
	if not _damaged[slot]: return true
	var bytes=_initial[slot]
	if not bytes is PackedByteArray: return false
	for n in 100:
		var copy:=base+"recovery-%d-%02d.bak"%[slot,n]
		if FileAccess.file_exists(copy):
			if _contents(copy)==bytes: return true
			continue
		var file:=FileAccess.open(copy,FileAccess.WRITE)
		if not file: return false
		file.store_buffer(bytes)
		file.flush()
		file.close()
		return _contents(copy)==bytes
	return false

func save() -> bool:
	var data := {"version":7,"generation":generation+1,"squad":squad,
		"trained":unlocked() if training_from<0 else mini(unlocked(),training_from)}
	for key in ["tier","stage","seals","levels","stars","best","song","sounds","song_level","sfx_level","shake","full","resume"]:
		data[key] = get(key)
	if not _valid(data):
		failed=true
		return false
	failed=true
	# A restored backup may have the "wrong" parity. Always preserve the slot
	# we actually loaded. Also reject stale sessions before touching either.
	for i in 2:
		var bytes=_contents(base+str(i)+".sav")
		if bytes is bool or _future or typeof(bytes)!=typeof(_initial[i]) or bytes!=_initial[i]:
			conflict=true
			return false
	var slot:=1-_latest if _latest>=0 else (generation+1)%2
	if not _preserve(slot): return false
	var path:=base+str(slot)+".sav"
	var raw:=JSON.stringify(data).to_utf8_buffer()
	if raw.size()>MAX_SLOT: return false
	var file:=FileAccess.open(path,FileAccess.WRITE)
	if not file: return false
	file.store_buffer(raw)
	file.flush()
	var status:=file.get_error()
	file.close()
	var written=_contents(path)
	if status!=OK or not written is PackedByteArray or written!=raw:
		_initial[slot]=written
		_damaged[slot]=true
		return false
	_initial[slot]=written
	_damaged[slot]=false
	_latest=slot
	generation+=1
	conflict=false
	failed=false
	return true

func completed()->int:
	return RECORDS-stars.count(0)

func unlocked() -> int:
	return R.unlocks(completed())

func has_route(t: int) -> bool:
	if t==SKY: return cleared(RAIL)==8
	if t==RAIL: return cleared(VOYAGE)==8
	if t==VOYAGE: return cleared(0)==8
	return t==0 or (t>0 and t<VOYAGE and cleared(t-1)==8)

func scenery() -> int:
	return stage+maxi(0,tier-2)*8

func cleared(t: int) -> int:
	for i in 8:
		if stars[t*8+i]==0: return i
	return 8

func buy(kind: int) -> bool:
	if kind<0 or kind>=unlocked() or levels[kind]>=5 or not resume.is_empty(): return false
	var price: int = PRICES[levels[kind]]
	if seals<price: return false
	seals-=price
	levels[kind]+=1
	if save(): return true
	levels[kind]-=1
	seals+=price
	return false

func goal() -> int:
	if not resume.get("old_clock",false): return GOALS[tier][stage]
	if tier==SKY: return Clouds.GOALS[stage]
	if tier==RAIL: return Railway.GOALS[stage]
	if tier==VOYAGE: return [58,63,71,76,68,77,83,94][stage]
	return [47,45,48,63,59,65,69,91][stage]+[0,8,12][tier]

func first_reward() -> int:
	return 4+stage/2+(tier-2 if tier>=VOYAGE else tier)

func finish(won: bool,hp: float,kills: int,seconds: int) -> Dictionary:
	var target:=goal()
	resume={}
	train_veterans()
	var index := stage+8*tier
	var count := int(won)+int(won and hp>=.65)+int(won and hp>=.65 and seconds<=target)
	var reward := int(kills>0)
	var fresh: bool = stars[index]==0 and won
	var before := unlocked()
	if won:
		reward = first_reward() if fresh else 2
		if stars[index]>0 and stars[index]<count: reward+=1
		stars[index] = maxi(stars[index],count)
		if best[index]==0 or seconds<best[index]:
			best[index]=seconds
	seals+=reward
	for recruit in range(before,unlocked()):
		levels[recruit]=maxi(levels[recruit],R.join_level(recruit))
	save()
	return {"goal":target,"stars":count,"reward":reward,"fresh":fresh,"new_unit":before if unlocked()>before else -1}
