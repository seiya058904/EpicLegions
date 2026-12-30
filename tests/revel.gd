extends "res://tests/tide.gd"
## Check real input and mid-flight save restoration in addition to explicit
## two-sided interactions which a particular campaign may never exercise.
const Revel:=preload("res://game/revel.gd")
var restored:={}

func _initialize():
	base=preload("res://tests/slots.gd").fresh("revel")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func skills():
	for side in [1,-1]:
		var team:=0 if side==1 else 1
		var b=arena()
		var panda=place(b,R.GONG,side,195.)
		var line: Array=[]
		for i in 5: line.append(place(b,R.TITAN,-side,195.+(18+i*9)*side))
		cast(b,panda,line[0])
		for i in 5:
			expect((line[i].hushed_until>0)==(i<3),"Three nearest rivals")
		b._damage(line[0],panda,20,1,true)
		expect(panda.max_hp-panda.hp==20 and line[0].hushed_until>0,"Mirror spent a gong strike")
		panda.push=0
		b._damage(line[0],panda,20,2)
		expect(panda.max_hp-panda.hp==30 and panda.push==0 and line[0].hushed_until==0,"Gong reduction")
		b._damage(line[0],panda,20,0)
		expect(panda.max_hp-panda.hp==50,"Multiple discounts from one ring")
		b._siege(line[1],40)
		expect(b.castle_max[team]-b.castle_hp[team]==roundi(20*R.SIEGE[R.TITAN]),"Ringing during siege")
		var boss=place(b,R.MONARCH,-side,215.)
		boss.hushed_until=1.
		expect(Revel.soften(b,boss,20)==16,"Boss resistance")
		b.elapsed=Revel.MUFFLE+.01
		b._damage(line[2],panda,20,0)
		expect(panda.max_hp-panda.hp==70,"Gong remained after deadline")

		b=arena()
		var acrobat=place(b,R.PARASOL,side,214.)
		var attacker=place(b,R.BOAR,-side,214.+28*side)
		b._prepare(acrobat,attacker,false)
		acrobat.phase=.24
		b._damage(attacker,acrobat,30,2)
		b._damage(attacker,acrobat,30,2)
		expect(acrobat.hp==acrobat.max_hp and acrobat.push==0 and acrobat.pulse==1,"Airborne dodge")
		boss=place(b,R.BULL,-side,216.)
		b._damage(boss,acrobat,22,0)
		expect(acrobat.max_hp-acrobat.hp==22,"Royal attack missed")
		b._damage(attacker,acrobat,20,0,true)
		acrobat.phase=.62
		b._damage(attacker,acrobat,8,0)
		expect(acrobat.max_hp-acrobat.hp==50,"Dodge outside jump or against reflected hit")
		acrobat.phase=.41
		b._act(acrobat,DT)
		expect(acrobat.dive>.85 and attacker.hp<attacker.max_hp,"Kick did not coincide with lunge")
		simulate(b,60)
		expect(acrobat.dive==0,"Landing reset")

		b=arena()
		var raccoon=place(b,R.PLATE,side,200)
		line.clear()
		for i in 4: line.append(place(b,R.TITAN,-side,200.+(60+i*22)*side))
		cast(b,raccoon,line[0])
		for i in 3:
			var shot=b.shots[0]
			expect(shot.target==line[i].id and shot.pierced.size()==i,"Plate visited the wrong target")
			b._fly(shot,1.)
			expect(line[i].max_hp-line[i].hp==roundi(raccoon.power*(1.+.3*i)),"Bounce potency "+str(i))
		expect(b.shots[0].phase==1. and line[3].max_hp==line[3].hp,"Plate hit a fourth rival")

		b=arena()
		var shadow=place(b,R.PUPPET,side,204)
		var bow=place(b,R.BOW,side,188)
		var front=place(b,R.BOAR,-side,204.+38*side)
		var foe=place(b,R.TITAN,-side,204.+83*side)
		expect(b._target(shadow)==foe,"Tiger ignored the heavy rank")
		cast(b,shadow,foe)
		b._fly(b.shots[0],1.)
		expect(foe.claws==3 and b._target(shadow)==front,"Tiger mark did not redirect its next attack")
		b._damage(shadow,foe,1,0)
		b._damage(bow,foe,1,0,true)
		expect(foe.claws==3,"Caster or reflection spent claw")
		var hp: int=foe.hp
		for i in 4: b._damage(bow,foe,2,0)
		expect(foe.claws==0 and hp-foe.hp==8+foe.tiger_power*3,"Three allied hits did not exhaust mark")

		b=arena()
		var fish=place(b,R.KOI,side,210.)
		foe=place(b,R.TITAN,-side,210.+67*side)
		var ally=place(b,R.GUARD,side,210.+12*side)
		var reserve=place(b,R.GUARD,side,210.-102*side)
		ally.hp-=44
		ally.chill=2.
		reserve.hp=2
		reserve.chill=3.
		fish.hp=2
		cast(b,fish,foe)
		var bubble=b.shots[0]
		b._fly(bubble,1.)
		expect(foe.hp==foe.max_hp-fish.power and bubble.target==ally.id and bubble.returned,"Water targeting")
		hp=ally.hp
		b._fly(bubble,1.)
		expect(ally.chill==0 and ally.hp-hp==mini(44,roundi(fish.power*1.07)) and fish.hp==2 and reserve.hp==2,"Fish cure")
		ally.chill=1.
		cast(b,fish,foe)
		bubble=b.shots[-1]
		b._fly(bubble,1.)
		b._damage(foe,ally,999,2)
		var walls=b.castle_hp.duplicate()
		b._fly(bubble,1.)
		expect(ally.hp==0 and b.castle_hp==walls,"Lost bubble healed a corpse or struck a gate")

		b=arena()
		var dragon=place(b,R.DANCE,side,210)
		place(b,R.DANCE,side,220)
		place(b,R.GUARD,side,210.+side*96)
		expect(Revel.company(b,dragon)==0,"Empty dance")
		for id in [R.BOW,R.BOW,R.BOW]: place(b,id,side,201)
		expect(Revel.company(b,dragon)==1,"Repeated units gave spare stars")
		for id in [R.PUPPET,R.KOI,R.HAWK]: place(b,id,side,196)
		line.clear()
		for j in 3: line.append(place(b,R.TITAN,-side,210.+side*(24+19*j)))
		cast(b,dragon,line[0])
		expect(dragon.pearls==3 and b.shots.size()==3,"Three pearl cap")
		for i in 3: expect(b.shots[i].target==line[i].id,"Stars did not fan out")
		b._damage(dragon,line[0],9999,0)
		b._fly(b.shots[0],1.)
		expect(b.shots[0].pulses==1 and b.shots[0].target==line[1].id,"Orphaned star skipped its neighbour")
		b._damage(dragon,line[1],9999,0)
		b._fly(b.shots[0],1.)
		expect(b.shots[0].phase==1. and b.castle_hp==b.castle_max,"Star chased more than one fallen target")

		for j in range(R.GONG,R.DANCE+1):
			b=arena()
			var pen=place(b,j,side,b.GATE[1-team]-13*side)
			pen.wait=0
			simulate(b,164)
			expect(b.castle_hp[1-team]<b.castle_max[1-team],"Missed siege "+R.NAMES[j])

