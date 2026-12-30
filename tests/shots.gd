extends SceneTree
## In-engine captures from actual seeded battles. Only writes to the given local evidence directory.
const Scene=preload("res://main.tscn")
const PLAN=[0,1,0,3,1,5,0,1,4,3,0,1,2,1]
const LEVELS=[[1,1,1,1,1,1],[2,2,1,1,1,1],[2,2,2,1,1,1],[3,2,2,2,1,1],[3,3,2,2,1,1],[3,3,3,2,2,1],[4,3,3,3,2,2],[4,4,3,3,2,2]]
var g
var folder:="res://build/review/"
var n:=0
var failures:=0
func _initialize():
	DirAccess.make_dir_recursive_absolute(folder)
	call_deferred("run")
func frame():
	g._refresh()
	await process_frame
	await RenderingServer.frame_post_draw
func snap(key: String):
	await frame()
	var img:=root.get_texture().get_image()
	var err:=img.save_png(folder+key+".png")
	if err!=OK or img.get_size()!=Vector2i(480,270): failures+=1
	print(key," ",img.get_size()," save=",err)
func click(key: String):
	await frame()
	if not g.ui.targets.has(key):
		push_error("No button: "+key+" on "+g.screen)
		failures+=1
		return
	var e:=InputEventMouseButton.new()
	e.position=g.ui.targets[key].get_center()
	e.button_index=MOUSE_BUTTON_LEFT
	e.pressed=true
	root.push_input(e,true)
	g.pointer=Vector2(-1,-1)
func run():
	g=Scene.instantiate()
	g.test_mode=true
	g.save_path=preload("res://tests/slots.gd").fresh("snap")
	root.add_child(g)
	g.set_process(false)
	g.t=3.2
	g.world_time=4.0
	await snap("title")
	await click("map")
	await snap("map")
	await click("start")
	await snap("start")
	await click("army_0")
	await click("army_1")
	await click("pause")
	await snap("pause")
	await click("settings")
	await snap("settings")
	await click("close")
	await click("resume")
	await click("pause")
	await click("abandon")
	await click("map")
	await click("start")
	while g.screen=="fight" and g.ticks<8000:
		g._tick()
	await snap("loss")
	await click("retry")
	for stage in [0,1,2,3,4,5,6,7]:
		g.profile.stage=stage
		g.profile.levels=g.R.ranks(LEVELS[stage])
		for i in stage: g.profile.stars[i]=2
		g._begin(3)
		await frame()
		n=0
		var hit:=false
		var loss:=false
		var ruin:=false
		var lightning:=false
		var volley:=false
		var charge:=false
		while g.screen=="fight" and g.ticks<14400:
			if g.ticks%18==0 and g.sim.result==0:
				while PLAN[n%PLAN.size()]>=g.sim.unlocked: n+=1
				var i:int=PLAN[n%PLAN.size()]
				if g.sim.can_summon(i):
					g._summon(i)
					n+=1
			g._tick()
			g.t+=g.STEP
			if g.ticks%30==0:
				g.sound.tick(.5,false)
				await process_frame
			if g.ticks==1230 or (stage>=4 and g.ticks==1980): await snap("field%d_%d"%[stage,g.ticks])
			if stage==0 and g.ticks==630: await snap("opening")
			if stage in [4,5,7] and g.ticks==1795: await snap("rush%d"%stage)
			if not volley and stage in [0,5,7] and g.sim.shots.size()>=4:
				for bolt in g.sim.shots:
					if bolt.kind==g.R.BOW and bolt.volley==2 and bolt.phase>.34 and bolt.phase<.58:
						volley=true
						await snap("volley%d"%stage)
						break
			if not charge and stage==2:
				for rider in g.sim.units:
					if rider.state=="charge" and rider.x>260 and rider.x<310:
						charge=true
						await snap("flank")
						break
			if not lightning:
				for index in g.fx.active:
					var burst=g.fx.pool[index]
					if burst.name=="bolt" and burst.age>=.05:
						lightning=true
						await snap("lightning%d"%stage)
						break
			if not hit and g.gate_hp[1]<.6 and g.gate_hp[1]>.4:
				hit=true
				if stage in [0,5,7]: await snap("siege%d"%stage)
			if not loss and g.gate_hp[1]<.28:
				loss=true
				if stage in [0,5,7]: await snap("breach%d"%stage)
			if not ruin and g.finish_time>.33:
				ruin=true
				if stage in [0,7]: await snap("collapse%d"%stage)
			if stage==7 and g.finish_time>.0 and (roundi(g.finish_time*60) in [6,15,26,39,55,87]):
				await snap("fall%d"%roundi(g.finish_time*60))
		print("Battle ",stage+1," ",g.sim.result," ",g.ticks," ",g.sim.peak)
		if g.screen!="result" or g.sim.result!=1 or (stage>=4 and not lightning): failures+=1
		if stage in [0,7]:
			await snap("result%d"%stage)
			await click("camp")
			await snap("camp%d"%stage)
			if stage==7:
				while g.selected>=g.R.PAGE: await click("backpage")
				await click("pick_5")
				await snap("titan")
				await click("map")
				await snap("elite")
	g.sound.stop()
	await create_timer(.16).timeout
	print("Capture failures=",failures)
	quit(1 if failures else 0)
