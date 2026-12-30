extends SceneTree
## Count nearby silhouettes and arrows whose recipients died during flight.
## Aggregate per pair and per projectile, never per render frame.
const B=preload("res://game/battle.gd")
const R=preload("res://game/roster.gd")
const DT:=1.0/60.0
const PLANS:=["01031501430121","0101101","06711839A610"]
var near:=0
var pile:=0
var idles:=0
var samples:=0
var launched:=0
var missed:=0
var landed:=0
var wins:=0
var stalled:=0
var games:=0
var errors:=0
var stretch:=0
var widest:=0.0
var allies:=0

func expect(value: bool,note: String):
	if not value:
		errors+=1
		if errors<6: push_error(note)

func census(b):
	samples+=1
	var seen: Array=[]
	for u in b.units:
		if u.hp<=0 or u.reach<60 or R.airborne(u.kind): continue
		var x:=roundi(u.draw_x)
		if u.state=="idle": idles+=1
		allies+=1
		for v in seen:
			if u.side!=v.side or absf(u.y-v.y)>=17: continue
			var d:=absi(x-roundi(v.draw_x))
			if d<4: pile+=1
			if d<10: near+=1
		seen.append(u)

func run_match(stage: int,plan: String,seed_value: int):
	var b:=B.new()
	b.setup(stage,R.ranks([4,4,3,3,3,3,3,3,3,3,3,3]),0,seed_value)
	b.unlocked=12
	var cursor:=0
	for f in 14400:
		if f%18==0 and b.summon(R.CODES.find(plan[cursor%plan.length()])): cursor+=1
		for s in b.shots:
			if s.kind!=R.BOW or s.target==0: continue
			if s.phase+DT/s.duration>=1:
				launched+=1
				if not b._living.has(s.target): missed+=1
				else: landed+=1
		b.step(DT)
		for evt in b.events:
			if evt.type=="attack":
				var extra:=absf(evt.draw_tx-evt.draw_x)-absf(evt.tx-evt.x)
				widest=maxf(widest,extra)
				if extra>10:
					if stretch<4: print("Stretched ",stage," ",plan," ",seed_value," ",f," ",evt)
					stretch+=1
		b.events.clear()
		if f%30==11: census(b)
		if b.result: break
	stalled+=int(b.result==0)
	wins+=int(b.result==1)
	games+=1

func promises():
	var b:=B.new()
	b.setup(1,R.ranks([]),0,19)
	b.next_wave=999
	var first=b._spawn(R.BOW,1)
	var second=b._spawn(R.BOW,1)
	var one=b._spawn(R.BOW,-1)
	var two=b._spawn(R.BOW,-1)
	first.x=150
	second.x=150
	one.x=238
	two.x=251
	one.hp=5
	b._prepare(first,one,false)
	b._prepare(second,one,false)
	b._release(first)
	b._release(second)
	expect(b.shots.size()==2 and b.shots[0].target==one.id and b.shots[1].target==two.id,"Volley assignments")
	expect(one.incoming>0 and two.incoming>0,"Missing reservations")
	b._fly(b.shots[0],1.0)
	b._fly(b.shots[1],1.0)
	expect(one.hp==0 and two.hp>0 and one.incoming==0 and two.incoming==0,"Orphaned reservations")
	b._launch(first,two,8,0)
	b._damage(second,two,100,0)
	var hp: int=b.castle_hp[1]
	b._fly(b.shots[2],1.0)
	expect(b.castle_hp[1]==hp and b.events.back().type=="shaft","An arrow teleported to the gate")
	var guard=b._spawn(R.GUARD,-1)
	guard.x=210
	b._launch(first,guard,8,0)
	b._fly(b.shots[3],1.0)
	expect(guard.incoming==0 and guard.block>0 and b.events.any(func(e):return e.type=="deflect"),"Guard did not deflect")
	for i in 42:
		var unit=b._spawn(R.BOW,1)
		unit.x=250
	b._arrange()
	for v in b.units:
		if v.kind!=R.BOW or v.side!=1: continue
		var p: float=R.FILE_OFFSET[v.kind][v.row]+v.destination
		expect(p>=-B.REAR and p<=12 and v.x+p>=B.GATE[0]+5,"Formation outside the field")

func _initialize():
	promises()
	var samples_per_case:=1 if OS.get_cmdline_user_args().is_empty() else int(OS.get_cmdline_user_args()[0])
	for stage in [2,5,7]:
		for strategy in PLANS:
			for seed_value in range(1,samples_per_case+1):
				run_match(stage,strategy,seed_value)
	# Regression seeds for two retreating files, and a rider hitting a titan.
	if samples_per_case<5: run_match(5,PLANS[2],5)
	if samples_per_case<8: run_match(7,PLANS[2],8)
	print("Lineup games=",games," wins=",wins," stalled=",stalled," samples=",samples,
		" figures=",allies," near=",near," overlap=",pile," free=",idles,
		" arrows=",launched," alive=",landed," missed=",missed," stretch=",stretch," max=",widest)
	expect(stalled==0,"Long fight")
	expect(stretch==0 and pile*8<allies,"Formation or melee spacing regression")
	expect(missed*4<launched and landed>300,"Archer assignments regressed")
	print("Lineup errors=",errors)
	quit(int(errors>0))
