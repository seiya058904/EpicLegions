extends "res://game/strokes.gd"
## Hand-stepped wind, tongues and fireworks on the native battle grid.
const R:=preload("res://game/roster.gd")
const INK:=Color("261838")
const GOLD:=Color("ffbe3c")
const LIT:=Color("fff6b3")
const PINK:=Color("ff6176")
const BERRY:=Color("af2852")
const JADE:=Color("8cf1af")
const LEAF:=Color("becf46")
const SEA:=Color("178e8d")
const TINT:=[Color("52deff"),Color("ffd64c"),Color("ff5e76")]

func event(f,e):
	var x: float=e.draw_tx
	var y: float=e.ty
	var s: int=e.side
	match e.type:
		"scatter":
			if f.spent.size()<32: f.spent.append(Vector4(x,y,e.value,0))
			f.play("spark",x,y+8,s,.58)
			return
		"root":
			f._rubble(x,y,3,s)
			return
		"bough":
			f.play("land",x,y,s,.78)
			f.shake=maxf(f.shake,1.02)
			return
		"chime":
			f.flare(x,GOLD,.5,77)
			f.shock(x,y,LEAF,77)
		"bloom":
			var hue: Color=TINT[clampi(e.value,0,2)] if e.value>=0 else GOLD
			f.flare(x,hue,.47 if e.value>=0 else .25,59)
		"venom":
			if e.value>0: return
	emit_stroke(e,.25 if e.type=="tongue" else (.49 if e.type in ["fan","siphon","chime","bloom"] else .33))

func _tongue(c: Node2D,a: Vector2,b: Vector2,t: float,steal: bool):
	var k: float=smoothstep(0,.21,t)*(1.-smoothstep(.37,.97,t))
	var p:=a.lerp(b,k).round()
	c.draw_line(a.round(),p,BERRY,3)
	c.draw_line(a.round(),p,PINK)
	c.draw_rect(Rect2(p-Vector2(2,2),Vector2(5,5)),BERRY)
	c.draw_rect(Rect2(p-Vector2(1,1),Vector2(3,3)),PINK)
	c.draw_rect(Rect2(p-Vector2(1,2),Vector2(2,1)),LIT)
	if steal and t>.21:
		p.y-=roundi(sin(PI*t)*5)
		c.draw_rect(Rect2(p-Vector2(3,4),Vector2(7,7)),INK)
		c.draw_rect(Rect2(p-Vector2(2,3),Vector2(5,6)),Color("cceafa"))
		c.draw_rect(Rect2(p-Vector2(1,2),Vector2(3,4)),SEA)
		c.draw_rect(Rect2(p+Vector2(-1,3),Vector2(3,1)),INK)

func _blood(c: Node2D,a: Vector2,b: Vector2,t: float,s: int,drain: bool):
	if t<.54:
		for n in [-1,1]:
			var p:=b+Vector2(-10*s,n*10)
			for j in 6:
				var r:=clampf(t*1.96+j*.082-.38,0,1)
				var q:=(b+Vector2(s*(22*r-11),n*(10-19*r)+4*sin(PI*r))).round()
				if j>0:
					c.draw_line(p,q,BERRY,3 if j<4 else 2)
					c.draw_line(p,q,LIT if j>3 else PINK)
				p=q
	if t<.22 or not drain: return
	var v:=b.lerp(a,smoothstep(.22,.76,t)).round()
	v.y-=roundi(11*sin(PI*(t-.22)*.88))
	c.draw_rect(Rect2(v-Vector2(3,1),Vector2(7,3)),INK)
	c.draw_rect(Rect2(v-Vector2(2,0),Vector2(5,2)),PINK)
	for d in [-2,1]:
		c.draw_rect(Rect2(v+Vector2(d,-1),Vector2(2,2)),PINK)
	c.draw_rect(Rect2(v+Vector2(-2,-1),Vector2.ONE),LIT)
	c.draw_rect(Rect2(v+Vector2(0,2),Vector2.ONE),BERRY)

func _gust(c: Node2D,a: Vector2,b: Vector2,t: float,s: int,small:=false):
	var sign_x:=float(s)
	var tip:=a.lerp(b,smoothstep(0,.77,t))
	var r: float=(3.6 if small else 7.2)*sin(PI*t)
	for n in [-1,1]:
		var p:=tip+Vector2(-sign_x*r*2.8,0)
		for i in 11:
			var angle: float=-1.5+i*.59
			var rad:=r*(1-i*.064)
			var q:=(tip+Vector2(sign_x*(cos(angle)*rad+n*r*.75),n*(r*.89+sin(angle)*rad))).round()
			c.draw_line(p,q,SEA,3 if not small else 2)
			c.draw_line(p,q,JADE)
			p=q
	for n in 4:
		var v:=(tip+Vector2(cos(n*2.2+t*9)*r*1.71,sin(n*4+t*4)*r*2.1)).round()
		c.draw_rect(Rect2(v-Vector2.ONE,Vector2(3,2)),Color("f25926"))
		c.draw_rect(Rect2(v-Vector2(0,2),Vector2(1,3)),GOLD)

func _fire(c: Node2D,p: Vector2,t: float,hue: Color,r: int,quiet: bool):
	var rad: float=r*(1.-(1.-t)*(1.-t))
	var trail:=rad*(.34+t*.61)
	var fall:=Vector2(0,roundi(4*t*t))
	var color:=Color(hue,(1.-smoothstep(.56,.98,t))*(.67 if quiet else 1.))
	for j in 10:
		var delta:=Vector2.from_angle(j*TAU/10.0)*(1.0 if j%2==0 else .75)
		var end:=(p+delta*rad+fall).round()
		c.draw_line((p+delta*trail+fall).round(),end,color,2 if r>10 and t<.41 else 1)
		c.draw_rect(Rect2(end,Vector2.ONE),Color(LIT,color.a))
		if j%2==0 and t>.33: c.draw_rect(Rect2((end+delta*2+fall).round(),Vector2.ONE),color)

