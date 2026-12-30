extends "res://tests/company.gd"
## Optional custom command row. Stored orders always carry permanent actor IDs.
const MIX:=[R.GUARD,R.FOX,R.OWL,R.HARP,R.MAGE,R.LION]

func _initialize():
	base=preload("res://tests/slots.gd").fresh("lineup")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func wheel(up: bool):
	var e=InputEventMouseButton.new()
	e.position=Vector2(130,240)
	e.button_index=MOUSE_BUTTON_WHEEL_UP if up else MOUSE_BUTTON_WHEEL_DOWN
	e.pressed=true
	root.push_input(e,true)
	e.pressed=false
	root.push_input(e,true)

func try_invalid():
	var p=Profile.new(base+"invalid-")
	const HUD=preload("res://game/interface.gd")
	for n in range(1,1021):
		var shown:=float(HUD.cooldown(n/60.0))
		expect(shown+.000001>=n/60.0 and shown<n/60.0+.1,"Cooldown rounded down "+str(n))
	expect(p.decode_squad(MIX).is_empty(),"Locked cards accepted")
	p.stars.fill(3)
	p.best.fill(39)
	p.seals=44
	for invalid in [null,42,"012345",{},[1,2,3],[-1,0,2,3,4,5],[1,1,2,3,4,5],[3.2,1,2,3,4,5],[null,2,3,4,5,6],[R.COUNT,2,3,4,5,6]]:
		expect(p.decode_squad(invalid).is_empty(),"Bad squad "+str(invalid))
	p.squad=[0,0,1,1,1,7]
	expect(p.save(),"Write sample")
	var recovered=Profile.new(p.base)
	expect(recovered.squad.is_empty() and recovered.completed()==Profile.RECORDS and recovered.seals==44,"Damaged preset erased progress")
	expect(recovered.save_squad(MIX),"Valid squad rejected")
	recovered.resume={"seed":1,"tick":0,"input":[]}
	expect(not recovered.save_squad(range(6)) and recovered.squad==MIX,"Squad changed during a battle")

func pick(k: int):
	while g.selected/R.PAGE!=k/R.PAGE: key(KEY_E)
	await press("pick_"+str(k))
	expect(g.selected==k,"Failed to select "+str(k))

func hover_item(action: String):
	await draw()
	if not g.ui.targets.has(action):
		expect(false,"No hover target "+action)
		return
	var move=InputEventMouseMotion.new()
	move.position=g.ui.targets[action].get_center()
	root.push_input(move,true)
	await draw()

func jump_checks():
	var original: String=state()
	var purse: int=g.sim.gold
	await press("companies")
	g.t+=.2
	await record("index")
	await hover_item("company_6")
	await record("index-sky")
	await press("company_6")
	expect(g.page==6 and not g.index_open and g.ui.targets.is_empty(),"Jump did not clear obsolete buttons")
	g.t+=.3
	await record("index-closed")
	key(KEY_F)
	expect(g.page==g.squad_page(),"Common team from tab")
	key(KEY_F)
	expect(g.page==6,"Wrong return team via index")
	await press("companies")
	key(KEY_ESCAPE)
	expect(not g.index_open and g.page==6 and g.screen=="fight","Escape should close index first")
	await press("companies")
	key(KEY_SPACE)
	expect(g.screen=="pause" and not g.index_open,"Index over pause screen")
	key(KEY_F4)
	expect(g.page==6,"Function keys over pause screen")
	key(KEY_SPACE)
	for i in g.page_count():
		key(KEY_F1+i)
		expect(g.page==i,"Wrong company key "+str(i))
		for slot in R.PAGE:
			expect(g.card(slot)==(MIX[slot] if i==g.squad_page() else i*6+slot),"Wrong tab card")
	for i in g.page_count():
		await press("companies")
		g.t+=.2
		await press("company_"+str(i))
		expect(g.page==i and not g.index_open,"Missing company button "+str(i))
	expect(state()==original and g.sim.gold==purse and g.orders.is_empty(),"Switching company produced a game command")

