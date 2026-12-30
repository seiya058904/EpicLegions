extends "res://tests/company.gd"
## Live scene from a v4 coast clear through all eight railway stations.
const Rail=preload("res://game/railway.gd")
const PLAN="01031501430121"
const RANKS=[5,5,4,4,3,3,4,3,3,3,2,2,2,2,2,2,2,3]
func _initialize():
	base=preload("res://tests/slots.gd").fresh("rail")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func platform():
	for i in 8:
		for mode in [0,1,2]:
			var b=B.new()
			b.setup(i,R.ranks([]),Rail.ROUTE,2)
			b.next_wave=999
			if mode>0:
				for n in (1 if mode==1 else B.LIMIT): place(b,R.GUARD,1,48)
			b.elapsed=Rail.FIRST-1.25-DT*1.5
			b.events.clear()
			for n in 4:
				b.step(DT)
				var cues: Array=b.events.filter(func(e): return e.type=="approach")
				expect(cues.size()==int(n>=1),"Early or duplicate train call")
				if n==1 and not cues.is_empty():
					expect(cues[0].kind==Rail.GUESTS[i] and cues[0].value==0,"Wrong whistle")
			b.elapsed=Rail.FIRST-DT*1.5
			b.step(DT)
			expect(b.arrivals==0 and b.arrival==Rail.FIRST,"Early arrival")
			var cash: int=b.gold
			b.step(DT)
			expect(b.arrival==Rail.FIRST+Rail.INTERVAL,"Missed timetable")
			expect(b.arrivals==int(mode==1),"Empty field or overflow")
			var ring: Array=b.events.filter(func(e): return e.type=="guest")
			expect(ring.size()==int(mode==1),"Ticket bell without passenger")
			expect(b.gold==cash and b.cooldowns[Rail.GUESTS[i]]==0,"Guest charged a fee")
			if mode==1:
				var u=b._living[b._id]
				expect(u.kind==Rail.GUESTS[i] and u.rank==3 and u.side==1,"Unexpected passenger")
				simulate(b,20)
				expect(b.arrivals==1,"Passenger duplicate")
	# A missed departure must never switch the order of the two guests.
	for stage in 8:
		var b=B.new()
		b.setup(stage,R.ranks([]),Rail.ROUTE,2)
		b.next_wave=999
		b.elapsed=Rail.FIRST
		Rail.board(b)
		expect(b.arrivals==0 and b.passenger_id==0,"Empty platform changed passenger")
		place(b,R.GUARD,1,48)
		for ride in range(1,6):
			var at: float=Rail.FIRST+Rail.INTERVAL*ride
			var expected: int=Rail.SPECIALISTS[stage] if ride%2==1 else Rail.GUESTS[stage]
			expect(at==b.arrival and Rail.passenger(stage,at)==expected,"Timetable mismatch")
			b.events.clear()
			b.elapsed=at-1.25
			Rail.board(b,DT)
			expect(b.events.size()==1 and b.events[0].type=="approach" and b.events[0].kind==expected and b.events[0].value==ride%2,"Wrong service call")
			b.elapsed=at
			var have: int=b.gold
			var delay: float=R.CD[expected]*.5
			b.cooldowns[expected]=delay
			Rail.board(b)
			var member=b._living.get(b.passenger_id)
			expect(member and member.kind==expected and member.rank>=3 and b.welcomed==at,"Wrong guest")
			expect(b.gold==have and b.cooldowns[expected]==delay and b.arrivals==ride,"Charged for a guest")
		b.setup(stage,R.ranks([]),Rail.ROUTE,2)
		expect(b.passenger_id==0 and b.arrivals==0 and b.welcomed<0,"Stale reception")
	var visitors:=[]
	for i in 8:
		if not visitors.has(Rail.SPECIALISTS[i]): visitors.append(Rail.SPECIALISTS[i])
		for index in 45:
			for code in Rail.formation(i,index):
				expect(R.CODES.find(code)>=0 and R.CODES.find(code)<R.NAMES.size(),"Invalid rail formation")
	for k in range(R.LAYER,R.MAMMOTH+1): expect(visitors.has(k),"Missing specialist")

