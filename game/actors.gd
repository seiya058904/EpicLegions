extends RefCounted
## Atlas coordinates are shared with tools/units.py.
## 48 base poses per side plus the archer’s two 20-frame high shots.

const ATLAS: Texture2D = preload("res://art/units/legions.png")
const GUARDIANS: Texture2D = preload("res://art/units/guardians.png")
const G:=preload("res://game/guardians.gd")
const HIGH:=G.High
const DIAL:=preload("res://game/dial.gd")
const REVEL: Texture2D = preload("res://art/units/revel.png")
const SKY: Texture2D = preload("res://art/units/sky.png")
const STEAM: Texture2D = preload("res://art/units/steam.png")
const GROVE: Texture2D = preload("res://art/units/grove.png")
const AMBER: Texture2D = preload("res://art/units/amber.png")
const TIDE: Texture2D = preload("res://art/units/tide.png")
const AUX: Texture2D = preload("res://art/units/auxiliaries.png")
const R = preload("res://game/roster.gd")
const WALK_HZ := R.WALK_HZ
# Heavy fist and light weapon arcs have separate timing. Both cross the
# impact mark on frame 27 at the battle's release phase of 0.42.
const FOLLOW := [27,18,28,19,29,20,30,31,21,32,33]
const TITAN_RETURN := [27, 28, 29, 30, 18, 19, 31, 20, 32, 21, 33]

func _local(kind: int) -> int:
	if R.guardian(kind): return kind-R.TURTLE
	if kind==R.SPROUT: return 6
	return kind%6

func _sheet(kind: int) -> Texture2D:
	if kind<R.PIKE: return ATLAS
	if kind<R.CRAB or kind==R.SPROUT: return AUX
	if R.guardian(kind): return GUARDIANS
	if kind>=R.GONG: return REVEL
	if kind>=R.BANNER: return SKY
	if kind>=R.LAYER: return STEAM
	if kind>=R.FROG: return GROVE
	if kind>=R.SCARAB: return AMBER
	return TIDE

func _cell(kind: int,side: int,frame: int) -> Rect2:
	if kind==R.BOW and frame>=48:
		var slot:=frame-48+(20 if side<0 else 0)
		return Rect2(slot%16*64,1272+(slot/16)*32,64,32)
	var h := 32 if kind<5 else 52
	var row := (frame >> 4) + (3 if side<0 else 0)
	var band := kind*192 if kind<6 else _local(kind)*312
	return Rect2((frame%16)*64,band+row*h,64,h)

func resolve(u,time: float) -> int:
	# Use travelled distance for gait. Walking in place through a slow spell
	# used to advance at the unmodified frame rate; a paused foot now stays put.
	if u.broken_egg: return 38
	if u.state=="egg": return 37+mini(2,int(u.phase*3))
	if u.block>0 and u.kind==R.TITAN and u.state=="attack" and (u.phase<.33 or u.phase>.58):
		return _frame(u.kind,"block",1-u.block,time)
	if u.block>0 and u.state in ["idle","walk","hit"]:
		return _frame(u.kind,"block",1-u.block,time)
	if u.state=="walk" or u.state=="charge":
		var rush: bool=u.kind==R.BOAR and u.state=="charge"
		var stride: float=23.0 if rush else R.SPEED[u.kind]/WALK_HZ[u.kind]
		return (14 if rush else 6)+((floori(u.travel*8.0/stride)+u.id*3)&7)
	var frame:=_frame(u.kind,pose(u),u.phase,time)
	return frame+34 if u.kind==R.BOW and u.state=="attack" and u.raised else frame

func shadow(canvas: Node2D,u,x: int,extent: float,opacity: float,frame: int):
	var source:=_cell(u.kind,u.side,frame)
	source.position.x+=1024
	var length := 12 if R.heavy(u.kind) else 8
	var dest := Rect2(x-32+roundi(extent*.52),roundi(u.floor_y)-1,64,-length)
	canvas.draw_texture_rect_region(_sheet(u.kind),dest,source,Color(.075,.043,.17,opacity))


