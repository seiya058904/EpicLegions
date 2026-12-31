extends RefCounted
## All coordinates are on the same 480 x 270 world grid as the actors.
## Sheets have a 16 px margin for parallax and integer camera shake.

const Court=preload("res://game/court_draw.gd")
const Fall=preload("res://game/fall.gd")
const Rail=preload("res://game/rail_draw.gd")
const Sea=preload("res://game/sea_draw.gd")
const FIELDS := [
	preload("res://art/land/field_0.png"),
	preload("res://art/land/field_1.png"),
	preload("res://art/land/field_2.png"),
	preload("res://art/land/field_3.png"),
	preload("res://art/land/field_4.png"),
	preload("res://art/land/field_5.png"),
	preload("res://art/land/field_6.png"),
	preload("res://art/land/field_7.png"),
	preload("res://art/land/field_8.png"),
	preload("res://art/land/field_9.png"),
	preload("res://art/land/field_10.png"),
	preload("res://art/land/field_11.png"),
	preload("res://art/land/field_12.png"),
	preload("res://art/land/field_13.png"),
	preload("res://art/land/field_14.png"),
	preload("res://art/land/field_15.png"),
	preload("res://art/land/field_16.png"),
	preload("res://art/land/field_17.png"),
	preload("res://art/land/field_18.png"),
	preload("res://art/land/field_19.png"),
	preload("res://art/land/field_20.png"),
	preload("res://art/land/field_21.png"),
	preload("res://art/land/field_22.png"),
	preload("res://art/land/field_23.png"),
	preload("res://art/land/field_24.png"),
	preload("res://art/land/field_25.png"),
	preload("res://art/land/field_26.png"),
	preload("res://art/land/field_27.png"),
	preload("res://art/land/field_28.png"),
	preload("res://art/land/field_29.png"),
	preload("res://art/land/field_30.png"),
	preload("res://art/land/field_31.png"),
]
const BORDERS=preload("res://art/land/borders.png")
# Haze is drawn between strips, never over characters or projectiles.
const AIR:=[
	Color("fff3c6"),Color("ffd099"),Color("ff9962"),Color("93c6ec"),
	Color("ffcddd"),Color("71a0e0"),Color("ff8a52"),Color("e26286"),
	Color("ceffff"),Color("ffdbc7"),Color("ffffbb"),Color("ffcb84"),
	Color("50b7e8"),Color("da8aa2"),Color("b2e8ff"),Color("fe956d"),
	Color("badeff"),Color("ffdb99"),Color("97eeea"),Color("ffc383"),
	Color("ecddff"),Color("ff7635"),Color("3ad3cc"),Color("e2b3fb"),
	Color("c8edff"),Color("fdf2ab"),Color("ffdaef"),Color("ffd5b8"),
	Color("e579a4"),Color("70b1da"),Color("ff7430"),Color("fff4bb")
]
const FORTS := preload("res://art/land/forts.png")
const KEEPS := preload("res://art/land/keeps.png")
const SUN_X := [292,186,284,308,181,317,334,240,249,164,326,192,246,290,274,163,302,175,277,338,184,263,251,302,345,122,240,326,310,227,240,240]
const SUN_Y := [51,69,79,63,57,56,68,59,54,70,60,56,88,55,51,75,52,57,52,57,51,81,42,68,60,52,76,65,57,62,74,72]
const TINT := [
	Color.WHITE, Color("fff2dd"), Color("ffcabf"), Color("c8dcf2"),
	Color("efe6ff"), Color("9badf1"), Color("ffbaa8"), Color("f8a7b9"),
	Color.WHITE,Color("fff2f0"),Color("fffadc"),Color("ffeaaf"),
	Color("afa4ed"),Color("e4adeb"),Color("c4e6ff"),Color("ffcfcd"),
	Color.WHITE,Color("ffd5b2"),Color("e3fff1"),Color("ffe2c8"),
	Color("e8efff"),Color("ffb394"),Color("98d7fa"),Color("e6cbff"),
	Color("deffff"),Color("ffe8ad"),Color("e8d3fb"),Color("ffdbd6"),
	Color("e5b0f2"),Color("a7cafa"),Color("ffaf77"),Color("ffedcc"),
]
const NIGHT := [0.08, 0.12, 0.65, 0.58, 0.50, 0.91, 0.68, 0.90, .07, .16, .13, .19, .86, .87, .73, .60, .08,.30,.09,.18,.10,.88,.64,.82,.09,.13,.38,.26,.78,.81,.67,.12]
const SPARKS := [
	Color("fff7bc"), Color("ffe77e"), Color("ff7b38"), Color("dceeff"),
	Color("fff5ff"), Color("a2ffed"), Color("ffa43d"), Color("ff7244"),
]
# Owned by the battle presentation. A paused frame must never mutate it.
var impact := [0.0, 0.0]
var collapse := [-1.0,-1.0]
var calm:=false
var broken_from := [2,2]


