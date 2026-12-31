extends SceneTree
## Run from the clean extracted project. Check a mouse click in physical client coordinates
## including the bars added by integer stretching. Never read or write the default save.
var game
var issues:=0
var probes:=0

func _initialize():
	call_deferred("run")

func check(ok: bool,what: String):
	if not ok:
		push_error(what)
		issues+=1

func point(where: Vector2):
	var e:=InputEventMouseButton.new()
	e.position=where
	e.global_position=where
	e.button_index=MOUSE_BUTTON_LEFT
	e.pressed=true
	root.push_input(e,false)
	e.pressed=false
	root.push_input(e,false)

func pulse():
	game.t+=.16
	game._refresh()
	await process_frame
	await process_frame

func physical(action: String):
	await pulse()
	var buttons: Dictionary=game.ui.targets
	check(buttons.has(action),"missing "+action)
	if not buttons.has(action): return
	var area: Rect2=buttons[action]
	check(Rect2(0,0,480,270).encloses(area),"offscreen "+action)
	for key in buttons:
		if key!=action: check(not area.intersects(buttons[key]),action+" overlaps "+key)
	var at: Vector2=area.get_center().floor()
	probes+=1
	point(root.get_final_transform()*at)

func frames():
	# Fail if a moving weapon or an idle crown leaves the 192 x 102 book plate.
	var sheets:={}
	for k in game.R.COUNT:
		var f: Vector2i=game.Interface.framing(k)
		var texture=game.actors._sheet(k)
		if not sheets.has(texture): sheets[texture]=texture.get_image()
		if game.Interface.greeter(k)==k:
			for pose in range(45,48):
				var cell:=Rect2i(game.actors._cell(k,1,pose))
				var shape: Rect2i=sheets[texture].get_region(cell).get_used_rect()
				var ceiling: int=79+shape.position.y-cell.size.y+4
				check(ceiling>=47,"Victory header overlap, kind %d y %d"%[k,ceiling])
		var slots:=[0,1,2,3,4,5,22,23,24,25,26,27,28,29,30,31,32,33]
		if k<=game.R.TITAN or k>=game.R.LAYER: slots.append_array([14,15,16,17,18,19,20,21])
		for slot in slots:
			var src:=Rect2i(game.actors._cell(k,1,slot))
			var used: Rect2i=sheets[texture].get_region(src).get_used_rect()
			var x: int=(90 if k==game.R.PIKE else 96)+(used.position.x+game.actors._offset(k,1,slot))*f.x
			var y: int=84+f.y+(used.position.y-src.size.y+4)*f.x
			var drift:=8 if k==game.R.HAWK and slot>5 else 0
			check(x>=6 and x+used.size.x*f.x<=186 and y>=0 and y+used.size.y*f.x+drift<=102,
				"Camp framing kind %d slot %d x %d y %d"%[k,slot,x,y])

func adjacent_tabs(count: int,vertical: bool):
	for band in range(1,count):
		if not vertical: await physical("companies")
		await pulse()
		var left: Rect2=game.ui.targets["company_"+str(band-1)]
		var right: Rect2=game.ui.targets["company_"+str(band)]
		var at:=right.get_center().floor()
		if vertical:
			check(left.end.y==right.position.y,"Gap in book tabs")
			at.y=right.position.y
		else:
			check(left.end.x==right.position.x,"Gap in company strip")
			at.x=right.position.x
		var edge: Vector2=root.get_final_transform()*at
		point(edge-(Vector2.DOWN if vertical else Vector2.RIGHT))
		check((game.selected/game.R.PAGE if vertical else game.page)==band-1,"One physical pixel before edge "+str(band))
		probes+=1
		if not vertical: await physical("companies")
		await pulse()
		point(edge)
		check((game.selected/game.R.PAGE if vertical else game.page)==band,"Wrong owner of edge "+str(band))
		probes+=1

