extends "res://tests/company.gd"
## Three-file keystrokes, armor, detached projectiles and deterministic clock recovery.

func _initialize():
	base=preload("res://tests/slots.gd").fresh("tide")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func cast(b,u,v):
	b._prepare(u,v,false)
	b._release(u)
	u.phase=.43

func skills():
	var b=arena()
	var crab=place(b,R.CRAB,1,210)
	var archer=place(b,R.BOW,-1,264)
	var bard=place(b,R.HARP,1,188)
	crab.y=bard.y
	for i in 4: b._damage(archer,bard,10,0)
	expect(bard.max_hp-bard.hp==25 and crab.carapace==0,"Crab must intercept exactly three arrows")
	var giant=place(b,R.TITAN,-1,233)
	cast(b,crab,giant)
	expect(crab.carapace==1,"A landed pincer earns a plate")
	b._damage(giant,crab,100,2)
	expect(crab.max_hp-crab.hp==54 and crab.carapace==0 and crab.push==0,"Plate did not absorb impact")
	cast(b,bard,giant)
	expect(crab.beat==3.05 and bard.beat==0 and giant.beat==0,"Chorus should only affect non-musician allies")
	bard.swings=0
	cast(b,bard,giant)
	expect(crab.beat==3.05,"Two choruses stacked")
	var before: float=crab.wait
	simulate(b,15)
	expect(is_equal_approx(before-crab.wait,.335),"Haste affected the wrong clock")
	b=arena()
	var diver=place(b,R.HOOK,1,150)
	giant=place(b,R.TITAN,-1,190)
	var target=place(b,R.MAGE,-1,237)
	expect(b._target(diver)==target,"Anchor should prefer vulnerable backline")
	cast(b,diver,target)
	simulate(b,14)
	expect(target.x<205 and target.x>=170 and target.reel_lock>0,"Hook failed to reel in target")
	b._release(diver)
	expect(target.haul<35,"Hook chained on a locked target")
	cast(b,diver,giant)
	var hp: int=giant.hp
	b._damage(diver,giant,100,0)
	expect(giant.haul==0 and giant.exposed>0 and hp-giant.hp==136,"Giant should be exposed but stationary")
	b=arena()
	var bell=place(b,R.BELL,1,105)
	var victims: Array=[]
	for i in 5:
		var v=place(b,R.GUARD,-1,153+i*23)
		v.y=170
		victims.append(v)
	cast(b,bell,victims[0])
	for i in 4:
		expect(victims[i].max_hp-victims[i].hp==roundi(bell.power*pow(.78,i)),"Wrong jump damage")
	expect(victims[4].hp==victims[4].max_hp,"Arc exceeded four targets")
	b=arena()
	var sapper=place(b,R.BOMB,1,175)
	giant=place(b,R.TITAN,-1,253)
	cast(b,sapper,giant)
	var s=b.shots[0]
	while s.phase<1: b.step(DT)
	expect(giant.hp==giant.max_hp and b.shots.size()==1,"Bomb detonated before fuse")
	simulate(b,20)
	expect(giant.hp<giant.max_hp and b.shots.is_empty(),"Timed explosion missing")
	b=arena()
	sapper=place(b,R.BOMB,1,175)
	giant=place(b,R.TITAN,-1,253)
	cast(b,sapper,giant)
	giant.x=399
	simulate(b,130)
	expect(giant.hp==giant.max_hp,"Bomb followed a target after release")
	b=arena()
	var whale=place(b,R.WHALE,1,350)
	whale.wait=0
	simulate(b,170)
	var hits:=0
	for e in b.events:
		if e.type=="plume": hits+=1
	expect(hits==3 and whale.pulse==3 and b.castle_hp[1]<b.castle_max[1],"Walking barrage or gate damage missing")

func digest():
	var actors:=[]
	for u in g.sim.units:
		actors.append([u.id,u.haul,u.carapace,u.beat,u.exposed,u.reel_lock,u.incoming,u.offset,u.destination])
	for s in g.sim.shots: actors.append([s.id,s.ox,s.tx,s.land_time,s.phase])
	return state()+JSON.stringify(actors)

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
			for j in g.fx.active:
				var burst=g.fx.pool[j]
				if burst.age<.1 or seen.has(burst.name): continue
				if burst.name in ["shell","powder","plume","zap","splash"]:
					seen[burst.name]=true
					await record("tide-"+burst.name)
			for u in g.sim.units:
				if u.kind==R.HOOK and u.state=="attack" and u.phase>.46 and u.phase<.64 and absf(u.aim_x-u.draw_x)>65 and not seen.has("hook"):
					seen["hook"]=true
					await record("tide-hook")
			if g.sim.units.size()>16 and not seen.has("ranks"):
				seen["ranks"]=true
				await record("tide-ranks")
		if g.ticks%60==0:
			g.sound.tick(1.0,false)
			await process_frame
	expect(g.sim.result!=0,"Timeout in "+plan)
	print("Tide plan ",plan," winner ",g.sim.result," time ",snappedf(g.sim.elapsed,.1)," orders ",index)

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
	await press("page")
	await press("page")
	for k in range(R.CRAB,R.WHALE+1):
		await press("pick_"+str(k))
		expect(g.selected==k,"Camp mismatch")
		g.t+=.51
		await record("unit-%d"%k)
		g.t+=.51+g.Battle.SWING[k]*.46
		await record("move-%d"%k)
	await press("buy")
	expect(g.profile.levels[R.WHALE]==5 and g.profile.seals==80,"Whale upgrade failed")
	await press("map")
	await press("tier_0")
	await press("stage_5")
	await press("start")
	g._begin(15)
	await press("page")
	await press("page")
	key(KEY_1)
	key(KEY_2)
	expect(g.orders.size()==2 and g.page==2,"Orders not on page three")
	for i in 634: g._tick()
	if g.sim.can_summon(R.HARP): key(KEY_3)
	await press("pause")
	var before=digest()
	await leave()
	await enter()
	expect(g.screen=="pause" and g.page==2 and digest()==before,"Tide replay diverged")
	await press("resume")
	await press("pause")
	await press("abandon")
	await press("map")
	for plan in ["C0DC1F1CE1G","CECDCGCDE","01HC10E1"]:
		await shoot(plan)
	if render:
		for name in ["powder","plume","zap","splash","hook","ranks"]:
			expect(seen.has(name),"Missing visible action "+name)
	await leave()
	print("Tide checks=",checks," errors=",errors)
	quit(int(errors>0))
