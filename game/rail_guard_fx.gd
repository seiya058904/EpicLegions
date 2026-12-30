extends RefCounted
## Each motif uses the same sites and windows as the actual damage. It is
## drawn from the caster's local time, including when frost slows a swing.
const R:=preload("res://game/roster.gd")
const G:=preload("res://game/guardians.gd")
const PAPER:=Color("fffde7")
const GOLD:=Color("ffda52")
const PINK:=Color("ff709d")
const GLASS:=Color("61f6ee")
const EDGE:=Color("312249")
const OCEAN:=Color("237cca")
const ROSE:=Color("bd3267")
const HOT:=Color("ff8736")

static func event(f,e):
	var x: float=e.draw_tx
	var y: float=e.ty
	match e.type:
		"facet":
			f.play("spark",x,y-8,e.side,.8)
		"prism":
			if e.value==0:
				f.play("crack",e.draw_x,e.y-19,e.side,.86)
				f.play("poof",x,y,e.side,.65)
			else:
				f.shock(x,y,PINK,46)
				f.flare(x,GLASS,.65,68)
		"quench":
			f.play("frost",e.draw_x,e.y-6,e.side,.8)
			f.play("poof",e.draw_x-10*e.side,e.y-16,-e.side,.9,.13)
			f.flare(e.draw_x,GLASS,.44,55)
		"anvil":
			f.play("land",x,y,e.side,.91)
			f._rubble(x,y,9,e.side)
			f.shock(x,y,HOT,40)
			f.flare(x,HOT,.8,82)
			f.shake=maxf(f.shake,2.2 if e.value==0 else 1.65)
		"meteor":
			f.shock(x,y,GLASS,42)
			f.flare(x,GOLD,.76,71)
			f.play("spark",x,y,e.side)
			f.shake=maxf(f.shake,1.45 if e.value>0 else .68)

static func diamond(c: Node2D,x: int,y: int,r: int,col: Color):
	for i in range(-r,r+1):
		var w: int=roundi(r*.67*pow(1.-absf(i)/r,2.))
		c.draw_rect(Rect2(x-w-1,y+i,2*w+3,1),EDGE)
		c.draw_rect(Rect2(x-w,y+i,2*w+1,1),col)
	c.draw_rect(Rect2(x,y-r+1,1,2*r-1),PAPER)

static func orbit(c: Node2D,x: int,y: int,r: float,t: float,col: Color,edge: Color):
	for i in 24:
		var angle: float=i*TAU/24+t*1.53
		var dx:=roundi(cos(angle)*r)
		var dy:=roundi(sin(angle)*r*.31)
		var w:=2 if absi(dx)>r*.75 else 4
		c.draw_rect(Rect2(x+dx-1,y+dy-1,w+1,3),edge)
		c.draw_rect(Rect2(x+dx,y+dy,w-1,1),PAPER if i%4==0 else col)

static func ground(c: Node2D,u):
	var p: float=u.phase
	var x:=roundi(u.aim_x)
	var y:=roundi(u.aim_y)
	match u.kind:
		R.MOTH:
			if p>=.42: return
			orbit(c,x,y,G.PRISM,p*3,PINK,ROSE)
			orbit(c,x,y,5.+p*43,-p*3,GLASS,OCEAN)
		R.SMITH:
			if p>=G.REPRISE or (p>=.42 and not u.charged): return
			var repeat:=p>=.42
			var pt:=Vector2i(u.mark) if repeat else Vector2i(x,y)
			var t: float=(p-.42)/(G.REPRISE-.42) if repeat else p/.42
			var col:=GLASS if u.chill>0 else HOT
			orbit(c,pt.x,pt.y,G.ANVIL,t,col,EDGE)
			for i in range(-3,4):
				var h:=2+roundi(4*t)
				c.draw_rect(Rect2(pt.x+i*5-2,pt.y-h,3,h),EDGE)
				c.draw_rect(Rect2(pt.x+i*5-2,pt.y-h,3,2),col)
		R.ASTRAL:
			for i in (3 if u.charged else 2):
				var t: float=p-G.FALL[i]
				if t>0 or t<-.38: continue
				var pt:=G.site(u,i)
				orbit(c,roundi(pt.x),roundi(pt.y),G.STAR,t*3,GOLD if t>-.18 else GLASS,EDGE)

static func guides(c: Node2D,u):
	if u.pulse<0: return
	var p: float=u.phase
	var x:=roundi(u.aim_x)
	var y:=roundi(u.aim_y)
	match u.kind:
		R.MOTH:
			if p<.42:
				diamond(c,x,y-29+roundi(8*p),2+roundi(p*4),PINK if u.shield>0 else GLASS)
		R.SMITH:
			if p>=G.REPRISE or (p>=.42 and not u.charged): return
			if p>=.42: x=roundi(u.mark.x)
			for i in [-1,1]:
				for j in 5:
					var h: int=x+i*(20+absi(j-2))
					c.draw_rect(Rect2(h-1,y-8+j,4,2),EDGE)
					c.draw_rect(Rect2(h,y-8+j,2,1),GLASS if u.chill>0 else GOLD)
		R.ASTRAL:
			for i in (3 if u.charged else 2):
				var t: float=G.FALL[i]-p
				if t<.11 or t>.38: continue
				var pt:=G.site(u,i)
				diamond(c,roundi(pt.x),roundi(pt.y-21-t*35),3,GLASS if t>.19 else GOLD)

