extends SceneTree
## Frozen 1.0.0 observations. The pseudo-player supplies only legal taps.
const Profile=preload("res://game/profile.gd")
const Scene=preload("res://main.tscn")
var failures:=0

func check(ok: bool,note: String):
	if ok: return
	push_error(note)
	failures+=1

func signature(b) -> int:
	var state=[b.castle_hp,b.kills,b.gold,b.wave_index,b.result]
	for u in b.units:
		state.append([u.id,u.kind,u.side,u.hp,roundi(u.x*1000),u.y,u.swings,u.state,roundi(u.phase*10000)])
	for s in b.shots:
		state.append([s.id,s.kind,s.side,s.target,roundi(s.x*1000),roundi(s.y*1000)])
	return JSON.stringify(state).hash()

func _initialize():
	call_deferred("run")

func run():
	var prefix:=preload("res://tests/slots.gd").fresh("legacy")
	var stars:=[]
	var best:=[]
	for i in 24:
		stars.append(2 if i<7 else 0)
		best.append(65 if i<7 else 0)
	var inputs:=[0,181,1080,1263,2521,7565,8280,9541,11164,13143,13320,13861,15482,16381,
		17100,17821,18540,20343,21241,23945,24300,25201,26464,27363,28080,28801,30242,31141,
		31500,32581,32760,33843,34921]
	var raw:={"version":1,"generation":7,"levels":[4,4,3,3,2,2],"stage":7,"tier":0,"seals":11,
		"full":false,"shake":true,"song":false,"sounds":false,"stars":stars,"best":best,
		"resume":{"tick":3600,"seed":3,"input":inputs}}
	var file:=FileAccess.open(prefix+"1.sav",FileAccess.WRITE)
	file.store_string(JSON.stringify(raw))
	file.close()
	var g=Scene.instantiate()
	g.test_mode=true
	g.save_path=prefix
	root.add_child(g)
	g.set_process(false)
	check(g.screen=="pause" and g.sim.classic and g.sim.unlocked==6,"1.0 campaign did not resume under 1.0 rules")
	check(g.profile.seals==11 and g.profile.levels.size()==Profile.R.COUNT,"Upgrade credit lost")
	check(g.profile.levels.slice(0,6)==raw.levels and g.profile.levels[6]==1,"Legacy ranks")
	check(g.orders.size()==33 and signature(g.sim)==3701165494,"1.0 fight diverged at 3600")
	g.activate("resume")
	for i in 180: g._tick()
	check(signature(g.sim)==4235255403,"1.0 fight diverged at 3780")
	g.activate("pause")
	var p=Profile.new(prefix)
	check(p.resume.get("rules")==1 and p.generation==8 and p.resume.input.size()==33,"Reload rules")
	g.activate("abandon")
	g.activate("map")
	g.activate("start")
	check(not g.sim.classic and g.sim.unlocked==9,"Next battle should unlock new troops")
	await create_timer(.1).timeout
	g.sound.stop()
	await create_timer(.18).timeout
	g.free()
	await process_frame
	print("Legacy checks failures=",failures)
	quit(int(failures>0))
