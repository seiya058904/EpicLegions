extends RefCounted
## The champion animation, telegraphs and blows share the actor's local clock.
const R=preload("res://game/roster.gd")
const Rules=preload("res://game/high_guards.gd")
const ATLAS=preload("res://art/units/wind_magic.png")
const INK:=Color("281933")
const GOLD:=Color("ffcd38")
const IVORY:=Color("fffad5")
const SUN:=Color("ffa237")
const RED:=Color("f4424f")
const PINK:=Color("ffa5a6")
const BLUE:=Color("50efeb")

static func piece(c: Node2D,index: int,x: int,y: int,side:=1):
	var src:=Rect2((index%8)*32,(index/8)*32+(128 if side<0 else 0),32,32)
	c.draw_texture_rect_region(ATLAS,Rect2(x-16,y-16,32,32),src)

static func event(f,e):
	var x: float=e.draw_tx
	var y: float=e.ty
	match e.type:
		"chess":
			f.flare(x,PINK,.56,67)
			for i in range(-2+e.value,3,2):
				f.play("poof",x+i*Rules.TILE,y+6,e.side,.73)
			f.shake=maxf(f.shake,1.23 if e.value==0 else .78)
		"lantern":
			f.flare(e.draw_x+19*e.side,GOLD,.56 if e.value else .25,52)
		"disperse":
			f.play("feathers",x,y,e.side)
			if e.value==0:
				f.play("spark",x,y+3,-e.side,.76)
				f.flare(x,BLUE,.47,47)
		"clap":
			f.play("land",x,y+1,e.side,.89)
			f.shock(x,y,GOLD,51)
			f.flare(x,SUN,.82,80)
			f.shake=maxf(f.shake,2.34)
		"jam":
			f.shock(x,y+8,BLUE,39)
			f.flare(x,BLUE,.44,64)
			f._rubble(x,y,6,-e.side)
			f.shake=maxf(f.shake,1.3)

static func feathers(c: Node2D,x: int,y: int,t: float,side: int):
	for i in 3:
		var dx:=roundi(side*(1-i)*t*17)
		var dy:=roundi(31*t*t-(20+11*(i%2))*t)
		if t<.84: piece(c,20+posmod(i+floori(t*4),4),x+dx,y+dy,side if i!=2 else -side)
		else: c.draw_rect(Rect2(x+dx,y+dy,2,2),INK)
		if t<.34:
			c.draw_rect(Rect2(x+dx*2,y-dy,2,3),IVORY if i%2 else GOLD)

static func projectile(c: Node2D,s,f,ink: bool):
	var x:=roundi(s.draw_x)
	var y:=roundi(s.draw_y)
	var p: float=s.phase
	var d: int=s.side if absf(s.draw_tx-s.draw_ox)<6 else signi(roundi(s.draw_tx-s.draw_ox))
	if not ink:
		f._light(c,x,y,15,GOLD,.52 if p<.24 else .17)
		return
	var key:=16+clampi(int(p*18),0,3) if p<.218 else 8+posmod(int(f.clock*22)+s.volley*3,8)
	if p>.14:
		for i in 2:
			var w:=4-i*2
			var tx:=x-d*(9+3*i)
			var ty:=y+(-2 if i==0 else 2)
			c.draw_rect(Rect2(tx-(w if d>0 else 0),ty,w,1),GOLD if i==0 else IVORY)
	piece(c,key,x,y,d)

static func guide_number(u) -> int:
	if u.phase<.42: return 0
	if u.charged and u.phase<Rules.SECOND: return 1
	return -1

