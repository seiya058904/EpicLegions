extends Node
## Optional local QA run. All input goes to the ordinary scene, using an isolated profile.
## -- --legions-benchmark [--endurance | --marathon | --watch]
var g
var start_usec:=0
var last_usec:=0
var phase:="boot"
var frames:=PackedFloat64Array()
var peak:=0
var peaks:=0
var peak_lights:=0
var resets:=0
var next_wave:=0
var idx:=0
var soak:=false
var marathon:=false
var watch:=false
var qa_end:=0
var ink_end:=0
var paint_end:=0
var post_end:=0
var slowest:=0
var checkpoint_us:=0
var max_save:=0
var saved:=0
var longest:=0
var subject:=""
var high_draws:=0
var incidents:=PackedStringArray()
var scenes:={}
var intervals:=0
var bad_frames:=0
var last_report:=0
var seen:={}
var commanders:={}
var failed:=false
const SEQ=[0,1,0,3,1,5,0,1,4,3,0,1,2,1]

func _ready():
	g=get_parent()
	watch=OS.get_cmdline_user_args().has("--watch")
	marathon=watch or OS.get_cmdline_user_args().has("--marathon")
	g.draw.connect(func(): ink_end=Time.get_ticks_usec())
	g.overlay.draw.connect(func(): paint_end=Time.get_ticks_usec())
	RenderingServer.frame_post_draw.connect(_rendered)
	print("QA driver=",AudioServer.get_driver_name()," hz=",AudioServer.get_mix_rate()," cap=",Engine.max_fps," video=",RenderingServer.get_video_adapter_name()," watch=",watch)
	soak=marathon or OS.get_cmdline_user_args().has("--endurance")
	process_priority=100
	print("QA boot at ",Time.get_ticks_msec()," ms. Window ",get_window().size," game ",get_viewport_rect().size," content ",get_window().get_final_transform())

func _rendered():
	post_end=Time.get_ticks_usec()

func trace(now: int):
	var delta:=now-last_usec
	frames.append(delta*.001)
	# One interval includes the previous harness input, repaint and renderer,
	# the frame limiter / OS gap and then the current simulation. A long gap
	# can include a driver wait or scheduling delay. It isn't proof of either.
	if delta>25000:
		if incidents.size()<12 or delta>longest:
			incidents.append(str("QA hitch at=",now/1000,"ms duration_us=",delta," phase=",phase," scene=",subject,
				" qa=",qa_end-last_usec," before_draw=",ink_end-qa_end," canvas=",paint_end-ink_end,
				" render=",post_end-paint_end," gap=",g.step_start-post_end," step=",now-g.step_start,
				" incl_save=",checkpoint_us," units=",g.sim.units.size()," effects=",g.fx.active,
				" canvas_compiles=",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_CANVAS)))
		longest=maxi(longest,delta)
	checkpoint_us=0
	slowest=maxi(slowest,now-g.step_start)
	if frames.size()%60==1:
		high_draws=maxi(high_draws,RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	last_usec=now

func get_viewport_rect() -> Rect2:
	return get_viewport().get_visible_rect()

func press(key: String):
	if not g.ui.targets.has(key):
		push_error("Missing input "+key+" on "+g.screen)
		failed=true
		return
	var e=InputEventMouseButton.new()
	e.button_index=MOUSE_BUTTON_LEFT
	e.pressed=true
	e.position=g.ui.targets[key].get_center()
	get_viewport().push_input(e,true)
	e.pressed=false
	get_viewport().push_input(e,true)
	g.pointer=Vector2(-1,-1)

func report():
	if frames.is_empty(): return
	frames.sort()
	var total:=0.0
	var late:=0
	for v in frames:
		total+=v
		if v>25.0: late+=1
	intervals+=frames.size()
	bad_frames+=late
	print("QA ",phase," frames=",frames.size()," simulation=",snapped(g.sim.elapsed,.01),"s avg_fps=",snapped(frames.size()*1000/total,.1),
		" ms median=",snapped(frames[frames.size()/2],.01)," p95=",snapped(frames[int(frames.size()*.95)],.01),
		" p99=",snapped(frames[int(frames.size()*.99)],.01)," max=",snapped(frames[-1],.01)," >25ms=",late," peak_units=",peak," shots=",peaks," bursts=",peak_lights,
		" cards=",seen.size()," bosses=",commanders.size()," rounds=",resets," regions=",scenes.size()," objects=",Performance.get_monitor(Performance.OBJECT_COUNT)," static_bytes=",OS.get_static_memory_usage()," vram=",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED))
	print("QA stats step_max_us=",slowest," sampled_draw_peak=",high_draws," resources=",Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT),
		" nodes=",Performance.get_monitor(Performance.OBJECT_NODE_COUNT)," orphans=",Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT),
		" audio=",AudioServer.get_driver_name()," saves=",saved," max_save_us=",max_save)
	peak=0
	peaks=0
	slowest=0
	# Console IO can itself stall. Drain messages only at reporting boundaries.
	if not incidents.is_empty():
		print("\n".join(incidents))
		incidents.clear()
	high_draws=0
	peak_lights=0
	frames.clear()

