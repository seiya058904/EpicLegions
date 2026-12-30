extends "res://tests/tide.gd"
## The same enlistment bonus applies across paths, replays and previous save formats.
func _initialize():
	base=preload("res://tests/slots.gd").fresh("training")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func ledger():
	for i in R.COUNT:
		var initial:=1 if i<9 else (2 if i<17 else (3 if i<25 else 4))
		expect(R.join_level(i)==initial,"Off by one at recruit "+str(i))
	for route in [[0,1,2,3,4,5],[0,3,4,5,1,2]]:
		var p=Profile.new(base+"order-"+str(route[1])+"-")
		var cost:=0
		for chapter in route:
			p.tier=chapter
			for stage in 8:
				p.stage=stage
				var prior: int=p.unlocked()
				var reward=p.finish(true,1,10,38)
				expect(reward.fresh and not p.failed,"First win should persist")
				if prior<R.COUNT:
					expect(p.levels[prior]==R.join_level(prior),"New recruit missed training")
					for rank in range(1,p.levels[prior]): cost+=p.PRICES[rank]
				var before=p.levels.duplicate()
				var second=p.finish(true,1,10,38)
				expect(not second.fresh and second.new_unit==-1 and before==p.levels,"Replay granted rank")
			var disk=Profile.new(p.base)
			expect(disk.levels==p.levels and disk.refunded==0 and disk.seals==p.seals,"Duplicate bonus")
		print("Paths ",route," total saved training ",cost," medals")
	var blocked=Profile.new(base+"order-1-0.sav/blocked-")
	blocked.seals=50
	expect(not blocked.buy(0) and blocked.failed and blocked.seals==50 and blocked.levels[0]==1 and blocked.generation==0,"Unwritable purchase charged a medal")
	var bad=Profile.new(base+"input-")
	expect(bad.save(),"Valid settings")
	bad.levels[0]=6
	expect(not bad.save() and bad.generation==1 and Profile.new(bad.base).levels[0]==1,"Invalid save replaced last generation")

func old_save(playing: bool):
	var stem: String=base+"old-"+str(int(playing))+"-"
	var p=Profile.new(stem)
	p.stars.fill(3)
	p.best.fill(77)
	p.seals=10
	p.levels[R.ENGINE]=4
	p.levels[R.WHALE]=2
	p.levels[R.BAT]=5
	p.tier=2
	p.stage=7
	p.resume={"tick":3,"seed":7,"input":[0]} if playing else {}
	expect(p.save(),"Prepare old sample")
	var raw=JSON.parse_string(FileAccess.get_file_as_string(stem+"1.sav"))
	raw.version=3
	raw.stars=raw.stars.slice(0,32)
	raw.best=raw.best.slice(0,32)
	raw.erase("trained")
	var file=FileAccess.open(stem+"1.sav",FileAccess.WRITE)
	file.store_string(JSON.stringify(raw))
	file.close()
	p=Profile.new(stem)
	if playing:
		expect(p.resume.tick==3 and p.levels[R.WHALE]==2 and p.refunded==0 and p.seals==10,"Halfway rules changed")
		expect(p.save(),"Re-pause before training")
		p=Profile.new(stem)
		expect(p.levels[R.WHALE]==2 and p.refunded==0,"Re-pause issued rank")
		p.finish(false,0,0,5)
	expect(p.refunded==13 and p.seals==23,"Earlier investments not credited once")
	expect(p.levels[R.ENGINE]==4 and p.levels[R.WHALE]==3 and p.levels[R.BAT]==5 and p.levels[R.ENT]==4,"Migration lowered rank")
	expect(p.save(),"Store training prefix")
	p=Profile.new(stem)
	expect(p.refunded==0 and p.seals==23 and p.levels[R.WHALE]==3 and p.resume.is_empty(),"Second migration")

