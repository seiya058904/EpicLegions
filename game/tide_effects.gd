extends RefCounted
## Short lived arcs use the positions at contact, a chain follows its victim.
const R=preload("res://game/roster.gd")
const INK:=Color("261832")
const EDGE:=Color("8e90ae")
const GOLD:=Color("ffb947")
const IVORY:=Color("fff897")
const BLUE:=Color("41d5fa")
const WHITE:=Color("fffde2")
const NOTE:=Color("ffe060")
var arcs:=[]

func tick(dt: float):
	for i in range(arcs.size()-1,-1,-1):
		arcs[i][2]+=dt
		if arcs[i][2]>.23: arcs.remove_at(i)

func event(f,e):
	match e.type:
		"shell":
			f.play("shell",e.draw_tx,e.ty+1,e.side,.71)
			f.play("parry",e.draw_x+e.side*6,e.y,e.side,.61)
		"pinch": f.play("crack",e.draw_tx,e.ty,-e.side,.7)
		"snag": f.play("parry",e.draw_tx,e.ty,-e.side,.72)
		"expose": f.play("crack",e.draw_tx,e.ty-14,e.side,.78)
		"chorus":
			f.play("splash",e.draw_x,e.y,e.side,.86)
			f.shock(e.draw_x,e.y,Color("85f7ed"),84)
		"arc":
			if arcs.size()<40:
				arcs.append([Vector2(e.draw_x,e.y).round(),Vector2(e.draw_tx,e.ty).round(),-e.value*.034,e.id])
			f.play("zap",e.draw_tx,e.ty,e.side,.74,.034*e.value)
			if e.value==0: f.flare(e.draw_tx,BLUE,.40,55)
		"powder":
			f.play("powder",e.draw_tx,e.ty,e.side,.95)
			f.flare(e.draw_tx,GOLD,.54,54)
			f.shake=maxf(f.shake,1.53)
		"plume":
			f.play("plume" if e.value==2 else "splash",e.draw_tx,e.ty,e.side,.88)
			f.flare(e.draw_tx,BLUE,.41,48)
			if e.value==2:
				f.shake=maxf(f.shake,1.68)
				f.shock(e.draw_tx,e.ty,BLUE,40)

func _chunk(c: Node2D,x: int,y: int,w: int,h: int,color: Color):
	c.draw_rect(Rect2(x,y,w,h),color)

func draw(c: Node2D,quiet: bool):
	for a in arcs:
		var t: float=a[2]
		if t<0: continue
		var start: Vector2=a[0]
		var end: Vector2=a[1]
		var n:=clampi(ceili(start.distance_to(end)/6),2,24)
		var jitter: int=floori(t*23)+int(a[3])
		var p:=start
		var ink:=Color("51e3ff")
		ink.a=(1.0-smoothstep(.08,.23,t))*(.75 if quiet else 1.0)
		var light:=Color("fffcbd",ink.a)
		for j in range(1,n+1):
			var v:=start.lerp(end,float(j)/n)
			if j<n: v.y+=sin(j*23.3+jitter*4.67)*3.45
			v=v.round()
			c.draw_line(p,v,ink,3 if t<.12 else 2)
			c.draw_line(p,v,light,1)
			if j%5==1:
				c.draw_line(v,v+Vector2(5,4 if j%2 else -4),ink)
			p=v

static func draw_anchor(c: Node2D,hand: Vector2,goal: Vector2,phase: float,side: int):
	var amount:=smoothstep(.28,.42,phase)*(1.0-smoothstep(.65,.84,phase))
	if amount<.04: return
	var end:=hand.lerp(goal,amount).round()
	var link:=clampi(ceili(hand.distance_to(end)/4),1,52)
	var points:=PackedVector2Array()
	for j in range(link+1):
		var f:=float(j)/link
		var at:=hand.lerp(end,f)
		at.y+=roundi(sin(PI*f)*(5 if phase>.7 else -3))
		points.append(at.round())
	c.draw_polyline(points,INK,3)
	c.draw_polyline(points,EDGE,1)
	for j in range(1,link):
		c.draw_rect(Rect2(points[j]-Vector2.ONE,Vector2(2,2)),WHITE if j%2 else GOLD)
	for col in [INK,Color("c9d4db")]:
		var w:=3 if col==INK else 1
		c.draw_line(end-Vector2(side*5,0),end,col,w)
		for s in [-1,1]:
			c.draw_line(end,end+Vector2(-3*side,s*4),col,w)
			c.draw_line(end+Vector2(-3*side,s*4),end+Vector2(-5*side,s*4),col,w)

