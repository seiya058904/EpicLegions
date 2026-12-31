extends Node2D
const Battle = preload("res://game/battle.gd")
const Actors = preload("res://game/actors.gd")
const Land = preload("res://game/land.gd")
const Fx = preload("res://game/effects.gd")
const Profile = preload("res://game/profile.gd")
const Sound = preload("res://game/sound.gd")
const Overture=preload("res://game/overture.gd")
const Interface = preload("res://game/interface.gd")
const R = preload("res://game/roster.gd")
const STEP := 1.0/60.0

var profile: Profile
var sim := Battle.new()
var actors := Actors.new()
var land := Land.new()
var fx := Fx.new()
var sound: Sound
var ui: Interface
var light := Node2D.new()
var overlay := Node2D.new()
var screen := "title"
var previous := "title"
var selected := 0
var t := 0.0
var world_time := 0.0
var pan := 0.0
var pointer := Vector2(-1,-1)
var message := ""
var ttl := 0.0
var reward := {}
var running := false
var finish_time := 0.0
var seed_value := 1
var ticks := 0
var orders := []
var acc := 0.0
var test_mode := false
var web:=OS.has_feature("web")
var browser
var web_pause
var measuring:=false
var step_start:=0
var save_path := Profile.DEFAULT
var page := 0
var index_open:=false
var index_at:=0.
var poses:=PackedByteArray()
var lighting:=PackedVector3Array()
var projected:=PackedVector2Array()
var draft: Array=[]
var placed := -1
var last_company := 0
var attempted := false
var announce := 0.0
var herald := 0
var scenery := 0
var exit_warning:=0.
var exiting:=false
var gate_hp := [1.0,1.0]

func _ready():
	get_tree().auto_accept_quit=false
	var benchmark:=OS.get_cmdline_user_args().has("--legions-benchmark")
	if benchmark:
		measuring=true
		test_mode=true
		save_path="user://test-"+str(OS.get_process_id())+"-"+str(Time.get_ticks_usec())+"-"
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	if web:
		browser=JavaScriptBridge.get_interface("legionWindow")
		if not test_mode: save_path="user://epic-legions-3-"
	else: get_window().min_size=Vector2i(480,270)
	if not web and not test_mode:
		var area:=DisplayServer.screen_get_usable_rect()
		var dim:=Vector2i(480,270)
		if area.size.x>0 and size_too_big(area.size):
			get_window().size=dim*maxi(1,mini(area.size.x/480,(area.size.y-40)/270))
			get_window().position=area.position+(area.size-get_window().size)/2
	profile=Profile.new(save_path)
	if profile.resume.is_empty() and profile.stars[profile.tier*8+profile.stage]>0 and profile.stage<7:
		profile.stage=mini(profile.cleared(profile.tier),7)
	if web: profile.full=false
	if profile.full and not test_mode:
		get_window().mode=Window.MODE_FULLSCREEN
	ui=Interface.new(self,overlay)
	add_child(light)
	var mat:=CanvasItemMaterial.new()
	mat.blend_mode=CanvasItemMaterial.BLEND_MODE_ADD
	light.material=mat
	light.draw.connect(_additive)
	add_child(overlay)
	overlay.draw.connect(ui.paint)
	sound=Sound.new(self)
	sound.settings(profile.song,profile.sounds,profile.song_level,profile.sfx_level)
	if profile.resume.is_empty(): sound.track("banner")
	scenery=profile.scenery()
	if not profile.resume.is_empty(): _resume()
	elif profile.refunded>0: say("新兵整训，退回 %d 勋章"%profile.refunded,3.2)
	elif profile.recovered: say("存档异常，已回退" if profile.generation else "存档异常，已保留原档",3.5)
	elif profile.migrated: say("已继承旧版军团进度",3.0)
	if benchmark: add_child(preload("res://game/benchmark.gd").new())
	if web:
		if not OS.is_userfs_persistent(): say("此浏览器可能无法保留进度",5.)
		if browser: RenderingServer.frame_post_draw.connect(_browser_ready,CONNECT_ONE_SHOT)
	_refresh()

