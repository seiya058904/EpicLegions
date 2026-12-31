extends "res://tests/company.gd"
## A reproducible siege census. Count close pairs at head height, drift while
## settled and phase changes outside the simulation. The same seeds must yield
## identical gates, health, kills, treasury, shots, and finishing tick.
var shoulders:=0
var faces:=0
var total:=0
var age:=0
var shifts:=0
var max_drift:=0.0
var last:={}
var parked:=0

func _initialize():
	base=preload("res://tests/slots.gd").fresh("parade")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func census(b):
	age+=1
	var visible:=[]
	for u in b.units:
		if u.hp<=0 or u.reach<60 or R.airborne(u.kind) or R.guardian(u.kind): continue
		total+=1
		if last.has(u.id) and absf(u.x-last[u.id].x)<.02 and u.spread>.96:
			parked+=1
			var distance:=absf(u.draw_x-last[u.id].y)
			max_drift=maxf(max_drift,distance)
			if distance>1: shifts+=1
		last[u.id]=Vector2(u.x,u.draw_x)
		for v in visible:
			if v.side!=u.side or absf(u.draw_y-v.draw_y)>14: continue
			var dx:=absf(roundi(u.draw_x)-roundi(v.draw_x))
			if dx<5: faces+=1
			if dx<10: shoulders+=1
		visible.append(u)

func muster(label: String,n: int,foes: bool):
	var b=g.sim
	g.profile.tier=0
	g.profile.stage=7
	g._begin(17)
	b.next_wave=9999
	g.attempted=true
	b.castle_max=[400000,400000]
	b.castle_hp=b.castle_max.duplicate()
	last.clear()
	for j in n:
		for side in ([1,-1] if foes else [1]):
			var u=b._spawn(R.BOW,side)
			u.x=240-side*55 if foes else 319
			u.wait=1+(j*19%25)*.02
			if foes:
				u.hp=20000
				u.max_hp=u.hp
	var count:=faces
	var close:=shoulders
	for tick in 432:
		g._tick()
		g.t+=DT
		if tick>300 and tick%6==0: census(b)
		if tick==353: await record("parade-"+label)
		if tick==401: await record("line-"+label)
	print("Cluster ",label," size=",n," overlap=",faces-count," close=",shoulders-close)

func history(stage: int,tier: int,seed_value: int,plan: String):
	var b=g.sim
	g.profile.stage=stage
	g.profile.tier=tier
	g._begin(seed_value)
	g.attempted=true
	var cursor:=0
	var orders:=0
	var record_ticks:=[]
	var positions:=0
	last.clear()
	for i in 14400:
		if i%18==0:
			var k:=R.CODES.find(plan[cursor%plan.length()])
			if b.summon(k): cursor+=1
		for e in b.events: g.fx.event(e,b,g.scenery,g.sound)
		b.events.clear()
		g._tick()
		g.t+=DT
		if i%12==0:
			census(b)
			for u in b.units:
				if u.hp>0:
					positions+=roundi(10*u.x)*u.hp
			orders+=b.shots.size()
			record_ticks.append([positions,b.gold,b.kills,b.castle_hp.duplicate(),b.shots.size()])
		if i in [795,1590,3180,4900] and plan=="0101101":
			await record("march-%d"%i)
		if b.result!=0: break
		if i%180==0: await process_frame
	record_ticks.append([b.result,cursor,g.ticks,b.gold,b.kills,b.castle_hp])
	var summary:=JSON.stringify(record_ticks).hash()
	print("March ",plan," signature=",summary," taps=",cursor," ticks=",g.ticks," gold=",b.gold," kills=",b.kills," flight=",orders)
	expect(b.result!=0,"Timeout "+plan)
	return summary

func high_aim():
	for side in [1,-1]:
		var b=arena()
		var u=place(b,R.BOW,side,240)
		var v=place(b,R.GUARD,-side,240+side*97)
		b._block[u.team]=true
		b._prepare(u,v,false)
		u.phase=.42
		b._release(u)
		var arrow=b.shots[0]
		expect(u.raised and g.actors.resolve(u,0)==61,"High shot pose")
		expect(arrow.draw_y==u.draw_y-14 and arrow.draw_x==u.draw_x+side*9,"Nock mismatch")
		expect(arrow.y==u.line_y-9 and sin(arrow.draw_angle)<-.25,"Projection changed trajectory")
		var frozen: Vector2=Vector2(arrow.draw_x,arrow.draw_y)
		u.x-=side*42
		expect(frozen==Vector2(arrow.draw_x,arrow.draw_y),"Launch point followed archer")
		b._fly(arrow,1)
		expect(is_equal_approx(arrow.draw_y,arrow.y+v.dy) and arrow.draw_x==v.draw_x,"Arrow did not meet target")
		v.x=u.x+side*25
		b._prepare(u,v,false)
		u.phase=.42
		expect(not u.raised and g.actors.resolve(u,0)==27,"Point blank loft")
		b._block[u.team]=false
		v=place(b,R.HAWK,-side,u.x+side*75)
		b._prepare(u,v,false)
		expect(u.raised,"Failed to aim at flyer")
		var seen_high:={}
		for t in 1000:
			u.phase=t*.001
			var index: int=g.actors.resolve(u,0)
			seen_high[index]=1
		expect(seen_high.size()==20 and seen_high.keys().min()==48 and seen_high.keys().max()==67,"Incomplete bow bank")
		for index in seen_high:
			var rect: Rect2=g.actors._cell(R.BOW,side,index)
			expect(rect.size.y==32 and rect.position.y>=0 and rect.end.y<=g.actors.Cells.BASE and rect.end.x<=2048 and rect.size.x>1,"Bad bow cell")
		b=arena()
		for j in 12:
			u=place(b,R.BOW,side,240)
			b._arrange()
			expect(b.massed(u)==(j==11),"Mass threshold changed")
			for actor in b.units:
				if actor.side==side and not b.massed(actor):
					var extent: float=R.FILE_OFFSET[actor.kind][actor.row]+actor.destination
					expect(extent>=-78 and extent<=12,"Small party sprawled")

func run():
	var p=Profile.new(base)
	p.stars.fill(2)
	p.best.fill(72)
	p.levels.fill(5)
	p.stage=7
	p.tier=2
	p.song=false
	p.sounds=false
	expect(p.save(),"Test campaign")
	await enter()
	high_aim()
	await muster("dozen",12,false)
	await muster("siege",32,false)
	await muster("full",48,false)
	await muster("cross",48,true)
	print("Census actors=",total," overlap=",faces," near=",shoulders," shift=",shifts," parked=",parked," max=",max_drift)
	expect(faces<40 and shifts<30 and shoulders<3600,"Massed archers lost ranks")
	total=0
	faces=0
	shoulders=0
	shifts=0
	parked=0
	max_drift=0
	var fingerprints=[]
	fingerprints.append(await history(7,2,1,"0101101"))
	fingerprints.append(await history(5,3,9,"O1Q13S01R01T"))
	fingerprints.append(await history(7,2,17,"0I1J1C0G0M0H"))
	fingerprints.append(await history(7,1,7,"018076A9011B"))
	print("Field actors=",total," overlap=",faces," near=",shoulders," shift=",shifts," parked=",parked," max=",max_drift)
	expect(fingerprints==[1419758001,1252768682,2501671386,3999912497],"Battle timeline diverged")
	expect(faces*20<total and shoulders*4<total,"Field obscured")
	await leave()
	print("Parade checks=",checks," errors=",errors)
	quit(int(errors>0))
