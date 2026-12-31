extends SceneTree
## Native viewport audit for every battlefield, regiment, boss and menu.
## The two small montages below are for review only. They never enter the game.
const Scene=preload("res://main.tscn")
const R=preload("res://game/roster.gd")
var g
var dir:="res://build/folio/"
var lineup: Node2D
var faults:=0
var plate:=0

func _initialize():
	var args:=OS.get_cmdline_user_args()
	if args.size() and args[0].is_valid_identifier(): dir="res://build/"+args[0]+"/"
	DirAccess.make_dir_recursive_absolute(dir)
	call_deferred("run")

func snap(label: String):
	g._refresh()
	await process_frame
	await RenderingServer.frame_post_draw
	var picture:=root.get_texture().get_image()
	if picture.get_size()!=Vector2i(480,270) or picture.save_png(dir+label+".png")!=OK: faults+=1

func portrait():
	lineup.draw_rect(Rect2(0,0,480,270),Color("393654"))
	for j in 5:
		var k:=plate*5+j
		if k>R.LAST_GUARDIAN: break
		lineup.draw_rect(Rect2(0,j*54,480,53),Color("767693") if j%2 else Color("585479"))
		for i in 8:
			var state: String=["idle","walk","attack","attack","attack","hit","death","victory"][i]
			g.actors.paint(lineup,k,-1 if R.guardian(k) else 1,30+i*60,50+j*54,state,[0.,.3,.27,.42,.67,.34,.37,.0][i],.37)

func run():
	g=Scene.instantiate()
	g.test_mode=true
	g.save_path=preload("res://tests/slots.gd").fresh("folio")
	root.add_child(g)
	g.set_process(false)
	g.t=3.2
	g.world_time=4.0
	await snap("title")
	g.profile.stars.fill(2)
	g.profile.levels.fill(4)
	g.profile.seals=86
	g.profile.stage=5
	for route in 6:
		g.profile.tier=route
		g.switch_to("map")
		g.t+=1.6
		await snap("map%d"%route)
	g.switch_to("camp")
	for n in 8:
		g._jump_page(n)
		g.selected=n*6+5
		g.t+=1.55
		await snap("camp%d"%n)
	g.activate("arrange")
	if g.draft.is_empty(): faults+=1
	g.t+=.5
	await snap("formation")
	for n in 32:
		g.profile.tier=[0,3,4,5][n/8]
		g.profile.stage=n%8
		g._begin(4)
		g.world_time=6.5
		g.t+=1.5
		if g.scenery!=n: faults+=1
		await snap("scenery%02d"%n)
		g.attempted=true
		g.sim.next_wave=900
		for j in 24:
			var side:=1 if j%2==0 else -1
			var u=g.sim._spawn((n*6+j/2)%R.COUNT,side)
			u.x=240-side*(20+j/2*11)
		for i in 105: g._tick()
		await snap("clash%02d"%n)
	g.t+=.5
	g.switch_to("pause")
	await snap("pause")
	g.activate("settings")
	g.t+=.5
	await snap("settings")
	g.visible=false
	lineup=Node2D.new()
	lineup.draw.connect(portrait)
	root.add_child(lineup)
	for i in 12:
		plate=i
		lineup.queue_redraw()
		await snap("actors%02d"%i)
	g.sound.stop()
	await create_timer(.2).timeout
	print("FOLIO 32 scenes, 58 actors. Errors=",faults)
	quit(int(faults>0))
