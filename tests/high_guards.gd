extends "res://tests/company.gd"
## Test counters on both sides, then pause the actual battle in each tell.
const Rules=preload("res://game/high_guards.gd")
const Clouds=preload("res://game/clouds.gd")
const STOPS:={2:R.ROOK,5:R.RAVEN,7:R.MONARCH}

func _initialize():
	base=preload("res://tests/slots.gd").fresh("sky-guards")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func meters():
	for k in range(R.TURTLE,R.LAST_GUARDIAN+1):
		var u=B.Unit.new()
		u.kind=k
		u.state="attack"
		for charged in [false,true]:
			u.charged=charged
			var hits: Array=[.42]
			if k==R.ASTRAL: hits=[.42,.61,.8] if charged else [.42,.61]
			elif charged and k in [R.TURTLE,R.SMITH,R.KING]: hits.append(.69)
			elif k==R.ROOK and charged: hits.append(.715)
			var start:=0.
			for i in hits.size():
				u.pulse=i
				var end: float=hits[i]
				expect(B.Guardians.next_strike(u)==end,"Wrong strike "+R.NAMES[k])
				for n in 11:
					u.phase=lerpf(start,end,n*.1)
					expect(is_equal_approx(B.Guardians.warning(u),n*.1),"Gauge tracks wrong strike "+R.NAMES[k])
				start=end
			for pulse in [-1,hits.size()]:
				u.pulse=pulse
				expect(B.Guardians.warning(u)<0.,"Gauge lingered after attack")
			u.pulse=0
			u.state="death"
			expect(B.Guardians.warning(u)<0.,"Meter charged after death")
			u.state="attack"

