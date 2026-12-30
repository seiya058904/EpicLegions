extends RefCounted
## All cloth, birds, mechanisms and wind use the same world seconds. No free-running tweens.
const MAP:=preload("res://art/land/airmap.png")
const Clouds:=preload("res://game/clouds.gd")
const MOTION:=preload("res://art/land/skyline.png")
const VANES:=[Vector2i(87,86),Vector2i(379,72),Vector2i(247,72)]
const LIGHT:=Color("fffbe0")
const SUN:=Color("ffc646")
const SAPPHIRE:=Color("63bbff")
const ROSE:=Color("ffc5cf")
const COLD:=Color("8adfed")
const FORK:=[-21,-5,7,-11,-20,5,1,-28,3,-4,-13,-14,-6]
const WATER:=[Vector3i(86,79,14),Vector3i(159,103,17),Vector3i(214,80,13),
	Vector3i(253,80,13),Vector3i(304,103,17),Vector3i(380,79,14)]
const PYRES:=[Vector2i(100,117),Vector2i(149,133),Vector2i(331,133),Vector2i(380,117)]
const LAMPS:=[Vector2i(95,61),Vector2i(132,67),Vector2i(175,53),
	Vector2i(316,46),Vector2i(349,64),Vector2i(403,62)]
const SPARKS:=[LIGHT,SUN,ROSE,ROSE,SUN,COLD,Color("ff8a31"),LIGHT]

static func sprite(c: Node2D,x: int,y: int,u: int,v: int,w: int,h: int,tint:=Color.WHITE):
	c.draw_texture_rect_region(MOTION,Rect2(x,y,w,h),Rect2(u,v,w,h),tint)

static func gleam(c: Node2D,x: int,y: int,col: Color,t: float):
	var n:=roundi(cos(t)*3)
	if n<=0: return
	c.draw_rect(Rect2(x-n,y,1+2*n,1),col)
	c.draw_rect(Rect2(x,y-n,1,1+2*n),col)
	c.draw_rect(Rect2(x,y,1,1),LIGHT)

static func behind(c: Node2D,i: int,t: float,pan: float,calm: bool):
	if i!=5: return
	var age:=fposmod(t+1.91,8.6)
	if age>.62: return
	# A single winding sheet of light stays behind the belfry.
	var energy: float=1.-smoothstep(.13,.62,age)
	if not calm: c.draw_rect(Rect2(0,0,480,136),Color(COLD,energy*.18))
	var n:=floori((t+1.91)/8.6)
	var x:=(177 if n%2==0 else 292)-roundi(pan*4)
	var start:=Vector2(x,5)
	for j in 13:
		var delta:=-1 if n%2==1 else 1
		var end:=Vector2(start.x+delta*FORK[j],start.y+7+(j*3)%5)
		c.draw_line(start,end,Color(COLD,energy*.37),5)
		c.draw_line(start,end,Color(LIGHT,energy*(.26 if calm else .85)))
		if j in [4,8]:
			var branch:=end
			for k in 4:
				var tip:=branch+Vector2(delta*(7+(k*7)%8),6)
				c.draw_line(branch,tip,Color(COLD,energy*.5))
				branch=tip
		start=end

