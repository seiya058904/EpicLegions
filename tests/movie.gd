extends SceneTree
## Native 60 Hz capture from the real scene. A seeded campaign is played from
## its first tick. Only the requested span is shown, with normal resources,
## levels and cooldowns. The first clicks and the final result go through
## the shipping UI. Use --preview to inspect the cuts without writing a movie.
const MAIN=preload("res://main.tscn")
const R=preload("res://game/roster.gd")
const PROFILE=preload("res://game/profile.gd")
const DT:=1./60.
# Label, route, stage, seed, order cycle, first visible tick, duration.
const REEL:=[
	["orders",0,0,3,"01031501430121",0,234],
	["ember",0,6,14,"01031501430121",1190,336],
	["volley",2,7,1,"0101101",1872,318],
	["sails",3,7,7,"018076A9011B",1170,342],
	["train",4,7,9,"UVUWUXUYUZ",629,300],
	["orbits",4,7,9,"UVUWUXUYUZ",1452,321],
	["belfry",5,5,3,"01k01h1",1452,300],
	["wings",5,7,4,"abacadaeaf",2018,330],
	["parade",5,7,4,"ghijgkl",1453,336],
	["siege",5,7,4,"ghijgkl",2820,588]]
var g
var cursor:=0
var frame:=0
var label:=""
var stills:={}
var pipe:={}
var failed:=false
var preview:=false

func _initialize():
	call_deferred("film")

func fail(msg: String):
	failed=true
	push_error(msg)

func capture():
	if preview and not stills.has(frame): return
	if failed: return
	var image:=root.get_texture().get_image()
	if image.get_size()!=Vector2i(480,270):
		fail("Wrong capture scale")
		return
	if preview:
		if image.save_png("res://build/review/v2-"+stills[frame]+".png")!=OK: fail("Preview not written")
	elif not pipe.is_empty():
		image.convert(Image.FORMAT_RGBA8)
		pipe.stdio.store_buffer(image.get_data())
		if pipe.stdio.get_error()!=OK: fail("Video encoder pipe closed")

func press(key: String):
	if not g.ui.targets.has(key):
		fail("No such button "+key)
		return
	var e=InputEventMouseButton.new()
	e.position=g.ui.targets[key].get_center()
	e.button_index=MOUSE_BUTTON_LEFT
	e.pressed=true
	root.push_input(e,true)
	e.pressed=false
	root.push_input(e,true)
	g.pointer=Vector2(-1,-1)
	g.ui.hover=""

func tag(name: String,ticks: int):
	label=name
	print("CUT ",label," start=",frame," duration=",ticks," screen=",g.screen," time=",g.ticks)
	stills[frame+ticks/2]=label
	if ticks>=300: stills[frame+ticks-58]=label+"-b"

func hold(name: String,ticks: int):
	tag(name,ticks)
	for i in ticks:
		g._process(DT)
		frame+=1
		await process_frame

func act(pattern: String,show: bool):
	if g.sim.result or g.ticks%18!=0: return
	var k:=R.CODES.find(pattern[cursor%pattern.length()])
	if not g.sim.can_summon(k): return
	var before: int=g.orders.size()
	if show and not g.ui.targets.has("army_"+str(k)) and g.squad_page()<0 and g.page!=k/6:
		g._jump_page(k/6)
	if show and g.ui.targets.has("army_"+str(k)):
		press("army_"+str(k))
	else:
		g._summon(k)
	if g.orders.size()!=before+1: fail("Order lost in "+label)
	cursor+=1

