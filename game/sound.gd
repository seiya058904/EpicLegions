extends RefCounted
const R=preload("res://game/roster.gd")

var voices: Array[AudioStreamPlayer] = []
const MAPS:=["march","march","march","mist","mist","mist","eclipse","eclipse",
	"sails","sails","sails","sails","mist","clock","mist","clock",
	"local","letters","orbit","local","letters","local","letters","orbit",
	"zephyr","zephyr","gambit","silk","silk","belfry","regalia","regalia"]
# Offset in the performer sheet, then duration of a bar in eighth notes.
const WIND:={"zephyr":[11,6],"gambit":[13,6],"silk":[15,8],"belfry":[17,6],"regalia":[19,8]}
const LAYERS:=["","-drums","-lift"]
const LEVEL:=[-80.0,-21.0,-13.0,-8.0,-4.0,0.0]
const FEEDBACK:=["buy","confirm","victory","loss","locked","coin","card-1","page"]
var music: AudioStreamPlayer
var previous: AudioStreamPlayer
var song_db:=0.0
var sound_db:=0.0
var tension:=0.0
var lifted:=false
var drums: AudioStreamSynchronized
var title:="banner"
var latency:=0.0
var cursor:=0.
const NAMES:={"banner":"风起王旗","march":"晴风行进曲","eclipse":"余烬王座",
	"mist":"雾中灯塔","sails":"白帆追浪","clock":"钟摆城堡",
	"local":"云桥快车","letters":"雪夜来信","orbit":"星河终章",
	"zephyr":"燕子与风车","gambit":"黑白圆舞曲","silk":"桃花渡","belfry":"灯下鸦影","regalia":"天穹加冕礼"}
const TEMPO:={"banner":.213,"march":.176,"eclipse":.191,"sails":.177,"mist":.213,"clock":.159,
	"local":.186,"letters":.219,"orbit":.207,
	"zephyr":.167,"gambit":.191,"silk":.198,"belfry":.232,"regalia":.181}

# The horn pickup follows the tonic of the current score, including the title.
const TONIC:={"banner":62,"march":60,"eclipse":62,"mist":64,"sails":62,"clock":57,
	"local":62,"letters":59,"orbit":57,"zephyr":62,"gambit":60,"silk":62,"belfry":57,"regalia":58}
const AIR:=[
	"wind","wind","wind","rain","heights","wind","furnace","furnace",
	"surf","surf","wind","wind","rain","surf","surf","heights",
	"turbines","surf","rain","turbines","heights","furnace","surf","turbines",
	"heights","wind","heights","wind","heights","rain","furnace","heights"]
var callout: AudioStreamPlayer
var air: AudioStreamPlayer
var clips := {}
var next := {}
var sfx_on := true
var music_on := true
var rng := RandomNumberGenerator.new()
var time := 0.0
var duck := 0.0

func _init(host: Node):
	rng.seed = 1919
	for name in ["banner","wind","surf","rain","heights","furnace","turbines"]:
		var stream: AudioStreamOggVorbis = load("res://audio/" + name + ".ogg")
		stream.loop = true
		clips[name] = stream
	for name in TEMPO:
		if name=="banner": continue
		var pair:=AudioStreamSynchronized.new()
		pair.stream_count=3 if name in WIND else 2
		for layer in pair.stream_count:
			var key: String=name+LAYERS[layer]
			var stream: AudioStreamOggVorbis=load("res://audio/"+key+".ogg")
			stream.loop=true
			pair.set_sync_stream(layer,stream)
			if layer>0: pair.set_sync_stream_volume(layer,-60.)
		clips[name]=pair
	for name in ["swing-1","swing-2","swing-3","hit-1","earth-1","bigboom-1","explode-1","fire-1","fire-2","roar-1","ice-1","land-1","portal-3","zap-1","card-1","jump-1"]:
		clips[name] = load("res://audio/" + name + ".mp3")
	for name in ["confirm","locked","buy","victory","loss","heal","coin","bow","clang","bugle","page","toll","whistle","ticket","fanfare","buckler","crackle","timbers","wings","muster"]:
		clips[name] = load("res://audio/" + name + ".wav")
	music = _add(host)
	previous = _add(host)
	callout = _add(host)
	callout.stream=clips.fanfare
	air = _add(host)
	air.stream = clips.wind
	air.volume_db = -28
	for i in 22:
		voices.append(_add(host))