static func distant(c: Node2D,i: int,t: float,pan: float,calm: bool):
	var u:=roundi(pan*4.)
	match i:
		0:
			for j in 4:
				var xx: int=[78,111,313,355][j]+roundi(17*sin(t*.21+j))
				var yy: int=[26,66,54,24][j]+roundi(8*sin(t*.56+j))
				sprite(c,xx-u,yy,640+36*j,200,36,56,Color("edfbffff"))
			var f:=posmod(floori(t*6),8)
			var x:=232+roundi(46*sin(t*.18))-u
			var y:=70+roundi(7*cos(t*.72))
			sprite(c,x-40,y-39,f*80,200,80,88)
		1:
			for j in VANES.size():
				var f:=posmod(floori(t*(13.6-j*2.1))+j*7,24)
				var at: Vector2i=VANES[j]
				if j<2: sprite(c,at.x-u-20,at.y-20,f*40,160,40,40)
				else: sprite(c,at.x-u-40,at.y-40,(f%12)*80,(f/12)*80,80,80)
		2:
			gleam(c,237-u,73,LIGHT,t*3.2)
			for s in [-1,1]: gleam(c,240-u+s*64,66,SUN,t*2.6+s*2.)
		3:
			var x:=posmod(floori(t*27)+178,673)-99
			var y:=52+roundi(9*sin(t*.78))
			for j in 4:
				var offset:=posmod((j*41-x)*-1,673)-72
				var frame:=posmod(floori(t*11)+j*4,12)
				sprite(c,offset-u,33+roundi(7*sin(t*.8+j))+j%2*13,frame*40,344,40,28)
			sprite(c,x-u,y-27,posmod(floori(t*8.3),12)*80,288,80,56)
		4:
			var f:=posmod(floori(t*8.6),12)
			sprite(c,87-u,80,f%6*144,372+(f/6)*48,144,48)
			gleam(c,240-u,40,LIGHT,t*3.5)
			for j in 2:
				gleam(c,130-u+220*j,66,SUN,t*2.4+j*3.)
		5:
			var glint:=posmod(floori(t*7.4),16)
			sprite(c,216-u,78,glint*48,468,48,40)
			for j in 6:
				var f:=posmod(floori(t*16.)+j*3,12)
				var x:=posmod(floori(t*41)+j*47+75,688)-55
				sprite(c,x-u,32+(j%3)*14+roundi(5*cos(t*1.7+j*5)),480+f*40,344,40,28)
			for j in LAMPS.size():
				var at: Vector2i=LAMPS[j]
				gleam(c,at.x-u,at.y,SUN,t*2.1+j*1.5)
		6:
			gleam(c,240-u,92,SUN,t*3.6)
			for j in 9:
				var x:=240+roundi(47*cos(j*.73+t*.09))
				var y:=74+roundi(47*sin(j*.73+t*.09))
				c.draw_rect(Rect2(x,y,2,1),Color(SUN,.5))
		7:
			for j in WATER.size():
				var a: Vector3i=WATER[j]
				for k in range(8):
					var y:=posmod(floori(t*(29+j))+k*11+j*8,65)
					var x:=a.x-u+2+posmod(k*3+j*2,a.z-5)
					c.draw_rect(Rect2(x,a.y+y,1,4+(k+j)%9),Color(LIGHT,.8 if k%3==2 else .48))
			var y:=34+roundi(3*sin(t*1.6))
			sprite(c,164-u,y,0,508,152,62)
			gleam(c,235-u,y+22,LIGHT,t*4.8)
			for s in [-1,1]: gleam(c,240-u+s*40,y+28,ROSE,t*2.8+s*2.)

static func middle(c: Node2D,i: int,t: float,pan: float):
	var u:=roundi(pan*8)
	if i==6:
		for j in PYRES.size():
			var at: Vector2i=PYRES[j]
			sprite(c,at.x-u-16,at.y-40,posmod(floori(t*10)+3*j,8)*32+160,508,32,42)
	elif i==2:
		for s in [-1,1]: gleam(c,240+s*132-u,139,SUN,3.1*t+s*2.)

static func details(c: Node2D,i: int,t: float,calm: bool):
	var tint: Color=SPARKS[i]
	for j in range(10 if calm else 22):
		var x:=posmod(j*139+floori(t*(13+j%4*7)),525)-22
		var y:=posmod(j*97+floori(t*(15+j%3*5)),155)+22
		match i:
			3:
				x+=roundi(sin(j+t*3.)*8.)
				var size:=2+roundi(cos(t*6.+j))
				c.draw_rect(Rect2(x,y,size,1),ROSE)
				c.draw_rect(Rect2(x+1,y-1,1,1),LIGHT)
			5:
				y=posmod(j*177+roundi(t*130),175)+16
				c.draw_line(Vector2(x,y),Vector2(x-2,y+6),Color(COLD,.35))
			6:
				c.draw_rect(Rect2(x,198-y,1,2),SUN if j%2 else tint)
			2,4,7:
				if j%3==0: gleam(c,(j*97+34)%480,39+j*7%98,tint,j*3+t*3.2)
			_:
				c.draw_rect(Rect2(x,y,j%4+1,1),Color(tint,.7))

