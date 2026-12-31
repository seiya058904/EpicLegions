extends "res://tests/company.gd"
## Sample the test process's own mix only. No system output or input device.
const Music=preload("res://game/sound.gd")
var tape:=AudioEffectCapture.new()

func icons():
	if not render: return
	g.t+=.22
	await draw()
	var screen:=root.get_texture().get_image()
	var atlas: Image=g.Interface.BAND.get_image()
	for i in 4:
		var n:=0
		var lit: bool=[g.profile.song,g.profile.sounds,g.profile.shake,g.profile.full][i]
		var source:=atlas.get_region(Rect2i(i*16,128 if lit else 144,16,16))
		for x in 16:
			for y in 16:
				var c:=source.get_pixel(x,y)
				if c.a<.9: continue
				var pixel:=screen.get_pixel(162+x,79+i*29+y)
				n+=int(absf(pixel.r-c.r)+absf(pixel.g-c.g)+absf(pixel.b-c.b)<.03)
		expect(n>36,"Wrong sound icon "+str([i,n,lit]))

func seats():
	if not render: return
	# The GPU may have advanced a frame since bar_tick. Accept any real pose
	# for each musician but require the full ink silhouette of the correct row.
	var screen:=root.get_texture().get_image()
	var atlas: Image=g.Interface.BAND.get_image()
	var row: int=Music.WIND[g.sound.title][0]
	for j in 2:
		var same:=false
		for pose in 6:
			var painted:=0
			var wrong:=0
			for x in 32:
				for y in 32:
					var c:=atlas.get_pixel(32*pose+x,32*(row+j)+y)
					if c.a<.9: continue
					painted+=1
					var pixel:=screen.get_pixel(158+132*j+x,25+y)
					if absf(pixel.r-c.r)+absf(pixel.g-c.g)+absf(pixel.b-c.b)>.03: wrong+=1
			if painted>110 and wrong<5:
				same=true
				break
		expect(same,"Musician missing "+str([g.screen,g.sound.title,j]))

func level(seconds: float) -> float:
	# Wait for the previous render quantum to drain. The dummy device mixes in
	# 4096-frame blocks; a fixed 85 ms wait could still read the prior state.
	var deadline:=Time.get_ticks_msec()+700
	tape.clear_buffer()
	while tape.get_frames_available()<8192 and Time.get_ticks_msec()<deadline:
		await process_frame
	tape.clear_buffer()
	await create_timer(seconds).timeout
	var frames:=tape.get_frames_available()
	if frames==0: return -1.
	var sum:=0.
	var data:=tape.get_buffer(frames)
	var last:=-1
	for i in frames:
		var point:=data[i]
		sum+=point.length_squared()
		if point.length_squared()>.00000001: last=i
	print("Capture frames=",frames," last signal=",last," end time=",Time.get_ticks_msec())
	return sqrt(sum/frames*.5)