func run():
	try_invalid()
	await enter()
	await press("camp")
	await draw()
	expect(not g.ui.targets.has("arrange"),"New players must see the original controls")
	await hover_item("company_6")
	await record("untrained")
	await press("company_6")
	expect(g.selected==R.BANNER and g.profile.unlocked()==2,"Tab bypassed recruitment")
	key(KEY_F1)
	key(KEY_F8)
	expect(g.selected==R.GONG,"Missing parade book company")
	key(KEY_F1)
	key(KEY_F9)
	expect(g.selected==0,"Invalid book company")
	for j in 5:
		g.profile.stars[j]=2
		g.profile.best[j]=56
	await press("arrange")
	await press("page")
	await press("pick_"+str(R.DRAGON))
	await press("place_0")
	expect(g.draft==range(6),"Locked unit replaced a regular trooper")
	await press("cancel")
	await press("backpage")
	g.profile.stars.fill(3)
	g.profile.best.fill(46)
	g.profile.levels.fill(4)
	g.profile.seals=77
	g.profile.song=false
	g.profile.sounds=false
	g.profile.tier=3
	g.profile.stage=0
	expect(g.profile.save(),"Setup")
	await press("arrange")
	expect(g.draft==range(6) and g.ttl==0,"Empty draft should have no stale lock warning")
	await pick(R.FOX)
	await record("draft")
	await press("place_1")
	expect(g.draft[1]==R.FOX and g.profile.squad.is_empty(),"Draft mutated saved team")
	await press("place_4")
	expect(g.draft[1]==R.PRIEST and g.draft[4]==R.FOX,"Swap duplicated a unit")
	key(KEY_ESCAPE)
	expect(g.draft.is_empty() and g.screen=="camp" and g.profile.squad.is_empty(),"Escape should cancel")
	await press("arrange")
	for j in R.PAGE:
		await pick(MIX[j])
		if j%2: key(KEY_1+j)
		else: await press("place_"+str(j))
		expect(g.draft[j]==MIX[j],"Wrong slot")
		if j==1: await record("set-fox")
	g.t+=.46
	await record("mixed")
	await press("company_6")
	expect(g.selected==R.PHOENIX and g.draft==MIX,"Switching lost current slot or draft")
	key(KEY_F2)
	expect(g.selected==R.DRAGON and g.draft==MIX,"Wrong preview in draft")
	g.t+=.62
	await record("dragon-draft")
	key(KEY_F4)
	key(KEY_ENTER)
	expect(g.draft.is_empty() and g.profile.squad==MIX and g.screen=="camp","Enter should only commit")
	await press("arrange")
	await press("restore")
	expect(g.draft==range(6),"Reset draft")
	await press("cancel")
	expect(g.profile.squad==MIX,"Cancel after reset")
	g.t+=1.7
	await record("marked")
	await press("start")
	g._begin(712,true)
	expect(g.squad_page()==-1 and g.page==0 and g.card(1)==R.BOW,"Legacy combat acquired a squad")
	g._begin(712)
	expect(g.squad_page()==R.COUNT/R.PAGE and g.page==g.squad_page(),"Squad should start on top")
	for j in R.PAGE:
		expect(g.card(j)==MIX[j],"Input row mismatch")
	await record("quick")
	await jump_checks()
	key(KEY_2)
	expect(g.orders==[R.FOX] and g.sim.gold==100-R.COST[R.FOX],"Shortcut deployed wrong unit")
	var held=InputEventKey.new()
	held.keycode=KEY_1
	held.pressed=true
	held.echo=true
	root.push_input(held,true)
	expect(g.orders==[R.FOX],"Key repeat produced a second order")
	wheel(true)
	expect(g.page==R.COUNT/R.PAGE-1,"Wheel should leave squad")
	for j in range(g.page,R.FOX/R.PAGE,-1): wheel(true)
	await press("army_"+str(R.FOX))
	expect(g.orders==[R.FOX],"Page changes bypassed cooldown")
	await press("quick")
	expect(g.page==g.squad_page(),"Missing bookmark")
	key(KEY_F)
	expect(g.page==R.FOX/R.PAGE,"Saved return page")
	key(KEY_F)
	key(KEY_TAB)
	expect(g.page==0,"Tab after squad")
	key(KEY_E)
	key(KEY_E)
	expect(g.page==2,"Return to tide")
	key(KEY_F)
	for i in 530: g._tick()
	await press("army_"+str(R.HARP))
	expect(g.orders.back()%Profile.STRIDE==R.HARP,"Direct mouse selection")
	await press("pause")
	var before=state()
	await leave()
	await enter()
	expect(g.screen=="pause" and g.profile.squad==MIX and g.page==g.squad_page() and state()==before,"Squad replay failed")
	await press("resume")
	key(KEY_F)
	expect(g.page==2,"Return page lost after restore")
	await record("return")
	key(KEY_F)
	var idx:=0
	while g.screen=="fight" and g.ticks<10000:
		if g.sim.result==0 and g.ticks%18==0:
			var slot: int=[0,1,0,2,3,0,4,0,1,5][idx%10]
			if g.sim.can_summon(MIX[slot]):
				key(KEY_1+slot)
				idx+=1
		g._tick()
		if g.ticks==1291 or g.ticks==2061: await record("team-%d"%g.ticks)
		if g.ticks==1291:
			await press("companies")
			g.t+=.15
			await record("team-index")
			await press("company_"+str(g.squad_page()))
		if g.ticks%60==0: await process_frame
	expect(g.sim.result==1 and idx>=10,"Mixed formation could not finish the battle")
	await press("camp")
	await press("arrange")
	await press("restore")
	await press("accept")
	expect(g.profile.squad.is_empty(),"Restore did not disable squad")
	await press("start")
	expect(g.page==0 and g.squad_page()==-1,"Normal page missing")
	key(KEY_F8)
	expect(g.page==7,"Missing parade team")
	key(KEY_F1)
	key(KEY_F9)
	expect(g.page==0,"Invalid F9 deployed regular team")
	await press("companies")
	key(KEY_1)
	expect(not g.index_open and g.orders==[0],"Index swallowed immediate order")
	await leave()
	print("Squad checks=",checks," errors=",errors)
	quit(int(errors>0))
