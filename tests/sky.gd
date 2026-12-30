extends "res://tests/tide.gd"
## Check both sides and the previous six-company checkpoint vocabulary.
const Court:=preload("res://game/sky.gd")

func _initialize():
	base=preload("res://tests/slots.gd").fresh("court")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func skills():
	for side in [1,-1]:
		var team:=0 if side==1 else 1
		var b=arena()
		var mouse=place(b,R.BANNER,side,210)
		var foe=place(b,R.TITAN,-side,210+18*side)
		var unit=place(b,R.PIKE,side,210-34*side)
		var other=place(b,R.PIKE,side,210-79*side)
		cast(b,mouse,foe)
		b._damage(foe,unit,9,2)
		b._damage(foe,other,9,2)
		expect(unit.push==0 and unit.hp==unit.max_hp-9 and other.push>0,"Standard held the wrong rank")
		b._siege(unit,100)
		var siege: int=b.castle_max[1-team]-b.castle_hp[1-team]
		expect(siege==roundi(122.*R.SIEGE[R.PIKE]),"Banner bonus")
		b.elapsed=Court.FLAG_TIME
		b._damage(foe,unit,10,2)
		expect(unit.push>0,"Standard never folded")
		b=arena()
		var snow=place(b,R.SNOW,side,206)
		var line: Array=[]
		for j in 4:
			var body=place(b,R.TITAN,-side,206+side*(72+j*15))
			body.y=snow.y
			line.append(body)
		var scout=place(b,R.HAWK,-side,206+side*32)
		cast(b,snow,line[0])
		simulate(b,62)
		expect(scout.hp==scout.max_hp and line[3].hp==line[3].max_hp,"Rolling snow hit a flier or a fourth foe")
		expect(line[0].chill>0 and line[1].chill>0 and line[2].chill>0,"Snow trail missed a target")
		var actual: int=line[0].max_hp-line[0].hp
		expect(actual>snow.power and line[0].hp<line[2].hp,"Snowball did not grow or melt")
		b=arena()
		var ram=place(b,R.RAM,side,213)
		foe=place(b,R.PIKE,-side,213+side*55)
		other=place(b,R.PIKE,-side,213+side*73)
		other.y=ram.y
		foe.y=ram.y
		var away=place(b,R.PIKE,-side,213+side*102)
		for target in [foe,other,away]: target.bound=2.
		b._prepare(ram,foe,false)
		simulate(b,27)
		expect(ram.height>16 and ram.dive>.2 and foe.hp==foe.max_hp,"Missing ram anticipation")
		simulate(b,20)
		expect(foe.hp<foe.max_hp and other.hp<other.max_hp and away.hp==away.max_hp,"Wrong stomp range "+str([ram.mark,foe.hp,other.hp,away.hp]))
		simulate(b,58)
		expect(ram.dive==0 and ram.height==0,"Mounted knight stuck in air")
		b=arena()
		var tailor=place(b,R.SHEARS,side,203)
		var patient=place(b,R.PIKE,side,203+side*51)
		other=place(b,R.BOW,side,203-side*30)
		foe=place(b,R.TITAN,-side,203+side*68)
		patient.hp=20
		var purse: int=b.gold
		cast(b,tailor,foe)
		b._damage(foe,patient,900,2)
		expect(patient.saved and patient.hp==2*tailor.power and b.gold==purse and b._living.has(patient.id),"A rescue paid bounty or lost the patient")
		cast(b,tailor,foe)
		expect(other.thread_until>0 and patient.thread_until==0,"A fighter received a second life twice")
		b._damage(foe,patient,900,2)
		expect(patient.hp==0 and b._count[team]==2,"Rescue duplicated a file")
		b.elapsed=Court.STITCH_TIME+.01
		b._damage(foe,other,900,0)
		expect(other.hp==0,"Late thread resurrected an ally")
		b=arena()
		var gate: float=b.GATE[1-team]
		var mill=place(b,R.MILL,side,gate-side*147)
		foe=place(b,R.TITAN,-side,gate-side*100)
		mill.wait=0
		simulate(b,120)
		expect(b.castle_hp[1-team]<b.castle_max[1-team] and foe.hp==foe.max_hp and mill.heat==1,"Windmill lost gate priority")
		cast(b,mill,null)
		expect(mill.wait<R.PERIOD[R.MILL] and mill.heat==2,"Second shot did not speed up")
		b._walk(mill,DT,16.)
		expect(mill.heat==0,"Mobile windmill retained speed")
		b=arena()
		var bird=place(b,R.PHOENIX,side,210)
		foe=place(b,R.TITAN,-side,210+side*24)
		purse=b.gold
		b._damage(foe,bird,2000,2)
		expect(bird.reborn and bird.state=="egg" and b._count[team]==1 and b.gold==purse and b.kills==0,"Egg confused for kill")
		simulate(b,155)
		expect(bird.state=="egg" and bird.phase>.98 and bird.swings==0,"Premature hatching")
		simulate(b,1)
		expect(bird.state=="idle" and bird.hp==roundi(bird.max_hp*.64) and foe.hp<foe.max_hp,"Rebirth missed the line")
		purse=b.gold
		b._damage(foe,bird,2000,0)
		expect(bird.hp==0 and b._count[team]==0 and b.kills==team and b.gold==purse+team*R.BOUNTY[R.PHOENIX],"Wrong bounty "+str([bird.hp,b._count[team],b.kills,b.gold,purse]))
		b=arena()
		bird=place(b,R.PHOENIX,side,220)
		foe=place(b,R.TITAN,-side,220+side*64)
		foe.y=bird.y
		cast(b,bird,foe)
		expect(b.shots.size()==3,"Missing feather")
		b._damage(foe,bird,3000,0)
		b._damage(foe,bird,3000,0)
		expect(bird.broken_egg and preload("res://game/actors.gd").new().resolve(bird,0.)==38,"A smashed egg flashed a full phoenix")
		simulate(b,95)
		expect(b.shots.is_empty() and bird.hp==0 and foe.hp<=foe.max_hp-bird.power,"Detached feather or broken egg")
		b=arena()
		bird=place(b,R.PHOENIX,side,220)
		foe=place(b,R.TITAN,-side,250)
		b._damage(foe,bird,4000,1)
		simulate(b,30)
		var arrested: float=bird.phase
		b._siege(foe,500000)
		simulate(b,180)
		expect(b.result==-side and bird.state=="egg" and is_equal_approx(arrested,bird.phase),"Nest hatched after siege")
		for j in range(R.BANNER,R.PHOENIX+1):
			b=arena()
			var pen=place(b,j,side,gate-13*side)
			pen.wait=0
			simulate(b,164)
			expect(b.castle_hp[1-team]<b.castle_max[1-team],"Court failed siege "+R.NAMES[j])

