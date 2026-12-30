extends "res://tests/tide.gd"
## Isolated physical rules and live replay of the fourth page through the HUD.

func _initialize():
	base=preload("res://tests/slots.gd").fresh("amber")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func skills():
	for side in [1,-1]:
		var b=arena()
		var tank=place(b,R.SCARAB,side,220)
		var v=place(b,R.MAGE,-side,220+side*18)
		b._damage(v,tank,40,0)
		expect(tank.carapace==15 and tank.max_hp-tank.hp==25,"Amber reservoir")
		cast(b,tank,v)
		expect(v.hp==v.max_hp-tank.power-15 and v.lift>0 and tank.carapace==0,"Horn counter")
		b._damage(v,tank,105,0)
		expect(tank.carapace<=tank.power*2,"Unbounded reservoir")
		b=arena()
		var fox=place(b,R.FOX,side,220)
		var foes: Array=[]
		for i in 4:
			var other=place(b,R.TITAN,-side,220+side*(44+i*16))
			other.y=fox.y
			foes.append(other)
		cast(b,fox,foes[0])
		var shot=b.shots[0]
		for n in 48:
			b._fly(shot,DT)
			if shot.returned: break
		expect(shot.returned and shot.pierced.is_empty(),"Moon failed to turn")
		for i in 4:
			expect(foes[i].max_hp-foes[i].hp==(fox.power if i<3 else 0),"Outgoing contacts")
		for n in 48:
			b._fly(shot,DT)
			if shot.phase>=1: break
		for i in 4:
			var expected: int=(fox.power if i<3 else 0)+(roundi(fox.power*.76) if i>0 else 0)
			expect(foes[i].max_hp-foes[i].hp==expected,"Returning contacts "+str(i))
		b=arena()
		fox=place(b,R.FOX,side,360 if side>0 else 120)
		cast(b,fox,null)
		simulate(b,75)
		var gate: int=1-fox.team
		expect(b.castle_max[gate]-b.castle_hp[gate]==roundi(fox.power*R.SIEGE[R.FOX]),"Double siege")
		b=arena()
		var digger=place(b,R.MOLE,side,360 if side>0 else 120)
		var bow=place(b,R.BOW,-side,digger.x+29*side)
		b._prepare(digger,bow,false)
		digger.phase=.22
		b._launch(bow,digger,30,0)
		b._fly(b.shots[0],1)
		expect(digger.hp==digger.max_hp and digger.incoming==0,"Buried arrow cleanup")
		b._release(digger)
		expect(b.castle_max[gate]-b.castle_hp[gate]==roundi(digger.power*R.SIEGE[R.MOLE]),"Under the gate")
		b=arena()
		digger=place(b,R.MOLE,side,230)
		var rock=place(b,R.TITAN,-side,230+60*side)
		cast(b,digger,rock)
		expect(rock.max_hp-rock.hp==roundi(digger.power*1.56),"Carve through stone")
		b=arena()
		var hive=place(b,R.HIVE,side,210)
		var a=place(b,R.TITAN,-side,210+43*side)
		v=place(b,R.TITAN,-side,210+60*side)
		cast(b,hive,a)
		expect(b.shots.size()==2 and b.shots[0].target!=b.shots[1].target,"Paired bees separated")
		b._damage(a,hive,900,0)
		simulate(b,110)
		for foe in [a,v]: expect(foe.max_hp-foe.hp==hive.power+2*roundi(hive.power*.54),"Three stings")
		expect(b.shots.is_empty(),"Bees expired after owner death")
		b=arena()
		var time=place(b,R.SAND,side,230)
		bow=place(b,R.BOW,-side,230+85*side)
		var opposing=place(b,R.SAND,-side,230+79*side)
		for i in 3: b._launch(bow,time,12,i)
		expect(time.incoming==36,"Promise set")
		cast(b,time,bow)
		expect(time.incoming==12 and b.shots[0].target==bow.id and b.shots[0].returned,"Promise detached")
		expect(b._target(bow)==time,"Redirected arrow left a false lethal marker")
		cast(b,opposing,time)
		expect(b.shots.size()==4 and b.shots[0].target==bow.id,"Endless reflection")
		simulate(b,76)
		expect(bow.hp<bow.max_hp and time.incoming==0,"Reflected impact")
		b=arena()
		var lion=place(b,R.LION,side,230)
		tank=place(b,R.CRAB,side,215)
		v=place(b,R.TITAN,-side,230+29*side)
		var far=place(b,R.BOW,side,230-89*side)
		cast(b,lion,v)
		expect(lion.shield>0 and tank.shield==lion.shield and v.shield==0 and far.shield==0,"Allied radius")
		tank.shield=0
		for i in 2: cast(b,lion,v)
		expect(tank.shield==0,"Sun recharged too soon")
		cast(b,lion,v)
		expect(tank.shield==roundi(lion.power*.48),"Missing fourth sunrise")

