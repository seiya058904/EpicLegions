extends SceneTree
## Isolated skill invariants and real input/replay through the active scene.
const B=preload("res://game/battle.gd")
const R=preload("res://game/roster.gd")
const Profile=preload("res://game/profile.gd")
const Game=preload("res://main.tscn")
const DT:=1.0/60.0
var g
var errors:=0
var checks:=0
var base:=""
var seen:={}
var render:=false

func expect(ok: bool,note: String):
	checks+=1
	if ok: return
	push_error(note)
	errors+=1

func _initialize():
	base=preload("res://tests/slots.gd").fresh("company")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func arena():
	var b:=B.new()
	b.setup(0,R.ranks([]),0,17)
	b.next_wave=999
	b.unlocked=R.COUNT
	return b

func place(b,kind: int,side: int,x: float):
	var actor=b._spawn(kind,side)
	actor.x=x
	actor.wait=9
	return actor

func simulate(b,ticks: int):
	for i in ticks: b.step(DT)

func skills():
	for data in [R.COST,R.CD]:
		expect(data.size()==R.COUNT,"Cards and prices must agree")
	for data in [R.NAMES,R.ROLES,R.SPEED,R.HP,R.POWER,R.REACH,R.PERIOD,R.SWING,R.SIEGE,
			R.BOUNTY,R.WIDTH,R.WALK_HZ,R.SHADOW,R.FILE_OFFSET]:
		expect(data.size()==R.NAMES.size(),"Missing unit column")
	var b=arena()
	var p=place(b,R.PIKE,1,200)
	var boar=place(b,R.BOAR,-1,231)
	boar.charged=true
	simulate(b,3)
	expect(boar.hp<boar.max_hp and boar.push>0 and not boar.charged and p.hp==p.max_hp,"A braced pike should break the charge")
	var guard=place(b,R.GUARD,-1,218)
	var archer=place(b,R.BOW,-1,225)
	archer.y=guard.y
	p.wait=0
	simulate(b,25)
	expect(guard.hp<guard.max_hp and archer.hp<archer.max_hp,"Two targets on a pike")
	b=arena()
	var owl=place(b,R.OWL,1,200)
	owl.wait=0
	guard=place(b,R.GUARD,-1,250)
	guard.x=240
	simulate(b,52)
	expect(guard.chill>0,"Frost did not slow the guard")
	var before: int=guard.hp
	b._damage(place(b,R.MAGE,1,180),guard,20,0)
	expect(guard.chill==0 and before-guard.hp==31,"Melt bonus did not consume frost")
	b=arena()
	var hawk=place(b,R.HAWK,1,180)
	guard=place(b,R.GUARD,-1,225)
	archer=place(b,R.BOW,-1,299)
	b._prepare(hawk,b._target(hawk),false)
	expect(hawk.target==archer.id,"Diver targeted the shield")
	simulate(b,32)
	expect(hawk.dive>.9 and archer.hp<archer.max_hp and guard.hp==guard.max_hp,"Diving contact")
	simulate(b,45)
	expect(hawk.dive==0 and hawk.height>20,"Falcon did not climb")
	b=arena()
	hawk=place(b,R.HAWK,1,310)
	place(b,R.GUARD,-1,190)
	simulate(b,20)
	expect(hawk.x>310 and hawk.state=="walk","Ground units already behind the bird blocked its path")
	b=arena()
	var cart=place(b,R.ENGINE,1,190)
	var group:=[]
	for n in 4:
		var foe=place(b,R.GUARD,-1,235+n*24)
		foe.y=cart.y
		group.append(foe)
	b._launch(cart,group[0],cart.power,0)
	simulate(b,36)
	expect(group[0].hp<group[1].hp and group[1].hp<group[2].hp and group[2].hp<group[3].hp,"Piercing falloff or cap")
	expect(group[3].hp==group[3].max_hp and b.shots.is_empty(),"A bolt struck a fourth target")
	b=arena()
	var stag=place(b,R.STAG,1,198)
	stag.wait=0
	guard=place(b,R.GUARD,-1,260)
	simulate(b,32)
	var buds=b.units.filter(func(u): return u.kind==R.SPROUT)
	expect(buds.size()==1 and buds[0].side==1 and buds[0].x>stag.x and buds[0].x<guard.x,"Sapling in wrong file")
	expect(not b.summon(R.SPROUT),"A companion occupied a card")
	b=arena()
	var dragon=place(b,R.DRAGON,1,180)
	var cluster:=[]
	for i in 3:
		var target=place(b,R.TITAN,-1,205+20*i)
		target.y=dragon.y
		cluster.append(target)
	dragon.wait=0
	simulate(b,90)
	for target in cluster:
		expect(target.max_hp-target.hp==4*dragon.power,"Breath needs four pulses")
	expect(dragon.pulse==4,"Breath pulse count")
	var other=place(b,R.GUARD,1,155)
	var value: int=other.hp
	b._breathe(dragon)
	expect(other.hp==value,"Friendly fire")
	b=arena()
	var seed=place(b,R.STAG,1,340)
	for i in B.LIMIT-1: place(b,R.GUARD,1,170)
	b._seeds.append(seed)
	simulate(b,1)
	expect(b._count[0]==B.LIMIT and b._seeds.is_empty(),"Companions bypassed army cap")

