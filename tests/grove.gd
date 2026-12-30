extends "res://tests/tide.gd"
## Spell cancellation, source lifetime, target selection and the fifth hotbar.

func _initialize():
	base=preload("res://tests/slots.gd").fresh("grove")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func skills():
	for side in [1,-1]:
		var b=arena()
		var frog=place(b,R.FROG,side,220)
		var guard=place(b,R.GUARD,-side,220+side*14)
		var crab=place(b,R.CRAB,-side,220+side*24)
		crab.shield=11
		expect(b._target(frog)==crab,"Tongue missed shield")
		cast(b,frog,crab)
		expect(crab.shield==0 and frog.shield==frog.power+11 and crab.carapace==2,"Peel one shell")
		cast(b,frog,guard)
		expect(guard.guarded==1 and frog.shield==frog.power+11+roundi(.65*frog.power),"Steal ready parry")
		for j in 5:
			crab.shield=32
			cast(b,frog,crab)
		expect(frog.shield<=frog.power*3 and crab.carapace==0,"Unlimited frog armor")
		b=arena()
		var bat=place(b,R.BAT,side,240)
		guard=place(b,R.GUARD,-side,240+side*17)
		bat.hp=14
		guard.shield=bat.power
		cast(b,bat,guard)
		expect(bat.hp==14 and guard.shield==0,"Drained armor")
		guard.hp=6
		cast(b,bat,guard)
		expect(bat.hp==17 and guard.hp==0,"Overkill lifesteal")
		b=arena()
		var scout=place(b,R.DART,side,200)
		var small=place(b,R.BOW,-side,200+side*33)
		var giant=place(b,R.TITAN,-side,200+side*72)
		expect(b._target(scout)==giant,"Thorn should seek heavy")
		cast(b,scout,giant)
		simulate(b,22)
		expect(giant.thorn!=0 and b._target(scout)==small,"Thorn failed to spread")
		var old: int=giant.thorn
		b._launch(scout,giant,scout.power,0)
		simulate(b,23)
		expect(giant.thorn!=0 and giant.thorn!=old and b.shots.size()==1,"Poison stacked")
		var priest=place(b,R.PRIEST,-side,giant.x)
		b._prepare(priest,giant,true)
		b._release(priest)
		priest.phase=.43
		var h: int=giant.hp
		expect(giant.thorn==0,"Priest failed to cleanse")
		simulate(b,54)
		expect(giant.hp==h and b.shots.is_empty(),"Expired poison hit")
		b=arena()
		scout=place(b,R.DART,side,200)
		giant=place(b,R.TITAN,-side,200+side*66)
		cast(b,scout,giant)
		b._damage(giant,scout,3000,0)
		simulate(b,185)
		var ticks:=0
		for e in b.events:
			if e.type=="venom": ticks+=1
		expect(ticks==5 and giant.thorn==0 and b.shots.is_empty(),"Lost the dead archer's poison or leaked a tick")
		b=arena()
		var dancer=place(b,R.FAN,side,220)
		var bow=place(b,R.BOW,-side,220+side*60)
		bow.y=dancer.y
		var mage=place(b,R.MAGE,-side,220+side*60)
		var ally=place(b,R.BOW,side,220)
		for i in 4: b._launch(bow,dancer,7,0)
		b._launch(mage,dancer,7,0)
		b._launch(ally,bow,7,0)
		cast(b,dancer,bow)
		expect(dancer.incoming==7 and b.shots.size()==3,"Wind cancellation lost incoming reservation")
		expect(b.shots[1].kind==R.MAGE and b.shots[2].side==side and bow.push>0,"Wind touched spell or ally")
		simulate(b,50)
		expect(dancer.incoming==0,"Last wind reservation not consumed")
		b=arena()
		var bunny=place(b,R.ROCKET,side,220)
		guard=place(b,R.GUARD,-side,220+side*25)
		bow=place(b,R.BOW,-side,220+side*75)
		var bird=place(b,R.HAWK,-side,220+side*96)
		place(b,R.TITAN,-side,220+side*85)
		expect(b._target(bunny)==bird,"Anti-air primary")
		cast(b,bunny,bird)
		expect(b.shots.size()==1 and b.shots[0].volley<0,"No apex")
		b._damage(bow,bunny,500,0)
		simulate(b,19)
		var targets: Array=[]
		for s in b.shots:
			expect(s.target not in targets and s.target>0,"Duplicate shell target")
			targets.append(s.target)
		expect(targets.size()==3 and bird.id in targets,"Split lost bird or dead source")
		simulate(b,70)
		expect(b.shots.is_empty() and bird.hp<bird.max_hp,"No air hit")
		b=arena()
		bunny=place(b,R.ROCKET,side,240+153*side)
		cast(b,bunny,null)
		simulate(b,88)
		var team: int=1-bunny.team
		expect(b.castle_max[team]-b.castle_hp[team]==roundi(roundi(bunny.power*1.48)*R.SIEGE[R.ROCKET]),"Triple castle damage")
		b=arena()
		var tree=place(b,R.ENT,side,220)
		var ally1=place(b,R.GUARD,side,220-8*side)
		ally1.hp=7
		var boar=place(b,R.BOAR,-side,220+side*37)
		boar.charged=true
		boar.travel=57
		giant=place(b,R.TITAN,-side,220+side*43)
		giant.y=boar.y
		bird=place(b,R.HAWK,-side,220+side*41)
		cast(b,tree,boar)
		expect(not boar.charged and boar.travel==0 and boar.bound>1 and bird.bound==0,"Roots did not intercept")
		expect(giant.bound>0 and giant.bound<1 and ally1.hp>7,"Bell support / heavy resistance")
		# Keep the healed shield behind the tree. If it walks up to the
		# rider there is already an in-range target when the roots expire.
		ally1.x=tree.x-80*side
		var before: float=boar.x
		simulate(b,48)
		expect(boar.x==before and giant.bound==0,"Root movement window")
		simulate(b,65)
		expect(boar.x!=before and not boar.charged,"Root expiration")
		boar.bound=1
		boar.x=tree.x+side*14
		boar.state="idle"
		boar.wait=0
		simulate(b,2)
		expect(boar.state=="attack","Roots should not silence melee")
		boar.thorn=99
		b._siege(tree,99999)
		expect(boar.bound==0 and boar.thorn==0 and b.shots.is_empty(),"Effects after victory")

