extends "res://game/strokes.gd"
## Short mechanical accents, letter arcs and mirror relays in world space.
const R:=preload("res://game/roster.gd")
const INK:=Color("241831")
const BLUE:=Color("2683c1")
const GLASS:=Color("66fbff")
const MILK:=Color("fff8d7")
const YELLOW:=Color("ffef74")
const GOLD:=Color("ffae27")
const WINE:=Color("a73250")
const ROSE:=Color("fe6483")

func event(f,e):
	var x: float=e.draw_tx
	var y: float=e.ty
	match e.type:
		"spike":
			f._rubble(x,y,3,e.side)
		"repair":
			f.play("heal",x,y,e.side,.82)
			f._float_text(x+7*e.side,y-8,e.value,false)
			f.flare(x,GLASS,.45,49)
			return
		"tusk":
			f.play("cut" if e.side==1 else "red",x,y+8,e.side,.97)
			return
		"jet":
			f.shock(e.draw_x+36*e.side,e.y,GLASS,48)
			f.flare(e.draw_x+39*e.side,GLASS,.47,81)
			f.shake=maxf(f.shake,1.53)
		"starshot":
			f.play("spark",x,y,e.side,.83)
			f.flare(x,YELLOW,.54,72)
		"tether":
			f.play("spark",x,y,e.side,.62)
			return
		"refraction":
			f.flare(x,GLASS,.24,42)
		"weld": f.flare(x,GLASS if e.value<2 else GOLD,.30+.11*e.value,48)
	emit_stroke(e,.5 if e.type in ["express","jet"] else (.19 if e.type=="refraction" else .32))

func rails(c: Node2D,b,clock: float):
	for team in 2:
		if b.track_until[team]<=b.elapsed: continue
		var length:=roundi(absf(b.track_tip[team]-b.GATE[team]))
		if length<6: continue
		var s:=1 if team==0 else -1
		var left:=roundi(minf(b.track_tip[team],b.GATE[team]))
		var y:=191 if team==0 else 166
		for k in range(0,length,9):
			c.draw_rect(Rect2(left+k,y-1,4,8),Color("3b2538aa"))
			c.draw_rect(Rect2(left+k+1,y-1,2,7),Color("d8834ea5"))
		for dy in [0,4]:
			c.draw_rect(Rect2(left,y+dy,length,2),Color("402438b8"))
			c.draw_rect(Rect2(left,y+dy,length,1),Color("ffdb86d2"))
		var hue:=GLASS if s==1 else ROSE
		for i in range(0,length,34):
			var d:=i+posmod(int(clock*51),34)
			if d>=length-4: continue
			var x:=roundi(b.GATE[team])+s*d
			c.draw_rect(Rect2(x+s,y+2,2,1),hue)
			c.draw_rect(Rect2(x,y+1,1,3),hue)

func mail(c: Node2D,p: Vector2,s: int):
	c.draw_rect(Rect2(p.x-4,p.y-3,9,7),INK)
	c.draw_rect(Rect2(p.x-3,p.y-2,7,5),MILK)
	for j in [-1,1]:
		c.draw_line(p+Vector2(j*3,-2),p,WINE)
	c.draw_rect(Rect2(p,Vector2(2,2)),ROSE)
	c.draw_rect(Rect2(p.x-9*s,p.y-1,3,1),YELLOW)

func mirror(c: Node2D,p: Vector2):
	c.draw_rect(Rect2(p.x-2,p.y-3,5,7),INK)
	c.draw_rect(Rect2(p.x-3,p.y-1,7,3),INK)
	c.draw_rect(Rect2(p.x-1,p.y-2,3,5),GOLD)
	c.draw_rect(Rect2(p.x-2,p.y-1,5,3),YELLOW)
	c.draw_rect(Rect2(p.x-1,p.y-1,3,3),GLASS)
	c.draw_rect(Rect2(p.x-1,p.y-1,2,1),MILK)

func link(c: Node2D,sim,u,x: int,y: int,clock: float):
	var other=sim._living.get(u.glass_id)
	if not other: return
	var a:=Vector2(x,y-(34 if R.heavy(u.kind) else 22))
	var b:=Vector2(roundi(other.draw_x),roundi(other.draw_y)-(34 if R.heavy(other.kind) else 22))
	var n:=clampi(ceili(a.distance_to(b)/4),3,28)
	for j in n:
		var t: float=(j+fposmod(clock*4.,1.))/n
		var p:=(a.lerp(b,t)+Vector2(0,-13*sin(t*PI))).round()
		c.draw_rect(Rect2(p-Vector2(1,1),Vector2(3,3)),INK)
		c.draw_rect(Rect2(p,Vector2(2,1)),GLASS if j%3!=0 else GOLD)
	mirror(c,a)
	mirror(c,b)

func _star(c: Node2D,p: Vector2,r: int,col: Color):
	c.draw_rect(Rect2(p.x-r,p.y-1,r*2+1,3),col)
	c.draw_rect(Rect2(p.x-1,p.y-r,3,r*2+1),col)
	c.draw_rect(Rect2(p.x-r+1,p.y,r*2-1,1),MILK)
	c.draw_rect(Rect2(p.x,p.y-r+1,1,r*2-1),MILK)

const STEAM:=preload("res://art/units/muster0.png")