func lineage():
	var main:=base
	base+="-seven-"
	var p=Profile.new(base)
	p.stars.fill(2)
	p.best.fill(73)
	p.levels.fill(4)
	p.levels[R.PHOENIX]=5
	p.squad=[0,1,4,R.BANNER,R.LAYER,R.PHOENIX]
	p.seals=85
	p.song=false
	p.sounds=false
	p.tier=5
	p.stage=7
	p.resume={"tick":190,"seed":12,"rules":3,"page":7,"return_page":6,"input":[0]}
	expect(p.save(),"V6 journal seed")
	var raw=JSON.parse_string(FileAccess.get_file_as_string(base+"1.sav"))
	raw.version=6
	raw.levels=raw.levels.slice(0,R.GONG)
	raw.trained=R.GONG
	var file=FileAccess.open(base+"1.sav",FileAccess.WRITE)
	file.store_string(JSON.stringify(raw))
	file.close()
	var expected:=""
	for j in 2:
		await enter()
		expect(g.screen=="pause" and g.sim.unlocked==R.GONG and g.page==g.squad_page() and g.card(5)==R.PHOENIX and g.last_company==6,"V6 bookmark page changed")
		expect(g.profile.levels[R.GONG]==1 and g.profile.seals==85 and g.profile.levels[R.PHOENIX]==5,"Promotion during suspended battle")
		expect(not g.sim.can_summon(R.GONG) and g.profile.decode_squad([0,1,2,3,4,R.GONG]).is_empty(),"Suspended roster bypass")
		if j==0: expected=digest()
		else: expect(expected==digest(),"V6 repeat loading changed the fight")
		await press("resume")
		await press("pause")
		if j==0: await leave()
	await press("abandon")
	await press("map")
	expect(g.profile.levels==p.levels and g.profile.squad==p.squad and g.profile.seals==85,"V6 veteran grant or squad lost")
	await press("start")
	expect(g.page==g.squad_page() and g.page==R.COUNT/R.PAGE and g.sim.unlocked==R.COUNT,"New roster not applied after departure")
	await leave()
	base=main
	p=Profile.new(base+"-recruit-")
	p.stars.fill(3)
	p.best.fill(80)
	for i in range(40,Profile.RECORDS): p.stars[i]=0
	p.tier=Profile.SKY
	for i in 6:
		p.stage=i
		var result=p.finish(true,.78,8,55)
		var k: int=R.GONG+i
		expect(result.new_unit==k and p.levels[k]==4 and not p.failed,"First-win unlock "+str(i))
		expect(p.finish(true,.91,8,50).new_unit==-1,"Repeat grant")