func capture():
	var s=g.sound
	tape.buffer_length=1.5
	var index:=AudioServer.get_bus_effect_count(0)
	AudioServer.add_bus_effect(0,tape)
	s.settings(true,false)
	s.field(8)
	s.tick(1.,false)
	s.drums.set_sync_stream_volume(0,-80.)
	s.drums.set_sync_stream_volume(1,-80.)
	var silent: float=await level(.24)
	s.pressure(true,1.0,false)
	s.tick(1.3,false)
	var drums: float=await level(.52)
	s.drums.set_sync_stream_volume(0,0.)
	s.tick(2.,false)
	var loud: float=await level(.41)
	s.settings(true,false,1,5)
	s.tick(.95,false)
	var soft: float=await level(.43)
	s.settings(false,false)
	var off: float=await level(.25)
	print("Mix rms silent=",silent," drums=",drums," full=",loud," low=",soft," off=",off)
	expect(silent>=0 and silent<.001 and drums>.002 and loud>.009 and soft>0 and soft<loud*.25 and off==0,"Real mixer transition")
	g._leave()
	g.profile.stars.fill(2)
	for field in [16,20,23,24,26,27,29,31]:
		g.profile.tier=4 if field<24 else 5
		g.profile.stage=field%8
		s.settings(true,false)
		g._begin(3)
		expect(s.title==Music.MAPS[field],"Real battle selected a different score")
		await press("pause")
		if field>=24:
			s.tick(1.,false)
			s.drums.set_sync_stream_volume(0,-80.)
			s.pressure(false,1.,false,true)
			s.tick(1.,false)
			var breeze:=await level(.59)
			s.pressure(false,1.,false)
			s.tick(1.,false)
			var calm:=await level(.23)
			print("Tailwind mix ",s.title," rms=",breeze," calm=",calm)
			expect(calm>=0. and calm<.0003 and breeze>.0007,"Tailwind not audible or leaked "+s.title)
			s.drums.set_sync_stream_volume(0,0.)
		s.pressure(true,1.,false,field>=24)
		s.tick(1.3,false)
		var combined: float=await level(.37)
		print("Stage mix ",s.title," rms=",combined," playback=",s.music.get_playback_position()," tick=",s.bar_tick())
		expect(combined>.01 and combined<.27,"Missing music or regional mix too loud")
		var position: float=s.music.get_playback_position()
		var audio_time: float=s.bar_tick()*Music.TEMPO[s.title]
		expect(absf(position-s.latency-audio_time)<.34,"Beat drift after delayed update")
		await record("players-"+s.title)
		if field>=24: seats()
		await press("settings")
		g._process(.18)
		for t in 9: g._process(.2)
		expect(s.drums.get_sync_stream_volume(1)<-58,"Settings above pause left music at battle level")
		if field>=24:
			expect(s.drums.get_sync_stream_volume(2)<-58,"Gust continued through pause")
		await record("song-"+s.title)
		if field>=24: seats()
		await press("close")
		g._leave()
		s.settings(false,false)
		expect(s.bar_tick()==0,"Muted musicians still moving")
	s.settings(false,true)
	s.event({"type":"approach","value":1})
	expect(s.voices.any(func(v): return v.playing and v.stream==s.clips.whistle and is_equal_approx(v.pitch_scale,1.125)),"Express pitch")
	s.event({"type":"guest"})
	expect(s.voices.any(func(v): return v.playing and v.stream==s.clips.ticket),"Missing ticket")
	s.settings(false,false)
	if OS.get_cmdline_user_args().has("--listen"):
		await listen()
	AudioServer.remove_bus_effect(0,index)

var sent:=0
func battle_step():
	if g.ticks%18==0:
		const PLAN="01031501430121"
		var kind:=int(PLAN[sent%PLAN.length()])
		if g.sim.can_summon(kind):
			key(KEY_1+kind)
			sent+=1
	g._process(DT)

func listen():
	var s=g.sound
	s.settings(true,true)
	var rail:=OS.get_cmdline_user_args().has("--rail")
	var wind:=OS.get_cmdline_user_args().has("--wind")
	var layered:=0
	if wind:
		s.settings(false,false)
		g.profile.levels.fill(3)
		g.profile.tier=5
		g.profile.stage=7
		g._begin(4)
		for j in 1500: battle_step()
		s.settings(true,true)
	else: s.field(23 if rail else 8)
	s.tick(1.,false)
	tape.clear_buffer()
	var out:=PackedByteArray()
	var clip_count:=0
	var peak:=0.
	var start:=Time.get_ticks_usec()
	for step in (100 if wind else 80):
		if rail and step==10: s.event({"type":"approach","value":0})
		if rail and step==22: s.event({"type":"guest"})
		if not wind and step==29:
			s.event({"type":"spawn","side":-1,"kind":R.ASTRAL if rail else R.TURTLE})
			s.pressure(true,1.,false)
		if not wind and step==41: s.event({"type":"tell","kind":R.ASTRAL if rail else R.TURTLE})
		if not wind and step>=45 and step%3==0:
			s.play("bow",-14)
			s.play("hit-1",-15)
			s.play("swing-1",-16)
		if not wind and step==57:
			s.play("earth-1",-8)
			s.play("explode-1",-9)
		if not wind and step==65:
			s.play("bigboom-1",-6)
			s.pressure(false,0,true)
		if wind:
			for frame in 6:
				battle_step()
				if s.drums.get_sync_stream_volume(2)>-16 and s.tension==1: layered+=1
				while Time.get_ticks_usec()-start<(step*6+frame+1)*1000000/60:
					await process_frame
		else:
			s.tick(.1,false)
			await create_timer(.1).timeout
		var n:=tape.get_frames_available()
		var pcm:=tape.get_buffer(n)
		var base_byte:=out.size()
		out.resize(base_byte+n*4)
		for i in n:
			var p:=pcm[i]
			peak=maxf(peak,maxf(absf(p.x),absf(p.y)))
			if absf(p.x)>1 or absf(p.y)>1: clip_count+=1
			out.encode_s16(base_byte+4*i,clampi(roundi(p.x*32767),-32768,32767))
			out.encode_s16(base_byte+4*i+2,clampi(roundi(p.y*32767),-32768,32767))
	if wind:
		print("Wind and leader overlap frames=",layered," orders=",sent)
		expect(layered>60 and sent>6,"The capture missed a simultaneous gust and leader")
	var wav:=AudioStreamWAV.new()
	wav.format=AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate=roundi(AudioServer.get_mix_rate())
	wav.stereo=true
	wav.data=out
	print("Stage mix peak=",peak," clipping=",clip_count)
	expect(wav.save_to_wav("res://build/review/mix.wav")==OK and clip_count==0,"Mix clipped or could not be saved")

