extends "res://tests/company.gd"
## Compare projected poses at native resolution. Read alpha directly from the
## gameplay atlas. Count visible body pixels after allies and opponents have
## been painted, before particles, lighting, health bars and status icons.
const CASES:=[
	["dawn",0,6,14,"01031501430121"],
	["march",2,7,1,"0101101"],
	["mixed",2,7,19,"0I1J1C0G0M0H"],
	["wings",3,7,7,"018076A9011B"],
	["steam",4,7,9,"UVUWUXUYUZ"],
	["night",4,7,4,"ghgigjgkgl"],
	["tiles",5,2,13,"g1h1jl"],
	["crow",5,5,3,"01k01h1"],
	["revel",5,7,4,"ghijgkl"],
	["court",5,7,4,"abacadaeaf"],
	["raiders",2,7,9,"g1h1jl"],
	["knights",2,6,8,"abcabd"],
	["barrage",4,6,14,"01Q0L0M1"],
	["grove",3,6,5,"OQOP1SO"]]
# Captured with the original row projection before introducing staging.
# Hash only combat values, never draw order, effect coordinates or poses.
const CONTROL:=[3136352350,1427701346,1687328407,3081133698,1237614412,384454347,1415646870,
	190162555,3916127294,2641747132,4026168646,1203389645,1426751640,1732566726]
var layers:={}
var pixels:={}
var field:=PackedInt32Array()
var seq:=0
var stats:={}
var footprint:=[]
var mode:=""
var drift:=0.
var prev:={}
var shift_count:=0
var still:=0

func _initialize():
	base=preload("res://tests/slots.gd").fresh("sight")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	mode=OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() else "sight"
	field.resize(480*270)
	call_deferred("run")

func coverage(u,index: int) -> PackedInt32Array:
	var id: int=u.kind*160+int(u.side<0)*80+index
	if pixels.has(id): return pixels[id]
	var source:=Rect2i(g.actors._cell(u.kind,u.side,index))
	var tex: Texture2D=g.actors._sheet(u.kind)
	if not layers.has(tex): layers[tex]=tex.get_image()
	var layer: Image=layers[tex]
	var offset: int=g.actors._offset(u.kind,u.side,index)
	var body:=PackedInt32Array()
	for y in source.size.y:
		for x in source.size.x:
			if layer.get_pixel(source.position.x+x,source.position.y+y).a>.15:
				body.append((y-source.size.y+4)*480+x+offset)
	pixels[id]=body
	return body

func count(key: String,n: float):
	if not stats.has(key): stats[key]=[0,0.,0,0]
	var data: Array=stats[key]
	data[0]+=1
	data[1]+=n
	data[2]+=int(n<.35)
	data[3]+=int(n<.1)

func measure():
	var b=g.sim
	seq+=1
	var layer=b.painted()
	for j in range(layer.size()-1,-1,-1):
		var u=layer[j]
		if u.hp<=0 and u.phase>.8: continue
		var index: int=g.actors.resolve(u,g.world_time+.297*u.id)
		var x:=roundi(u.draw_x-u.side*u.tilt*3)
		var y:=roundi(u.draw_y)
		var cell:=x+480*y
		var body:=coverage(u,index)
		var n:=0
		for offset in body:
			var loc:=cell+offset
			if loc>=0 and loc<field.size() and field[loc]!=seq:
				n+=1
				field[loc]=seq
		if u.hp<=0: continue
		var ratio:=float(n)/maxi(1,body.size())
		count("army",ratio)
		if u.state in ["attack","cast"] and u.phase>.24 and u.phase<.61: count("contact",ratio)
		if R.guardian(u.kind): count("boss",ratio)
		elif R.heavy(u.kind): count("giants",ratio)
		elif R.airborne(u.kind): count("air",ratio)
		elif u.reach<60: count("foot",ratio)
		else: count("range",ratio)
		if u.kind in [R.KOI,R.DANCE,R.PARASOL,R.PHOENIX,R.MILL]: count(R.CODES[u.kind],ratio)
		if u.state=="idle" and prev.has(u.id):
			var old: Vector3=prev[u.id]
			if absf(u.x-old.x)<.25:
				var shift:=Vector2(u.draw_x-old.y,u.draw_y-old.z).length()
				drift=maxf(shift,drift)
				shift_count+=int(shift>3)
				still+=1
		if u.state=="idle": prev[u.id]=Vector3(u.x,u.draw_x,u.draw_y)
		else: prev.erase(u.id)

