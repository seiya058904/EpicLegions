extends "res://game/strokes.gd"
## Small stage props ride in the portrait strip of the unit atlas. All positions
## snap to the same 480x270 grid as the characters, even inside the book.
const R:=preload("res://game/roster.gd")
const ART:=preload("res://art/units/muster0.png")
const INK:=Color("201632")
const MILK:=Color("fffbe2")
const GOLD:=Color("ffbf3d")
const AZURE:=Color("3b91f5")
const ICE:=Color("a5faff")
const TEA:=Color("3ad397")
const PINK:=Color("ff8fa9")

func icon(c: Node2D,p: Vector2,i: int):
	c.draw_texture_rect_region(ART,Rect2(p.round()-Vector2(10,10),Vector2(20,20)),Rect2(1344+20*i,preload("res://game/cells.gd").BASE+60,20,20))

func event(f,e):
	var x: float=e.draw_tx
	var y: float=e.ty
	var life:=.32
	match e.type:
		"gong":
			f.flare(e.draw_x,GOLD,.46,48)
			life=.42
		"twirl":
			f.flare(x,PINK,.32,38)
			life=.41
		"flutter": life=.36
		"saucer": f.flare(x,AZURE,.27,35)
		"tiger":
			f.flare(x,GOLD,.35,39)
			life=.41
		"bubble": f.flare(x,ICE,.29,38)
		"lotus":
			f.flare(x,TEA,.47,51)
			if e.value: f._float_text(x,y-4,e.value,false)
			life=.52
		"pageant":
			f.flare(x,GOLD,.33+.11*e.value,62)
			f.shake=maxf(f.shake,.65+.18*e.value)
		"pearl": f.flare(x,GOLD,.36,37)
	emit_stroke(e,life)

func projectile(c: Node2D,f,s,ink: bool):
	var p:=Vector2(s.draw_x,s.draw_y).round()
	if not ink:
		if s.kind==R.DANCE: f._light(c,p.x,p.y,17,GOLD,.38)
		elif s.kind==R.KOI: f._light(c,p.x,p.y,13,TEA if s.returned else ICE,.31)
		return
	var v:=Vector2.from_angle(s.draw_angle)
	var frame:=posmod(floori(s.phase*7.),4)
	match s.kind:
		R.PLATE:
			for i in 2:
				var d:=p-v*(6+4*i)+Vector2(0,2*i+1)
				c.draw_line(d.round(),(d-v*6).round(),MILK if not i else AZURE)
			icon(c,p,frame)
		R.PUPPET:
			for i in 3:
				var d:=p-v*(6+4*i)+Vector2(0,(i+frame)%3-1)
				c.draw_line(d.round(),(d-v*5).round(),INK,2)
			icon(c,p,4+int(s.side<0))
		R.KOI:
			for j in 2:
				var d:=(p-v*(9+6*j)+Vector2(0,(j+frame)%3-2)).round()
				c.draw_rect(Rect2(d,Vector2(2,2)),TEA if s.returned else ICE)
				c.draw_rect(Rect2(d,Vector2.ONE),MILK)
			icon(c,p,7 if s.returned else 6)
		R.DANCE:
			for i in 3:
				var d:=(p-v*(7+4*i)).round()
				c.draw_rect(Rect2(d,Vector2(3-i,2)),AZURE if i==2 else GOLD)
			icon(c,p,8)

func sparks(c: Node2D,p: Vector2,t: float,count: int,r: int,color: Color,alternate: Color):
	for i in count:
		var a:=Vector2.from_angle(TAU*i/count)
		var start:=p+a*(2.+(r+2*(i%2))*t)
		var end:=start+a*(1.+sin(t*PI)*3.)
		c.draw_line(start.round(),end.round(),color if i%2==0 else alternate)
		if t<.5: c.draw_rect(Rect2(start.round(),Vector2.ONE),MILK)

func petals(c: Node2D,p: Vector2,t: float,side: int,count: int):
	for i in count:
		var angle:=PI*(1.1+.66*i/count)
		var tip:=Vector2(cos(angle)*side,sin(angle))*t*(17+i%3*6)
		tip.y+=t*t*18
		icon(c,p+tip,10+posmod(i+int(t*5),3))

func ripple(c: Node2D,p: Vector2,t: float,side: int,radius: int,hue: Color):
	for y in range(-radius,radius+1):
		var step:=roundi(3.8*float(y*y)/(radius*radius))
		var x:=roundi(t*(radius+5))-step
		var a:=p+Vector2(side*x,y)
		c.draw_rect(Rect2(a.round(),Vector2(2,1)),hue)
		if absi(y)<radius-1: c.draw_rect(Rect2((a+Vector2(side,0)).round(),Vector2.ONE),MILK)

# Native y anchors for the three embroidered stars on each of the nine
# wind-up frames in tools/revel.py. Each lit jewel becomes one projectile.
const ANCHORS:=[[-19,-21,-27],[-21,-26,-26],[-22,-29,-27],[-24,-32,-26],
	[-25,-32,-27],[-27,-32,-28],[-24,-30,-26],[-22,-27,-24],[-20,-21,-19]]

func charge(c: Node2D,p: Vector2,phase: float,side: int,n: int):
	if phase>=.42: return
	var frame:=mini(8,int(phase*9/.42))
	for i in mini(n,frame/2+1):
		var d:=p+Vector2((-16+i*9)*side-int(side<0),ANCHORS[frame][i])
		icon(c,d,8)
		if frame>5:
			c.draw_line(d-Vector2(0,3),d+Vector2(0,3),MILK)
			c.draw_line(d-Vector2(3,0),d+Vector2(3,0),MILK)