func _browser_ready():
	web_pause=JavaScriptBridge.create_callback(_hide_browser)
	browser.ready(web_pause)

func _hide_browser(_args):
	if screen=="fight" and sim.result==0: activate("pause")

func size_too_big(size: Vector2i) -> bool:
	return get_window().size.x>size.x or get_window().size.y+40>size.y

var light_was_active := false
func _refresh():
	queue_redraw()
	# Clear the final battle frame once, then leave the empty layer alone.
	if running or light_was_active:
		light.queue_redraw()
	light_was_active=running
	overlay.queue_redraw()

func _process(dt: float):
	if measuring: step_start=Time.get_ticks_usec()
	dt=minf(dt,.2)
	t+=dt
	ttl=maxf(0,ttl-dt)
	if running:
		sound.pressure(sim.boss!=null and sim.boss.hp>0,minf(gate_hp[0],gate_hp[1]),sim.result!=0,sim.tailwind)
	sound.tick(dt,screen in ["pause","confirm"] or (screen=="settings" and previous=="pause") or (screen=="result" and t-ui.entered<2.1))
	if running and screen=="fight":
		acc+=dt
		while acc>=STEP:
			acc-=STEP
			_tick()
	elif not running:
		world_time+=dt
		pan=sin(world_time*.31)*.83
		fx.tick(dt)
	_refresh()

func _tick():
	world_time+=STEP
	fx.tick(STEP)
	announce=maxf(0,announce-STEP)
	sim.step(STEP)
	ticks+=1
	for evt in sim.events:
		fx.event(evt,sim,scenery,sound)
		if evt.type=="wave" and evt.kind>=2:
			herald=evt.kind
			announce=1.65
	sim.events.clear()
	for i in 2:
		if sim.castle_hp[i]<=0 and gate_hp[i]>0:
			land.broken_from[i]=land.damage_state(gate_hp[i])
			land.collapse[i]=0.0
		elif land.collapse[i]>=0.0:
			land.collapse[i]+=STEP
		gate_hp[i]=float(sim.castle_hp[i])/sim.castle_max[i]
		land.impact[i]=fx.since[i] if profile.shake else 0
	var average:=0.0
	for u in sim.units: average+=u.x
	var goal:=0.0 if sim.units.is_empty() else (average/sim.units.size()-240)/192.0
	pan=move_toward(pan,goal,.004)
	if sim.result!=0:
		if finish_time==0:
			index_open=false
			reward=profile.finish(sim.result==1,gate_hp[0],sim.kills,ceili(sim.elapsed))
		if finish_time<.75 and finish_time+STEP>=.75 and sim.result==1: sound.cadence()
		finish_time+=STEP
		if finish_time>=1.93 and screen=="fight":
			sound.play("victory" if sim.result==1 else "loss",-5,.15,1,0)
			switch_to("result")
	elif ticks%600==0 and not test_mode:
		_checkpoint()

func _checkpoint():
	if running and sim.result==0:
		var old_clock: bool=profile.resume.get("old_clock",false)
		profile.resume={"tick":ticks,"input":orders.duplicate(),"seed":seed_value,
			"rules":1 if sim.classic else (2 if sim.local_only else 3),"page":page,"return_page":last_company}
		if old_clock: profile.resume.old_clock=true
		if sim.unlocked<profile.unlocked(): profile.resume.roster=sim.unlocked
	profile.save()