static func ground(c: Node2D,u):
	var p: float=u.phase
	var x:=roundi(u.aim_x)
	var y:=roundi(u.aim_y)
	if u.kind==R.ROOK:
		var n:=guide_number(u)
		if n<0: return
		var notice: float=p/.42 if n==0 else (p-.42)/(Rules.SECOND-.42)
		var span:=roundi(smoothstep(0.,.16,notice)*16)
		for i in range(-2,3):
			var a:=x+i*Rules.TILE-10
			var active:=posmod(i,2)==n
			var top:=178-span
			var fill:=Color("b51340d4") if active else Color("fff2caa0")
			c.draw_rect(Rect2(a,top,Rules.TILE,span*2+1),fill)
			c.draw_rect(Rect2(a,top,Rules.TILE,1),IVORY if active else INK)
			c.draw_rect(Rect2(a,top+span*2,Rules.TILE,1),RED if active else INK)
			if active:
				c.draw_rect(Rect2(a+1,top,1,span*2+1),GOLD)
				c.draw_rect(Rect2(a+19,top,1,span*2+1),GOLD)
				if notice>.74: c.draw_rect(Rect2(a+2,top+1,17,span*2-2),Color("ff765968"))
	elif u.kind==R.MONARCH and p<.42:
		var radius:=int(Rules.CLAP)+(8 if u.charged else 0)
		var v:=clampi(y,168,186)
		c.draw_rect(Rect2(x-radius,v-3,2*radius+1,7),Color("851634c8"))
		c.draw_rect(Rect2(x-radius,v-3,2*radius+1,1),RED)
		c.draw_rect(Rect2(x-radius,v+3,2*radius+1,1),RED)
		for d in [-1,1]:
			c.draw_rect(Rect2(x+d*radius-1,v-7,3,15),INK)
			c.draw_rect(Rect2(x+d*radius,v-6,1,13),IVORY)
			for m in 4:
				var q:=radius-4-posmod(m*9+int(63*p),radius-8)
				for i in range(-3,4):
					c.draw_rect(Rect2(x+(q+absi(i))*d-1,v+i,2,1),IVORY if m%2==0 else GOLD)

static func tower(c: Node2D,x: int,t: float):
	if t<0 or t>=1: return
	var h:=roundi(31*(smoothstep(.0,.16,t)-smoothstep(.44,.78,t)))
	if h>0:
		c.draw_texture_rect_region(ATLAS,Rect2(x-16,179-h,32,h),Rect2(0,96,32,h))
	for i in 6:
		var a:=maxf(0,t-i*.025)
		var u:=x+roundi((i%3-1)*14*a+(4 if i%2 else -4))
		var v:=179-roundi((84+i%4*16)*a-107*a*a)
		if v>179: continue
		var w:=2 if t<.8 else 1
		c.draw_rect(Rect2(u-w,v-w,w*2+1,w*2+1),INK)
		c.draw_rect(Rect2(u-w+1,v-w+1,w*2-1,w*2-1),IVORY if i%2 else RED)

static func guides(c: Node2D,u):
	var p: float=u.phase
	if u.kind==R.ROOK:
		var n:=guide_number(u)
		if n<0: return
		var t: float=p/.42 if n==0 else (p-.42)/(Rules.SECOND-.42)
		for i in range(-2+n,3,2):
			var x:=roundi(u.aim_x)+i*Rules.TILE
			var y:=110+roundi(smoothstep(.08,.96,t)*10)
			piece(c,25,x,y)
			for m in range(-4,5):
				var w:=4-absi(m)
				c.draw_rect(Rect2(x+m,196,1,w+2),INK)
				if w: c.draw_rect(Rect2(x+m,196,1,w),GOLD)
			if t>.63:
				for j in range(-1,2):
					c.draw_rect(Rect2(x+j*4-1,y-10+absi(j)*2,2,3),IVORY)
	elif u.kind==R.MONARCH and p>=Rules.FIST_START and p<Rules.FIST_BACK:
		hands(c,u,p)
	elif u.kind==R.RAVEN and p<.42:
		for i in u.flock:
			var at:=Rules.ember(u,i)
			piece(c,16+posmod(int(p*21)+i,2),roundi(at.x),roundi(at.y),u.side)