func note(c: Node2D,x: int,y: int):
	_chunk(c,x-2,y-4,5,5,INK)
	_chunk(c,x-4,y-1,5,4,INK)
	_chunk(c,x-1,y-3,1,4,IVORY)
	_chunk(c,x-3,y,3,2,NOTE)
	_chunk(c,x,y-3,2,1,GOLD)

func unit(c: Node2D,sim,u,x: int,y: int,clock: float):
	if u.kind==R.HOOK and u.state=="attack" and u.phase>.28 and u.phase<.84:
		var goal:=Vector2(u.aim_x,u.aim_y-11)
		var v=sim._living.get(u.target)
		if v: goal=Vector2(v.draw_x,v.draw_y-10)
		draw_anchor(c,Vector2(x+u.side*6,y-7),goal,u.phase,u.side)
	if u.kind==R.CRAB and u.carapace>0:
		for j in u.carapace: _chunk(c,x-u.side*(8-j*2),y-8,1,1,WHITE)
	if u.exposed>0.0:
		var top:=y-42-roundi(sin(clock*7))
		var tint:=GOLD if u.exposed>.5 else IVORY
		for i in 3:
			_chunk(c,x-4+i,top+i,9-i*2,3,INK)
			_chunk(c,x-3+i,top+i+1,7-i*2,1,tint)
		_chunk(c,x-1,top-4,3,5,INK)
		_chunk(c,x,top-3,1,5,tint)
	if u.beat>.05:
		var t:=fposmod(clock*1.85+u.id*.637,1)
		if t<.48: note(c,x+u.side*7,y-(38 if R.heavy(u.kind) else 18)-roundi(t*15))

func projectile(c: Node2D,f,s,ink: bool):
	var x:=roundi(s.draw_x)
	var y:=roundi(s.draw_y)
	if not ink:
		if s.kind==R.WHALE: f._light(c,x,y,25,BLUE,.43)
		elif s.kind==R.BOMB: f._light(c,x,y,12,GOLD,.32)
		return
	if s.kind==R.HARP:
		note(c,x,y)
		_chunk(c,x-6*s.side,y,2,1,BLUE)
		return
	var pearl: bool=s.kind==R.WHALE
	var flash: bool=not pearl and s.phase>=1.0 and fmod(s.land_time,.122)<.06
	_chunk(c,x-4,y-2,9,5,INK)
	_chunk(c,x-2,y-4,5,9,INK)
	_chunk(c,x-3,y-3,7,7,INK)
	var face:=BLUE if pearl else (Color("f15c2d") if flash else Color("554464"))
	_chunk(c,x-3,y-1,7,3,face)
	_chunk(c,x-1,y-3,3,7,face)
	_chunk(c,x-2,y-2,5,5,face)
	_chunk(c,x-2,y-2,2,2,WHITE)
	if pearl:
		_chunk(c,x-1,y-1,4,3,Color("adffef"))
		_chunk(c,x,y,1,1,WHITE)
		var dir:=Vector2.from_angle(s.draw_angle)
		for j in 3:
			var at: Vector2=(Vector2(x,y)-dir*(6+j*4)).round()
			c.draw_rect(Rect2(at,Vector2(2,2)),BLUE if j%2 else WHITE)
	else:
		_chunk(c,x-1,y-5,3,2,GOLD)
		_chunk(c,x-2,y-7,2,3,INK)
		_chunk(c,x-3,y-7,2,2,IVORY)
		_chunk(c,x-5,y-8+int(fmod(f.clock*20,3)),1,1,GOLD)