func _resume():
	var r:=profile.resume
	_begin(int(r.seed),r.get("rules",2)==1,r.get("rules",2)==2)
	if r.has("roster"):
		sim.unlocked=mini(int(r.roster),sim.unlocked)
		page=maxi(0,squad_page())
	if r.get("page") is float or r.get("page") is int:
		page=clampi(int(r.page),0,page_count()-1)
	if (r.get("return_page") is float or r.get("return_page") is int):
		last_company=clampi(int(r.return_page),0,(sim.unlocked-1)/R.PAGE)
	var index:=0
	for i in range(int(r.tick)+1):
		while index<r.input.size() and int(r.input[index])/Profile.STRIDE==i:
			var order:=int(r.input[index])
			if not sim.summon(order%Profile.STRIDE):
				_leave()
				switch_to("title")
				say("本局记录损坏，已保留军团进度",3.0)
				return
			orders.append(order)
			index+=1
		if i<r.tick: sim.step(STEP)
		sim.events.clear()
	for i in 2:
		gate_hp[i]=float(sim.castle_hp[i])/sim.castle_max[i]
	if sim.result!=0:
		# If a later version changes timing, a stale checkpoint cannot grant a reward.
		_leave()
		switch_to("title")
		return
	ticks=int(r.tick)
	world_time=sim.elapsed
	fx.clock=sim.elapsed
	attempted=not orders.is_empty()
	switch_to("pause")

func _begin(seed_number: int,classic:=false,old_service:=false):
	sim.setup(profile.stage,profile.levels,profile.tier,seed_number,classic,old_service)
	sim.unlocked=mini(6,profile.unlocked()) if classic else profile.unlocked()
	page=maxi(0,squad_page())
	last_company=0
	seed_value=seed_number
	scenery=profile.scenery()
	ticks=0
	acc=0
	world_time=0
	orders=[]
	pan=0
	gate_hp.fill(1.0)
	land.impact.fill(0.0)
	land.collapse.fill(-1.0)
	finish_time=0
	announce=0
	reward={}
	attempted=false
	running=true
	fx.reset()
	fx.calm=not profile.shake
	land.calm=fx.calm
	switch_to("fight")
	sound.field(scenery)

func _leave():
	running=false
	sim.units.clear()
	sim.events.clear()
	sim.shots.clear()
	profile.resume={}
	profile.train_veterans()
	fx.reset()
	land.impact.fill(0.0)
	land.collapse.fill(-1.0)
	gate_hp.fill(1.0)
	sound.track("banner")

func switch_to(next: String):
	if next!="camp": draft.clear()
	screen=next
	index_open=false
	ui.entered=t
	ui.examined=t
	ui.studied=""
	ui.targets.clear()
	ui.hover=""
	ttl=0
	if screen in ["camp","map","title"]:
		scenery=profile.scenery()
	if screen=="camp": selected=mini(selected,profile.unlocked()-1)
	_refresh()

func say(s: String,duration:=1.1):
	message=s
	ttl=duration

func _summon(k: int):
	if sim.result!=0 or screen!="fight" or k<0 or k>=R.COUNT: return
	if index_open:
		index_open=false
		ui.targets.clear()
		_refresh()
	if sim.summon(k):
		attempted=true
		orders.append(ticks*Profile.STRIDE+k)
		sound.play("card-1",-11,.07)
		ttl=0
		for evt in sim.events: fx.event(evt,sim,scenery,sound)
		sim.events.clear()
	else:
		sound.play("locked",-16,.2)
		if k>=sim.unlocked: say(R.requirement(k))
		elif sim.cooldowns[k]>0: say("整备中  "+Interface.cooldown(sim.cooldowns[k])+" 秒",.52)
		elif sim.gold<Battle.COST[k]: say("还差 %d 金币"%(Battle.COST[k]-sim.gold),.65)
		else: say("军队已满")

func _next():
	if profile.stage<7: profile.stage+=1
	elif profile.tier<2:
		profile.tier+=1
		profile.stage=0

func squad_page() -> int:
	if sim.classic or profile.squad.is_empty(): return -1
	return (sim.unlocked+R.PAGE-1)/R.PAGE

func page_count() -> int:
	return (sim.unlocked+R.PAGE-1)/R.PAGE+int(squad_page()!=-1)