func unit(c: Node2D,u,x: int,y: int,now: float):
	if u.kind==R.DANCE and u.state=="attack" and u.pearls: charge(c,Vector2(x,y),u.phase,u.side,u.pearls)
	var mark:=Vector2(x,y-(40 if R.heavy(u.kind) else 28))
	if u.tiger_until>now:
		icon(c,mark,9)
		for i in u.claws:
			c.draw_rect(Rect2(mark+Vector2(-5+i*4,4),Vector2(4,3)),INK)
			c.draw_rect(Rect2(mark+Vector2(-4+i*4,5),Vector2(2,1)),GOLD)
		mark.x+=10
	if u.hushed_until>now:
		for i in 2:
			for k in range(-3,4):
				var point:=mark+Vector2(k,3-absi(k)-i*4)
				c.draw_rect(Rect2(point-Vector2(0,1),Vector2(1,4)),INK)
				c.draw_rect(Rect2(point,Vector2(1,2)),GOLD if i else MILK)

func draw(c: Node2D,calm: bool):
	for v in strokes:
		var t:=v.age/v.life
		var p:=v.b.round()
		var side:=v.side
		match v.key:
			"gong":
				var origin:=v.a.round()+Vector2(11*side,-11)
				for i in (2 if calm else 3):
					var w:=t*1.47-.225*i
					if w>0. and w<1.: ripple(c,origin,w,side,11-i*2,GOLD)
			"muffle":
				for s in [-1,1]:
					if t<.7: ripple(c,p,.68*t,s,4,AZURE)
			"saucer":
				sparks(c,p,t,4+2*v.value,10+2*v.value,ICE,AZURE)
			"twirl","flutter":
				petals(c,p,t,side,4 if calm else 7)
				if v.key=="twirl" and t<.55:
					var last:=p+Vector2(-side*27,1)
					for j in 9:
						var pt:=(p+Vector2(side*(j*3-24),sin((j+1)*PI/10)*(8.-t*3)-j*.42)).round()
						c.draw_line(last,pt,PINK,2)
						c.draw_line(last+Vector2(0,1),pt+Vector2(0,1),MILK)
						last=pt
			"tiger":
				sparks(c,p,t,6,13,GOLD,INK)
			"rake":
				for i in 3:
					var start:=(p+Vector2((i*5-10+t*12)*side,9-t*11)).round()
					var end:=start+Vector2(6*side,-7)
					c.draw_line(start,end,INK,3)
					c.draw_line(start,end,GOLD if t>.34 else MILK)
			"bubble": sparks(c,p,t,6,9,ICE,AZURE)
			"lotus":
				sparks(c,p,t,6,13,TEA,ICE)
				icon(c,p-Vector2(0,t*16.),7)
			"pageant":
				sparks(c,p,t,6,9,GOLD,MILK)
			"pearl":
				sparks(c,p,t,6 if calm else 10,12+v.value*3,AZURE,GOLD)

func study(c: Node2D,k: int,phase: float):
	if k==R.DANCE: charge(c,Vector2.ZERO,phase,1,3)
	var t:=(phase-.42)/.37
	if t<0 or t>=1.: return
	match k:
		R.GONG:
			ripple(c,Vector2(16,-11),t*.66,1,9,GOLD)
			if t>.22: ripple(c,Vector2(15,-11),(t-.22)*.55,1,6,GOLD)
		R.PLATE: icon(c,Vector2(17+17*t,-17-9*sin(t*PI)),posmod(int(t*6),4))
		R.PARASOL: petals(c,Vector2(5,-13),t,1,6)
		R.PUPPET: icon(c,Vector2(22+18*t,-20-9*sin(t*PI)),4)
		R.KOI: icon(c,Vector2(20+16*sin(t*PI),-16-t*14),6+int(t>.54))
		R.DANCE:
			for i in 3:
				var w:=t*1.12-i*.048
				if w>0 and w<1:
					var d:=Vector2(26+w*20,-19+(i-1)*(5.+10.*w)-4.*w)
					c.draw_line(d.round(),(d-Vector2(6,(i-1)*4-1)).round(),GOLD)
					icon(c,d,8)

func scenery(c: Node2D,k: int,x: int,y: int,time: float):
	# Animate only the margins. Never obscure the tiger's leap or the ribbon kick.
	match k:
		R.GONG:
			for j in 4:
				var t:=fposmod(time*.23+j*.278,1.)
				var u:=x+34+roundi(t*36+7*sin(t*11+j))+(87 if j%2 else 0)
				var h:=y+3+roundi(t*71)
				var d:=1 if sin(t*9+j)>.23 else -1
				c.draw_line(Vector2(u,h),Vector2(u+d*3,h-2),Color("70a649"))
				c.draw_rect(Rect2(u+d,h-1,2,1),Color("d0e478"))
		R.PLATE:
			for j in 2:
				var t:=sin(time*3+j*2.)
				if t>0: c.draw_rect(Rect2(x+10+160*j,y+50+roundi(3*t),2,4),MILK)
		R.PARASOL,R.KOI:
			for j in 6:
				var t:=fposmod(time*.52+j*.321,1.)
				var w:=roundi(8*sin(t*PI))
				if w<=0: continue
				var u:=x+(35 if j%2==0 else 134)+roundi(11*t)+j
				var h:=y+69+j%3*3 if k==R.PARASOL else y+78+j%3*4
				c.draw_rect(Rect2(u,h,w,1),MILK if k==R.PARASOL else ICE)
		R.DANCE:
			for j in 2:
				var t:=fposmod(.5*time+.51*j,1.)
				if t<.68: sparks(c,Vector2(x+24+140*j,y+21-j*3),t/.68,8,12,GOLD if not j else ICE,MILK)