static func paint(c: Node2D,u,f,ink: bool):
	var s: int=u.side
	var p: float=u.phase if u.state=="attack" and u.pulse>=0 else -1.
	var col:=PINK if u.kind==R.MOTH else (HOT if u.kind==R.SMITH else GLASS)
	var x:=roundi(u.draw_x)
	var y:=roundi(u.draw_y)
	if not ink:
		var l:=.47 if p>0 and p<.42 else (.24 if u.awake else .12)
		f._light(c,x,y-22,31,col,l*(.45 if f.calm else 1.))
		if p>0 and p<.42: f._light(c,u.aim_x,u.aim_y-5,29,col,p*(.42 if f.calm else .91))
		return
	if u.awake:
		for i in 5:
			var n:=posmod(i*11+int(f.clock*24),37)
			var a:=x-14+i*7+roundi(sin(f.clock*4+i)*2)
			c.draw_rect(Rect2(a,y-7-n,2,2 if n<18 else 1),col if i%2 else GOLD)
	if p<0: return
	var tx:=roundi(u.aim_x)
	var ty:=roundi(u.aim_y)
	match u.kind:
		R.MOTH:
			if p<.42 and u.shield>0:
				for k in 3:
					var n:=k*TAU/3+p*10
					diamond(c,x+roundi(cos(n)*21),y-22+roundi(sin(n)*14),2,PINK if k==0 else GLASS)
			if p>=.42 and p<.66 and u.pulse>0: prism(c,tx,ty,(p-.42)/.24,u.pulse>1)
		R.SMITH:
			if p>.29 and p<.56: forge(c,x,y,tx,ty,s,(p-.42)/.13)
			if u.charged and p>.56 and p<.83: forge(c,x,y,roundi(u.mark.x),ty,s,(p-G.REPRISE)/.13)
		R.ASTRAL:
			for i in (3 if u.charged else 2):
				var site:=G.site(u,i)
				star(c,roundi(site.x),roundi(site.y),s,(p-G.FALL[i])/.137)

static func prism(c: Node2D,x: int,y: int,t: float,full: bool):
	var height: float=smoothstep(0.,.24,t)*(1.-smoothstep(.46,.98,t))
	for k in range(-2,3):
		var h:=maxi(2,roundi((34-7*absi(k))*height*(1. if full else .38)))
		for i in h:
			var u:=x+k*(6+roundi(i*.3))
			var w:=1+roundi((1.-absf(.61-float(i)/h)*1.74)*4.)
			w=maxi(w,0)
			c.draw_rect(Rect2(u-w-1,y-i,2*w+3,1),EDGE)
			c.draw_rect(Rect2(u-w,y-i,2*w+1,1),PINK if k%2 else GLASS)
			c.draw_rect(Rect2(u,y-i,w,1),ROSE if k%2 else OCEAN)
			c.draw_rect(Rect2(u-w,y-i,1,1),PAPER)
	if full and t>.15 and t<.9:
		for i in 5:
			var a:=PI*(.08+.21*i)
			diamond(c,x+roundi(cos(a)*(24+18*t)),y-roundi(sin(a)*(28+24*t)-9*t*t),2,GOLD)

static func forge(c: Node2D,x: int,y: int,tx: int,ty: int,s: int,t: float):
	if t<0.:
		var arc:=clampf(1.+t,0,1)
		for i in 23:
			var q:=arc-i*.024
			if q<0: break
			var h:=x+roundi(sin(q*PI*.55)*33*s)
			var k:=y-roundi(7.+cos(q*PI*.5)*34)
			c.draw_rect(Rect2(h,k,2 if i>15 else 3,2),HOT)
			if i<15: c.draw_rect(Rect2(h,k-1,2,1),PAPER)
		return
	for j in range(-3,4):
		var h:=roundi((1.-t)*(24-3*absi(j)))
		for i in h:
			var a:=tx+j*4+roundi(i*j*.42)
			var w:=1+roundi(3*(1.-float(i)/h))
			c.draw_rect(Rect2(a-w,ty-i,2*w,1),HOT)
			c.draw_rect(Rect2(a,ty-i,w,1),GOLD if i>4 else PAPER)

static func star(c: Node2D,x: int,y: int,s: int,t: float):
	if t< -1.0 or t>=1.: return
	if t<0:
		var a:=x+roundi(60*t*s)
		var b:=y+roundi(83*t)
		for i in 27:
			var w:=maxi(1,4-i/7)
			var h:=a-roundi(i*.73)*s
			c.draw_rect(Rect2(h-w,b-i,2*w+1,1),HOT if i<19 else GOLD)
			c.draw_rect(Rect2(h-w+1,b-i,w,1),PAPER if i<12 else GOLD)
			if i%3!=0: c.draw_rect(Rect2(h+6*s,b-i+4,2,1),GLASS)
		diamond(c,a,b,6,GOLD)
	else:
		var grow: float=smoothstep(0,.12,t)*(1-smoothstep(.18,1,t))
		var h:=4+roundi(grow*21)
		for i in h:
			var w:=roundi(19*pow(1.-float(i)/h,4))
			c.draw_rect(Rect2(x-w-1,y-i,2*w+3,1),GOLD)
			c.draw_rect(Rect2(x-w/2,y-i,w+1,1),PAPER)
		for j in 8:
			var n:=j*PI/4+t*.62
			var a:=x+roundi(cos(n)*(7+t*26))
			var b:=y-9+roundi(sin(n)*(6+t*13)-16*t+5*t*t)
			diamond(c,a,b,2 if t<.75 else 1,GLASS if j%2==0 else GOLD)