func reservations():
	var b=arena()
	var one=place(b,R.DART,1,210)
	var two=place(b,R.DART,1,210)
	var titan=place(b,R.TITAN,-1,290)
	var dancer=place(b,R.FAN,-1,275)
	cast(b,one,titan)
	expect(titan.darts==1 and b._target(two)==dancer,"Darts converged in flight")
	cast(b,dancer,two)
	expect(titan.darts==0 and b.shots.is_empty(),"Fan retained a target")
	var sand=place(b,R.SAND,-1,266)
	cast(b,one,titan)
	cast(b,sand,one)
	expect(titan.darts==0,"Reflected thorn left a target")
	cast(b,two,titan)
	simulate(b,30)
	expect(titan.darts==0 and titan.thorn>0,"Poison should replace reservation")
	var previous: int=titan.hp
	cast(b,one,titan)
	simulate(b,26)
	expect(previous-titan.hp>one.power,"Refresh lost pending pulse")
	for n in 3:
		b=arena()
		b.elapsed=128
		b.classic=n==2
		if n:
			for j in 6: place(b,R.GUARD,1,200)
		b.wave_index=2
		b.next_wave=DT
		simulate(b,1)
		expect((b.relief>0)==(n==1),"Relief threshold or legacy timing")
		expect(not b.regrouping() or b._queue.is_empty(),"Reinforcements still coming")
		simulate(b,221)
		expect(b.regrouping()==(n==1),"Lost the opening after the wave")
		b.setup(0,R.ranks([]))
		expect(b.relief==0,"A battle inherited the previous delay")

func encounter():
	var p=Profile.new(base)
	p.song=false
	p.sounds=false
	p.seals=12
	p.stage=7
	p.tier=2
	for i in 23:
		p.stars[i]=2
		p.best[i]=100
	for i in p.unlocked(): p.levels[i]=5
	expect(p.save(),"Late campaign profile")
	await enter()
	await press("camp")
	for j in R.BAT/R.PAGE: await press("page")
	await press("pick_"+str(R.BAT))
	expect(g.profile.levels[R.BAT]==1 and not g.ui.targets.has("buy"),"Locked preview was granted early")
	g.t+=.5
	await record("veteran-locked")
	await press("map")
	await press("start")
	g._begin(1)
	var idx:=0
	var plan:="0101101"
	var delayed:=false
	var restored:=false
	while g.screen=="fight" and g.ticks<14400:
		if g.sim.result==0 and g.ticks%18==0:
			var kind:=R.CODES.find(plan[idx%plan.length()])
			if g.sim.can_summon(kind):
				key(KEY_1+kind)
				idx+=1
		g._tick()
		g.t+=DT
		if g.sim.regrouping() and not delayed and not g.sim.boss:
			delayed=true
			await record("veteran-surge")
			await press("pause")
			var before=state()
			var remaining: float=g.sim.relief
			await leave()
			await enter()
			expect(g.screen=="pause" and state()==before and g.sim.relief==remaining,"Relief lost on checkpoint")
			restored=true
			await press("resume")
		if g.ticks%90==0: await process_frame
	expect(g.sim.result==1 and g.screen=="result","Crown victory")
	expect(delayed and restored,"No regrouping in late siege")
	if g.sim.result==1:
		expect(g.reward.new_unit==R.BAT and g.profile.levels[R.BAT]==4,"Wrong starting bat level")
		g.t+=.19
		await record("veteran-fold")
		g.t+=.64
		await record("veteran")
		await press("camp")
		expect(g.selected==R.BAT,"Newcomer lost after result")
		await record("veteran-trained")
		var old: int=g.profile.seals
		await press("buy")
		expect(g.profile.levels[R.BAT]==5 and g.profile.seals==old-5,"Wrong upgrade charge")
	await leave()

func run():
	ledger()
	old_save(true)
	old_save(false)
	reservations()
	await encounter()
	print("Training checks=",checks," errors=",errors)
	quit(int(errors>0))