func lineage():
	var main:=base
	base+="-six-"
	var p=Profile.new(base)
	p.stars.fill(2)
	p.best.fill(90)
	p.levels.fill(4)
	p.levels[R.MAMMOTH]=5
	p.squad=[R.LAYER,1,4,R.LION,5,R.MAMMOTH]
	p.seals=85
	p.song=false
	p.sounds=false
	p.resume={"tick":190,"seed":12,"rules":3,"page":6,"return_page":4,"input":[0]}
	expect(p.save(),"Old bookmark seed")
	var raw=JSON.parse_string(FileAccess.get_file_as_string(base+"1.sav"))
	raw.levels=raw.levels.slice(0,R.BANNER)
	raw.trained=R.BANNER
	var file=FileAccess.open(base+"1.sav",FileAccess.WRITE)
	file.store_string(JSON.stringify(raw))
	file.close()
	for j in 2:
		await enter()
		expect(g.screen=="pause" and g.sim.unlocked==R.BANNER and g.page==g.squad_page() and g.card(5)==R.MAMMOTH and g.last_company==4,"Existing quick page changed after expansion")
		expect(g.profile.levels[R.BANNER]==1 and g.profile.seals==85 and g.profile.levels[R.MAMMOTH]==5,"Changed a rank mid-replay")
		await press("resume")
		if j==0:
			await press("pause")
			await leave()
	await press("pause")
	await press("abandon")
	await press("map")
	expect(g.profile.levels==p.levels and g.profile.squad==p.squad and g.profile.seals==85,"Missing veterans or duplicate credit")
	await press("start")
	expect(g.page==g.squad_page() and g.page==R.COUNT/R.PAGE and g.sim.unlocked==R.COUNT,"Company not released after old campaign")
	await leave()
	base=main
	p=Profile.new(base+"-recruit-")
	p.stars.fill(3)
	p.best.fill(80)
	for i in range(34,Profile.RECORDS): p.stars[i]=0
	p.tier=4
	for i in range(2,8):
		p.stage=i
		var result=p.finish(true,.78,8,55)
		var k: int=R.BANNER+i-2
		expect(result.new_unit==k and p.levels[k]==4 and not p.failed,"Cloud recruit order "+str(i))
		expect(p.finish(true,.91,8,50).new_unit==-1,"Repeat promotion")