func summary(crowd:=false):
	var minima: Dictionary=({"army":.52,"foot":.36,"range":.485,"giants":.46,"air":.69,"contact":.525,"boss":.98}
		if crowd else {"army":.88,"foot":.87,"range":.86,"giants":.915,"air":.95,"contact":.845,"boss":.98})
	for key in minima:
		expect(stats.has(key) and stats[key][1]>=stats[key][0]*minima[key],"Covered sprites in "+key)
	expect(stats.army[3]<(.18 if crowd else .008)*stats.army[0],"Too many invisible units")
	if not crowd: expect(shift_count<=265 and still>11000,"Excess drift of settled ranks")
	for key in ["army","foot","range","air","giants","boss","contact","k","l","i","f","e"]:
		if not stats.has(key): continue
		var d=stats[key]
		print("%-8s units %d shown %.3f obscured %.3f hidden %.3f"%[key,d[0],100.*d[1]/d[0],100.*d[2]/d[0],100.*d[3]/d[0]])
	print("Idle positions=",still," shifts=",shift_count," max_delta=",drift)
	stats.clear()
	still=0
	shift_count=0
	drift=0.

func mission(spec: Array):
	var b=g.sim
	g.profile.stage=spec[2]
	g.profile.tier=spec[1]
	g._begin(spec[3])
	g.attempted=true
	var plan: String=spec[4]
	var i:=0
	var serial:=0
	prev.clear()
	for frame in 14400:
		if frame%18==0 and b.summon(R.CODES.find(plan[i%plan.length()])): i+=1
		g._tick()
		g.t+=DT
		if frame%18==3:
			var data: Array=[serial,frame,i,b.result,b.castle_hp,b.gold,b.kills,b.units.size(),b.shots.size()]
			for u in b.units:
				data.append([u.id,u.kind,u.x,u.hp,u.y,u.phase,u.state,u.shield,u.target])
			for s in b.shots:
				data.append([s.id,s.kind,s.ox,s.x,s.tx,s.y,s.ty,s.phase,s.power,s.target])
			serial=hash(data)
			measure()
		if render and spec[0] in ["revel","march","court","night","crow","steam"] and frame in [587,1042,1523,1620,1774,2256,2674,3103]:
			await record("%s-%s-%d"%[mode,spec[0],frame])
		if b.result!=0: break
		if frame%300==0: await process_frame
	var tick_count: int=g.ticks
	expect(b.result!=0,"Timeout "+spec[0])
	footprint.append(hash([serial,b.result,tick_count,b.castle_hp,b.kills,b.gold,i]))
	print("March ",spec[0]," result ",b.result," ticks ",tick_count," orders ",i," hash ",footprint.back())

func melee():
	var b=g.sim
	for pattern in 3:
		g.profile.tier=[0,4,5][pattern]
		g.profile.stage=7
		g._begin(77+pattern)
		g.attempted=true
		b.next_wave=999.
		prev.clear()
		for i in 48:
			for s in [1,-1]:
				var k: int=(i+3*int(s<0))%R.COUNT
				if pattern==1: k=[R.PHOENIX,R.MAMMOTH,R.DANCE,R.SCOPE,R.GUARD,R.BOW,R.PLATE,R.KOI][i%8]
				if pattern==2: k=[R.PLATE,R.KOI,R.GONG,R.PARASOL,R.PUPPET,R.DANCE][i%6]
				if i==4 and s==-1: k=[R.KING,R.ASTRAL,R.MONARCH][pattern]
				var u=b._spawn(k,s)
				u.x=240-s*(18+(i%8)*21+(i/8)*3)
		for frame in 301:
			g._tick()
			g.t+=DT
			if frame%6==0 and frame>=60: measure()
			if frame in [60,130,240,300]:
				await record("%s-mass-%d-%d"%[mode,pattern,frame])
			if frame%80==0: await process_frame