func pose(u) -> String:
	if u.kind==R.KING and u.state=="attack" and u.charged and u.phase>=.59 and u.phase<=.84:
		return "reprise"
	if u.state=="attack" and u.pulse>0:
		if u.kind==R.ROOK and u.charged and u.phase>=.54: return "stamp"
		if u.kind==R.SMITH and u.charged and u.phase>=.51: return "hammer"
		if u.kind==R.ASTRAL:
			if u.charged and u.phase>=.665: return "constellation"
			if u.phase>=.475: return "starlight"
	return u.state

func paint(canvas: Node2D, kind: int, side: int, x: float, y: float, state: String,
		phase: float, time: float, flash: float = 0.0, rim := Color.WHITE, amount:=0.0, edge:=0, frame: int=-1, tint:=Color.WHITE, heat:=0) -> void:
	if frame<0: frame=_frame(kind,state,clampf(phase,0.0,1.0),time)
	var tex := _sheet(kind)
	var source := _cell(kind,side,frame)
	var dest := Rect2(Vector2(roundi(x)-32,roundi(y)-source.size.y+4),source.size)
	var alpha := 1.0 - smoothstep(0.68, 1.0, phase) if state == "death" else 1.0
	if amount>.04:
		rim.a=amount*alpha
		var mask:=source
		mask.position.x+=1024
		var behind:=dest
		behind.position+=Vector2(edge,-1)
		canvas.draw_texture_rect_region(tex,behind,mask,rim)
	canvas.draw_texture_rect_region(tex, dest, source, Color(tint,alpha))
	if kind==R.MAMMOTH and heat>0 and state!="death":
		var at: Vector2i=DIAL.GAUGE[frame]
		for i in mini(3,heat):
			var h:=i+2
			var px:=roundi(x)+side*(at.x+i*3)-(2 if side<0 else 0)
			var py:=roundi(y)+at.y+1-h
			canvas.draw_rect(Rect2(px,py,2,h),Color("f22e39") if heat==3 else Color("ff993b"))
			canvas.draw_rect(Rect2(px,py,2,1),Color("fff041"))
	if flash > 0.01:
		source.position.x += 1024
		var light := Color(1.0, 0.97, 0.86, minf(0.86, flash * 0.9) * alpha)
		canvas.draw_texture_rect_region(tex, dest, source, light)


func portrait(canvas: Node2D, kind: int, side: int, x: int, y: int) -> void:
	var index := _local(kind)*2+(1 if side<0 else 0)
	var tex:=_sheet(kind)
	canvas.draw_texture_rect_region(tex, Rect2(x-13,y-10,26,20),Rect2(index*26,tex.get_height()-20,26,20))


