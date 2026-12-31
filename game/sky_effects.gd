extends "res://game/strokes.gd"
## Short signals with distinct forms. Reuse the portrait strip for projectiles,
## badges, blowing wool and the wings of the returning sunbird.
const R:=preload("res://game/roster.gd")
const ART:=preload("res://art/units/muster0.png")
const Court:=preload("res://game/sky.gd")
const LIT:=Color("fff7c6")
const GOLD:=Color("ffb62d")
const ICE:=Color("baf7fe")
const SKY:=Color("46bbff")
const HOT:=Color("ff623e")
const RUBY:=Color("d53249")
const WINE:=Color("78213e")

func icon(c: Node2D,p: Vector2,n: int,down:=false):
	var src:=Rect2(320+n*20,preload("res://game/cells.gd").BASE+60,20,20)
	c.draw_texture_rect_region(ART,Rect2(p.round()-Vector2(10,10),Vector2(20,-20 if down else 20)),src)

func event(f,e):
	var x: float=e.draw_tx
	var y: float=e.ty
	match e.type:
		"pennant": f.flare(x,GOLD,.27,65)
		"salute":
			f.play("cut" if e.side==1 else "red",x,y+6,e.side,.73)
			return
		"snow": f.flare(x,ICE,.32,43)
		"stomp":
			f.shock(x,y,ICE,36)
			f.shake=maxf(1.27,f.shake)
			f._rubble(x,y,4,e.side)
		"snip": f.flare(x,GOLD,.39,42)
		"unravel":
			f._float_text(x,y-5,e.value,false)
			f.play("heal",x,y,e.side,.87)
			f.flare(x,GOLD,.47,51)
		"cork":
			f._rubble(x,y,4,e.side)
			f.play("spark",x,y,e.side,.82)
		"feather":
			f.play("fire",x,y+4,e.side,.71)
			f.flare(x,HOT,.32,56)
			return
		"ashes":
			f._rubble(x,y,8,e.side)
			f.flare(x,HOT,.45,63)
			f.play("dust",x,y,e.side,.77)
		"rebirth":
			f.shock(x,y,GOLD,55)
			f.flare(x,GOLD,.91,106)
			f.play("spark",x,y-17,e.side,.98)
			f.shake=maxf(1.5,f.shake)
	emit_stroke(e,.62 if e.type in ["stitch","rebirth","ashes","pennant"] else .34)

func flakes(c: Node2D,p: Vector2,t: float,hue: Color,r: int):
	for i in 6:
		var v:=(p+Vector2.from_angle(PI*1.08+.57*i)*(r+i%2*5)*t+Vector2(0,11*t*t)).round()
		c.draw_rect(Rect2(v,Vector2(2,2)),hue if i%2 else LIT)

func unit(c: Node2D,u,x: int,y: int,now: float):
	if u.state=="egg":
		var drop:=clampf(u.phase/.126,0.,1.)
		if drop<1.:
			for s in [-1,1]:
				var dx: int=s*5
				var trail:=roundi(drop*minf(18.,-u.fly_shift*u.hatch_height*.27))
				c.draw_rect(Rect2(x+dx,y-12-trail,1,trail),GOLD)
				c.draw_rect(Rect2(x+dx,y-12-trail,1,mini(3,trail)),LIT)
		elif u.phase<.23:
			var t: float=(u.phase-.126)/.104
			for s in [-1,1]:
				var wing:=Vector2(x+s*roundi(6+9*t),roundi(u.floor_y)-roundi(6*sin(PI*t)))
				c.draw_rect(Rect2(wing,Vector2(3,1)),GOLD)
				if t<.72: c.draw_rect(Rect2(wing-Vector2(0,2),Vector2(1,3)),LIT)
		elif u.phase>.84:
			for s in [-1,1]:
				var n:=roundi((u.phase-.84)*90)
				var beam:=Vector2(x+10*s,y-9)
				for j in 3:
					var d:=Vector2(s,j-1)
					c.draw_line(beam+d*2,beam+d*(2+n/3),LIT if n%5<3 else GOLD)
		for i in 3:
			var phase:=fmod(u.phase*2.+i*.33,1.)
			var pos:=Vector2(x+roundi(sin(phase*6+i*2)*6),y-8-roundi(phase*17.))
			c.draw_rect(Rect2(pos,Vector2(1,2)),GOLD if i%2 else HOT)
	elif u.thread_until>now:
		icon(c,Vector2(x,y-(36 if R.heavy(u.kind) else 24)),24)
	if u.banner_until>now and u.kind!=R.BANNER:
		var v:=Vector2(x,y-3)
		c.draw_line(v+Vector2(-4,0),v+Vector2(4,0),GOLD,2)
		c.draw_line(v+Vector2(-2,0),v+Vector2(2,0),LIT)
	if u.kind==R.MILL:
		for i in u.heat:
			c.draw_rect(Rect2(x+(i*3-11)*u.side,y-17,2,3),GOLD)
	elif u.kind==R.RAM and u.dive>.21 and u.dive<.86:
		var s: int=u.side if u.phase<.51 else -u.side
		for j in 2:
			c.draw_line(Vector2(x-s*(14+6*j),y-3-j*4),Vector2(x-s*(23+6*j),y-3-j*4),LIT)