func earlier():
	var p=Profile.new(base)
	for k in 8:
		p.stars[k]=3
		p.stars[24+k]=2
	p.levels=R.ranks(RANKS)
	p.tier=3
	p.stage=7
	p.song=false
	p.sounds=false
	p.seals=10
	expect(p.save(),"Prepare rail pass")
	var s=base+"1.sav"
	var raw=JSON.parse_string(FileAccess.get_file_as_string(s))
	raw.version=4
	raw.stars=raw.stars.slice(0,32)
	raw.best=raw.best.slice(0,32)
	var f=FileAccess.open(s,FileAccess.WRITE)
	f.store_string(JSON.stringify(raw))
	f.close()
	var old=Profile.new(base)
	expect(old.generation==1 and old.completed()==16 and old.levels==p.levels and old.stars.size()==Profile.RECORDS and old.stars==p.stars,"Earlier branch lost")
	expect(old.cleared(4)==0 and old.has_route(4),"Lost rail ticket")
	old.tier=4
	old.stage=0
	old.stars[31]=0
	expect(not old.save(),"Early departure allowed")
	old.stars[31]=1
	old.stars[33]=2
	expect(not old.save(),"A hole in the rail line")
	old.stars[33]=0
	old.stage=1
	expect(not old.save(),"A hole in station selection")

func route_state():
	return [state(),g.sim.arrival,g.sim.arrivals,g.sim.welcomed,g.sim.passenger_id,g.profile.completed(),g.scenery]

func cycle():
	await press("pause")
	var previous=route_state()
	await leave()
	await enter()
	expect(g.screen=="pause" and previous==route_state(),"Timetable diverged on load")
	await press("resume")

func old_timetable():
	base=preload("res://tests/slots.gd").fresh("rail-v5")
	earlier()
	await enter()
	g.profile.tier=Rail.ROUTE
	g.profile.stage=0
	g._begin(3,false,true)
	var n:=0
	for i in 2163:
		if i%18==0:
			var kind:=int(PLAN[n%PLAN.length()])
			if g.sim.can_summon(kind):
				key(KEY_1+kind)
				n+=1
		g._tick()
	expect(g.sim.arrivals==2 and g.sim._living[g.sim.passenger_id].kind==R.FROG,"Pre-express guest changed")
	await cycle()
	expect(g.sim.local_only and g.profile.resume.rules==2,"Old checkpoints silently upgraded")
	g._leave()
	g._begin(3)
	expect(not g.sim.local_only and g.sim.passenger_id==0,"Fresh game inherited old line")
	await leave()

func run():
	platform()
	await enter()
	await press("map")
	await press("tier_4")
	expect(g.profile.tier==0 and g.profile.completed()==0,"Expedition skipped")
	await leave()
	base=preload("res://tests/slots.gd").fresh("rail-v4")
	earlier()
	await enter()
	await press("map")
	await press("tier_4")
	await press("stage_1")
	expect(g.scenery==16 and g.profile.stage==0,"Skipped a rail stop")
	g.ttl=0
	g.world_time=6.1
	await record("rail-map")
	await press("start")
	for stage in 8:
		expect(g.profile.stage==stage and g.scenery==16+stage and g.screen=="fight","Route index lost")
		g._begin(3)
		var idx:=0
		while g.sim.result==0 and g.ticks<14400:
			if g.ticks%18==0:
				var k:=int(PLAN[idx%PLAN.length()])
				if g.sim.can_summon(k):
					key(KEY_1+k)
					idx+=1
			g._tick()
			g.t+=DT
			if g.ticks in [550,682,810,1590,1880,2473]:
				await record("rail-%d-%d"%[stage,g.ticks])
			if stage in [0,4,6,7] and g.ticks in [758,1979,2089,2140,2175,2216]:
				await record("passenger-%d-%d"%[stage,g.ticks])
			if g.ticks in [704+stage%3,779+stage%3,2084+stage%3,2159+stage%3]: await cycle()
			if g.ticks%240==0: await process_frame
		print("Station ",stage+1," win=",g.sim.result," seconds=",snappedf(g.sim.elapsed,.1)," troops=",idx," escorts=",g.sim.arrivals)
		if g.sim.result!=1:
			expect(false,"Train stopped")
			await leave()
			quit(1)
			return
		expect(g.profile.stars[stage+32]>0 and g.profile.cleared(1)==0 and g.profile.completed()==17+stage,"Main route changed")
		expect(g.sim.arrivals>=1 and g.sim.welcomed>0,"Passenger missing")
		while g.screen=="fight": g._tick()
		g.t+=1.
		await draw()
		if stage==7:
			await record("rail-end")
			await press("sky")
			expect(g.screen=="map" and g.profile.tier==Profile.SKY and g.scenery==24,"No link to the high road")
			await press("tier_4")
			await press("title")
			break
		await press("next")
	await leave()
	await enter()
	expect(g.profile.completed()==24 and g.profile.cleared(4)==8,"Route progress lost")
	await press("map")
	await record("rail-return")
	await press("tier_1")
	expect(g.profile.stage==0 and g.scenery==0,"Elite route lost")
	await press("tier_4")
	await press("stage_3")
	expect(g.scenery==19 and g.ui.map_reward().contains("最快"),"Rush record lost")
	await leave()
	await old_timetable()
	print("Railway checks=",checks," errors=",errors)
	quit(int(errors>0))