func _add(host: Node) -> AudioStreamPlayer:
	var v := AudioStreamPlayer.new()
	host.add_child(v)
	return v

func bar_tick() -> int:
	if not music_on or not music.playing: return 0
	# Read the actual audio position, independent of a slow or paused simulation.
	# Suppress small jitter, allow the playback cursor to wrap at the loop.
	var at:=maxf(0.,music.get_playback_position()+AudioServer.get_time_since_last_mix()-latency)
	if at>=cursor or cursor-at>1.: cursor=at
	return floori(cursor/TEMPO[title])

func _beat_reset():
	cursor=0.
	latency=AudioServer.get_output_latency()

func field(stage: int):
	track(MAPS[stage])
	ambience(AIR[stage])

func cadence():
	if not music_on: return
	callout.volume_db=-14.5+song_db
	callout.pitch_scale=pow(2.,(TONIC[title]-62)/12.)
	callout.play()
	duck=maxf(duck,.85)

func ambience(name: String):
	var stream: AudioStream=clips[name]
	if air.stream==stream: return
	air.stream=stream
	air.volume_db=-28+sound_db if sfx_on else -80
	if sfx_on: air.play()

func track(name: String):
	title=name
	tension=0.
	lifted=false
	if name=="banner": ambience("wind")
	callout.stop()
	if music.stream==clips[name] and music.playing: return
	_beat_reset()
	previous.stop()
	var swap:=previous
	previous=music
	music=swap
	music.stream=clips[name]
	drums=music.stream as AudioStreamSynchronized
	if drums:
		for i in range(1,drums.stream_count): drums.set_sync_stream_volume(i,-60.)
	music.volume_db=-40+song_db if music_on else -80
	if music_on: music.play()

func stop():
	for v in voices: v.stop()
	music.stop()
	previous.stop()
	air.stop()
	callout.stop()

func drain(tree: SceneTree):
	# A single frame may have queued multiple crossfades. The final dt may
	# already exceed a timer's duration. Give the audio thread real time to
	# retire the playbacks, even in accelerated tests and under heavy load.
	await tree.process_frame
	stop()
	var until:=Time.get_ticks_msec()+180
	await tree.process_frame
	while Time.get_ticks_msec()<until:
		await tree.create_timer(.02,true,false,true).timeout

func settings(song: bool,sounds: bool,song_level:=5,sfx_level:=5):
	var change: float=LEVEL[sfx_level]-sound_db
	song_db=LEVEL[song_level]
	sound_db=LEVEL[sfx_level]
	music_on=song
	sfx_on=sounds
	callout.volume_db=-14.5+song_db
	if not song:
		callout.stop()
		music.stop()
		previous.stop()
		music.volume_db=-80
		if drums:
			for i in range(1,drums.stream_count): drums.set_sync_stream_volume(i,-60.)
	elif music.stream and not music.playing:
		_beat_reset()
		music.volume_db=-40+song_db
		music.play()
	if not sounds:
		for v in voices: v.stop()
		air.stop()
		next.clear()
	else:
		for v in voices:
			if v.playing: v.volume_db+=change
		if not air.playing: air.play()
	air.volume_db=-28+sound_db if sfx_on else -80

func pressure(commander: bool,health: float,ended: bool,wind:=false):
	lifted=wind and not ended
	if ended: tension=0.
	elif commander: tension=1.0
	elif health<=.32: tension=.76
	elif health<=.65: tension=.4
	else: tension=0.