func _frame(kind: int, state: String, phase: float, time: float) -> int:
	match state:
		"walk":
			return 6 + (floori(time * WALK_HZ[kind] * 8.0) & 7)
		"charge", "run":
			return (14 if kind == 2 else 6) + (floori(time * 23.0) & 7)
		"hammer":
			if phase<.60: return 24+mini(2,int((phase-.51)*3/.09))
			if phase<G.REPRISE: return 14+mini(7,int((phase-.60)*8/.09))
			return 27+mini(6,int((phase-G.REPRISE)*7/.31))
		"starlight", "constellation":
			var hit: float=G.FALL[1] if state=="starlight" else G.FALL[2]
			if phase<hit: return 14+clampi(int((phase-hit+.135)*5/.135),0,4)
			if phase<hit+.092: return 19+mini(2,int((phase-hit)*3/.092))
			return 30+mini(3,int((phase-hit-.092)*4/(1.-hit-.092)))
		"stamp":
			# The tower dashes back up from the opening squash. Contact lands
			# on exactly the same tick as the second pair of columns.
			if phase<HIGH.SECOND:
				var t: float=(phase-.54)/(HIGH.SECOND-.54)
				return [19,28,18,17,26,16,25,26,17][clampi(int(t*9),0,8)]
			var t: float=(phase-HIGH.SECOND)/(1.-HIGH.SECOND)
			return [27,18,28,19,29,20,30,21,31,32,33][mini(10,int(t*11))]
		"reprise":
			return 21-mini(7,int((phase-.59)*8.0/.1)) if phase<G.REPRISE else 14+mini(7,int((phase-G.REPRISE)*8.0/.15))
		"attack", "cast":
			if (kind>=R.LAYER and kind<R.COUNT) or kind>=R.ROOK:
				if phase<.42: return [22,23,14,24,15,25,16,26,17][mini(8,int(phase*9/.42))]
				return [27,18,28,19,29,20,30,21,31,32,33][mini(10,int((phase-.42)*11/.58))]
			if kind==R.SMITH and phase<.42:
				if phase<.32: return 22+mini(4,int(phase*5/.32))
				return 14+mini(7,int((phase-.32)*8/.10))
			if kind==R.MOTH:
				if phase<.35: return 22+mini(4,int(phase*5/.35))
				if phase<.42: return 14+mini(3,int((phase-.35)*4/.07))
				if phase<.78: return [27,28,18,29,19,30,20,21][mini(7,int((phase-.42)*8/.36))]
				return 31+mini(2,int((phase-.78)*3/.22))
			if kind==R.KING and phase>=.33 and phase<.42:
				return 14+mini(7,int((phase-.33)*8.0/.09))
			# The raised sword and the airborne fist connect at battle's 42% mark.
			if kind == 5:
				if phase >= 0.42:
					return TITAN_RETURN[mini(10, int((phase - 0.42) * 11.0 / 0.58))]
				if phase >= 0.35:
					return 14 + mini(3, int((phase - 0.35) * 4.0 / 0.07))
				return 22 + mini(4, int(phase * 5.0 / 0.35))
			if kind<R.TITAN and kind!=R.BOAR:
				# A short motion accent around contact after the weapon has been read.
				var load_time:=.295 if kind==R.GUARD else .265
				if phase<load_time: return 22+mini(4,int(5*phase/load_time))
				if phase<.42: return 14+mini(3,int(4*(phase-load_time)/(.42-load_time)))
				if phase<.485: return 27
				return FOLLOW[1+mini(9,int(10*(phase-.485)/.515))]
			# Long weapons settle into a held silhouette before the thrust.
			# Heavy chambers hang on the impact longer than a light bow.
			if phase < .42:
				var load:=.32 if R.heavy(kind) or kind==R.ENGINE else .275
				if phase<load: return 22+mini(3,int(phase*4./load))
				return 26
			var dwell:=.535 if R.heavy(kind) else .49
			if phase<dwell: return 27
			return 28+mini(5,int((phase-dwell)*6./(1.-dwell)))
		"hit":
			return 34 if phase<.21 else (35 if phase<.61 else 36)
		"block":
			return 37 + mini(2, int(phase * 3.0))
		"death":
			return 40 if phase<.12 else (41 if phase<.27 else (42 if phase<.51 else (43 if phase<.72 else 44)))
		"victory":
			return [45,45,46,46,47,45][posmod(floori((time+kind*.037)*8.),6)]
		_:
			if R.guardian(kind):
				var cadence: float=[3.6,4.3,4.,7.5,4.7,5.3,3.8,6.2,4.6][kind-R.TURTLE]
				return posmod(floori(time*cadence),6)
			if R.soaring(kind): return posmod(floori(time*12),6)
			if kind in [R.PHOENIX,R.MILL,R.BANNER,R.KOI,R.DANCE,R.PLATE,R.PARASOL]: return posmod(floori(time*7.5),6)
			if kind in [R.DRAGON,R.CRAB,R.HARP,R.BELL,R.WHALE,R.HIVE,R.SAND,R.LION]: return posmod(floori(time*6),6)
			if kind == 5:
				return posmod(floori(time * 4.0), 6)
			if fposmod(time, 3.2) > 3.09:
				return 5
			return [0,0,1,2,3,4,4,3,2,1][posmod(floori(time*(5.5+float(kind%5)*.28)),10)]
