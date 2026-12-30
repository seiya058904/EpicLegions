extends SceneTree
## Exercise the real scene and its input dispatch, without using a player's profile.
const MAIN = preload("res://main.tscn")
const PLAN = [0,1,0,3,1,5,0,1,4,3,0,1,2,1]
var g
var base := ""
var checks := 0
var problems := 0

func _initialize():
	base=preload("res://tests/slots.gd").fresh("flow")
	call_deferred("run")

func expect(ok: bool,note: String):
	checks+=1
	if not ok:
		push_error(note)
		problems+=1
		if problems>8: quit(1)

func redraw():
	g._refresh()
	await process_frame
	await process_frame

func click(target: String):
	await redraw()
	if not g.ui.targets.has(target):
		expect(false,"Missing "+target+" on "+g.screen)
		return
	var pt: Vector2=g.ui.targets[target].get_center()
	mouse(pt)
	expect(g.ui.hit(pt)==target or g.ui.targets.is_empty() or not g.ui.targets.has(target),"overlap "+target)

func mouse(pt: Vector2):
	var e:=InputEventMouseButton.new()
	e.position=pt
	e.pressed=true
	e.button_index=MOUSE_BUTTON_LEFT
	root.push_input(e,true)
	e.pressed=false
	root.push_input(e,true)

func key(k):
	var e:=InputEventKey.new()
	e.keycode=k
	e.pressed=true
	root.push_input(e,true)
	e.pressed=false
	root.push_input(e,true)

func mount():
	g=MAIN.instantiate()
	g.test_mode=true
	g.save_path=base
	root.add_child(g)
	g.set_process(false)
	await redraw()

func remount():
	g.sound.stop()
	await create_timer(.12).timeout
	g.queue_free()
	await process_frame
	await mount()

func signature() -> String:
	var arr=[g.sim.elapsed,g.sim.castle_hp,g.sim.gold,g.sim.kills,g.sim.cooldowns,g.orders]
	for u in g.sim.units: arr.append([u.id,u.hp,u.state,u.phase,u.x,u.y])
	for s in g.sim.shots: arr.append([s.id,s.x,s.y,s.phase])
	return JSON.stringify(arr)

func rush():
	var n:=0
	await redraw()
	while g.screen=="fight" and g.ticks<14400:
		if g.ticks%18==0 and g.sim.result==0:
			while PLAN[n%PLAN.size()]>=g.sim.unlocked: n+=1
			var i:int=PLAN[n%PLAN.size()]
			if g.sim.can_summon(i):
				mouse(Vector2(114+58*i,232))
				n+=1
		g._tick()
		if g.ticks%180==0:
			g.sound.tick(3.0,false)
			await process_frame
	expect(g.screen=="result","Timed out")
	print("FLOW ",g.profile.tier,"/",g.profile.stage+1," result=",g.sim.result," time=",snapped(g.sim.elapsed,.1)," orders=",g.orders.size()," stars=",g.reward.get("stars",-1)," credit=",g.profile.seals," rank=",g.profile.levels)

func run():
	seed(624881)
	await mount()
	expect(g.screen=="title","fresh start")
	expect(g.ui.map_reward().contains("猪骑士"),"first victory unlock preview")
	await click("camp")
	for i in range(6):
		await click("pick_"+str(i))
		expect(g.selected==i,"selection")
	await click("map")
	await click("tier_1")
	await click("stage_4")
	expect(g.profile.tier==0 and g.profile.stage==0,"locked level")
	await click("title")
	await click("settings")
	for toggle in ["sound","music","motion","full"]: await click(toggle)
	await click("close")
	await remount()
	expect(not g.profile.song and not g.profile.sounds and not g.profile.shake and g.profile.full,"settings reload")
	key(KEY_ENTER)
	await redraw()
	key(KEY_1)
	key(KEY_1)
	mouse(Vector2(172,231))
	key(KEY_6)
	expect(g.sim.gold==10 and g.sim.units.size()==2,"first turn checks")
	for i in 530:
		g._tick()
		if i in [110,306,400]: key(KEY_1)
	var snapshot:=signature()
	key(KEY_SPACE)
	expect(g.screen=="pause","pause")
	g._process(.1)
	expect(snapshot==signature(),"paused time")
	await remount()
	expect(g.screen=="pause" and signature()==snapshot,"seeded restore")
	await click("settings")
	await click("music")
	await click("close")
	await click("abandon")
	await click("keep")
	await click("resume")
	key(KEY_ESCAPE)
	await click("abandon")
	await click("map")
	expect(g.profile.resume.is_empty(),"abandon")
	await click("start")
	for i in 5000:
		if g.screen=="result": break
		g._tick()
	expect(g.screen=="result" and g.sim.result==-1 and g.profile.seals==0,"idle loss")
	await click("retry")
	for tier in 3:
		for stage in 8:
			if tier>0:
				var offer: String="首胜   +%d 勋章"%g.profile.first_reward()
				if g.profile.unlocked()<g.R.COUNT: offer="胜利解锁  "+g.R.NAMES[g.profile.unlocked()]
				expect(g.ui.map_reward()==offer,"wrong unlock forecast")
			var won:=false
			for attempt in 5:
				expect(g.screen=="fight" and tier==g.profile.tier and stage==g.profile.stage,"campaign index")
				await rush()
				if g.sim.result==1:
					won=true
					break
				await click("retry")
			if not won:
				expect(false,"campaign needs another strategy")
				quit(1)
				return
			if tier==2 and stage==7: break
			if tier==0 or (tier==1 and stage<=5):
				await click("camp")
				while g.selected>=g.R.PAGE: await click("backpage")
				for id in [1,0,3,2,5,4,1,0,3,2,5,4]:
					var p=g.profile
					if id>=p.unlocked() or p.levels[id]>=5 or p.seals<p.PRICES[p.levels[id]]: continue
					await click("pick_"+str(id))
					await click("buy")
				await click("start")
			else: await click("next")
	await click("title")
	var ranks=g.profile.levels.duplicate()
	await remount()
	expect(g.profile.cleared(2)==8 and ranks==g.profile.levels and g.screen=="title","full save at credits")
	await click("map")
	await click("tier_0")
	await click("stage_0")
	await click("start")
	expect(g.sim.unlocked==g.R.unlocks(24) and g.profile.stage==0 and g.profile.tier==0,"replay")
	print("FLOW checks=",checks," failures=",problems," profile=",base)
	g.sound.stop()
	await create_timer(.16).timeout
	quit(1 if problems else 0)