func paint(canvas: Node2D, stage: int, time: float, pan: float, left_hp: float, right_hp: float,local_only:=false) -> void:
	var field: Texture2D = FIELDS[stage]
	var drift := roundi(pan * 8.0)
	_strip(canvas, field, -16, 0, 0, 132)
	var clouds := roundi(time * (6.0 if stage == 3 else 3.0) - pan * 2.0 - 16.0) % 512
	if clouds < 480:
		_strip(canvas, field, clouds, 6, 132, 125)
	if clouds > 0:
		_strip(canvas, field, clouds - 512, 6, 132, 125)
	if stage>=24: Court.behind(canvas,stage-24,time,pan,calm)
	elif stage>=8 and stage<16: Sea.sky(canvas,stage-8,time)
	_strip(canvas, field, -16 - roundi(pan * 4.0), 0, 257, 158)
	if stage>=24: Court.distant(canvas,stage-24,time,pan,calm)
	elif stage>=16: Rail.distant(canvas,stage-16,time,pan,local_only)
	elif stage>=8: Sea.distant(canvas,stage,time,pan)
	else: _sky_light(canvas, stage, time)
	var haze: Color=AIR[stage]
	haze.a=.29-.12*NIGHT[stage]
	canvas.draw_texture_rect_region(BORDERS,Rect2(-5,14,490,128),Rect2(300,0,480,128),haze)
	_strip(canvas, field, -16 - drift, 74, 415, 94)
	if stage>=24: Court.middle(canvas,stage-24,time,pan)
	if stage < 2:
		# The hub is anchored to the mill on the middle strip.
		var step := int(time * (9.0 if stage == 0 else 12.0)) % 24
		var hub_x := 273 if stage == 0 else 124
		_sprite(canvas, hub_x - drift - 20, 90, (step % 12) * 40,
			368 + stage * 80 + (40 if step >= 12 else 0), 40, 40)
	if stage < 3:
		_birds(canvas, time, stage)
	if stage < 8 and stage != 2 and stage != 3:
		for i in 7:
			var t := time * 1.55 + i * 4.7
			var x := 193 + (i * 57) % 100 - drift
			var glint := Color("ffde88") if stage >= 6 else Color("feffff")
			glint.a = 0.32 + 0.30 * sin(t)
			canvas.draw_rect(Rect2(x, 132 + (i * 13) % 7, 4 + roundi(2.0 * sin(t)), 1), glint)
	haze.a=.22 if stage>=8 else .11
	canvas.draw_texture_rect_region(BORDERS,Rect2(-5,33,490,119),Rect2(300,0,480,128),haze)
	_strip(canvas, field, -16, 138, 509, 80)
	if stage>=24: Court.details(canvas,stage-24,time,calm)
	elif stage>=16: Rail.details(canvas,stage-16,time,pan)
	elif stage>=8: Sea.details(canvas,stage,time,pan)
	else: _weather(canvas, stage, time)
	_light_path(canvas,stage,time,drift)
	castle(canvas, stage, time, 1, left_hp)
	castle(canvas, stage, time, -1, right_hp)
	if left_hp>=0 and right_hp>=0:
		for side in 2:
			var shift:=roundi(pan*10.)+roundi(1.6*sin(time*.8+side))
			var edge: int=-16 if not side else 384
			canvas.draw_texture_rect_region(BORDERS,Rect2(edge-shift,-6,112,72),
				Rect2(300+224*(stage%3)+112*side,400+72*(stage/3),112,72))