func card(slot: int) -> int:
	return profile.squad[slot] if page==squad_page() else slot+page*R.PAGE

func page_title(index: int) -> String:
	return "常用" if index==squad_page() else R.TITLES[index]

func _page_feedback():
	index_open=false
	ttl=0
	ui.hover=""
	ui.targets.clear()
	ui.examined=t
	sound.play("page",-13,.05,1.02)
	_refresh()

func _jump_page(index: int):
	if screen=="fight" and sim.result==0:
		if index<0 or index>=page_count(): return
		if page!=squad_page(): last_company=page
		page=index
	elif screen=="camp":
		# Keep the position within the new six-card page, also while editing.
		if index<0 or index>=R.TITLES.size(): return
		selected=index*R.PAGE+selected%R.PAGE
	else: return
	_page_feedback()

func _turn_page(direction: int):
	if screen=="fight" and sim.result==0:
		var count:=page_count()
		if count>1: _jump_page(posmod(page+direction,count))
	elif screen=="camp": _jump_page(posmod(selected/R.PAGE+direction,R.TITLES.size()))

func _quick():
	var pinned:=squad_page()
	if pinned<0 or sim.result!=0 or screen!="fight": return
	_jump_page(last_company if page==pinned else pinned)

func _toggle_index():
	if screen!="fight" or sim.result!=0 or page_count()<3: return
	index_open=not index_open
	index_at=t
	ttl=0
	ui.targets.clear()
	ui.hover=""
	sound.play("page",-15,.03,1.16 if index_open else .89)
	_refresh()

func _edit_squad(action: String,id: int):
	if screen!="camp" or profile.unlocked()<=R.PAGE: return
	ttl=0
	if action=="arrange":
		draft=range(R.PAGE) if profile.squad.is_empty() else profile.squad.duplicate()
		placed=-1
	elif draft.is_empty(): return
	elif action=="cancel":
		draft.clear()
	elif action=="restore":
		draft=range(R.PAGE)
		placed=-1
	elif action=="accept":
		if not profile.save_squad(draft): return
		draft.clear()
		say("已恢复先锋" if profile.squad.is_empty() else "出征先显示常用队",1.15)
		sound.play("confirm",-12,.14)
	elif action.begins_with("place_") and id>=0 and id<R.PAGE:
		if selected>=profile.unlocked():
			sound.play("locked",-15)
			say(R.requirement(selected),1)
			return
		var from:=draft.find(selected)
		if from!=-1: draft[from]=draft[id]
		draft[id]=selected
		placed=id
		sound.play("jump-1",-14,.06,1.12)
	# The next frame owns its own hit map. Do not click through a changed row.
	ui.targets.clear()
	ui.hover=""
	_refresh()