func digest():
	var state_extra: Array=[]
	for s in g.sim.shots: state_extra.append([s.origin.id,s.returned,s.pulses,s.promise])
	return super.digest()+JSON.stringify(state_extra)

func shoot(plan: String):
	g._begin(12)
	var index:=0
	while g.screen=="fight" and g.ticks<14400:
		if g.sim.result==0 and g.ticks%18==0:
			var k: int=R.CODES.find(plan[index%plan.length()])
			if g.sim.can_summon(k):
				for j in R.COUNT/R.PAGE:
					if g.page==k/R.PAGE: break
					key(KEY_TAB)
				key(KEY_1+k%R.PAGE)
				index+=1
		g._tick()
		g.t+=DT
		if render:
			for s in g.sim.shots:
				if s.side<0: continue
				if s.kind==R.FOX and s.returned and s.phase>.18: await snap("moon")
				if s.kind==R.HIVE and s.pulses==1: await snap("bee")
			for j in g.fx.amber.seals:
				if j.w>.13 and j.w<.26:
					if j.z==2: await snap("lion")
					if j.z<0: await snap("time")
			for u in g.sim.units:
				if u.kind==R.MOLE and u.state=="attack" and u.phase>.44 and u.phase<.48: await snap("mole")
		if g.ticks%60==0: await process_frame
	expect(g.sim.result!=0,"Timeout in "+plan)
	print("Amber plan ",plan," winner ",g.sim.result," time ",snappedf(g.sim.elapsed,.1)," orders ",index)

func snap(tag: String):
	if seen.has(tag): return
	seen[tag]=true
	await record("amber-"+tag)

func run():
	skills()
	var p=Profile.new(base)
	p.stars.fill(2)
	p.best.fill(90)
	p.levels.fill(4)
	p.stage=5
	p.seals=85
	p.song=false
	p.sounds=false
	expect(p.save(),"Write profile")
	await enter()
	await press("camp")
	for j in 3: await press("page")
	for k in range(R.SCARAB,R.LION+1):
		await press("pick_"+str(k))
		expect(g.selected==k,"Camp mismatch")
		g.t+=.51
		await record("unit-%d"%k)
		g.t+=.51+g.Battle.SWING[k]*.46
		await record("move-%d"%k)
	await press("buy")
	expect(g.profile.levels[R.LION]==5 and g.profile.seals==80,"Lion upgrade")
	await press("map")
	await press("tier_3")
	await press("stage_2")
	await press("start")
	g._begin(15)
	for j in R.SCARAB/R.PAGE: key(KEY_TAB)
	key(KEY_1)
	key(KEY_2)
	expect(g.orders.size()==2 and g.page==3,"Fourth company orders")
	for i in 537: g._tick()
	if g.sim.can_summon(R.HIVE): key(KEY_4)
	await press("pause")
	var before=digest()
	await leave()
	await enter()
	expect(g.screen=="pause" and g.page==3 and digest()==before,"Amber replay diverged")
	await press("resume")
	await press("pause")
	await press("abandon")
	await press("map")
	for plan in ["ILIJIIKILMJN","01M01KJIL","010N01"]:
		await shoot(plan)
	if render:
		for name in ["moon","bee","mole","lion","time"]:
			expect(seen.has(name),"Missing visible "+name)
	await leave()
	print("Amber checks=",checks," errors=",errors)
	quit(int(errors>0))