func _puff(c: Node2D,p: Vector2,frame: int,s: int):
	var src:=Rect2(1344+frame*20+(80 if s<0 else 0),preload("res://game/cells.gd").BASE+40,20,20)
	c.draw_texture_rect_region(STEAM,Rect2(p-Vector2(10,10),Vector2(20,20)),src)

func _jet(c: Node2D,a: Vector2,b: Vector2,t: float,quiet: bool,book:=false):
	var s:=1 if b.x>=a.x else -1
	var progress:=smoothstep(0.,.35,t)
	var head:=a.lerp(b,progress).round()
	var trail:=a.lerp(b,smoothstep(.29,.79,t)).round()
	if t<.68:
		c.draw_line(trail,head,BLUE,4)
		c.draw_line(trail,head,GLASS,2)
		c.draw_line(trail,head,MILK)
		for j in [-1,1]:
			var v:=Vector2(0,j*roundi((4 if book else 8)*sin(t*PI)))
			c.draw_line(trail.lerp(head,.32).round()+v*.5,head+v,GOLD,1)
	var count:=3 if book else (5 if quiet else 8)
	for j in count:
		var u:=float(j+1)/count
		var q:=minf(1.,u*progress+smoothstep(.41,.92,t)*.17)
		var pos:=a.lerp(b,q)
		var arc: float=(3 if book else 9)*sin(j*2.47+1.5*t)
		pos.y+=arc*progress-(7 if book else 16)*t*t
		var size:=roundi(3.*u*smoothstep(-.09,.28,t)-smoothstep(.49,.98,t)*3.5)
		if size>=0: _puff(c,pos.round(),size,s if j%2==0 else -s)

func _lance(c: Node2D,a: Vector2,b: Vector2,t: float,book:=false):
	var tail:=a.lerp(b,smoothstep(.15,.67,t)).round()
	if t<.64:
		c.draw_line(tail,b,BLUE,3)
		c.draw_line(tail,b,GLASS)
		for i in 3:
			var q:=(tail.lerp(b,.22+i*.31)+Vector2(0,(i*2-2)*t*4)).round()
			c.draw_rect(Rect2(q,Vector2(3,1)),MILK)
	_star(c,b,maxi(1,roundi((4 if book else 9)*sin(t*PI))),GOLD)
	for k in 4:
		var at:=(b+Vector2.from_angle(.785+PI*k*.5)*t*(8 if book else 16)).round()
		c.draw_rect(Rect2(at,Vector2(1,1) if book else Vector2(2,2)),YELLOW)

func _torch(c: Node2D,a: Vector2,b: Vector2,t: float,heat: int):
	if t<.8:
		c.draw_line(a,b,BLUE if heat<2 else WINE,4)
		c.draw_line(a,b,GLASS if heat<2 else GOLD,2)
		c.draw_line(a,b,MILK)
	for i in 7:
		var q:=(b+Vector2.from_angle(1.96+i*.6)*(3+i%3*2+6*t)+Vector2(0,9*t*t)).round()
		c.draw_rect(Rect2(q,Vector2(1,2)),YELLOW if i%2==0 else GOLD)

func draw(c: Node2D,quiet: bool):
	for v in strokes:
		var a:=v.a.round()
		var b:=v.b.round()
		var t:=v.age/v.life
		var s:=v.side
		match v.key:
			"express":
				var p:=((a+Vector2(4*s,-13)).lerp(b,t)-Vector2(0,13*sin(t*PI))).round()
				mail(c,p,s)
				if t>.66: _star(c,b,3,YELLOW)
			"looking","refraction":
				var p:=a+Vector2(15*s,-14) if v.key=="looking" else a+Vector2(0,-15)
				var q:=p.lerp(b,t).round()
				c.draw_line(p.lerp(q,.6).round(),q,GLASS,2)
				if v.key=="looking": mirror(c,q)
				else: _star(c,q,3,ROSE if t>.5 else GOLD)
			"spike":
				var x:=a+Vector2(s*15,-5)
				for i in 5:
					var p:=(x+Vector2.from_angle(PI+.72*i)*t*15+Vector2(0,t*t*6)).round()
					c.draw_rect(Rect2(p,Vector2(2,2)),GOLD if i%2 else MILK)
			"jet": _jet(c,a+Vector2(s*25,-9),b,t,quiet)
			"starshot": _lance(c,a+Vector2(s*10,-18),b,t)
			"weld": _torch(c,a+Vector2(s*17,-13),b,t,v.value)

func study(c: Node2D,k: int,p: float):
	var t: float=(p-.42)/.34
	if k==R.SCOPE and p>.23 and t<0: _star(c,Vector2(24,-11),2,GOLD)
	if t<0 or t>1: return
	match k:
		R.LAYER: _star(c,Vector2(16,-6),3,YELLOW)
		R.POST: mail(c,Vector2(24+roundi(12*t),-19-roundi(6*sin(PI*t))),1)
		R.MIRAGE: _star(c,Vector2(24,-12),2,GLASS)
		R.WELDER: _torch(c,Vector2(18,-13),Vector2(24,-15),t,3)
		R.SCOPE: _lance(c,Vector2(11,-18),Vector2(23,-18),t,true)
		R.MAMMOTH: _jet(c,Vector2(23,-8),Vector2(35,-12),t,false,true)