func activate(action: String):
	if action.is_empty():
		if index_open: _toggle_index()
		return
	if action=="companies":
		_toggle_index()
		return
	if action.begins_with("company_"):
		_jump_page(int(action.get_slice("_",1)))
		return
	if action=="quick":
		_quick()
		return
	ui.press(action)
	if action=="page" or action=="backpage":
		_turn_page(1 if action=="page" else -1)
		return
	var id:=int(action.get_slice("_",1))
	if action in ["arrange","cancel","restore","accept"] or action.begins_with("place_"):
		_edit_squad(action,id)
		return
	if screen=="map" and action.begins_with("scout_") and ui.targets.has(action):
		ui.studied="" if ui.studied==action else action
		sound.play("page",-17,.08)
		_refresh()
		return
	if action.begins_with("army_"):
		_summon(id)
		return
	if screen=="settings" and (action.begins_with("tune_") or action.begins_with("effects_")):
		if id<1 or id>5: return
		if action.begins_with("tune_"):
			profile.song_level=id
			profile.song=true
		else:
			profile.sfx_level=id
			profile.sounds=true
		sound.settings(profile.song,profile.sounds,profile.song_level,profile.sfx_level)
		if action.begins_with("effects_"): sound.play("clang",-13,.04,1.15,.0)
		_checkpoint()
		_refresh()
		return
	sound.play("card-1",-13,.04)
	match action.get_slice("_",0):
		"start","retry":
			_begin(randi_range(1,1900000000))
			sound.play("confirm",-11)
		"pause":
			if sim.result==0:
				switch_to("pause")
				_checkpoint()
		"resume":
			switch_to("fight")
		"settings":
			previous=screen
			switch_to("settings")
		"close":
			switch_to(previous)
		"sound","music","motion","full":
			if web and action=="full":
				if browser and browser.supported(): browser.toggle()
				else: say("请使用浏览器的全屏功能",2.)
				return
			if action=="sound": profile.sounds=not profile.sounds
			elif action=="music": profile.song=not profile.song
			elif action=="motion": profile.shake=not profile.shake
			else:
				profile.full=not profile.full
				if not test_mode: get_window().mode=Window.MODE_FULLSCREEN if profile.full else Window.MODE_WINDOWED
			fx.calm=not profile.shake
			land.calm=fx.calm
			sound.settings(profile.song,profile.sounds,profile.song_level,profile.sfx_level)
			_checkpoint()
		"abandon": switch_to("confirm")
		"keep": switch_to("pause")
		"map","title","camp","advance":
			if screen=="result" and sim.result==1 and action in ["camp","advance"]:
				_next()
				if reward.new_unit>=0: selected=reward.new_unit
			_leave()
			_checkpoint()
			switch_to("map" if action=="advance" else action)
		"next":
			_next()
			_begin(randi_range(1,1900000000))
		"rail","sky":
			var route:=Profile.SKY if action=="sky" else Profile.RAIL
			if profile.has_route(route):
				profile.tier=route
				profile.stage=mini(7,profile.cleared(route))
				_leave()
				scenery=profile.scenery()
				_checkpoint()
				switch_to("map")
		"tier":
			if profile.has_route(id):
				profile.tier=id
				profile.stage=mini(7,profile.cleared(id))
				scenery=profile.scenery()
				_checkpoint()
			elif id==Profile.SKY: say("先通关星轨八站")
			elif id==Profile.RAIL: say("先通关远航八岛")
			else: say("先完成远征" if id==Profile.VOYAGE else "先通关上一难度")
		"stage":
			if id>=0 and id<8 and id<=profile.cleared(profile.tier):
				profile.stage=id
				scenery=profile.scenery()
				_checkpoint()
			else: say("先攻下前一座城堡")
		"pick":
			selected=id
			ttl=0
		"buy":
			if profile.buy(selected):
				sound.play("buy",-8,.12,1,0)
				fx.play("spark",126,100)
				say("已升到 %d 级"%profile.levels[selected])
			else:
				sound.play("locked",-15)
				say("未能保存，勋章已退回" if profile.failed else "勋章不足")
		"quit":
			if web:
				_checkpoint()
				if not profile.failed: say("进度已保存在浏览器中" if OS.is_userfs_persistent() else "仅在当前页面保留进度",2.)
			else: _exit_game()

func _exit_game():
	if exiting: return
	_checkpoint()
	if profile.failed and exit_warning<=t:
		exit_warning=t+6.
		if screen=="fight" and sim.result==0: switch_to("pause")
		_refresh()
		return
	exiting=true
	set_process(false)
	set_process_input(false)
	await sound.drain(get_tree())
	get_tree().quit()

func _notification(what):
	if not is_node_ready() or exiting: return
	if what==NOTIFICATION_WM_CLOSE_REQUEST:
		_exit_game()
	elif what==NOTIFICATION_APPLICATION_FOCUS_OUT and screen=="fight" and not test_mode and sim.result==0:
		activate("pause")