func _light_path(c: Node2D,k: int,t: float,drift: int):
	var tint: Color=AIR[k]
	var night: float=NIGHT[k]
	var sx: int=SUN_X[k]
	var pulse:=sin(t*.32+k)
	# Broad pools separate the bright ridge from the ground plane. Windows
	# break the beam into columns on the greenhouse and the cloud stages.
	var beam_x:=sx-54-drift+roundi(10*pulse)
	tint.a=.66+pulse*.19
	c.draw_texture_rect_region(BORDERS,Rect2(beam_x,54,111,96),Rect2(300+116*(k%6),192,111,96),tint)
	var shade:=Color("24183f")
	shade.a=.38-.19*night
	c.draw_texture_rect_region(BORDERS,Rect2(-4,143,488,63),Rect2(300,0,480,128),shade)
	var shadow:=Color("231537",.24+night*.15)
	for side in 2:
		var end:=side*480
		var s:=1-2*side
		# Splayed stone courses in the shadow cast by each gate.
		c.draw_texture_rect_region(BORDERS,Rect2(54 if not side else 311,165,s*115,40),Rect2(300,132,64,48),shadow)
		c.draw_rect(Rect2(end+6*s if side==0 else end-86,180,80,2),Color("23173c36"))
		if k in [3,5,8,13,14,18,22,26,29,31]:
			for j in 4:
				var wave:=sin(t*2.7+j*1.4+k)
				var x:=end+s*(81+((j*113+k*23)%87))
				tint.a=.28+.22*wave
				c.draw_rect(Rect2(x,163+j*8,7+roundi(5*wave),1),tint)


func _sky_light(c: Node2D, stage: int, time: float):
	var sx: int = SUN_X[stage]
	var sy: int = SUN_Y[stage]
	if stage < 3:
		# Three stepped shafts of sunlight, occluded by the near treeline and the road.
		for i in 3:
			var a := sin(time*.27+i*.9)
			var end := sx-90+i*78+roundi(a*18)
			var k := 16 if i==1 else 9
			var shape := PackedVector2Array([Vector2(sx-3,sy),Vector2(sx+3,sy),
				Vector2(end+k,136),Vector2(end-k,136)])
			c.draw_colored_polygon(shape,Color(1.0,.94,.64,.088+a*.033))
	elif stage==4 or stage==5:
		var phase := fposmod(time+stage*3.6,12.2)
		if phase<1.05:
			for i in 13:
				var v := phase-.018*i
				if v<=0.0: continue
				c.draw_rect(Rect2(383-roundi(v*190),25+roundi(v*56),4,1),
					Color(.75,1.0,1.0,(1.0-i/13.0)*(1-smoothstep(.66,1.0,v))))
	elif stage==7:
		for i in 9:
			var a := i*2.4 + time*.34
			var x := roundi(cos(a)*27)
			var y := roundi(sin(a)*27)
			c.draw_rect(Rect2(sx+x-1,sy+y,3,1), Color(1,.75,.28,.6+.4*sin(time*3+i)))


func _strip(canvas: Node2D, tex: Texture2D, x: int, y: int, sy: int, h: int) -> void:
	canvas.draw_texture_rect_region(tex, Rect2(x, y, 512, h), Rect2(0, sy, 512, h))


func _sprite(canvas: Node2D, x: int, y: int, sx: int, sy: int, w: int, h: int, tint := Color.WHITE) -> void:
	canvas.draw_texture_rect_region(FORTS, Rect2(x, y, w, h), Rect2(sx, sy, w, h), tint)