func run():
	await enter()
	var s=g.sound
	expect(Music.MAPS.size()==g.Land.FIELDS.size(),"Missing regional arrangement")
	for k in Music.MAPS.size():
		s.field(k)
		expect(s.air.stream==s.clips[Music.AIR[k]] and s.air.stream.loop,"Regional ambience")
		s.cadence()
		expect(absf(s.callout.pitch_scale-pow(2.,(Music.TONIC[s.title]-62)/12.))<.001,"Fanfare tonic")
		var windy:=k>=24
		expect(s.title==Music.MAPS[k] and Music.NAMES.has(s.title) and s.drums!=null and s.drums.stream_count==(3 if windy else 2),"Missing synchronized score")
		var a=s.drums.get_sync_stream(0)
		var b=s.drums.get_sync_stream(1)
		expect(a.loop and b.loop and absf(a.get_length()-b.get_length())<.001,"Track drift")
		if windy:
			var c=s.drums.get_sync_stream(2)
			expect(c.loop and absf(a.get_length()-c.get_length())<.001,"Tailwind layer drift")
			expect(absf(a.get_length()-32.*Music.TEMPO[s.title]*Music.WIND[s.title][1])<.002,"Beat does not match bar")
			expect(s.drums.get_sync_stream_volume(2)<-58,"Audible gust at start")
		s.pressure(true,1.,false,windy)
		s.tick(1.,false)
		expect(s.drums.get_sync_stream_volume(1)>-10 and not s.previous.playing,"No drums or crossfade leaked")
		if windy:
			expect(is_equal_approx(s.drums.get_sync_stream_volume(2),-12.5),"Boss overpowering gust")
			s.tick(2.5,true)
			expect(s.drums.get_sync_stream_volume(2)<-58,"Gust still playing in pause")
			s.pressure(false,1.,false,true)
			s.tick(1.,false)
			expect(is_equal_approx(s.drums.get_sync_stream_volume(2),-10.),"Gust did not recover")
			s.settings(false,false)
			s.tick(1.,false)
			s.settings(true,false)
			expect(s.drums.get_sync_stream_volume(2)<-58,"Gust leaked across mute")
			s.tick(1.,false)
		s.pressure(false,.2,true,windy)
		s.tick(3.,false)
		if windy: expect(s.drums.get_sync_stream_volume(2)<-58,"Gust masked fanfare")
		expect(s.drums.get_sync_stream_volume(1)<-58,"End sting masked")
	s.track("banner")
	await press("settings")
	await icons()
	await press("effects_3")
	await press("tune_4")
	expect(g.profile.song_level==4 and g.profile.sfx_level==3,"Separate levels")
	await record("levels")
	await press("music")
	await press("sound")
	await press("motion")
	await press("full")
	expect(not s.air.playing and not s.callout.playing and not s.music.playing and not s.previous.playing,"Mute left sound playing")
	await icons()
	await record("silent")
	await press("close")
	await leave()
	await enter()
	s=g.sound
	expect(not s.sfx_on and not s.music_on and g.profile.sfx_level==3 and g.profile.song_level==4,"Settings did not persist")
	await press("settings")
	await press("music")
	await press("effects_2")
	expect(s.sfx_on and s.music_on and s.sound_db==-13 and s.song_db==-4,"Unmute levels lost")
	await press("close")
	await press("start")
	await press("pause")
	await press("settings")
	await press("tune_1")
	await press("close")
	await leave()
	await enter()
	expect(g.screen=="pause" and g.profile.song_level==1,"Paused level lost")
	await record("ensemble")
	await capture()
	await leave()
	print("Ensemble checks=",checks," errors=",errors)
	quit(int(errors>0))
