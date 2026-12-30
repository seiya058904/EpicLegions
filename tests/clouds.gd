extends "res://tests/company.gd"
## The wind is part of simulation time. Interrupt on both edges of a gust.
const Route=preload("res://game/clouds.gd")
const PLAN="010181"

func _initialize():
	base=preload("res://tests/slots.gd").fresh("high-road")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func timetable():
	var b:=B.new()
	b.setup(0,R.ranks([]),5,12)
	b.next_wave=99999
	for n in range(1,4201):
		b.step(DT)
		if n%60==0 or n%60==59:
			var active:=n>=600 and (n-600)%1080<300
			expect(b.tailwind==active,"Gust boundary "+str(n))
	var bells:=0
	for event in b.events:
		if event.type=="breeze": bells+=1
	expect(bells==4,"Missed or repeated wind event")
	for team in [1,-1]:
		for k in [R.HAWK,R.DRAGON,R.BELL,R.WHALE,R.POST,R.PHOENIX,R.BOW,R.RAM,R.BOAR]:
			b.setup(0,R.ranks([]),5,1)
			b.next_wave=9999
			b.elapsed=9.99
			b.step(DT)
			var u=place(b,k,team,170)
			var v=place(b,R.TITAN,-team,230)
			b._walk(u,DT,99.)
			var rate:=Route.PACE if team>0 else 1.
			expect(is_equal_approx(u.travel,R.SPEED[k]*DT*rate),"Wind speed changed wrong march")
			var strength:=Route.LIFT if R.airborne(k) and team>0 else 1.
			b._damage(u,v,100,0)
			expect(v.max_hp-v.hp==roundi(100*strength),"Wind hit mismatch "+R.NAMES[k])
			var health: int=v.hp
			b._damage(u,v,20,0,true)
			expect(health-v.hp==20,"Wind applied twice to a mirror echo")
			b._siege(u,100)
			expect(b.castle_max[v.team]-b.castle_hp[v.team]==roundi(100*R.SIEGE[k]*strength),"Wind siege mismatch")
			b.setup(0,R.ranks([]),0)
			expect(not b.tailwind and is_inf(b.gust),"Gust leaked into the valley")
	for j in 8:
		var fresh:={}
		for i in 36:
			var wave:=B.formation(j,Route.ROUTE,i)
			expect(not wave.is_empty(),"Empty cloud wave")
			for code in wave+Route.RESERVE[j]:
				var kind:=R.CODES.find(code)
				expect((kind>=0 and kind<R.COUNT) or R.guardian(kind),"Invalid guest "+code)
				fresh[kind]=true
		expect(fresh.size()>=8,"Narrow lineup")
		for k in B.scouts(j,5): expect(k in fresh,"Scouting mismatch")

func legacy():
	# A version 5 side-route save with no elite or crown victories, including a preset.
	var p:=Profile.new(base)
	p.tier=4
	p.stage=7
	for i in range(40):
		if i>=8 and i<24: continue
		p.stars[i]=1+i%3
		p.best[i]=80-i
	for i in p.unlocked(): p.levels[i]=maxi(3,R.join_level(i))
	p.squad=[0,1,8,5,4,3]
	p.seals=15
	p.song=false
	p.sounds=false
	expect(p.save(),"Failed to prepare branch")
	var path:=base+"1.sav"
	var raw=JSON.parse_string(FileAccess.get_file_as_string(path))
	raw.version=5
	raw.stars=raw.stars.slice(0,40)
	raw.best=raw.best.slice(0,40)
	var file=FileAccess.open(path,FileAccess.WRITE)
	file.store_string(JSON.stringify(raw))
	file.close()
	var old:=Profile.new(base)
	expect(old.generation==1 and old.completed()==24 and old.levels==p.levels and old.seals==15 and old.squad==p.squad,"Version 5 ranks changed")
	expect(old.stars==p.stars and old.best==p.best and old.has_route(5) and old.cleared(5)==0,"Old campaign overwritten")
	var withheld: Dictionary=raw.duplicate(true)
	withheld.tier=5
	withheld.stage=0
	expect(not old._valid(withheld),"Uncharted tier in old data")
	old.tier=5
	old.stage=0
	old.stars[39]=0
	expect(not old.has_route(5) and not old.save(),"Missing star terminal")
	old.stars[39]=1
	old.stars[41]=1
	expect(not old.save(),"Skipped harbour")
	old.stars[41]=0
	old.stage=2
	expect(not old.save(),"Locked game selectable")
	expect(Profile.new(base).generation==1,"Invalid generation displaced valid data")

func pause_load():
	await press("pause")
	var before:=[state(),g.sim.tailwind,g.sim.gust,g.scenery,g.profile.completed()]
	await leave()
	await enter()
	expect(g.screen=="pause" and before==[state(),g.sim.tailwind,g.sim.gust,g.scenery,g.profile.completed()],"Gust desync in replay")
	await press("resume")

func run():
	timetable()
	await enter()
	await press("map")
	await press("tier_5")
	expect(g.profile.tier==0 and g.ttl>0,"Clouds revealed early")
	await leave()
	base+="-branch-"
	legacy()
	await enter()
	await press("map")
	await press("tier_5")
	await press("stage_1")
	expect(g.scenery==24 and g.profile.stage==0,"Skipped first island")
	g.ttl=0
	g.world_time=3.83
	await record("cloud-map")
	await press("start")
	for stage in 8:
		expect(g.screen=="fight" and g.scenery==24+stage and g.profile.tier==5 and g.profile.stage==stage,"Wrong sky berth")
		g._begin(2)
		var j:=0
		while g.sim.result==0 and g.ticks<14400:
			if g.ticks%18==0:
				var k:=R.CODES.find(PLAN[j%PLAN.length()])
				if g.sim.can_summon(k):
					key(KEY_1+g.profile.squad.find(k))
					j+=1
			g._tick()
			g.t+=DT
			if g.ticks in [499,658,882,1310,1758,1967,2354]: await record("cloud-%d-%d"%[stage,g.ticks])
			if g.ticks in [599+stage%3,899+stage%3]: await pause_load()
			if g.ticks%240==0: await process_frame
		print("Cloud island ",stage+1," victory=",g.sim.result==1," elapsed=",snappedf(g.sim.elapsed,.1)," orders=",j)
		if g.sim.result!=1:
			expect(false,"Unbroken cloud "+str(stage))
			await leave()
			quit(1)
			return
		expect(g.profile.stars[40+stage]>0 and g.profile.completed()==25+stage and not g.profile.failed and g.profile.cleared(1)==0,"Other branch changed")
		while g.screen=="fight": g._tick()
		g.t+=1.
		await draw()
		if stage==7:
			await record("cloud-end")
			await press("title")
			break
		await press("next")
	await leave()
	await enter()
	expect(g.profile.cleared(5)==8 and g.profile.completed()==32,"Wind Court save lost")
	await press("map")
	g.world_time=5.4
	await record("cloud-return")
	for i in [1,0,3,4,5]:
		await press("tier_"+str(i))
		expect(g.profile.tier==i,"Unreachable route "+str(i))
	await press("stage_3")
	expect(g.scenery==27 and g.ui.map_reward().contains("最快"),"Missing wind chart record")
	await leave()
	print("High road checks=",checks," errors=",errors)
	quit(int(errors>0))
