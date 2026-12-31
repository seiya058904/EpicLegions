extends RefCounted
## Marks and hand-pixelled magic are tied to the simulation phase, including
## chill, interruption and replay. No extra timers survive their caster.
const R=preload("res://game/roster.gd")
const HighFx=preload("res://game/high_guard_fx.gd")
const RailFx=preload("res://game/rail_guard_fx.gd")
const G=preload("res://game/guardians.gd")
const INK:=Color("291632")
const BELL:=Color("79f6ff")
const GOLD:=Color("ffd358")
const HOT:=Color("ff8752")
const RED:=Color("f32f49")
const IVORY:=Color("fffce0")

static func event(f,e):
	var x: float=e.draw_x
	var y: float=e.y
	var tx: float=e.draw_tx
	var ty: float=e.ty
	var s: int=e.side
	if e.kind>=R.ROOK and e.type!="fracture":
		HighFx.event(f,e)
		return
	if e.kind>=R.MOTH and e.type!="fracture":
		RailFx.event(f,e)
		return
	match e.type:
		"fracture":
			f.play("parry",x,y-15,s)
			f._rubble(x,y-27,9,-s)
			f.flare(x,GOLD,.6,60)
			f.shake=maxf(f.shake,1.4)
		"well":
			f.play("splash",tx-8,ty,1,.92)
			f.play("splash",tx+9,ty,-1,.85,.05)
			f.shock(tx,ty,BELL,46 if e.value==0 else 59)
			f.flare(tx,BELL,.65,78)
		"ram":
			f._rubble(tx,ty-2,14,s)
			f.play("land",tx,ty,s)
			f.play("burst",tx+10*s,ty,s,.81,.11)
			f.shock(tx,ty,GOLD,49)
			f.flare(tx,HOT,.86,96)
			f.shake=maxf(f.shake,2.6)
		"eclipse":
			f.play("land",tx,ty,s,.9)
			f.play("hit",tx,ty-7,s,.95)
			f.shock(tx,ty,RED,61)
			f._rubble(tx,ty-3,7,s)
			f.flare(tx,RED,.95,110)
			f.shadow=.48
			f.shake=maxf(f.shake,2.4 if e.value==0 else 1.45)

static func ring(c: Node2D,x: int,y: int,r: int,age: float):
	for i in 30:
		if i%3==0: continue
		var theta:=i*TAU/30+age
		var u:=x+roundi(cos(theta)*r)
		var v:=y+roundi(sin(theta)*r*.33)
		var w:=3 if absf(cos(theta))<.75 else 2
		c.draw_rect(Rect2(u-1,v-1,w+2,3),Color("19548d"))
		c.draw_rect(Rect2(u,v,w,1),IVORY if i%3==1 else BELL)

static func ground(c: Node2D,u):
	if not u or u.state!="attack" or u.pulse<0: return
	if u.kind>=R.ROOK:
		HighFx.ground(c,u)
		return
	if u.kind>=R.MOTH:
		RailFx.ground(c,u)
		return
	var p: float=u.phase
	var x:=roundi(u.aim_x)
	var y:=roundi(u.aim_y)
	var s: int=u.side
	var repeat: bool=u.charged and u.kind!=R.BULL and p>=.42
	var t:=p/.42 if not repeat else (p-.42)/(G.REPRISE-.42)
	if t>=1: return
	match u.kind:
		R.TURTLE:
			ring(c,x,y,int(G.WELL)+(10 if repeat else 0),t)
			ring(c,x,y,roundi(4+G.WELL*t),-t)
		R.KING:
			if repeat: x=clampi(x+s*23,48,432)
			for i in range(-3,4):
				var w:=roundi(G.SWEEP-abs(i)*4)
				c.draw_rect(Rect2(x-w,y+i,2*w,1),Color("34153ad1"))
			for i in 7:
				var w:=x-27+i*9
				var h:=2+roundi(t*5)
				c.draw_rect(Rect2(w,y-h,2,h),RED)
				c.draw_rect(Rect2(w,y-h,2,1),GOLD)