func tick(dt: float,quiet: bool):
	time+=dt
	duck=maxf(0,duck-dt)
	if previous.playing:
		previous.volume_db-=dt*93
		if previous.volume_db< -51: previous.stop()
	if sfx_on:
		air.volume_db=move_toward(air.volume_db,(-33. if quiet else -26.5)+sound_db,dt*14.)
	var goal:=(-17.0 if quiet or duck>0 else -11.5)+song_db
	music.volume_db=move_toward(music.volume_db,goal if music_on else -80.0,dt*55)
	if drums and music_on:
		var mix:=drums.get_sync_stream_volume(1)
		var target: float=-60.0 if quiet or tension<=0 else -22.+tension*15.
		if not is_equal_approx(mix,target):
			drums.set_sync_stream_volume(1,move_toward(mix,target,dt*(75 if mix< -31 else 27)))
		# Fade a high countermelody from the same sample clock. A gust may
		# begin in the middle of a bar, even during a sustained boss chord.
		if drums.stream_count==3:
			var lift:=drums.get_sync_stream_volume(2)
			var gust: float=-60. if quiet or not lifted else (-12.5 if tension>=.76 else -10.)
			if not is_equal_approx(lift,gust):
				drums.set_sync_stream_volume(2,move_toward(lift,gust,dt*(132. if lift< -32. else 52.)))

func play(name: String, db: float = -10, gap: float = 0.08, pitch: float = 1.0, variance: float = 0.06):
	if not sfx_on or time < next.get(name,0.0):
		return
	next[name] = time+gap
	# Keep two channels for clicks and feedback even when a wave lands.
	var index := 0 if name in FEEDBACK else 2
	var channel := voices[index]
	for i in range(index,2 if index==0 else voices.size()):
		if not voices[i].playing:
			channel = voices[i]
			break
		if voices[i].volume_db < channel.volume_db:
			channel = voices[i]
	if channel.playing and channel.volume_db > db+sound_db and name not in ["victory","loss"]:
		return
	channel.stream = clips[name]
	channel.volume_db = db+sound_db
	channel.pitch_scale = pitch + rng.randf_range(-variance,variance)
	channel.play()
	if db >= -6:
		duck = .65

