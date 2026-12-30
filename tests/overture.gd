extends "res://tests/company.gd"
## Cover the first frame, blade impact, arrow pass, background changes and real menu targets.
const Theater=preload("res://game/overture.gd")
func _initialize():
	base=preload("res://tests/slots.gd").fresh("intro")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func run():
	await enter()
	expect(g.screen=="title" and not g.running,"No direct menu")
	var before=[g.profile.seals,g.profile.generation,g.profile.stars.duplicate(),g.orders.duplicate()]
	var targets: Dictionary=g.ui.targets.duplicate()
	var n:=0
	for field in g.Land.FIELDS.size():
		g.scenery=field
		expect(Theater.THEME[field] in range(9),"Theme index")
		for beat in ([4.,5.8,7.,8.1,8.85,10.6,11.6,12.14,13.7,16.7,18.95,20.52,25.2,28.,31.7,32.03,37.5] if field==0 else [8.12,12.82,19.16,25.42]):
			g.world_time=(beat-Theater.OFFSET)*g.Sound.TEMPO.banner
			g.t=g.world_time
			g.pan=sin(g.t*.31)*.83
			if field==0 or beat==8.12 or (field in [16,17,18] and beat==12.82):
				await record("title-%d-%.2f"%[field,beat])
			await draw()
			for key in targets:
				expect(g.ui.targets.has(key) and g.ui.targets[key]==targets[key] and g.ui.hit(targets[key].get_center())==key,"Moving button "+key)
			n+=1
	expect(g.sim.units.is_empty() and g.sim.shots.is_empty() and before==[g.profile.seals,g.profile.generation,g.profile.stars,g.orders],"Title wrote to campaign")
	g.profile.shake=false
	g.world_time=0
	g.scenery=0
	await press("start")
	expect(g.screen=="fight" and not g.orders and g.sim.elapsed==0 and g.sim.units.is_empty(),"Opening is not immediate")
	await leave()
	print("Overture scenes=",n," checks=",checks," errors=",errors)
	quit(int(errors!=0))