func _root(c: Node2D,p: Vector2,k: float):
	for d in [-1,1]:
		var tip:=p+Vector2(roundi(6*k*d),roundi(-7*k))
		var branch:=p+Vector2(roundi(9*k*d),-3)
		c.draw_line(p,branch,INK,3)
		c.draw_line(p,branch,Color("bd743f"))
		c.draw_line(branch,tip,INK,3)
		c.draw_line(branch,tip,GOLD)
		c.draw_rect(Rect2(tip-Vector2.ONE,Vector2(3,2)),LEAF)
		c.draw_rect(Rect2(tip+Vector2(2*d,-3),Vector2(2,3)),Color("79c143"))

func _bell(c: Node2D,p: Vector2,t: float):
	for n in 2:
		var r:=4+roundi(10*t)+n*4
		for d in [1,-1]:
			var v:=p+Vector2(r*d,0)
			if n==0 and t>.7: continue
			c.draw_line(v-Vector2(d,4),v,LIT,2)
			c.draw_line(v,v+Vector2(-2*d,4),GOLD,2)

func unit(c: Node2D,u,x: int,y: int,clock: float):
	if u.bound>0: _root(c,Vector2(x,roundi(u.floor_y)),minf(1.,u.bound*6))
	if u.thorn>0:
		var v:=Vector2(x-5*u.side,y-(38 if R.heavy(u.kind) else 24)-roundi(2*sin(clock*7)))
		c.draw_rect(Rect2(v-Vector2(1,2),Vector2(3,4)),INK)
		c.draw_rect(Rect2(v-Vector2(2,1),Vector2(5,3)),INK)
		c.draw_rect(Rect2(v-Vector2(1,0),Vector2(3,2)),Color("ba68ed"))
		c.draw_rect(Rect2(v-Vector2(0,1),Vector2(1,2)),Color("fa98f5"))

func draw(c: Node2D,quiet: bool):
	for v in strokes:
		var s:=v.side
		var t:=v.age/v.life
		match v.key:
			"tongue": _tongue(c,v.a+Vector2(8*s,-10),v.b-Vector2(0,9),t,v.value>0)
			"siphon": _blood(c,v.a-Vector2(0,13),v.b-Vector2(0,11),t,s,v.value>0)
			"fan": _gust(c,v.a+Vector2(11*s,-12),v.b+Vector2(9*s,-10),t,s)
			"bloom": _fire(c,v.b,t,TINT[v.value] if v.value>=0 else GOLD,13 if v.value>=0 else 20,quiet)
			"chime": _bell(c,v.a+Vector2(10*s,-24),t)
			"venom":
				for j in 3:
					var p:=(v.b+Vector2(8*(j-1)*t,-9-sin(t*PI)*10*(j%2+1))).round()
					c.draw_rect(Rect2(p,Vector2(2,2)),Color("d279f9"))

func projectile(c: Node2D,f,s,ink: bool):
	if s.phase>=1: return
	var p:=Vector2(s.draw_x,s.draw_y).round()
	if s.kind==R.DART:
		if not ink: return
		var tail:=(p-Vector2.from_angle(s.draw_angle)*7).round()
		c.draw_line(p,tail,INK,3)
		c.draw_line(p,tail,LIT)
		c.draw_rect(Rect2(tail-Vector2.ONE,Vector2(3,3)),LEAF)
		return
	var color: Color=TINT[s.volley] if s.volley>=0 else GOLD
	if not ink:
		f._light(c,p.x,p.y,16,color,.49)
		return
	for j in range(1,6):
		var t: float=s.phase-j*.049
		if t<0: break
		var at: Vector2=s.trace(t).round()
		c.draw_rect(Rect2(at,Vector2(2,2) if j<4 else Vector2.ONE),color)
	if s.volley>=0:
		c.draw_rect(Rect2(p-Vector2(2,1),Vector2(5,3)),color)
		c.draw_rect(Rect2(p-Vector2(1,2),Vector2(3,5)),LIT)
	else:
		c.draw_rect(Rect2(p-Vector2(3,4),Vector2(7,9)),INK)
		c.draw_rect(Rect2(p-Vector2(2,4),Vector2(5,8)),BERRY)
		c.draw_rect(Rect2(p-Vector2(2,1),Vector2(5,2)),GOLD)
		c.draw_rect(Rect2(p-Vector2(0,2),Vector2(1,4)),LIT)

func study(c: Node2D,k: int,phase: float):
	var t:=clampf((phase-.42)/.4,0,1)
	if t<=0 or t>=1: return
	match k:
		R.FROG: _tongue(c,Vector2(7,-10),Vector2(24,-9),t,true)
		R.BAT: _blood(c,Vector2(1,-11),Vector2(13,-13),t,1,true)
		R.DART:
			var p:=Vector2(13+roundi(11*t),-11)
			c.draw_line(p,p-Vector2(6,0),INK,2)
			c.draw_rect(Rect2(p-Vector2(6,1),Vector2(2,3)),LEAF)
		R.FAN: _gust(c,Vector2(14,-11),Vector2(21,-12),t,1,true)
		R.ROCKET:
			if t<.4: c.draw_line(Vector2(10,-13),Vector2(13,-13-roundi(t*19)),GOLD,2)
			else:
				for j in 3: _fire(c,Vector2(8+j*7,-19-3*(j%2)),(t-.4)/.6,TINT[j],5,false)
		R.ENT:
			_bell(c,Vector2(10,-24),t)
			_root(c,Vector2(25,0),sin(PI*t))