func digest():
	var data: Array=[]
	for u in g.sim.units:
		data.append([u.id,u.hushed_until,u.claws,u.tiger_id,u.tiger_power,u.tiger_until,u.pearls,u.aim_x,u.travel])
	for s in g.sim.shots:
		data.append([s.id,s.target,s.power,s.pulses,s.returned,s.pierced,s.duration,s.draw_ox,s.draw_tx,s.draw_y])
	return super.digest()+JSON.stringify(data)

func snap(label: String):
	if seen.has(label): return
	seen[label]=true
	await record("revel-"+label)

func shoot(plan: String):
	g._begin(4)
	key(KEY_F8)
	expect(g.page==7,"F8")
	var cursor:=0
	var loaded:={}
	while g.screen=="fight" and g.ticks<14400:
		if not g.sim.result and g.ticks%18==0:
			var k: int=R.CODES.find(plan[cursor%plan.length()])
			if g.sim.can_summon(k):
				if g.page!=k/R.PAGE: key(KEY_F1+k/R.PAGE)
				key(KEY_1+k%R.PAGE)
				cursor+=1
		g._tick()
		g.t+=DT
		var cue:=""
		for u in g.sim.units:
			if u.kind==R.DANCE and u.pearls==3 and u.state=="attack" and u.phase>.31 and u.phase<.42: await snap("ready")
			if u.claws>0 and u.tiger_until>g.sim.elapsed and not restored.has("mark"): cue="mark"
			if u.hushed_until>g.sim.elapsed and not restored.has("muted"): cue="muted"
			if u.kind==R.PARASOL and u.dive>.65 and not restored.has("spin"): cue="spin"
		for shot in g.sim.shots:
			if shot.kind==R.PLATE and shot.pierced.size()>0 and not restored.has("bounce"): cue="bounce"
			if shot.kind==R.KOI and shot.returned and not restored.has("cure"): cue="cure"
			if shot.kind==R.DANCE and shot.volley>0 and not restored.has("stars"): cue="stars"
			if shot.phase>.29 and shot.phase<.62:
				if shot.kind==R.DANCE: await snap("pearls")
				if shot.kind==R.KOI and shot.returned: await snap("return")
				if shot.kind==R.PUPPET: await snap("shadow")
		if render:
			for v in g.fx.revel.strokes:
				if v.age/v.life>.35 and v.age/v.life<.68: await snap(v.key)
			if g.ticks in [365,587,781,1042,1523,1774,2256,2674,3067]: await snap(str(g.ticks))
		if cue!="" and g.sim.result==0:
			loaded[cue]=true
			restored[cue]=true
			await press("pause")
			var before=digest()
			await leave()
			await enter()
			expect(g.screen=="pause" and before==digest(),"Divergent lantern battle on "+cue)
			await press("resume")
		if g.ticks%100==0: await process_frame
	print("Hundred Acts ",plan," result=",g.sim.result," orders=",cursor," time=",g.sim.elapsed," cues=",seen.keys()," pauses=",loaded.keys())
	expect(g.sim.result!=0 and g.screen=="result","Stalled lantern fight")

func run():
	skills()
	await lineage()
	var p=Profile.new(base)
	p.stars.fill(2)
	p.best.fill(80)
	p.levels.fill(4)
	p.tier=Profile.SKY
	p.stage=7
	p.seals=80
	p.song=false
	p.sounds=false
	expect(p.save(),"Campaign seed")
	await enter()
	await press("camp")
	await press("backpage")
	for k in range(R.GONG,R.DANCE+1):
		await press("pick_"+str(k))
		g.t+=.55
		await record("unit-%d"%k)
		g.t+=.47+R.SWING[k]*.54
		await record("move-%d"%k)
		g.t+=R.SWING[k]*.1
		await record("act-%d"%k)
	await press("map")
	await press("stage_7")
	await press("start")
	await shoot("ghijgkl")
	g.profile.tier=2
	await shoot("ghgigjgkgl")
	expect(restored.size()==6,"Missing saved skills "+str(restored.keys()))
	expect(seen.has("ready") and seen.has("shadow") and seen.has("return"),"Missing attack poses")
	await leave()
	print("Revel checks=",checks," errors=",errors)
	quit(int(errors>0))