func draw():
	g._refresh()
	await process_frame
	if render: await RenderingServer.frame_post_draw
	else: await process_frame

func record(label: String):
	if not render: return
	await draw()
	var error:=root.get_texture().get_image().save_png("res://build/review/"+label+".png")
	expect(error==OK,"Screenshot "+label)

func key(k):
	var e:=InputEventKey.new()
	e.keycode=k
	e.pressed=true
	root.push_input(e,true)
	e.pressed=false
	root.push_input(e,true)

func press(action: String):
	await draw()
	if not g.ui.targets.has(action):
		expect(false,"Button missing "+action+" at "+g.screen)
		return
	var rect: Rect2=g.ui.targets[action]
	expect(g.ui.hit(rect.get_center())==action and Rect2(0,0,480,270).encloses(rect),"Bad target "+action)
	var e:=InputEventMouseButton.new()
	e.position=rect.get_center()
	e.button_index=MOUSE_BUTTON_LEFT
	e.pressed=true
	root.push_input(e,true)
	e.pressed=false
	root.push_input(e,true)
	g.pointer=Vector2(-1,-1)

func enter():
	g=Game.instantiate()
	g.test_mode=true
	g.save_path=base
	root.add_child(g)
	g.set_process(false)
	await draw()

func state():
	var items=[g.sim.castle_hp,g.sim.gold,g.sim.kills,g.sim.elapsed,g.orders,g.sim.cooldowns,g.page]
	for u in g.sim.units: items.append([u.id,u.kind,u.side,u.hp,u.state,u.phase,u.x,u.y,u.dive,u.chill,u.pulse,u.target])
	for s in g.sim.shots: items.append([s.id,s.target,s.kind,s.x,s.y,s.phase,s.pierced])
	return JSON.stringify(items)

func leave():
	g.sound.stop()
	await create_timer(.18).timeout
	g.free()
	await process_frame

func run():
	skills()
	var p=Profile.new(base)
	p.stars.fill(2)
	p.best.fill(90)
	p.levels.fill(4)
	p.stage=5
	p.seals=80
	p.song=false
	p.sounds=false
	expect(p.save(),"Cannot save test profile")
	await enter()
	await press("camp")
	await press("page")
	for k in range(6,12):
		await press("pick_"+str(k))
		expect(g.selected==k,"Roster page selection")
		if k in [R.STAG,R.DRAGON]: await record("roster%d"%k)
	await press("buy")
	expect(g.profile.levels[R.DRAGON]==5 and g.profile.seals==75,"Upgrade didn't reach the dragon")
	await press("map")
	await press("tier_1")
	await press("stage_5")
	await press("start")
	g._begin(3)
	await press("page")
	expect(g.page==1 and g.sim.unlocked>=12,"Second company missing")
	await record("company")
	key(KEY_5)
	expect(g.orders==[R.STAG],"Key on page two must be unit 10")
	for i in 431: g._tick()
	await press("pause")
	var original=state()
	await leave()
	await enter()
	expect(g.screen=="pause" and state()==original,"Page, ranks or high unit IDs lost by checkpoint")
	await press("resume")
	key(KEY_Q)
	expect(g.page==0,"Q should return to first company")
	key(KEY_TAB)
	expect(g.page==1,"Tab should change company")
	await press("pause")
	await press("abandon")
	await press("map")
	var plans:=["06178091A36B1","061B701891","6A1709816B"]
	for plan in plans:
		g._begin(4)
		var cursor:=0
		while g.screen=="fight" and g.ticks<14400:
			if g.sim.result==0 and g.ticks%18==0:
				var k:=R.CODES.find(plan[cursor%plan.length()])
				if g.sim.can_summon(k):
					for page_delta in g.R.COUNT/g.R.PAGE:
						if g.page==k/R.PAGE: break
						key(KEY_TAB)
					key(KEY_1+k%R.PAGE)
					cursor+=1
			g._tick()
			g.t+=DT
			if g.ticks%40==0:
				g.sound.tick(40*DT,false)
				await process_frame
			if render and g.sim.result==0:
				for i in g.fx.active:
					var burst=g.fx.pool[i]
					if burst.name in ["leaf","claw","breath","frost","parry"] and burst.age>=.11 and not seen.has(burst.name):
						seen[burst.name]=true
						await record("skill-"+burst.name)
				for s in g.sim.shots:
					if s.side>0 and s.kind in [R.OWL,R.ENGINE] and s.phase>.4 and not seen.has(s.kind):
						seen[s.kind]=true
						await record("shot-"+str(s.kind))
		expect(g.sim.result!=0,"New company stalled")
		print("Company plan ",plan," won=",g.sim.result," ticks=",g.ticks," orders=",cursor)
	if render:
		for k in ["leaf","claw","breath",R.OWL,R.ENGINE]: expect(seen.has(k),"Unseen "+str(k))
	await leave()
	print("Company checks=",checks," errors=",errors)
	quit(int(errors>0))
