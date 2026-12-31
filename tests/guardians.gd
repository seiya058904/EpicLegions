extends "res://tests/company.gd"
## Attack commitment, parry and follow-through, including a remount during the wind-up.
const STAGES=[3,6,7]
const BOSSES=[R.TURTLE,R.BULL,R.KING]

func skills():
	for id in 9:
		var u=place(arena(),R.TURTLE+id,-1,280)
		u.state="attack"
		for awakened in [false,true]:
			u.charged=awakened
			var total: int=([2,1,2,1,2,3,2,1,1] if awakened else [1,1,1,1,1,2,1,1,1])[id]
			for i in range(-1,4):
				u.pulse=i
				expect(B.Guardians.pending(u)==(maxi(total-i,0) if i>=0 else 0),"Wrong tell count "+str([id,i,awakened]))
		u.pulse=0
		u.state="idle"
		expect(B.Guardians.pending(u)==0,"Tell survived recovery")
		u.state="attack"
		u.hp=0
		expect(B.Guardians.pending(u)==0,"Tell survived death")
	for tier in 3:
		for stage in 8:
			var count:=0
			for wave in 42:
				for c in B.formation(stage,tier,wave):
					if R.guardian(R.CODES.find(c)): count+=1
				for c in B.formation(stage,tier,wave,true):
					expect(R.CODES.find(c)<6,"A new boss reached an old checkpoint")
			expect(count==int(stage in STAGES),"Repeated or skipped guardian")
			if stage in STAGES: expect(B.scouts(stage,tier).has(BOSSES[STAGES.find(stage)]),"Hidden boss")
	var b=arena()
	var creature=place(b,R.TURTLE,-1,308)
	var rider=place(b,R.BOAR,1,222)
	b._prepare(creature,rider,false)
	rider.x=283
	simulate(b,65)
	expect(creature.swings==1 and rider.hp==rider.max_hp and creature.aim_x==222,"Geyser chased a rider")
	b=arena()
	var pike=place(b,R.PIKE,1,150)
	creature=place(b,R.BULL,-1,200)
	b._prepare(creature,pike,false)
	simulate(b,58)
	expect(creature.pulse==-1 and creature.hp<creature.max_hp and creature.exposed>0 and pike.hp==pike.max_hp,"Iron bull ran through a pike")
	b=arena()
	var wall=place(b,R.GUARD,1,150)
	wall.reach=80 # Hold this file in place without a mock physics step.
	creature=place(b,R.BULL,-1,200)
	b._prepare(creature,wall,false)
	simulate(b,55)
	for e in b.events:
		if e.type=="ram":
			expect(e.tx==creature.aim_x and e.ty==creature.aim_y,"Bull forecast missed a stationary target")
	expect(creature.x>=167 and creature.x<180 and wall.hp<wall.max_hp and wall.lift>0,"Missing lunge")
	b=arena()
	wall=place(b,R.GUARD,1,150)
	creature=place(b,R.BULL,-1,200)
	b._prepare(creature,wall,false)
	simulate(b,55)
	expect(creature.x>167 and creature.x>=wall.x+16 and wall.hp<wall.max_hp,"An advancing shield failed to shorten the charge")
	b=arena()
	creature=place(b,R.KING,-1,210)
	var front=place(b,R.TITAN,1,180)
	var rear=place(b,R.ENGINE,1,140)
	front.y=creature.y
	rear.y=creature.y
	b._damage(front,creature,creature.hp/2+1,0)
	expect(creature.awake and creature.exposed>0,"No opening at the fracture")
	b._prepare(creature,front,false)
	simulate(b,59)
	expect(front.hp<front.max_hp and rear.hp==rear.max_hp and creature.pulse==1,"Premature return cut")
	simulate(b,33)
	expect(rear.hp<rear.max_hp and creature.pulse==2,"Return cut missed exposed line")
	b._damage(front,creature,10000,0)
	expect(not b.boss and not b._living.has(creature.id),"Boss bar persisted")
	for k in BOSSES:
		b=arena()
		creature=place(b,k,-1,63)
		b._prepare(creature,null,false)
		simulate(b,70)
		expect(b.castle_hp[0]<b.castle_max[0],"Guardian failed to siege")
		expect(not b.summon(k),"Boss appeared on a card")
		b.setup(2,R.ranks([]))
		expect(not b.boss,"Boss leaked into next battle")

func duel(stage: int,boss_kind: int):
	await press("stage_"+str(stage))
	await record("boss-map"+str(stage))
	await press("start")
	g._begin(3)
	var idx:=0
	var plan:="01031501430121"
	var label:="boss-"+str(stage)
	while g.sim.result==0 and g.ticks<12000:
		if g.ticks%18==0:
			var k:=int(plan[idx%plan.length()])
			if k<g.profile.unlocked() and g.sim.can_summon(k):
				key(KEY_1+k)
				idx+=1
			elif k>=g.profile.unlocked(): idx+=1
		g._tick()
		g.t+=DT
		var u=g.sim.boss
		if u:
			if u.kind!=boss_kind: expect(false,"Wrong guardian")
			if u.x<393 and not seen.has(label):
				await record(label)
				seen[label]=true
			if u.state=="attack":
				for phase in [.19,.30,.37,.47,.54,.68,.74]:
					if u.phase>=phase and not seen.has(label+str(phase)):
						seen[label+str(phase)]=true
						await record(label+str(phase))
				if u.phase>.25 and not seen.has(label+"replay"):
					seen[label+"replay"]=true
					await press("pause")
					var previous=state()
					var target: float=u.aim_x
					var active: bool=u.awake
					await leave()
					await enter()
					expect(g.screen=="pause" and g.sim.boss and g.sim.boss.aim_x==target and g.sim.boss.awake==active and previous==state(),"Wind-up changed on relaunch")
					await press("resume")
		if g.ticks%90==0: await process_frame
	expect(g.sim.result!=0 and seen.has(label+"replay") and seen.has(label+str(.47)),"Missing duel "+label)
	print("Duel ",stage+1," ",g.sim.result," time ",snappedf(g.sim.elapsed,.1))
	while g.screen=="fight" and g.sim.result: g._tick()
	await press("map")

func run():
	skills()
	var p=Profile.new(base)
	p.stars.fill(2)
	p.best.fill(90)
	p.levels.fill(2)
	p.levels[0]=3
	p.levels[1]=3
	p.song=false
	p.sounds=false
	p.stage=3
	expect(p.save(),"Write profile")
	await enter()
	await press("map")
	for i in 3: await duel(STAGES[i],BOSSES[i])
	await leave()
	print("Guardians checks=",checks," errors=",errors)
	quit(int(errors>0))