func browse():
	# Physical mouse events in window coordinates even when integer scaling leaves bars.
	await physical("abandon")
	await physical("map")
	var profile=game.profile
	profile.stars.fill(2)
	profile.best.fill(90)
	profile.seals=100
	for tier in game.Interface.TIERS.size():
		await physical("tier_"+str(tier))
		for stage in 8:
			await physical("stage_"+str(stage))
			check(profile.tier==tier and profile.stage==stage and game.scenery==stage+maxi(0,tier-2)*8,"wrong region")
			var group: Array=game.Battle.scouts(stage,tier)
			var source:=""
			for j in range(8): source+=game.Battle.formation(stage,tier,j)
			for kind in group: check(source.contains(game.R.CODES[kind]),"wrong enemy")
	await physical("camp")
	for band in game.R.COUNT/game.R.PAGE:
		for i in game.R.PAGE:
			var k: int=band*game.R.PAGE+i
			await physical("pick_"+str(k))
			check(game.selected==k,"wrong card")
		await physical("page")
		check(game.selected/game.R.PAGE==(band+1)%(game.R.COUNT/game.R.PAGE),"wrong company")
	await adjacent_tabs(game.R.TITLES.size(),true)
	for band in range(game.R.TITLES.size()-1,-1,-1):
		await physical("company_"+str(band))
		check(game.selected/game.R.PAGE==band,"Wrong physical tab")
	await physical("buy")
	check(profile.levels[game.selected]==2,"buy failed")
	await physical("arrange")
	for j in 6: await physical("place_"+str(j))
	await physical("restore")
	await physical("cancel")
	check(profile.squad.is_empty(),"Cancel edited squad")
	await physical("arrange")
	await physical("page")
	await physical("pick_"+str(game.R.PIKE))
	await physical("place_0")
	await physical("accept")
	check(profile.squad==[game.R.PIKE,1,2,3,4,5],"Wrong custom row")
	await physical("start")
	check(game.screen=="fight" and game.page==game.squad_page(),"journal start")
	await physical("army_"+str(game.R.PIKE))
	check(game.orders==[game.R.PIKE],"Bookmark order ID")
	await physical("page")
	check(game.page==0,"First company")
	await physical("page")
	check(game.page==1,"second company")
	await physical("quick")
	check(game.page==game.squad_page(),"Quick recall")
	await physical("quick")
	check(game.page==1,"Return to previous company")
	for band in game.page_count():
		await physical("companies")
		await physical("company_"+str(band))
		check(game.page==band and not game.index_open,"Wrong physical company")
	await adjacent_tabs(game.page_count(),false)
	check(game.orders==[game.R.PIKE],"Extra orders on jump")
	await physical("pause")
	check(game.screen=="pause","small pause")

func run():
	game=load("res://main.tscn").instantiate()
	game.test_mode=true
	game.save_path=preload("res://tests/slots.gd").fresh("probe")
	root.add_child(game)
	game.set_process(false)
	await process_frame
	await process_frame
	check(game.screen=="title","title")
	var area:=root.size
	var factor:=mini(area.x/480,area.y/270)
	var margin:=(area-Vector2i(480,270)*factor)/2
	var matrix:=root.get_final_transform()
	check(matrix.get_scale()==Vector2(factor,factor),"noninteger scaling")
	check((matrix.origin-Vector2(margin)).length()<1.1,"centering")
	point(Vector2(margin+Vector2i(240,215)*factor))
	await process_frame
	await process_frame
	check(game.screen=="fight","scaled start")
	for i in 6:
		point(Vector2(margin+Vector2i(113+58*i,237)*factor))
	check(game.orders==[0,1] and game.sim.gold==10,"physical coordinates of cards")
	point(Vector2(margin+Vector2i(456,233)*factor))
	check(game.screen=="pause","pause at right edge")
	await physical("settings")
	for id in ["tune","effects"]:
		for step in 5:
			await physical(id+"_"+str(step+1))
			check((game.profile.song_level if id=="tune" else game.profile.sfx_level)==step+1,"audio levels")
	for id in ["sound","music","motion","full"]:
		await physical(id)
		await physical(id)
	await physical("close")
	check(game.screen=="pause","close settings")
	if area.x==960: frames()
	await browse()
	print("Physical input ",area," x",factor," bars=",margin," buttons=",probes," issues=",issues)
	game.sound.stop()
	await create_timer(.18).timeout
	quit(int(issues>0))
