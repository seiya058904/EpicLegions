extends "res://tests/tide.gd"
## Short, isolated mechanics tests plus save lineage, real deck selection and replay.
const S:=preload("res://game/steam.gd")

func _initialize():
	base=preload("res://tests/slots.gd").fresh("star-line")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func skills():
	for s in [1,-1]:
		var b=arena()
		var pioneer=place(b,R.LAYER,s,215)
		var enemy=place(b,R.TITAN,-s,215+21*s)
		var walker=place(b,R.GUARD,s,215-75*s)
		var team: int=walker.team
		cast(b,pioneer,enemy)
		expect(b.track_until[team]==S.RAIL_TIME and b.track_tip[team]==215,"Track not laid")
		b._walk(walker,.1,98)
		expect(absf(walker.travel-3.6)<.0001,"Wrong railway bonus")
		b.elapsed=S.RAIL_TIME
		b._walk(walker,.1,98)
		expect(absf(walker.travel-6.1)<.0001,"Permanent train speed")
		b.setup(2,R.ranks([]))
		expect(b.track_until[team]==0,"Track leaked through restart")
		b=arena()
		var post=place(b,R.POST,s,223)
		var bow=place(b,R.BOW,-s,223+57*s)
		var gun=place(b,R.ENGINE,s,223-26*s)
		var far=place(b,R.TITAN,s,223-101*s)
		var grunt=place(b,R.GUARD,-s,223+7*s)
		gun.wait=2.2
		expect(b._target(bow)==post and b._target(grunt)==null,"Postman did not fly above shields")
		cast(b,post,grunt)
		expect(is_equal_approx(gun.wait,1.15) and far.wait==9 and gun.express_until>0,"Letter delivered to wrong ally")
		cast(b,post,grunt)
		expect(is_equal_approx(gun.wait,1.15) and b.shots.size()==2,"Mail stacked")
		expect(b.shots[0].oy==post.line_y-19 and b.shots[0].draw_y==post.draw_y-19,"Envelope started below the beak")
		simulate(b,25)
		expect(grunt.hp<grunt.max_hp and not b.shots,"Missing envelope")
		b=arena()
		var mage=place(b,R.MIRAGE,s,200)
		var a=place(b,R.TITAN,-s,200+47*s)
		var z=place(b,R.TITAN,-s,200+119*s)
		cast(b,mage,a)
		expect(a.glass_id==z.id and z.max_hp-z.hp==roundi(.55*mage.power),"Mirror target")
		z.glass_id=a.id
		z.glass_end=a.glass_end
		z.glass_budget=452
		var h: int=a.hp
		b._damage(mage,a,200,0)
		expect(a.hp==h-200 and a.glass_budget==0 and z.max_hp-z.hp==mage.power*3,"Deferred hit cycled or exceeded total")
		var now: int=z.hp
		b.elapsed=a.glass_end
		a.glass_budget=200
		b._damage(mage,a,50,0)
		expect(z.hp==now,"Expired relay")
		b=arena()
		b.castle_hp[team]-=13
		var welder=place(b,R.WELDER,s,210)
		expect(b.castle_hp[team]==b.castle_max[team],"Repair missing or overflow")
		enemy=place(b,R.TITAN,-s,210+36*s)
		var other=place(b,R.TITAN,-s,210+34*s)
		for i in 6:
			var hp: int=enemy.hp
			cast(b,welder,enemy)
			expect(hp-enemy.hp==roundi(welder.power*(1.+.41*mini(i,3))),"Torch heat")
		other.chill=2.
		cast(b,welder,other)
		expect(welder.heat==0 and other.max_hp-other.hp==roundi(welder.power*1.56) and other.chill==0,"Weld target swap")
		b=arena()
		var fox=place(b,R.SCOPE,s,211)
		var front=place(b,R.GUARD,-s,211+22*s)
		var archer=place(b,R.BOW,-s,211+90*s)
		var back=place(b,R.PRIEST,-s,211+141*s)
		expect(b._target(fox)==back,"Scope stopped at the shield")
		cast(b,fox,back)
		expect(back.hp==maxi(0,back.max_hp-roundi(fox.power*1.38)) and archer.hp==archer.max_hp and front.hp==front.max_hp,"Scope bonus")
		b=arena()
		var tank=place(b,R.MAMMOTH,s,210)
		var bear=place(b,R.TITAN,-s,210+24*s)
		var next=place(b,R.BOAR,-s,210+65*s)
		far=place(b,R.BOW,-s,210+101*s)
		tank.shield=1
		for i in 4: b._damage(next,tank,1,0)
		expect(tank.heat==3,"Pressure did not charge")
		cast(b,tank,bear)
		expect(tank.heat==0 and next.hp<next.max_hp and next.push>0 and far.hp==far.max_hp,"Steam cone reached the wrong rank")
		var hp2: int=next.hp
		cast(b,tank,bear)
		expect(next.hp==hp2 and tank.pulse==1,"Pressure did not reset")
		for j in range(R.LAYER,R.MAMMOTH+1):
			b=arena()
			var fighter=place(b,j,s,b.GATE[1-team]-s*12)
			cast(b,fighter,null)
			simulate(b,38)
			expect(b.castle_hp[1-team]<b.castle_max[1-team],"New recruit could not siege "+R.NAMES[j])