static func emblem(c: Node2D,x: int,y: int,i: int,t: float,team: int,damage: int):
	if damage>=2: return
	var center:=x+(38 if team==0 else 41)
	var u:=center
	match i:
		0:
			if team==1:
				var py:=y+94
				for k in [-1,0,1]: gleam(c,center+10*k,py,SUN,t*2.2+k*2.)
			else:
				for v in [-1,1]:
					gleam(c,center+28*v,y+66,LIGHT,t*4.2+v)
		1:
			if team==0:
				var f:=posmod(floori(t*14),24)
				sprite(c,center-20,y+66,f*40,160,40,40)
			else: gleam(c,center,y+101,SUN,t*3.)
		2:
			if team==1: gleam(c,center,y+57,LIGHT,t*3.1)
			else:
				for v in [-1,1]: gleam(c,center+v*26,y+92,LIGHT,t*2.7+v*2)
		3:
			for j in 6:
				var phase:=fposmod(t*.63+j*.36,1.)
				var px:=center+roundi(7*sin(t*3+j))+25*(1 if j%2 else -1)
				c.draw_rect(Rect2(px,y+88+roundi(phase*36),2,2),ROSE)
		4:
			if team==1:
				var phase:=sin(t*4.)
				gleam(c,center+roundi(phase*9),y+96+roundi(phase*9),LIGHT,t*4.5)
			else: gleam(c,center+8,y+82,SUN,t*2.45)
		5:
			if team==1:
				gleam(c,center,y+94,LIGHT,t*4.)
			else: gleam(c,center-6,y+92,SUN,t*3.)
		6:
			if team==1:
				for k in 5:
					var a:=fposmod(.79*t+.2*k,1.)
					var dx:=roundi(sin(k*8+a*3.)*10)
					c.draw_rect(Rect2(center+dx,y+86-roundi(22*a),1,2),SUN if k%2 else LIGHT)
			else: gleam(c,center-4,y+82,LIGHT,t*2.7)
		7:
			for k in 8:
				var xx: int=28+3*((k/2)%2)+17*(k%2)
				if team==1: xx=79-xx
				c.draw_rect(Rect2(x+xx,y+86+posmod(k*37+floori(t*24),22),1,3),LIGHT)
			u=center-2 if team==0 else center+2
			gleam(c,u,y+73,LIGHT,t*2.5)
	# Team flags are on the game layer, leaving each regional roof free to break.


static func chart(c: Node2D,t: float,motion: bool):
	c.draw_texture_rect_region(MAP,Rect2(0,0,480,188),Rect2(0,0,480,188))
	# Float in and out of the foreground cloud bank, behind all hit targets.
	var x:=posmod(136+roundi(t*32),556)-38 if motion else 151
	var y:=152+roundi(4.*sin(t*2.5)-3.*cos(t*.84)) if motion else 151
	var f:=posmod(floori(t*12),8) if motion else 2
	if motion:
		for j in 15:
			var u:=posmod(j*79+roundi(18*t),480)
			var v:=39+posmod(j*41,109)
			var w:=sin(t*3.2+j*11.)
			if w>.76: gleam(c,u,v,LIGHT,t*4.6+j*11)
			else: c.draw_rect(Rect2(u,v,4+j%6,1),Color(LIGHT,.54))
		for j in 6:
			var k:=fposmod(t*2.1+j*.215,1.)
			c.draw_rect(Rect2(x-19-roundi(32*k),y+6+j%3*3,5-j%4,1),Color(LIGHT,1.-k))
	c.draw_texture_rect_region(MAP,Rect2(x-28,y-20,56,40),Rect2(56*f,250,56,40))

static func wind(c: Node2D,b,calm: bool):
	if calm: return
	var age: float=b.elapsed-b.gust+Clouds.INTERVAL
	var fade:=smoothstep(0.,.35,age)*smoothstep(0.,.5,Clouds.DURATION-age)
	if age<2.05:
		for j in 4:
			var f:=posmod(floori(age*15)+j*3,8)
			var flight:=age-j*.105
			var u:=roundi(-24+flight*305)
			var v:=roundi(111+8.*sin(flight*5.)-6.*j+4.*cos(j*7.+age*3.))
			c.draw_texture_rect_region(MAP,Rect2(u,v,22,18),Rect2(148+f*24,318,22,18))
			c.draw_rect(Rect2(u-4,v+12,5,1),Color(LIGHT,.84))
			c.draw_rect(Rect2(u-10,v+13,4,1),Color(COLD,.77))
	for j in 5:
		var sec:=fposmod(age*.49+j*.37,1.)
		var x: int=-61+roundi(565*sec)
		var y: int=70+posmod(j*53,103)+roundi(5.*sin(age*5+j))
		var f:=posmod(floori(age*13)+5*j,12)
		c.draw_texture_rect_region(MAP,Rect2(x,y,64,24),Rect2(f%7*64,348+f/7*26,64,24),Color(Color.WHITE,fade*.74))