func _input(e: InputEvent):
	if e is InputEventMouseMotion or e is InputEventMouseButton:
		pointer=e.position
		ui.hover=ui.hit(pointer)
		if e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_LEFT and e.pressed:
			activate(ui.hover)
		elif e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_DOWN,MOUSE_BUTTON_WHEEL_UP]:
			_turn_page(1 if e.button_index==MOUSE_BUTTON_WHEEL_DOWN else -1)
	elif e is InputEventKey and e.pressed and not e.echo:
		if e.keycode==KEY_F11 and not web: activate("full")
		elif screen in ["fight","camp"] and e.keycode>=KEY_F1 and e.keycode<=KEY_F1+R.TITLES.size() and not (e.alt_pressed or e.ctrl_pressed or e.meta_pressed):
			_jump_page(e.keycode-KEY_F1)
		elif e.keycode==KEY_ESCAPE and index_open:
			_toggle_index()
		elif screen=="camp" and not draft.is_empty() and e.keycode==KEY_ESCAPE:
			activate("cancel")
		elif e.keycode==KEY_ESCAPE:
			activate({"title":"settings","fight":"pause","pause":"resume","settings":"close","map":"title","camp":"map","confirm":"keep","result":"map"}.get(screen,""))
		elif e.keycode==KEY_SPACE:
			if screen=="fight": activate("pause")
			elif screen=="pause": activate("resume")
		elif e.keycode==KEY_ENTER or e.keycode==KEY_KP_ENTER:
			if screen=="camp" and not draft.is_empty(): activate("accept")
			elif screen in ["title","camp","map"]: activate("start")
			elif screen=="pause": activate("resume")
		elif screen=="map" and e.keycode in [KEY_LEFT,KEY_RIGHT]:
			var dest:=profile.stage+(-1 if e.keycode==KEY_LEFT else 1)
			if dest>=0 and dest<=mini(7,profile.cleared(profile.tier)): activate("stage_"+str(dest))
		elif screen=="map" and e.keycode>=KEY_1 and e.keycode<=KEY_8:
			activate("stage_"+str(e.keycode-KEY_1))
		elif screen=="fight" and e.keycode>=KEY_1 and e.keycode<=KEY_6:
			_summon(card(e.keycode-KEY_1))
		elif screen=="fight" and e.keycode==KEY_F: _quick()
		elif screen=="camp" and not draft.is_empty() and e.keycode>=KEY_1 and e.keycode<=KEY_6:
			activate("place_"+str(e.keycode-KEY_1))
		elif screen in ["fight","camp"] and e.keycode in [KEY_TAB,KEY_Q,KEY_E,KEY_LEFT,KEY_RIGHT]:
			_turn_page(-1 if e.keycode in [KEY_Q,KEY_LEFT] or e.shift_pressed else 1)

func _shadow(x: int,y: int,w: int):
	draw_rect(Rect2(x-w,y-2,w*2,3),Color("2b183956"))
	draw_rect(Rect2(x-w+3,y-3,w*2-6,5),Color("2b183933"))