func skills():
	meters()
	var actor=preload("res://game/actors.gd").new()
	for i in 1000:
		var t:=i/1000.
		var frame:=actor._frame(R.MONARCH,"attack",t,0.)
		var flying:=frame in [24,15,25,16,26,17,27,18,28,19,29,20]
		expect(flying==(t>=Rules.FIST_START and t<Rules.FIST_BACK),"Gauntlet sync "+str(i))
	for rate in [1.,.8,1.34]:
		var step: float=rate/60./R.SWING[R.ROOK]
		var at: float=ceili(Rules.SECOND/step)*step
		expect(actor._frame(R.ROOK,"stamp",at,0.)==27 and actor._frame(R.ROOK,"stamp",at-step,0.)!=27,"Reprise drift")
	for stage in 8:
		var found:=[]
		for index in 66:
			for letter in Clouds.formation(stage,index):
				var code:=R.CODES.find(letter)
				if R.guardian(code): found.append(code)
		expect(found==([STOPS[stage]] if stage in STOPS else []),"Repeated island boss")
	for s in [-1,1]:
		for k in STOPS.values():
			var b=arena()
			var u=place(b,k,s,b.GATE[int(s>0)]-s*17)
			b._prepare(u,null,false)
			simulate(b,100)
			expect(b.castle_hp[1-u.team]<b.castle_max[1-u.team],"No siege "+R.NAMES[k])
			b=arena()
			u=place(b,k,s,252)
			var victim=place(b,R.BOW,-s,252+s*38)
			b._prepare(u,victim,false)
			simulate(b,30)
			b._damage(victim,u,u.hp+80,2)
			simulate(b,115)
			expect(victim.hp==victim.max_hp and b.boss==null and b.shots.is_empty(),"Dead caster struck twice")
		for at in [.40,.42,.70]:
			var check=arena()
			var turret=place(check,R.ROOK,s,235)
			var enemy=place(check,R.BOW,-s,235+45*s)
			check._prepare(turret,enemy,false)
			turret.phase=at
			check._damage(enemy,turret,roundi(turret.max_hp*.53),0)
			expect(turret.awake and turret.charged==(at<.42),"Half health must precede the stamp")
		for charged in [true,false]:
			var b=arena()
			var u=place(b,R.ROOK,s,240-70*s)
			var line:=[]
			for i in range(-2,3):
				var v=place(b,R.BOW,-s,240+i*Rules.TILE)
				v.spread=0
				line.append(v)
			var bird=place(b,R.HAWK,-s,240)
			bird.spread=0
			u.awake=charged
			b._prepare(u,line[2],false)
			for item in line: item.spread=0
			line[2].x+=Rules.TILE
			b._release(u)
			for j in 5:
				expect((line[j].hp<line[j].max_hp)==(j in [0,4]),"Stamp retargeted after warning")
			expect(bird.hp==bird.max_hp and u.aim_x==240,"Hit air or changed centre")
			if charged:
				u.phase=.714
				for item in line: item.spread=0
				b._act(u,DT)
				expect(u.pulse==2 and line[1].hp<line[1].max_hp and line[3].hp<line[3].max_hp,"Missing return pattern")
			b=arena()
			u=place(b,R.ROOK,s,230)
			var hatchling=place(b,R.PHOENIX,-s,230+23*s)
			var lead=place(b,R.BOW,-s,230+37*s)
			expect(Rules.lead(b,u)==lead,"Blocked by low flyer")
			b._damage(u,hatchling,hatchling.hp+1,1)
			expect(Rules.lead(b,u)==hatchling,"Egg still flying")
			for counter in [R.MAGE,R.BOW,R.ENGINE,R.DART,R.SCOPE,R.ROCKET]:
				b=arena()
				u=place(b,R.RAVEN,s,220)
				u.awake=charged
				var archer=place(b,counter,-s,220+40*s)
				for j in 3: place(b,R.GUARD,-s,220+(62+21*j)*s)
				b._prepare(u,archer,false)
				var amount:=3 if charged else 2
				expect(u.flock==amount,"Missing lantern lights")
				b._damage(archer,u,3,0,true)
				expect(u.flock==amount,"Mirror counted as arrow")
				for i in 4: b._damage(archer,u,3,0)
				var intact: bool=counter==R.MAGE
				expect((u.flock==amount)==intact,"Arrow counter "+R.NAMES[counter])
				expect((u.exposed>0.)!=intact,"No reward for driving flock away")
				b._release(u)
				expect(b.shots.size()==(1+amount if intact else 1),"Incorrect pursuit count")
				var targets:=[]
				for shot in b.shots:
					expect(shot.kind==R.RAVEN and shot.duration>.32,"Invalid crow path")
					if shot.volley>0:
						var origin:=Rules.ember(u,shot.volley-1)
						expect(is_equal_approx(shot.draw_x,origin.x) and is_equal_approx(shot.draw_y,origin.y),"Light detached from crow")
						expect(shot.target not in targets,"Secondary crows doubled up")
						targets.append(shot.target)
				simulate(b,104)
				expect(archer.hp<archer.max_hp,"No initial lantern strike")
			for brace in [R.GUARD,R.DRAGON,R.TITAN,R.ENT,R.MAMMOTH]:
				b=arena()
				u=place(b,R.MONARCH,s,214)
				u.awake=charged
				var anchor=place(b,brace,-s,214+37*s)
				var other=place(b,R.BOW,-s,214+56*s)
				b._prepare(u,anchor,false)
				b._release(u)
				var held: bool=brace in [R.TITAN,R.ENT,R.MAMMOTH]
				expect((u.pulse<0)==held and (u.exposed>0)==held,"Fists ignored brace")
				expect((other.hp==other.max_hp)==held and anchor.hp<anchor.max_hp,"Wrong ally hit by fists")
				expect((other.push==0.)==held,"Wrong clap knockback")
				expect((anchor.block>0)==held,"Missing brace pose")
				if held: expect(u.mark==Vector2(anchor.draw_x,anchor.draw_y),"Clap FX missed the anchor")
			b=arena()
			u=place(b,R.MONARCH,s,200)
			var wall=place(b,R.TITAN,-s,200+35*s)
			wall.hp=1
			var guard=place(b,R.GUARD,-s,200+44*s)
			b._prepare(u,wall,false)
			b._release(u)
			expect(wall.hp==0 and guard.hp==guard.max_hp,"Final brace ignored")

