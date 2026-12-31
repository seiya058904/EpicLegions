extends "res://tests/company.gd"
## Verify actual scouting clicks, including friendly and hostile duplicates.
func _initialize():
	base=preload("res://tests/slots.gd").fresh("scouts")
	render=DisplayServer.get_name()!="headless"
	if render: DirAccess.make_dir_recursive_absolute("res://build/review")
	call_deferred("run")

func run():
	await enter()
	var ui=g.ui
	var font=ui.FONT
	var read:=0
	var twins:=0
	expect(ui.DUTY.size()==48,"Missing tactical role")
	for k in 48:
		var label: String=ui.JOBS[ui.DUTY[k]]+" · "+R.NAMES[k]+"   "+R.ROLES[k]
		expect(font.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,10).x<=222,"Tactical label too long "+label)
		expect(font.get_string_size(R.NAMES[k]+"  "+R.requirement(k),HORIZONTAL_ALIGNMENT_LEFT,-1,10).x<=190,"Recruitment hint overflow")
	await press("map")
	key(KEY_RIGHT)
	expect(g.profile.stage==0,"Walked into a locked stage")
	g.profile.stars.fill(3)
	g.profile.best.fill(140)
	for route in 6:
		await press("tier_"+str(route))
		for stage in 8:
			key(KEY_1+stage)
			await draw()
			expect(g.profile.stage==stage and g.profile.tier==route and ui.studied.is_empty(),"Stale stage")
			var units:=B.scouts(stage,route)
			if route==Profile.RAIL:
				units.append(g.Interface.Railway.GUESTS[stage])
				units.append(g.Interface.Railway.SPECIALISTS[stage])
			var count:=0
			for name in ui.targets.keys():
				if not name.begins_with("scout_"): continue
				var k:=int(name.get_slice("_",1))
				expect(count<units.size() and units[count]==k,"Wrong card order")
				if units.count(k)>1: twins+=1
				var rect: Rect2=ui.targets[name]
				for other in ui.targets:
					if other!=name: expect(not rect.intersects(ui.targets[other]),"Overlap "+name+" "+other)
				var generation: int=g.profile.generation
				await press(name)
				await draw()
				expect(ui.studied==name and g.profile.generation==generation and g.screen=="map","Scout altered the campaign")
				if route>=3 and stage==7 and count==units.size()-1: await record("intel"+str(route))
				await press(name)
				expect(ui.studied.is_empty(),"Failed to unpin")
				count+=1
				read+=1
			expect(count==units.size(),"Missing scout or reinforcement")
	key(KEY_LEFT)
	expect(g.profile.stage==6,"Map left arrow")
	key(KEY_RIGHT)
	expect(g.profile.stage==7,"Map right arrow")
	await press("start")
	expect(g.screen=="fight" and g.sim.elapsed==0 and g.orders.is_empty(),"Scout ordered a unit")
	for page in 8:
		key(KEY_F1+page)
		await draw()
		for slot in 6:
			var k:=page*6+slot
			var name:="army_"+str(k)
			expect(ui.targets.has(name),"Missing card "+name)
			g.pointer=ui.targets[name].get_center()
			ui.hover=ui.hit(g.pointer)
			await draw()
			expect(ui.hover==name and ui.hit(g.pointer)==name,"Moving target")
			if k==28 or k==47: await record("job"+str(k))
	await leave()
	print("Scouting stages=48 portraits=",read," repeated=",twins," checks=",checks," errors=",errors)
	quit(int(errors>0))