func castle(canvas: Node2D, stage: int, time: float, side: int, hp: float) -> void:
	if hp < 0.0:
		return
	var team := 0 if side == 1 else 1
	var hit := clampf(impact[team], 0.0, 1.0)
	var damage := damage_state(hp)
	var x := team * 400 - side * roundi(hit * (1.5 + 0.8 * cos(time * 78.0)))
	var y := roundi(hit * sin(82.0 * time))
	var sy := team * 184
	var tint: Color = TINT[stage]
	var shade := (sin(time * 0.43 + team * 2.1) + 1.0) * 0.034
	tint = tint.lerp(Color.WHITE, .32 if team==1 else .16).darkened(shade)
	canvas.draw_rect(Rect2(0 if team == 0 else 404, 177, 76, 5), Color("28193255"))
	canvas.draw_rect(Rect2(0 if team == 0 else 411, 182, 69, 2), Color("28193227"))
	var offset := team * 320 + 80 * damage + (stage/12)*640
	if damage==3:
		var age: float=collapse[team]
		if age>=0 and age<.98:
			Fall.split(canvas,x,y,stage,team,broken_from[team],tint,age)
			Fall.fissure(canvas,x,y,team,age,calm)
		if age<0 or age>.25:
			var reveal:=1.0 if age<0 else smoothstep(.25,.64,age)
			var cut:=roundi(64*(1-reveal))
			canvas.draw_texture_rect_region(KEEPS,Rect2(x,y+118+cut,80,66-cut),Rect2(offset,(stage%12)*184+118,80,66-cut),tint)
		if age<0 or age>=.91: Fall.keystone(canvas,stage,team,age)
		Fall.embers(canvas,team,age)
		return
	canvas.draw_texture_rect_region(KEEPS,Rect2(x,y,80,184),Rect2(offset,(stage%12)*184,80,184),tint)

	var warm := clampf(NIGHT[stage] + sin(time * 5.7 + team * 1.7) * 0.08, 0.0, 1.0)
	if stage>=24: Court.emblem(canvas,x,y,stage-24,time,team,damage)
	elif team==1 and stage>=16: Rail.emblem(canvas,x,y,stage-16,time,damage)
	elif team==1 and stage>=8: Sea.landmark(canvas,x,y,stage,time,damage)
	elif team==1: _landmark(canvas,x,y,stage,time,damage,warm)
	else: _sprite(canvas, x, y + 119, 432, sy + 119, 80, 65, Color(1,1,1,warm))
	# The portcullis throws broken bands of light onto the lane.
	var floor_light:=Color("ffb14c")
	floor_light.a=.38+warm*.44+.08*sin(9*time+stage)
	var shimmer:=(floori(time*6)+team*3)%8
	canvas.draw_texture_rect_region(BORDERS,Rect2(x-8 if not team else x-22,y+157,110*side,44),
		Rect2(300+shimmer%4*110,310+shimmer/4*44,110,44),floor_light)
	if damage>0:
		_siege(canvas,x,y,side,damage,time)
	if hit > 0.0:
		# Only sample the arch. The top of this atlas column holds flag frames.
		_sprite(canvas, x, y + 136, 320, sy + 136, 80, 48, Color(1, 1, 1, hit))
	# The pennant is lost with the upper timbers.
	if side == 1:
		var flag := int(time * 13.0) % 12
		_sprite(canvas, x + 39, y + 58, 320 + flag % 6 * 30, 16 if flag >= 6 else 0,
			9 if damage==2 else 30, 16, tint)
	for j in 2:
		var px := 26 if j == 0 else 68
		px = x + (px if side == 1 else 79 - px)
		var frame := (int(time * 12.0) + j * 5 + team * 3) % 12
		var glow := 0.74 + 0.16 * sin(time * 15.0 + j * 7.0)
		_sprite(canvas, px - 7, 133 + y, 320 + frame * 14, sy + 33, 14, 20)
		_sprite(canvas, px - 16, 132 + y, 400, 54, 32, 32, Color(1, 1, 1, glow))


func _siege(c: Node2D,x: int,y: int,side: int,damage: int,t: float):
	for i in damage:
		var px:=x+(0 if side==1 else 79)+side*(65 if i==0 else 18)
		var py:=y+(126 if i==0 else 147)
		var phase:=t*7.1+i*2.35
		var frame:=posmod(floori(phase*2),12)
		_sprite(c,px-7,py-16,320+frame*14,33 if side>0 else 217,14,20)
		_sprite(c,px-16,py-20,400,54,32,32,Color(1,.53,.22,.68+.19*sin(phase)))
		for j in 4:
			var age:=fposmod(.133*phase+.27*j,1.)
			var dx:=roundi(age*age*13+sin(phase*.35+j)*3)
			var dy:=roundi(age*32+4)
			c.draw_rect(Rect2(px-side*dx,py-dy,2 if age<.19 else 1,2),Color(1,.67,.2,1.-age))


func damage_state(hp: float) -> int:
	return 0 if hp>.65 else (1 if hp>.32 else (2 if hp>0 else 3))