func _army():
	fx.ground(self,sim)
	var actors_in_order:=sim.painted()
	var count:=actors_in_order.size()
	if poses.size()<count:
		poses.resize(count+16)
		lighting.resize(count+16)
		projected.resize(count+16)
	for idx in count:
		var u:=actors_in_order[idx]
		poses[idx]=actors.resolve(u,world_time+.297*u.id)
		var place:=u.draw_x
		var y:=u.draw_y
		projected[idx]=Vector2(roundi(place-u.side*u.tilt*3),roundi(y))
		var x:=roundi(place)
		var local:=fx.lamps.sample(x,fx.calm)
		lighting[idx]=local
		if u.state!="death" or u.phase<.7:
			var strength:=local.y
			var from_x: float=lerpf(Land.SUN_X[scenery],local.x,minf(1,strength*2.4))
			var extent:=clampf((x-from_x)*.11,-12,12)
			var opacity: float=.21-Land.NIGHT[scenery]*.1+strength*.35
			var height:=smoothstep(5.,76.,u.floor_y-y)
			actors.shadow(self,u,x,extent,opacity*(1.-.64*height),poses[idx])
			_shadow(x,roundi(u.floor_y),roundi(R.SHADOW[u.kind]*(1.-.31*height)))
	for idx in count:
		var u:=actors_in_order[idx]
		var x:=int(projected[idx].x)
		var y:=int(projected[idx].y)
		if u.state=="charge":
			for i in 3:
				var dx:=posmod(int(world_time*62)+i*4,13)
				draw_rect(Rect2(x-u.side*(dx+10),y-1-i*3,5-i,1),Color("ffedb6c9"))
		var local:=lighting[idx]
		# Keep a dark keyline under a pale backlight in night scenes. A real
		# nearby strike still owns the stronger, directional rim.
		var edge:=signi(roundi(local.x)-x)
		var hue: Color=fx.lamps.colors[int(local.z)]
		var amount:=local.y
		if amount<.13 and (R.heavy(u.kind) or u.state=="cast" or u.state=="attack"):
			edge=signi(Land.SUN_X[scenery]-x)
			amount=.14+.09*Land.NIGHT[scenery]
			hue=Land.AIR[scenery]
		actors.paint(self,u.kind,u.side,x,y,u.state,u.phase,
			world_time+.297*u.id,u.flash*(.28 if fx.calm else (.32 if fx.shadow>0 else .58)),
			hue,amount,edge,poses[idx],
			Battle.Stage.tint(sim,u),u.heat)
		if R.heavy(u.kind) and not R.guardian(u.kind) and u.hp>0 and u.hp<u.max_hp and u.state!="egg":
			var top:=maxi(63,y-51)
			draw_rect(Rect2(x-10,top,20,3),Color("201829"))
			draw_rect(Rect2(x-9,top+1,ceili(18.0*u.hp/u.max_hp),1),Color("77f9dc") if u.side>0 else Color("ff7356"))
	fx.draw(self,sim,true)
	for team in 2:
		if land.collapse[team]>=0:
			Land.Fall.fragments(self,scenery,team,land.collapse[team])
			if team==1: Land.Fall.capture(self,land.collapse[team],fx.calm)

func _parade():
	for j in 2:
		var side:=1 if j==0 else -1
		for i in 8:
			var kind:int=([1,6,3,0,2,4,7,0] if j==0 else [1,0,10,0,2,9,8,6])[i]
			var x:=int(48+fposmod(world_time*12+i*21,171))
			if side<0: x=480-x
			var y:=164+(i%3)*10
			_shadow(x,y,R.SHADOW[kind])
			actors.paint(self,kind,side,x,y-(33 if kind==R.HAWK else 0),"walk",0,world_time*.8+i*.31)

func _draw():
	if screen=="map": return
	var offset:=fx.offset()
	draw_set_transform(offset)
	var exhibition:=screen=="title" or (screen=="settings" and previous=="title")
	land.paint(self,scenery,world_time,pan,-1. if exhibition else gate_hp[0],-1. if exhibition else gate_hp[1],running and sim.local_only)
	if running:
		if fx.shadow>0:
			draw_rect(Rect2(-4,-4,488,278),Color(.08,.04,.24,fx.shadow*(.12 if fx.calm else .61)))
		if sim.tailwind and sim.result==0: Land.Court.wind(self,sim,fx.calm)
		_army()
	elif exhibition: Overture.drill(self)
	else: _parade()
	land.foreground(self,scenery,world_time,pan)
	if exhibition: Overture.frame(self)
	if running and profile.tier==Profile.RAIL: Land.Rail.greeting(self,sim,pan,fx.calm)
	if running and sim.boss: Fx.GuardianFX.guides(self,sim.boss)
	draw_set_transform(Vector2.ZERO)

func _additive():
	if running:
		light.draw_set_transform(fx.offset())
		fx.draw(light,sim,false)