func digest():
	var extra:=[]
	for u in g.sim.units: extra.append([u.id,u.bound,u.thorn,u.guarded,u.shield,u.travel])
	for s in g.sim.shots: extra.append([s.id,s.origin.id,s.volley,s.pulses,s.promise])
	return super.digest()+JSON.stringify(extra)

func reveal(tag: String):
	if seen.has(tag): return
	seen[tag]=true
	await record("grove-"+tag)

func shoot(plan: String):
	g._begin(7)
	for j in R.FROG/R.PAGE: key(KEY_TAB)
	var index:=0
	var restored:=false
	while g.screen=="fight" and g.ticks<14400:
		if not g.sim.result and g.ticks%18==0:
			var k: int=R.CODES.find(plan[index%plan.length()])
			if g.sim.can_summon(k):
				for j in g.page_count():
					if g.page==k/R.PAGE: break
					key(KEY_TAB)
				key(KEY_1+k%R.PAGE)
				index+=1
		g._tick()
		g.t+=DT
		if not restored:
			for s in g.sim.shots:
				if s.kind==R.ROCKET and s.volley==1:
					await press("pause")
					var before=digest()
					await leave()
					await enter()
					expect(g.screen=="pause" and digest()==before,"Forked rocket lost in checkpoint")
					await press("resume")
					restored=true
					break
		if render:
			for v in g.fx.grove.strokes:
				if v.side>0 and v.age/v.life>.27 and v.age/v.life<.52:
					await reveal(v.key if v.key!="bloom" or v.value>=0 else "burst")
			if g.ticks in [970,1400,2170,2800]: await reveal(str(g.ticks))
		if g.ticks%80==0: await process_frame
	expect(restored and g.sim.result!=0,"Missing split, stalled or test ended")
	print("Forest plan ",plan," result=",g.sim.result," orders=",index," time=",g.sim.elapsed)

func run():
	skills()
	var p=Profile.new(base)
	p.stars.fill(2)
	p.best.fill(90)
	p.levels.fill(4)
	p.stage=4
	p.seals=80
	p.song=false
	p.sounds=false
	expect(p.save(),"Write forest profile")
	await enter()
	await press("camp")
	for j in R.FROG/R.PAGE: await press("page")
	for k in range(R.FROG,R.ENT+1):
		await press("pick_"+str(k))
		expect(g.selected==k,"Wrong book position")
		g.t+=.55
		await record("unit-%d"%k)
		g.t+=.47+g.Battle.SWING[k]*.53
		await record("move-%d"%k)
	await press("buy")
	expect(g.profile.levels[R.ENT]==5 and g.profile.seals==75,"Ancient training")
	await press("map")
	await press("tier_3")
	await press("stage_5")
	await press("start")
	await shoot("OPOQOROSOT")
	if render:
		for name in ["siphon","tongue","venom","fan","burst","bloom","chime"]:
			expect(seen.has(name),"Missing battle cue "+name)
	await leave()
	print("Grove checks=",checks," errors=",errors)
	quit(int(errors>0))