func _landmark(c: Node2D,x: int,y: int,stage: int,time: float,damage: int,warm: float):
	var shift := roundi(sin(time*2.8)*3)
	var gold := Color("ffc04e")
	var edge := Color("291931")
	var pulse := Color(1,1,1,.38+.4*warm)
	var center := x+41
	if damage==2: return
	match stage:
		0:
			var phase := fposmod(time*.55,1.0)
			if phase<.28:
				var py := y+53+roundi(phase*64)
				c.draw_rect(Rect2(center+2,py,6,1),Color("fff6c7"))
		1,4:
			_sprite(c, center-16, y+84,400,54,32,32,pulse)
		2:
			for i in [9,73]: _sprite(c,x+i-16,y+94,400,54,32,32,pulse)
		3:
			c.draw_line(Vector2(center,y+80),Vector2(center+shift,y+90),edge,2)
			var px := center+shift
			for j in range(9):
				var w := 3+int(j*.4)+int(j>=7)*2
				c.draw_rect(Rect2(px-w-1,y+86+j,w*2+3,3),edge)
				c.draw_rect(Rect2(px-w,y+86+j,w*2+1,2),gold if j==8 else Color("da7130"))
				c.draw_rect(Rect2(px-w+2,y+86+j,2,2),Color("ffe48c"))
			c.draw_rect(Rect2(px-2,y+98,5,3),edge)
			c.draw_rect(Rect2(px-1,y+98,3,2),gold)
		5:
			var a := time*1.27
			var px := center-roundi(34*cos(a))
			var py := y+75+roundi(8*sin(a)-11*cos(a))
			c.draw_rect(Rect2(px-2,py-2,5,5),edge)
			c.draw_rect(Rect2(px-1,py-1,3,3),gold)
			c.draw_rect(Rect2(px-1,py-1,2,1),Color("fffda9"))
			_sprite(c,center-26,y+45,400,54,32,32,pulse)
		6:
			_sprite(c,center-16,y+90,400,54,32,32,pulse)
			for i in 7:
				var sign_x := 1 if i%2==0 else -1
				var t := fposmod(time*.94+i*.32,1.0)
				c.draw_rect(Rect2(center+sign_x*(28 if t<.38 else 32),y+121+roundi(38*t),1,3),gold)
		7:
			_sprite(c,center-16,y+84,400,54,32,32,pulse)
			for i: int in [-1,1]:
				var px := center+i*29
				var py := y+61+shift*i
				c.draw_colored_polygon(PackedVector2Array([Vector2(px,py-14),Vector2(px+4,py),
					Vector2(px,py+10),Vector2(px-4,py)]),edge)
				c.draw_rect(Rect2(px-1,py-2,3,6),Color("fe6237"))
				c.draw_rect(Rect2(px,py-1,1,3),gold)


func _birds(canvas: Node2D, time: float, stage: int) -> void:
	var flight := roundi(time * 14.0 + 143.0 * stage + 165.0) % 660 - 20
	for i in 5:
		var x := flight - i * 10
		var y := 45 + absi(2 - i) * 4 + roundi(7.0 * sin(time * 0.8 + i * 0.35))
		var wing := roundi(cos(10.0 * time + i * 2.7))
		var col := Color("36426bba")
		canvas.draw_rect(Rect2(x - 2, y - wing, 2, 1), col)
		canvas.draw_rect(Rect2(x, y, 1, 1), col)
		canvas.draw_rect(Rect2(x + 1, y - wing, 2, 1), col)


func _weather(canvas: Node2D, stage: int, time: float) -> void:
	# Analytic trajectories: no retained particles or per-frame spawn queue.
	var count := 63 if stage == 3 else (42 if stage == 4 else 18)
	for i in count:
		var x := i * 187 + (i * i * 31) % 91
		var y := i * 49 + (i * i * 61) % 77
		var t := time + i * 4.2
		var c: Color = SPARKS[stage]
		match stage:
			0, 1, 2:
				x += roundi(time * (10 + i % 7))
				y = 76 + (y + int(time * 7.0)) % 85 + roundi(sin(t) * 5.0)
				c.a = 0.52 + 0.32 * sin(t * 2.0)
			3:
				x -= int(time * 54.0)
				y = (y + int(time * 169.0)) % 193
				c.a = 0.41
				canvas.draw_line(Vector2(posmod(x, 484), y), Vector2(posmod(x, 484) - 2, y + 5), c)
				continue
			4:
				x += roundi(time * 8.0 + sin(t) * 4.0)
				y = (y + int(time * (14 + i % 8))) % 192
				c.a = 0.56 + sin(t) * 0.25
			5:
				x += roundi(cos(t * 0.6) * 7.0)
				y = 34 + y % 126 + roundi(sin(t) * 4.0)
				c.a = 0.5 + sin(t * 2.0) * 0.5
			_:
				x += roundi(time * 7.0 + sin(t) * 5.0)
				y = 158 - (y + int(time * (15 + i % 7))) % 125
				c.a = 0.63 + sin(t * 2.0) * 0.3
		canvas.draw_rect(Rect2(posmod(x, 484) - 2, y, 2 if i % 4 == 1 else 1, 1), c)


func foreground(canvas: Node2D, stage: int, time: float, pan: float) -> void:
	_strip(canvas, FIELDS[stage], -16 - roundi(pan * 12.0), 185, 589, 95)
	for team in 2:
		var dx:=roundi(pan*13.)+5
		canvas.draw_texture_rect_region(BORDERS,Rect2(team*364-15-dx,179,148,32),
			Rect2(team*148,stage*32,148,32))
	if stage == 3:
		for i in 7:
			var t := fposmod(time * 1.8 + i * 0.71, 1.0)
			var r := roundi(4.0 * t)
			canvas.draw_rect(Rect2(54 + 57 * i - r, 163 + (i * 43) % 29, 2 * r + 1, 1),
				Color(0.8, 0.91, 0.97, (1.0 - t) * 0.52))