func projectile(c: Node2D,f,s,ink: bool):
	var a:=Vector2(s.draw_x,s.draw_y).round()
	if not ink:
		if s.kind==R.PHOENIX: f._light(c,a.x,a.y,21,GOLD,.4)
		return
	match s.kind:
		R.SNOW:
			var scale:=clampi(int(Court.distance_gain(s)*4.),0,3)
			a.y+=1-scale
			icon(c,a,scale*4+posmod(floori(s.x*.24),4))
			var offset:=posmod(floori(s.x*.73),5)
			for i in 2:
				var p:=a+Vector2(-s.side*(8+offset+i*2),2+i*2)
				c.draw_rect(Rect2(p,Vector2(3,2)),ICE if i else LIT)
		R.MILL:
			icon(c,a,16+posmod(floori(s.x*.32),4))
			for k in range(2):
				var tail:=a+Vector2(-s.side*(10+k*6),0)
				c.draw_line(tail+Vector2(-s.side*3,-3),tail,LIT)
				c.draw_line(tail,tail+Vector2(-s.side*3,3),ICE)
		R.PHOENIX:
			if s.phase>=1.:
				if s.land_time>.15:
					c.draw_line(a+Vector2(-4,3),a+Vector2(4,3),HOT,2)
					c.draw_line(a+Vector2(-2,3),a+Vector2(1,2),GOLD)
				return
			var direction:=Vector2.from_angle(s.draw_angle)
			for j in 3:
				var p:=(a-direction*(6+j*4)).round()
				c.draw_rect(Rect2(p,Vector2(2,2)),HOT if j==2 else GOLD)
			icon(c,a,20+int(s.side<0),direction.y>=0.)

func draw(c: Node2D,calm: bool):
	for v in strokes:
		var a:=v.a.round()
		var b:=v.b.round()
		var side:=v.side
		var t:=v.age/v.life
		match v.key:
			"pennant","hold":
				for j in (2 if v.key=="pennant" else 1):
					var phase:=t-j*.23
					if phase>=0. and phase<.75:
						icon(c,a+Vector2(-10*side if v.key=="pennant" else 0,-18-roundi(phase*18)),25)
			"snow": flakes(c,b,t,SKY,15)
			"stomp","rebirth":
				var sun:=v.key=="rebirth"
				var travel:=smoothstep(.01,.63,t)
				for s in [-1,1]:
					var wing:=b+Vector2(s*(5+travel*(22 if sun else 14)),-3-travel*(30 if sun else 9))
					if t<.78: icon(c,wing,(26 if sun else 22)+int(s<0))
					if t>.37: flakes(c,wing,(t-.37)*1.59,GOLD if sun else LIT,13)
				if sun and not calm:
					for i in range(5):
						var ray:=Vector2.from_angle(3.72+.50*i)
						c.draw_line((b+ray*(7+42*t)).round(),(b+ray*(22+33*t)).round(),LIT)
			"stitch":
				var prev:=a+Vector2(7*side,-11)
				for i in range(1,13):
					var p:=(a+Vector2(7*side,-11)).lerp(b,i/12.)
					p.y-=sin(i*PI/12.)*(21-11*t)
					p=p.round()
					if i<=t*27 and i>=t*18-5:
						c.draw_line(prev,p,WINE,3)
						c.draw_line(prev,p,GOLD if i%2 else LIT)
					prev=p
			"snip":
				for j in [-1,1]:
					var v1: Vector2=Vector2(8,minf(1.,t*2.6)*7-7)*j
					c.draw_line((b+v1).round(),(b-v1+Vector2(0,6*j)).round(),RUBY,3)
					c.draw_line((b+v1).round(),(b-v1+Vector2(0,6*j)).round(),LIT)
			"unravel":
				icon(c,b-Vector2(0,roundi(15*t)+12),24)
				flakes(c,b-Vector2(0,9),t,GOLD,22)
			"ashes": flakes(c,a-Vector2(0,10),t,HOT,24)
			"cork": flakes(c,b,t,GOLD,11)

func study(c: Node2D,k: int,phase: float):
	var t:=(phase-.42)/.37
	if t<0 or t>=1.: return
	match k:
		R.BANNER: icon(c,Vector2(-12,-23-12*t),25)
		R.SNOW: icon(c,Vector2(16+6*t,-5),4+int(t*7.))
		R.RAM:
			for s in [-1,1]: icon(c,Vector2(s*(16+12*t),-6-t*4),22+int(s<0))
		R.SHEARS: icon(c,Vector2(23,-12-t*14),24)
		R.MILL: icon(c,Vector2(23+11*t,-10),16+int(t*4))
		R.PHOENIX:
			for j in 3: icon(c,Vector2(16+t*(14+2*j),-23+(j-1)*t*13),20,j>=1)
