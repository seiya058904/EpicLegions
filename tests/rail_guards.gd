extends "res://tests/company.gd"
## Locked target sites, group damage, interrupts and recovery in real battles.
const Rail:=preload("res://game/railway.gd")
const G:=preload("res://game/guardians.gd")
const STOPS:={2:R.MOTH,5:R.SMITH,7:R.ASTRAL}

func _initialize():
	base=preload("res://tests/slots.gd").fresh("rail-boss")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func skills():
	for stage in STOPS:
		var code: int=STOPS[stage]
		var n:=0
		for j in 100:
			for c in Rail.formation(stage,j):
				if R.guardian(R.CODES.find(c)):
					expect(R.CODES.find(c)==code,"Guardian on wrong train")
					n+=1
		expect(n==1 and B.scouts(stage,Rail.ROUTE).has(code),"Hidden or repeated boss")
		var b=arena()
		var boss=place(b,code,-1,65)
		expect(not b.summon(code),"A boss appeared on a card")
		b._prepare(boss,null,false)
		simulate(b,164)
		expect(b.castle_hp[0]<b.castle_max[0],"No damage to gate")
		if code==R.ASTRAL:
			expect(b.castle_max[0]-b.castle_hp[0]==roundi(boss.power*R.SIEGE[code]),"Stacked star hits on gate")
	for broken in [false,true]:
		var b=arena()
		var u=place(b,R.MOTH,-1,192)
		var tank=place(b,R.FROG,1,169)
		var allies=[place(b,R.PIKE,-1,180),place(b,R.BOW,-1,225),place(b,R.MAGE,-1,242)]
		b._prepare(u,tank,false)
		expect(u.shield>0,"Wings open on block")
		if broken:
			b._prepare(tank,u,false)
			b._release(tank)
			expect(tank.shield>0 and u.shield==0,"Frog failed to steal a wing shield")
			tank.shield=0
		b._release(u)
		expect(u.shield==0 and (u.exposed>0)==broken,"Shield window")
		expect(tank.max_hp-tank.hp==(roundi(u.power*.4) if broken else u.power),"Wing damage")
		expect((allies[0].shield>0)!=broken and allies[1].shield==allies[0].shield and allies[2].shield==0,"Gift limit")
	for quenched in [false,true]:
		var b=arena()
		var u=place(b,R.SMITH,-1,212)
		var tank=place(b,R.TITAN,1,176)
		var rear=place(b,R.TITAN,1,148)
		var flank=place(b,R.TITAN,1,139)
		flank.y=tank.y-29
		flank.bound=4
		rear.bound=4
		tank.bound=4
		u.awake=true
		b._prepare(u,tank,false)
		if quenched: u.chill=2.
		simulate(b,125)
		expect(u.pulse==(-1 if quenched else 2) and u.chill<=0,"Swing interrupted")
		expect((rear.hp==rear.max_hp)==quenched and (u.exposed>0)==quenched,"Ice must stop the return "+str([quenched,rear.hp,tank.hp,u.exposed,u.pulse,u.mark,rear.x,rear.y]))
		expect(tank.hp<tank.max_hp,"Primary failed to land")
		expect(flank.hp==flank.max_hp,"Hammer crossed the diagonal limit")
	for count in [1,2,4]:
		var b=arena()
		var u=place(b,R.ASTRAL,-1,300)
		var targets: Array=[]
		for i in count: targets.append(place(b,R.TITAN,1,244))
		var back=place(b,R.TITAN,1,174)
		u.awake=count>1
		b._prepare(u,targets[0],false)
		var mark: Vector2=u.mark
		back.x=110
		var middle=place(b,R.TITAN,1,209)
		# Lock the sample in place. A waiting soldier still marches into reach.
		for sample in b.units: sample.bound=4
		simulate(b,144)
		for v in targets:
			expect(v.max_hp-v.hp==roundi(u.power*1.25/count),"Star damage not divided")
		expect(back.hp==back.max_hp and u.mark==mark and mark.x==174,"Star chased a moving hero")
		expect(u.pulse==(3 if u.charged else 2) and (middle.hp<middle.max_hp)==u.charged,"Awakened third mark")
	var b=arena()
	var u=place(b,R.ASTRAL,-1,300)
	var v=place(b,R.TITAN,1,240)
	b._prepare(u,v,false)
	simulate(b,36)
	b._damage(v,u,u.hp+100,1)
	simulate(b,100)
	expect(not b.boss and v.max_hp==v.hp,"A dead boss kept casting")

func replay_state():
	var u=g.sim.boss
	return [state(),u.aim_x,u.aim_y,u.mark,u.charged,u.awake,u.shield,u.exposed]

func duel(stage: int):
	await press("stage_"+str(stage))
	await record("station-map"+str(stage))
	await press("start")
	g._begin(3)
	var idx:=0
	var plan:="01031501430121"
	var label:="station-"+str(stage)
	while g.sim.result==0 and g.ticks<12000:
		if g.ticks%18==0:
			var k:=int(plan[idx%plan.length()])
			if g.sim.can_summon(k):
				key(KEY_1+k)
				idx+=1
		g._tick()
		g.t+=DT
		var u=g.sim.boss
		if u:
			if u.kind!=STOPS[stage]: expect(false,"Wrong guardian")
			if u.x<397 and not seen.has(label):
				await record(label)
				seen[label]=true
			if u.state=="attack":
				for phase in [.19,.30,.37,.397,.43,.47,.54,.58,.64,.68,.74,.78,.84]:
					if u.phase>=phase and not seen.has(label+str(phase)):
						seen[label+str(phase)]=true
						await record(label+str(phase))
				if u.phase>.25 and not seen.has(label+"replay"):
					seen[label+"replay"]=true
					await press("pause")
					var previous=replay_state()
					await leave()
					await enter()
					expect(g.screen=="pause" and g.sim.boss and previous==replay_state(),"Changed targeting on relaunch")
					await press("resume")
		if g.ticks%110==0: await process_frame
	expect(g.sim.result!=0 and seen.has(label+"replay") and seen.has(label+str(.47)),"Missing duel "+label)
	print("Guardian ",stage+1," ",g.sim.result," time ",snappedf(g.sim.elapsed,.1))
	while g.screen=="fight" and g.sim.result: g._tick()
	await press("map")

func run():
	skills()
	var p=Profile.new(base)
	p.stars.fill(2)
	p.best.fill(90)
	p.levels.fill(3)
	p.song=false
	p.sounds=false
	p.tier=Rail.ROUTE
	p.stage=2
	expect(p.save(),"Write profile")
	await enter()
	await press("map")
	for i in STOPS: await duel(i)
	await leave()
	print("Star guard checks=",checks," errors=",errors)
	quit(int(errors>0))