static func crest(c: Node2D,x: int,y: int,t: float):
	# A split column vents into two sprays. The first drops fall before the
	# last crest reaches its apex, then the remaining stalk sinks.
	if t<0. or t>=1.: return
	var rise:=smoothstep(0.,.3,t)
	var fall:=smoothstep(.48,.87,t)
	var top:=y-3-roundi((rise-fall)*40)
	var foot:=y-2
	var r:=maxi(1,roundi(4*(1.-t)))
	if top<foot:
		c.draw_rect(Rect2(x-r-2,top,2*r+5,foot-top),Color("255cca"))
		c.draw_rect(Rect2(x-r-1,top,2*r+3,foot-top),BELL)
		c.draw_rect(Rect2(x-r,top,r+1,foot-top),IVORY)
	for s in [-1,1]:
		for k in 2:
			var speed:=clampf((t-.085*k)*2,0,1)
			if speed==0: continue
			var base:=y-roundi(41*rise)+k*6
			for j in range(23):
				var q:=j/22.
				if q>speed or q<(t-.39)*2.8: continue
				var a:=x+roundi(s*q*(22+9*k))
				var b:=base+roundi(q*q*34-q*(42-6*k))
				c.draw_rect(Rect2(a-1,b,3,4),Color("1a92ef"))
				c.draw_rect(Rect2(a-1,b-1,3,3),BELL)
				c.draw_rect(Rect2(a,b-1,2,1),IVORY)
		for n in 7:
			var age:=t-.029*n
			if age<=.08: continue
			var u:=x+roundi(s*age*(27+n*6))
			var v:=y-roundi((150+17*(n%3))*age-205*age*age)
			if v>y: continue
			c.draw_rect(Rect2(u,v,2,3),BELL)
			c.draw_rect(Rect2(u,v,2,1),IVORY)

static func warning(c: Node2D,x: int,y: int,t: float):
	if t<=0 or t>=1: return
	var r:=10-roundi(t*6)
	var h:=y-49+roundi(t*7)
	for n in range(-r,r+1):
		var w:=r-absi(n)
		c.draw_rect(Rect2(x-w-1,h+n,2*w+3,1),INK)
		c.draw_rect(Rect2(x-w,h+n,2*w+1,1),RED)
		if w>=2: c.draw_rect(Rect2(x-w+2,h+n,2*w-3,1),INK)
	c.draw_rect(Rect2(x-1,h-2,3,5),GOLD)
	c.draw_rect(Rect2(x-2,h-1,5,3),IVORY)
	for j in range(h+r+2,y-14,4):
		c.draw_rect(Rect2(x-1,j,2,2),RED)

static func chevrons(c: Node2D,x: int,y: int,s: int,p: float):
	for n in 3:
		var u:=x+s*(n*7-4)
		var v:=mini(195,y+7)
		for j in range(-3,4):
			var k:=u-absi(j)*s
			c.draw_rect(Rect2(k-2,v+j,5,1),INK)
			c.draw_rect(Rect2(k-1,v+j,3,1),GOLD)
			c.draw_rect(Rect2(k+s,v+j,1,1),IVORY if p*9>n else HOT)

static func sword(c: Node2D,x: int,y: int,s: int,t: float,reverse: bool):
	if t<=0 or t>=1: return
	# Build a crescent out of individual horizontal spans. At the end the
	# slash breaks up into three separated fragments, leaving the face clear.
	for i in 48:
		var fraction:=i/47.0
		var at:=1-fraction if reverse else fraction
		if at>t*2.1 or at<(t-.39)*1.6: continue
		if t>.61 and i%13>9: continue
		var w:=maxi(1,roundi(sin(fraction*PI)*9*(1-.48*t)))
		var r:=roundi((sin(fraction*PI)*21+fraction*17-12)*(1+t*.24))
		var u:=x+s*r
		var v:=y-48+i
		c.draw_rect(Rect2(u-w,v,2*w,1),INK)
		c.draw_rect(Rect2(u-(w if s>0 else 0),v,w+1,1),RED)
		c.draw_rect(Rect2(u,v,1,1),IVORY if t<.54 else HOT)
		if i%9==2: c.draw_rect(Rect2(u+s*13,v,2,2),GOLD)