func mass():
	g.profile.stage=resets%8 if soak else 4+resets%4
	if soak: g.profile.tier=[0,g.Profile.VOYAGE,g.Profile.RAIL,g.Profile.SKY][(resets/8)%4]
	g.profile.stars.fill(3)
	g.profile.levels.fill(5)
	g._begin(1384+resets)
	scenes[g.scenery]=true
	g.attempted=true
	g.sim.next_wave=1000.
	if g.profile.tier in [g.Profile.RAIL,g.Profile.SKY]:
		# Include the passing engine or a gust within the five-second segment.
		g.sim.elapsed=8.75
		g.world_time=g.sim.elapsed
	for i in 48:
		for side in [1,-1]:
			var kind: int=(i+resets+int(side<0)*3)%g.R.COUNT
			if i==2 and side<0:
				kind=g.R.TURTLE+resets%(g.R.LAST_GUARDIAN-g.R.TURTLE+1)
				commanders[kind]=1
			else: seen[kind]=1
			var u=g.sim._spawn(kind,side)
			u.x=240-side*(11+(i%8)*22+(i/8)*2)
	for i in 48:
		g.fx.play(["gate","fire","bolt","burst","block","land","plume","powder","zap","splash","parry","claw"][i%12],45+16*i,169+4*(i%6),1,.8)
	resets+=1
	subject="field-"+str(g.scenery)

func _process(_dt):
	var now:=Time.get_ticks_usec()
	if phase=="boot":
		if not g.ui.targets.has("start"): return
		print("QA first menu ",Time.get_ticks_msec()," ms")
		press("camp")
		phase="camp"
		return
	if phase=="camp":
		press("map")
		phase="map"
		return
	if phase=="map":
		press("start")
		phase="check"
		return
	if phase=="check":
		press("army_0")
		press("army_1")
		if g.orders.size()!=2 or g.sim.gold>15: failed=true
		press("pause")
		phase="pause"
		return
	if phase=="pause":
		press("resume")
		if g.screen!="fight" or failed:
			push_error("QA menu test failure")
			get_tree().quit(1)
			return
		print("QA controls OK ",Time.get_ticks_msec()," ms")
		last_usec=now
		start_usec=now
		g.profile.stage=7
		g.profile.stars.fill(2)
		g.profile.levels=g.R.ranks([4,4,3,3,2,2])
		g._begin(3)
		phase="campaign"
		subject="campaign"
		qa_end=Time.get_ticks_usec()
		return
	if phase=="exit": return
	var elapsed:=(now-start_usec)/1000000.0
	trace(now)
	peak=maxi(peak,g.sim.units.size())
	peaks=maxi(peaks,g.sim.shots.size())
	peak_lights=maxi(peak_lights,g.fx.active)
	if phase=="campaign":
		if g.ticks>=next_wave:
			var kind:int=SEQ[idx%SEQ.size()]
			if g.sim.can_summon(kind):
				press("army_"+str(kind))
				idx+=1
			next_wave=g.ticks+18
		if elapsed>=(42.0 if soak else 13.0):
			report()
			start_usec=now
			mass()
			phase="stress"
	elif phase=="stress":
		if g.ticks>=300 or g.sim.result!=0: mass()
		if watch and int(elapsed)/10>saved:
			var before:=Time.get_ticks_usec()
			g._checkpoint()
			checkpoint_us=Time.get_ticks_usec()-before
			max_save=maxi(max_save,checkpoint_us)
			if g.profile.failed: failed=true
			saved+=1
		if marathon and int(elapsed)/60>last_report/2: report()
		if int(elapsed)/30>last_report:
			last_report=int(elapsed)/30
			print("QA checkpoint ",last_report*30,"s, restarts=",resets," vram=",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED))
		if elapsed>=(11658.0 if watch else (1758.0 if marathon else (228.0 if soak else 12.0))):
			report()
			if seen.size()!=g.R.COUNT or commanders.size()<(g.R.LAST_GUARDIAN-g.R.TURTLE+1 if soak else 3) or (soak and scenes.size()<g.Land.FIELDS.size()):
				push_error("QA coverage missing")
				failed=true
			phase="exit"
			print("QA end ",Time.get_ticks_msec()," ms, items=",g.get_child_count()," total_frames=",intervals," late_frames=",bad_frames," longest_hitch_us=",longest," failed=",failed)
			g.sound.stop()
			g.set_process(false)
			await get_tree().create_timer(.2).timeout
			get_tree().quit(1 if failed else 0)
	qa_end=Time.get_ticks_usec()