func aim():
	for side in [1,-1]:
		for kind in [R.BOW,R.MAGE,R.HIVE,R.OWL,R.POST,R.MILL,R.PLATE,R.KOI]:
			var b=arena()
			var u=place(b,kind,side,240-55*side)
			var v=place(b,R.HAWK,-side,240+43*side)
			u.dress=-15
			v.dress=-9
			b._prepare(u,v,false)
			b._launch(u,v,1,0)
			var s=b.shots[0]
			var origin:=Vector2(s.draw_x,s.draw_y)
			expect(origin.distance_to(s.trace(0.))<.01 and is_equal_approx(s.draw_y,s.oy+u.dy-s.rise),"Barrel "+R.NAMES[kind])
			u.x-=side*17.
			v.x-=side*8.
			b._fly(s,s.duration*.37)
			expect(s.trace(0.).distance_to(origin)<.01,"Release point moved")
			expect(Vector2(s.draw_x,s.draw_y).distance_to(s.trace(s.phase))<.005,"Trail "+R.NAMES[kind])
			b._fly(s,1.)
			expect(is_equal_approx(s.draw_x,v.draw_x) and is_equal_approx(s.draw_y,v.draw_y-9),"Missed "+R.NAMES[kind])
			if kind==R.MAGE:
				var fire=b.events.filter(func(e): return e.type=="fire")
				expect(fire.size()==1 and is_equal_approx(fire[0].ty,v.draw_y),"Blast detached")
		var b=arena()
		var bird=place(b,R.PHOENIX,side,180)
		var foe=place(b,R.BOW,-side,290)
		var high: float=bird.draw_y
		b._damage(foe,bird,bird.hp,0)
		expect(is_equal_approx(bird.draw_y,high),"Egg teleported")
		simulate(b,10)
		expect(bird.draw_y>high and bird.draw_y<bird.floor_y,"No descent")
		simulate(b,22)
		expect(is_equal_approx(bird.draw_y,bird.floor_y),"No landing")
		simulate(b,124)
		expect(bird.state=="idle" and is_equal_approx(bird.draw_y,bird.floor_y),"Hatch snap")
		simulate(b,33)
		expect(is_equal_approx(bird.draw_y,high),"Wings failed to regain height")
		b._damage(foe,bird,bird.hp,0)
		simulate(b,26)
		expect(absf(bird.draw_y-bird.floor_y)<1.,"Dead fliers hover")
		b=arena()
		var sentry=place(b,R.KOI,side,240)
		foe=place(b,R.GUARD,-side,240+18*side)
		simulate(b,21)
		expect(sentry.hang<.21 and sentry.floor_y-sentry.draw_y<14,"Sword cannot reach")
		var list=b.units.duplicate()
		var frame=b.painted().duplicate()
		expect(b.units==list and frame==b.painted() and frame.size()==2,"Paint rearranged turns")

func exhibition():
	if not render: return
	var b=g.sim
	for side in [1,-1]:
		g.profile.tier=2
		g.profile.stage=7
		g._begin(321)
		g.attempted=true
		b.next_wave=999.
		var dragon=place(b,R.DRAGON,side,240-43*side)
		var foe=place(b,R.GUARD,-side,240+25*side)
		var bird=place(b,R.PHOENIX,side,240-side*130)
		foe.hp=5000
		foe.max_hp=5000
		for j in 5:
			var troop=place(b,[R.BOW,R.PLATE,R.GONG,R.HAWK,R.PIKE][j],-side,240+side*(78+j*15))
			troop.wait=.31+j*.04
		b._prepare(dragon,foe,false)
		for tick in 192:
			if tick==13: b._damage(foe,bird,bird.hp,0)
			g._tick()
			g.t+=DT
			if tick in [24,39,50,63,156,175,189]:
				await record("%s-flight-%d-%d"%[mode,side,tick])

func run():
	aim()
	var p=Profile.new(base)
	p.stars.fill(2)
	p.best.fill(75)
	p.levels.fill(4)
	p.song=false
	p.sounds=false
	p.stage=7
	expect(p.save(),"Campaign")
	await enter()
	for spec in CASES: await mission(spec)
	print("Campaigns ",footprint)
	expect(footprint==CONTROL,"Staging changed a fight")
	summary()
	await melee()
	print("Stress")
	summary(true)
	await exhibition()
	await leave()
	print("Sight checks=",checks," errors=",errors)
	quit(int(errors>0))