func digest():
	var data: Array=[]
	for u in g.sim.units: data.append([u.id,u.travel,u.heat,u.mark,u.reborn,u.saved,u.thread_until,u.thread_power,u.banner_until,u.aim_x])
	for s in g.sim.shots: data.append([s.id,s.target,s.pulses,s.pierced,s.land_time])
	return super.digest()+JSON.stringify(data)

func snap(label: String):
	if seen.has(label): return
	seen[label]=true
	await record("court-"+label)

func shoot(plan: String):
	g._begin(4)
	for j in R.BANNER/R.PAGE: key(KEY_TAB)
	var cursor:=0
	var loaded:={}
	while g.screen=="fight" and g.ticks<14400:
		if not g.sim.result and g.ticks%18==0:
			var k: int=R.CODES.find(plan[cursor%plan.length()])
			if g.sim.can_summon(k):
				for j in g.page_count():
					if g.page==k/R.PAGE: break
					key(KEY_TAB)
				key(KEY_1+k%R.PAGE)
				cursor+=1
		g._tick()
		g.t+=DT
		var keyframe:=""
		for u in g.sim.units:
			if u.kind==R.RAM and u.height>17: await snap("leap")
			if u.state=="egg" and u.phase>.17:
				if u.phase>.73: await snap("nest")
				await snap("egg")
				keyframe="egg"
			if u.thread_until>g.sim.elapsed and not loaded.has("thread"): keyframe="thread"
		for shot in g.sim.shots:
			if shot.kind==R.SNOW and shot.phase>.68: await snap("snowball")
			if shot.kind==R.PHOENIX and shot.phase>.31:
				await snap("firebird")
				if not loaded.has("feathers"): keyframe="feathers"
		if render:
			for v in g.fx.sky.strokes:
				if v.age/v.life>.35 and v.age/v.life<.68: await snap(v.key)
			if g.ticks in [436,579,840,1077,1359,1594,1810,2256,2885]: await snap(str(g.ticks))
		if keyframe!="" and not loaded.has(keyframe) and g.sim.result==0:
			loaded[keyframe]=true
			await press("pause")
			var before=digest()
			await leave()
			await enter()
			expect(g.screen=="pause" and before==digest(),"Cloud battle diverged on "+keyframe)
			await press("resume")
		if g.ticks%100==0: await process_frame
	print("Court ",plan," result=",g.sim.result," orders=",cursor," time=",g.sim.elapsed," cues=",seen.keys()," pauses=",loaded.keys())
	expect(g.sim.result!=0,"Court stalled")
	if plan=="abacadaeaf": expect(loaded.has("thread") and loaded.has("feathers"),"Cloud resume inputs lost")

func run():
	skills()
	await lineage()
	var p=Profile.new(base)
	p.stars.fill(2)
	p.best.fill(80)
	p.levels.fill(4)
	p.tier=2
	p.stage=7
	p.seals=80
	p.song=false
	p.sounds=false
	expect(p.save(),"Campaign seed")
	await enter()
	await press("camp")
	await press("company_6")
	for k in range(R.BANNER,R.PHOENIX+1):
		await press("pick_"+str(k))
		g.t+=.55
		await record("unit-%d"%k)
		g.t+=.47+R.SWING[k]*.54
		await record("move-%d"%k)
	await press("map")
	await press("stage_7")
	await press("start")
	await shoot("abacadaeaf")
	await shoot("0a1a1f")
	expect(seen.has("leap") and seen.has("egg") and seen.has("snowball"),"Skills not exercised")
	await leave()
	print("Court checks=",checks," errors=",errors)
	quit(int(errors>0))