# The hanging points echo the countdown on the health bar. The foremost
# point falls as its strike approaches. A parry cancels its pending points.
static func beats(c: Node2D,u):
	var n:=G.pending(u)
	if not n: return
	var start:=roundi(u.draw_x)-4*(n-1)
	var top:=maxi(67,roundi(u.draw_y)-55)
	var progress:=G.warning(u)
	for i in n:
		var x:=start+i*8
		var y:=top if i else top+roundi(4*smoothstep(.3,1.,progress))
		var col:=HOT if i>0 else GOLD
		c.draw_rect(Rect2(x-3,y-2,7,5),INK)
		c.draw_rect(Rect2(x-2,y-3,5,7),INK)
		c.draw_rect(Rect2(x-1,y+4,3,1),INK)
		c.draw_rect(Rect2(x-2,y-2,5,3),col)
		c.draw_rect(Rect2(x-1,y+1,3,1),col)
		c.draw_rect(Rect2(x,y+2,1,1),RED)
		c.draw_rect(Rect2(x-1,y-2,3,1),IVORY)
		c.draw_rect(Rect2(x,y-1,1,2),RED if i else IVORY)

static func guides(c: Node2D,u):
	if u: beats(c,u)
	if u and u.state=="attack" and u.kind>=R.ROOK:
		HighFx.guides(c,u)
		return
	if u and u.state=="attack" and u.kind>=R.MOTH:
		RailFx.guides(c,u)
	if u and u.state=="attack" and u.kind==R.BULL and u.phase<.39 and u.pulse>=0:
		chevrons(c,roundi(u.aim_x)+u.side*4,roundi(u.y),u.side,u.phase)

static func paint(c: Node2D,u,f,ink: bool):
	if not u or u.hp<=0: return
	if u.kind>=R.ROOK:
		HighFx.paint(c,u,f,ink)
		return
	if u.kind>=R.MOTH:
		RailFx.paint(c,u,f,ink)
		return
	var x:=roundi(u.draw_x)
	var y:=roundi(u.y)
	var s: int=u.side
	var p: float=u.phase if u.state=="attack" and u.pulse>=0 else -1.
	var hot: bool=p>0 and p<.42
	var col:=BELL if u.kind==R.TURTLE else (HOT if u.kind==R.BULL else RED)
	if not ink:
		var l:=.48 if hot else (.24 if u.awake else .11)
		f._light(c,x-s*6,y-23,30,col,l*(.48 if f.calm else 1.))
		if hot: f._light(c,u.aim_x,u.aim_y-3,28,col,p*(.42 if f.calm else 1.))
		return
	if u.awake:
		for i in 5:
			var n:=posmod(i*9+int(f.clock*25),34)
			var v:=y-12-n
			var a:=x-13+i*6+roundi(sin(i*1.3+f.clock*6)*3)
			c.draw_rect(Rect2(a,v,1,2 if n<22 else 1),GOLD if i%2 else HOT)
	if p<0: return
	match u.kind:
		R.TURTLE:
			crest(c,roundi(u.aim_x),roundi(u.aim_y),(p-.42)/.226)
			if u.charged: crest(c,roundi(u.aim_x),roundi(u.aim_y),(p-G.REPRISE)/.191)
			if hot:
				for i in 5:
					var rise:=posmod(i*7+int(p*84),23)
					var a:=roundi(u.aim_x)-19+i*9
					var b:=roundi(u.aim_y)-rise
					c.draw_rect(Rect2(a,b,2,2),BELL)
					c.draw_rect(Rect2(a,b,1,1),IVORY)
		R.BULL:
			if p<.27:
				for i in range(-1,2):
					var at:=Vector2(x+s*18+i*5,y-36)
					var to:=at+Vector2(i*3,-5+absi(i))
					c.draw_line(at,to,INK,5.)
					c.draw_line(at,to,GOLD,3.)
					c.draw_line(at,to,IVORY,1.)
			if p>.08 and p<.43:
				for i in 6:
					var d:=posmod(int(p*92)+i*3,19)
					var a:=x-s*(12+d)
					c.draw_rect(Rect2(a,y-2-i*3,3+i,1),GOLD if i%2 else IVORY)
		R.KING:
			warning(c,roundi(u.aim_x),y,p/.4)
			if u.charged: warning(c,clampi(roundi(u.aim_x)+s*23,48,432),y,(p-.47)/.2)
			if hot:
				for i in 8:
					var theta: float=i*PI/4+p*4
					var r:=23-roundi(p*29)
					var a:=roundi(cos(theta)*r)+x-s*8
					var b:=roundi(sin(theta)*r)+y-34
					c.draw_rect(Rect2(a-1,b,3,1),RED)
					c.draw_rect(Rect2(a,b-1,1,3),GOLD)
			sword(c,roundi(u.aim_x),y,s,(p-.35)/.24,false)
			if u.charged: sword(c,clampi(roundi(u.aim_x)+23*s,48,432),y,s,(p-.62)/.23,true)