func event(e: Dictionary):
	match e.type:
		"wave":
			if e.kind>1: play("muster",-19,.83,.94 if R.heavy(e.kind) else 1.14,.03)
		"breeze":
			play("heal",-15,.43,1.4,.01)
			play("swing-3",-16,.4,.77,.01)
		"chess":
			play("land-1",-12,.25,1.08+.24*e.value)
			play("clang",-13,.25,1.28+.28*e.value)
		"lantern":
			play("swing-1",-14,.23,.73)
			play("toll",-16,.21,1.36,.025)
		"disperse": play("ice-1",-12,.15,1.3+e.value*.13)
		"clap":
			play("earth-1",-9,.6,.75)
			play("clang",-12,.4,.91)
		"jam":
			play("clang",-8,.55,1.52)
			play("land-1",-13,.48,.75)
		"approach": play("whistle",-17.5,1.,1. if e.value==0 else 1.125,0.)
		"guest": play("ticket",-12,.6,1.,.0)
		"gong":
			play("toll",-12,.43,.89,.01)
			play("clang",-15,.36,.68,.02)
		"saucer": play("ice-1",-15,.14,1.04+.19*e.value,.02)
		"twirl": play("swing-2",-13,.18,1.24)
		"flutter": play("jump-1",-17,.2,1.6)
		"tiger": play("roar-1",-17,.44,1.48)
		"rake": play("swing-1",-16,.15,1.27)
		"bubble": play("jump-1",-17,.3,1.34)
		"lotus": play("heal",-17,.25,1.72,.01)
		"pageant":
			play("land-1",-12,.34,.94)
			play("ticket",-13,.43,.98,.02)
		"pearl": play("card-1",-17,.10,1.+.18*e.value,.0)
		"pennant": play("card-1",-18,.55,1.34)
		"salute": play("swing-1",-15,.21,1.22)
		"hold": play("clang",-16,.25,.91)
		"snow": play("ice-1",-15,.23,1.38)
		"stomp": play("land-1",-11,.31,.95)
		"snip": play("clang",-16,.29,1.48)
		"stitch": play("heal",-20,.4,1.21)
		"unravel": play("toll",-13,.42,1.55,.02)
		"cork": play("hit-1",-13,.37,.82)
		"feather": play("fire-1",-15,.35,1.15)
		"ashes": play("fire-2",-12,.42,.65)
		"rebirth":
			play("heal",-10,.56,1.18)
			play("roar-1",-12,.54,1.32)
		"spawn":
			if R.airborne(e.kind): play("wings",-16,.33,.75 if R.heavy(e.kind) else 1.19)
			if R.guardian(e.kind): play("bugle",-10,2.,.93 if e.kind==R.KING else 1.,.0)
			elif R.heavy(e.kind): play("roar-1",-8,1.4,.89 if e.kind==R.TITAN else 1.18)
			elif e.kind==R.SPROUT: play("portal-3",-16,.22,1.35)
			elif e.side == 1: play("jump-1",-9,.08,1.12)
		"tell":
			if e.kind==R.TURTLE: play("toll",-10,.75,.77,.01)
			elif e.kind==R.BULL: play("roar-1",-10,.8,.68)
			elif e.kind==R.MOTH: play("portal-3",-11,.66,1.36)
			elif e.kind==R.SMITH: play("clang",-10,.6,.66)
			elif e.kind==R.ASTRAL: play("toll",-10,.81,1.12,.01)
			elif e.kind==R.ROOK: play("portal-3",-16,.52,.98)
			elif e.kind==R.RAVEN: play("toll",-14,.55,.90)
			elif e.kind==R.MONARCH: play("roar-1",-11,.63,.76)
			else: play("portal-3",-12,.65,.63)
		"facet": play("heal",-17,.28,1.24)
		"prism": play("ice-1",-11,.12,1.33 if e.value else .91)
		"anvil":
			play("earth-1",-10,.22,.69)
			play("clang",-10,.16,.78 if e.value==0 else 1.02)
		"quench": play("ice-1",-9,.26,.88)
		"meteor":
			play("toll",-11,.21,1.5 if e.value<2 else 1.87,.01)
			play("land-1",-10,.18,.8)
		"fracture": play("ice-1",-9,.21,.61)
		"ram": play("earth-1",-7,.35,.69)
		"well": play("ice-1",-10,.34,.83)
		"eclipse":
			play("swing-3",-7,.3,.58 if e.value==0 else .84)
			play("land-1",-9,.26,.61)
		"attack":
			play("swing-%d" % rng.randi_range(1,3),-16,.16,1.15 if e.kind==0 else .87)
		"express": play("jump-1",-16,.23,1.57)
		"looking": play("portal-3",-14,.26,1.33)
		"refraction": play("ice-1",-16,.30,1.51)
		"starshot":
			play("zap-1",-12,.22,.67)
			play("bow",-14,.24,.77)
		"weld": play("fire-2",-15,.27,1.12+e.value*.11)
		"spike": play("clang",-13,.18,1.32)
		"repair": play("heal",-16,.6,.86)
		"jet":
			play("roar-1",-10,.57,.91)
			play("fire-1",-11,.46,.54)
		"tusk": play("swing-2",-11,.33,.61)
		"tongue": play("jump-1",-15,.18,1.44 if e.value>0 else .84)
		"siphon": play("swing-3",-13,.13,1.48)
		"venom":
			if not e.value: play("hit-1",-20,.24,1.63)
		"fan": play("swing-2",-11,.26,.63)
		"scatter": play("bow",-18,.25,1.39)
		"bloom": play("explode-1",-14,.12,1.03 if e.value<0 else 1.68)
		"chime": play("toll",-12,.73,1.24,.01)
		"bough": play("earth-1",-11,.34,.76)
		"horn": play("swing-1",-13,.16,1.24 if e.value>0 else .94)
		"turn": play("swing-2",-16,.21,1.49)
		"drill": play("earth-1",-15,.5,1.54)
		"breach": play("land-1",-9,.31,.69)
		"reverse": play("portal-3",-10,.3,1.46)
		"sunrise": play("heal",-14,.63,.73)
		"sunpaw": play("earth-1",-8,.42,.8)
		"claws": play("swing-1",-11,.18,.72)
		"sting": play("hit-1",-23,.24,1.71)
		"shell": play("clang",-11,.17,.82)
		"pinch": play("swing-2",-16,.18,.92)
		"snag": play("clang",-11,.23,.59)
		"chorus": play("heal",-12,.45,1.29)
		"arc": play("zap-1",-14,.21,1.37)
		"powder": play("explode-1",-10,.23,.82)
		"plume":
			play("ice-1",-12,.2,.65 if e.value==2 else .93)
			if e.value==2: play("earth-1",-12,.37,1.25)
		"charge": play("land-1",-10,.27,.84)
		"brace": play("clang",-10,.19,.87)
		"thrust": play("swing-2",-14,.13,1.18)
		"freeze": play("ice-1",-13,.24,.86)
		"shatter": play("ice-1",-9,.25,1.23)
		"dive": play("swing-3",-12,.18,.71)
		"breath":
			if e.value==0: play("fire-1",-9,.45,.58)
			elif e.value==2: play("fire-2",-11,.25,.73)
		"shoot":
			if e.kind==1: play("bow",-15,.105,1.08)
			elif e.kind==3: play("fire-%d" % rng.randi_range(1,2),-13,.21)
			elif e.kind==R.POST: play("swing-1",-18,.18,1.63)
			elif e.kind==R.SNOW: play("swing-2",-17,.25,.71)
			elif e.kind==R.MILL: play("land-1",-12,.23,1.32)
			elif e.kind==R.PLATE: play("swing-1",-17,.26,1.44)
			elif e.kind==R.DANCE: pass
			elif e.kind==R.PUPPET: play("swing-3",-15,.29,.75)
			elif e.kind==R.PHOENIX: play("swing-3",-14,.35,1.15)
			elif e.kind==R.DART: play("bow",-19,.13,1.74)
			elif e.kind==R.ROCKET:
				if e.value<0: play("fire-1",-15,.26,1.65)
			elif e.kind==R.FOX: play("swing-3",-14,.13,1.39)
			elif e.kind==R.HIVE: play("jump-1",-19,.22,1.8)
			elif e.kind==R.BOMB: play("swing-2",-17,.14,.91)
			elif e.kind==R.WHALE: play("land-1",-11,.16,.68)
			elif e.kind==R.ENGINE:
				play("bow",-10,.13,.61)
				play("land-1",-14,.18,.7)
			else: play("portal-3",-19,.24,1.18)
		"death":
			if e.kind == 5: play("earth-1",-7,.46,.71)
		"hit": play("hit-1",-15,.09,1.05,.16)
		"block":
			play("clang",-16,.13,1,.1)
			play("buckler",-19,.23,.9,.04)
		"fire":
			play("explode-1",-14,.2,1.15)
			play("crackle",-17,.26)
		"heal": play("heal",-15,.22,1,.01)
		"gold": play("coin",-18,.17)
		"thunder": play("zap-1",-9,.4,.74)
		"slam": play("earth-1",-8,.22,.84)
		"siege": play("land-1",-13,.17,.81)
		"win":
			play("bigboom-1",-6,1.0)
			play("timbers",-10,.5,.86,.0)