static func hands(c: Node2D,u,p: float):
	var jam: bool=u.pulse<0
	var x:=roundi(u.draw_x-u.side*u.tilt*3)
	var y:=roundi(u.draw_y)
	var tx:=roundi(u.aim_x)
	var ty:=clampi(roundi(u.aim_y)-16,147,173)
	if jam:
		tx=roundi(lerpf(tx,u.mark.x,smoothstep(.42,.468,p)))
		ty=roundi(lerpf(ty,u.mark.y-19,smoothstep(.42,.468,p)))
	var reach:=Rules.CLAP+11.+(8. if u.charged else 0.)
	var cast:=smoothstep(Rules.FIST_START,.317,p)
	var meet:=smoothstep(.324,.42,p)
	var recoil:=smoothstep(.425 if jam else .466,.547,p)
	var retrieve:=smoothstep(.563,Rules.FIST_BACK,p)
	var offset:=lerpf(20.,reach,cast)
	offset=lerpf(offset,29. if jam else 11.,meet)
	offset=lerpf(offset,45. if jam else 27.,recoil)
	offset=lerpf(offset,20.,retrieve)
	var cx:=lerpf(x,tx,cast-retrieve)
	var base:=lerpf(y-20,ty,cast-retrieve)
	var key:=0
	if p>.17: key=1
	if p>.311: key=2
	if p>.362: key=3
	if p>=.42: key=3 if jam else 7
	if p>.451: key=5 if jam else 3
	if p>.477: key=6 if jam else 4
	if p>.591: key=5 if jam else 2
	if p>.64: key=1
	if p>.69: key=0
	for d in [-1,1]:
		var h:=8. if d*u.side<0 else 16.
		var arc: float=sin(cast*PI)*(21+h)+sin(retrieve*PI)*(12+h)
		arc+=sin(recoil*PI)*(12 if jam else 5)
		arc+=7.*cast*(1.-meet)
		var a:=roundi(cx+d*offset)
		var b:=roundi(base-arc)
		if p>.333 and p<.445:
			for i in 3:
				var w:=11-3*absi(i-1)
				c.draw_rect(Rect2(a+d*14-(w if d<0 else 0),b-4+4*i,w,1),GOLD if i!=1 else IVORY)
		piece(c,key,a,b,-d)
	if p>=.42 and p<.642:
		var t: float=(p-.42)/.222
		var rise:=roundi(11*sin(t*PI))
		if jam:
			for d in [-1,1]:
				var a: int=tx+d*roundi(21+12*t)
				var b:=ty-22-rise
				for i in range(-5,6):
					var w:=5-absi(i)
					var tail:=5 if absi(i)<=2 else 0
					c.draw_rect(Rect2(a-1-(tail if d>0 else w),b+i,w+tail+3,1),INK)
					if w>0: c.draw_rect(Rect2(a-(tail-1 if d>0 else w-1),b+i,w+tail-1,1),IVORY if i==-1 else BLUE)
			return
		for d in [-1,1]:
			if t<.5:
				for j in 5:
					c.draw_rect(Rect2(tx+(4+j)*d-1,ty-12-j,3,1),RED)
			piece(c,27,tx+d*roundi(16+14*t),ty-17-rise)
		if t<.83: piece(c,26,tx,ty-20-rise)

static func paint(c: Node2D,u,f,ink: bool):
	var p: float=u.phase if u.state=="attack" else -1.
	var x:=roundi(u.draw_x)
	var y:=roundi(u.draw_y)
	var col:=PINK if u.kind==R.ROOK else GOLD
	var hot:=p>=0 and p<.42
	if not ink:
		if u.kind==R.RAVEN:
			f._light(c,x+19*u.side,y-14,25,GOLD,.60 if hot else .31)
			if hot:
				for i in u.flock:
					var at:=Rules.ember(u,i)
					f._light(c,at.x,at.y,14,GOLD,.46)
			return
		f._light(c,x,y-24,31,col,.4 if hot else (.24 if u.awake else .14))
		if u.kind==R.ROOK and p>=0.:
			for i in range(-2,3):
				if (i&1)==1 and not u.charged: continue
				var q: float=p-(.42 if (i&1)==0 else Rules.SECOND)
				if q>-.1 and q<.22: f._light(c,u.aim_x+i*Rules.TILE,164,20,PINK,.51-absf(q)*2)
		elif u.kind==R.MONARCH and p>=.31 and p<.51:
			if u.pulse<0:
				for d in [-1,1]: f._light(c,u.mark.x+d*20,u.mark.y-18,19,BLUE,.26)
			else: f._light(c,u.aim_x,u.aim_y-14,37,GOLD,.38-absf(p-.42)*3.)
		return
	if u.awake:
		for i in 4:
			var k:=posmod(i*9+int(f.clock*22),36)
			var a:=x-14+9*i+roundi(sin(f.clock*4+i)*2)
			c.draw_rect(Rect2(a,y-6-k,2,2 if k<19 else 1),col if i%2 else RED)
	if u.kind==R.ROOK and p>=.42:
		for i in range(-2,3):
			if (i&1)==1 and not u.charged: continue
			var dt: float=p-(.42 if (i&1)==0 else Rules.SECOND)
			tower(c,roundi(u.aim_x)+i*Rules.TILE,dt/.247)