func battle(spec: Array):
	var pattern: String=spec[4]
	g.profile.tier=spec[1]
	g.profile.stage=spec[2]
	var slots:=[]
	for code in pattern:
		var kind:=R.CODES.find(code)
		if kind not in slots: slots.append(kind)
	if slots.size()<=6 and slots.any(func(k): return k/6!=slots[0]/6):
		for k in R.COUNT:
			if slots.size()==6: break
			if k not in slots: slots.append(k)
		g.profile.squad=slots
	else: g.profile.squad=[]
	g.sound.settings(true,false)
	g._begin(spec[3])
	if g.squad_page()<0: g.page=R.CODES.find(pattern[0])/6
	g.pointer=Vector2(-1,-1)
	cursor=0
	for i in spec[5]:
		if g.sim.result: fail("Premature victory in "+spec[0]); break
		act(pattern,false)
		g._tick()
	g.sound.settings(true,true)
	tag(spec[0],spec[6])
	if spec[0]=="siege":
		stills[frame+334]="destruction"
		stills[frame+487]="ending"
	for i in spec[6]:
		if g.screen=="fight": act(pattern,true)
		g._process(DT)
		frame+=1
		await process_frame
	print("END CUT ",label," ticks=",g.ticks," orders=",g.orders.size()," result=",g.sim.result)

func film():
	var args:=OS.get_cmdline_user_args()
	preview=args.has("--preview")
	if preview: DirAccess.make_dir_recursive_absolute("res://build/review")
	elif args.has("--encoder"):
		# Avoid a second generation of lossy compression. Pass native RGBA
		# directly to the encoder. MovieWriter supplies the synchronous audio.
		var ffmpeg:=args[args.find("--encoder")+1]
		var target:=ProjectSettings.globalize_path("res://build/v2-color.mp4")
		var options:=PackedStringArray(["-nostdin","-hide_banner","-loglevel","error","-y",
			"-f","rawvideo","-pix_fmt","rgba","-video_size","480x270","-framerate","60","-i","pipe:0",
			"-an","-vf","scale=1920:1080:flags=neighbor:out_color_matrix=bt709,format=yuv420p",
			"-c:v","libx264","-threads","6","-preset","fast","-tune","animation","-crf","13",
			"-colorspace","bt709","-color_trc","bt709","-color_primaries","bt709",target])
		pipe=OS.execute_with_pipe(ffmpeg,options,true)
		if pipe.is_empty():
			fail("Failed to start encoder")
			quit(1)
			return
	if preview or not pipe.is_empty(): RenderingServer.frame_post_draw.connect(capture)
	g=MAIN.instantiate()
	g.test_mode=true
	g.save_path=preload("res://tests/slots.gd").fresh("movie")
	var p=PROFILE.new(g.save_path)
	p.stars.fill(2)
	p.best.fill(74)
	p.best[47]=0
	p.stars[47]=0
	p.seals=86
	p.levels.fill(4)
	if not p.save(): fail("Movie profile rejected")
	root.add_child(g)
	g.set_process(false)
	g.pointer=Vector2(-1,-1)
	await hold("title",210)
	g.selected=R.DRAGON
	press("camp")
	await hold("dragon",158)
	g._jump_page(7)
	await hold("lantern",126)
	press("pick_46")
	await hold("koi",112)
	press("map")
	await hold("map",78)
	press("tier_5")
	await hold("clouds",129)
	for spec in REEL:
		if failed: break
		await battle(spec)
	if g.sim.result!=1 or g.screen!="result" or g.profile.failed:
		fail("No valid victory on camera")
	g.sound.stop()
	if preview or not pipe.is_empty(): RenderingServer.frame_post_draw.disconnect(capture)
	if not pipe.is_empty():
		pipe.stdio.close()
		var until:=Time.get_ticks_msec()+20000
		while OS.is_process_running(pipe.pid) and Time.get_ticks_msec()<until: OS.delay_msec(16)
		if OS.is_process_running(pipe.pid): fail("Video flush timed out")
	# The Dummy driver drains voices in wall time even when the preview
	# renders 60 ticks in a fraction of a second. Let its mixer finish.
	for i in 16:
		if not OS.get_cmdline_args().has("--write-movie"): OS.delay_msec(14)
		await process_frame
	g.free()
	await process_frame
	print("FILM frames=",frame," errors=",int(failed))
	quit(int(failed))