func migrate():
	var name:=base+"prior-"
	var p=Profile.new(name)
	p.stars.fill(2)
	p.best.fill(90)
	p.levels.fill(4)
	p.squad=[R.ENT,1,3,12,15,21]
	p.seals=90
	expect(p.save(),"Seed save")
	var raw=JSON.parse_string(FileAccess.get_file_as_string(name+"1.sav"))
	raw.levels=raw.levels.slice(0,R.LAYER)
	raw.trained=R.LAYER
	var file=FileAccess.open(name+"1.sav",FileAccess.WRITE)
	file.store_string(JSON.stringify(raw))
	file.close()
	var prev=Profile.new(name)
	expect(prev.levels==p.levels and prev.squad==p.squad and prev.seals==p.seals,"Earlier 30-person unit progress lost")
	expect(prev.save() and Profile.new(name).refunded==0,"Retrained on relaunch")

func digest():
	var extra: Array=[g.sim.track_until,g.sim.track_tip]
	for u in g.sim.units: extra.append([u.id,u.glass_end,u.glass_id,u.glass_budget,u.express_until,u.heat,u.focus_id,u.travel])
	return super.digest()+JSON.stringify(extra)

func reveal(tag: String):
	if seen.has(tag): return
	seen[tag]=true
	await record("steam-"+tag)

func shoot(plan: String):
	g._begin(4)
	for j in R.LAYER/R.PAGE: key(KEY_TAB)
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
			for u in g.sim.units:
				if u.glass_end>g.sim.elapsed and u.glass_budget>0:
					await press("pause")
					var before=digest()
					await leave()
					await enter()
					expect(g.screen=="pause" and digest()==before,"Mirror or track lost on resume")
					await press("resume")
					restored=true
					break
		if render:
			for v in g.fx.steam.strokes:
				if v.age/v.life>.31 and v.age/v.life<.56:
					await reveal(v.key)
			for u in g.sim.units:
				if u.kind==R.MAMMOTH and u.heat==3 and u.hp>0: await reveal("pressure")
			if g.ticks in [439,705,970,1235,1590,2170,2800]: await reveal(str(g.ticks))
		if g.ticks%80==0: await process_frame
	expect(restored and g.sim.result!=0,"Missing relay, stalled or interrupted")
	print("Steam plan ",plan," result=",g.sim.result," orders=",index," time=",g.sim.elapsed)

func run():
	skills()
	migrate()
	var p=Profile.new(base)
	p.stars.fill(2)
	p.best.fill(90)
	p.levels.fill(4)
	p.tier=Profile.RAIL
	p.stage=7
	p.seals=80
	p.song=false
	p.sounds=false
	expect(p.save(),"Write steam profile")
	await enter()
	await press("camp")
	for j in R.LAYER/R.PAGE: await press("page")
	for k in range(R.LAYER,R.MAMMOTH+1):
		await press("pick_"+str(k))
		expect(g.selected==k,"Wrong railway book position")
		g.t+=.55
		await record("unit-%d"%k)
		g.t+=.47+g.Battle.SWING[k]*.53
		await record("move-%d"%k)
	await press("buy")
	expect(g.profile.levels[R.MAMMOTH]==5 and g.profile.seals==75,"Elephant training")
	await press("map")
	await press("stage_7")
	await press("start")
	await shoot("UVUWUXUYUZ")
	if render:
		for name in ["express","looking","weld","starshot","spike","jet","pressure"]:
			expect(seen.has(name),"Missing battle cue "+name)
	await leave()
	print("Steam checks=",checks," errors=",errors)
	quit(int(errors>0))