func replay_state():
	var u=g.sim.boss
	if not u: return []
	return [state(),u.aim_x,u.aim_y,u.mark,u.charged,u.awake,u.flock,u.pulse,u.exposed,g.sim.gust,g.sim.tailwind]

func view_once(name: String):
	if not name in seen:
		seen[name]=true
		await record("answer-"+name)

func witness():
	var u=g.sim.boss
	if u and u.state=="attack":
		if u.kind==R.ROOK and u.charged:
			if u.phase>=.61 and u.phase<=.68: await view_once("second")
			if u.phase>=.775 and u.phase<=.81: await view_once("rise")
		if u.kind==R.MONARCH and u.phase>=.431 and u.phase<=.44:
			await view_once("block" if u.pulse<0 else "clap")
		if u.kind==R.RAVEN and u.phase>=.33 and u.phase<=.41 and u.flock==0:
			await view_once("exposed")
	for i in g.fx.active:
		var effect=g.fx.pool[i]
		if effect.name=="feathers" and effect.age>=.12:
			await view_once("feathers")
			break
	for s in g.sim.shots:
		if s.kind==R.RAVEN and s.volley>0 and s.phase>=.44:
			await view_once("pursuit")
			break

func duel(stage: int,plan:="01031501430121",seed_number:=4):
	await press("stage_"+str(stage))
	if seed_number==4: await record("duel-map"+str(stage))
	await press("start")
	g._begin(seed_number)
	var idx:=0
	var label:="sky-duel-"+str(stage)+"-"
	var active:=false
	var paused:=false
	while g.sim.result==0 and g.ticks<14400:
		if g.ticks%18==0:
			var k:=int(plan[idx%plan.length()])
			if g.sim.can_summon(k):
				key(KEY_1+k)
				idx+=1
		g._tick()
		g.t+=DT
		if g.announce>0 and g.announce<=.97 and R.guardian(g.herald): await view_once("arrival"+str(stage))
		if g.sim.boss or not seen.has("pursuit"): await witness()
		var u=g.sim.boss
		if u:
			if u.kind!=STOPS[stage]: expect(false,"Wrong sky boss")
			if u.x<395 and not seen.has(label):
				await record(label+"walk")
				seen[label]=true
			if u.state=="attack":
				for phase in [.05,.17,.25,.365,.40,.43,.47,.505,.54,.61,.68,.74,.77,.84]:
					if u.phase>=phase and not seen.has(label+str(phase)):
						seen[label+str(phase)]=true
						await record(label+str(phase))
				if u.charged and u.phase>.66 and not seen.has(label+"angry"):
					seen[label+"angry"]=true
					await record(label+"angry")
				if u.phase>.25 and not paused:
					paused=true
					await press("pause")
					var previous=replay_state()
					await leave()
					await enter()
					expect(g.screen=="pause" and previous==replay_state(),"Caster changed during replay")
					expect(is_equal_approx(g.fx.clock,g.world_time),"Effect clock reset on reload")
					await press("resume")
				if u.phase>.424: active=true
		if g.ticks%180==0: await process_frame
	expect(g.sim.result!=0 and paused and active,"Missing duel "+label)
	print("High guard ",stage+1," ",g.sim.result," time ",snappedf(g.sim.elapsed,.1))
	while g.screen=="fight" and g.sim.result: g._tick()
	if g.sim.result: await press("map")

func run():
	skills()
	if not OS.get_cmdline_user_args().has("--logic-only"):
		var p=Profile.new(base)
		p.stars.fill(2)
		p.best.fill(90)
		p.levels.fill(3)
		p.song=false
		p.sounds=false
		p.tier=Clouds.ROUTE
		p.stage=2
		expect(p.save(),"Write profile")
		await enter()
		await press("map")
		for i in STOPS: await duel(i)
		await duel(2,"01015",1)
		await duel(5,"0101",2)
		await duel(7,"0101",2)
		for name in ["clap","block","feathers","pursuit","rise","second","exposed","arrival2","arrival5","arrival7"]:
			expect(name in seen,"Missed "+name)
		await leave()
	print("Sky guard checks=",checks," errors=",errors)
	quit(int(errors>0))
