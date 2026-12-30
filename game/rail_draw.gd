extends RefCounted
## The same 60 Hz clock schedules boarding, wheels, drifts and smoke. There are
## no live particle nodes on the chart and no easing that can drift over a pause.
const MAP:=preload("res://art/land/express.png")
const Rail=preload("res://game/railway.gd")
const Sea=preload("res://game/sea_draw.gd")
const PLATFORM:=[105,104,113,99,114,119,115,120]
const BLUE:=Color("361f46")
const GOLD:=Color("ffd552")
const LIGHT:=Color("fffee3")
const PEACH:=Color("ff957f")
const AIR:=Color("c0ffff")
const MOTES:=[LIGHT,PEACH,GOLD,Color("ff653a"),LIGHT,GOLD,AIR,Color("efe1ff")]

static func puff(c: Node2D,x: int,y: int,n: int,shade: Color):
	var size:=n*2+1
	c.draw_rect(Rect2(x-n,y-n+1,size,size-2),shade)
	c.draw_rect(Rect2(x-n+1,y-n,size-2,size),shade)

static func loco(c: Node2D,k: int,x: int,y: int,t: float,guest: int=-1):
	if x>481 or x< -169: return
	var j:=posmod(floori(t*15),4)
	c.draw_texture_rect_region(MAP,Rect2(x,y-32,112,32),Rect2(j*112,256+32*k,112,32))
	if guest>=0:
		var step:=1 if fposmod(t,1.125)<.31 else 0
		c.draw_texture_rect_region(MAP,Rect2(x+36,y-26,22,20),Rect2(guest*22,740+20*step,22,20))
	for i in 6:
		var age:=fposmod(t*1.47+i/6.,1.)
		var u:=x+9+roundi(age*43)
		var v:=y-26-roundi(19*age-3*sin(age*5))
		var shade:=Color(AIR if k==6 else LIGHT,.95*(1.-age*age))
		if k==6:
			c.draw_rect(Rect2(u,v,4,4),shade,false)
		elif k==7:
			c.draw_rect(Rect2(u-2,v,5,1),shade)
			c.draw_rect(Rect2(u,v-2,1,5),shade)
		else:
			puff(c,u,v,2+int(age*5),shade)
			puff(c,u-3,v+2,2+int(age*3),Color("c4cbdd87")*Color(1,1,1,shade.a))

static func chart(c: Node2D,t: float):
	c.draw_texture_rect_region(MAP,Rect2(0,0,480,188),Rect2(0,0,480,188))
	for j in 13:
		var x:=27+(j*283)%420
		var y:=40+(j*77)%94
		var a:=sin(t*1.9+j*2.48)
		if a<.6: continue
		c.draw_rect(Rect2(x-2,y,5,1),Color(LIGHT,a))
		c.draw_rect(Rect2(x,y-2,1,5),Color(GOLD,a))
	# A little night service runs on the lower border.
	var x:=484-posmod(roundi(t*32),637)
	c.draw_rect(Rect2(0,174,480,2),Color("352657"))
	c.draw_rect(Rect2(0,175,480,1),GOLD)
	loco(c,7,x,174,t)

static func cog(c: Node2D,x: int,y: int,t: float):
	var f:=posmod(floori(t*11),12)
	c.draw_texture_rect_region(MAP,Rect2(x-26,y-26,52,52),Rect2(f%6*52,512+f/6*52,52,52))

static func shoal(c: Node2D,x: int,y: int,t: float,k: int):
	var color:=Color("13558b") if k<3 else Color("ffbe48")
	var tail:=roundi(sin(t*3+k*1.5))
	var w:=15 if k<3 else 7
	var h:=4 if k<3 else 2
	if k>=3:
		c.draw_rect(Rect2(x+1,y-2,5,4),color)
		c.draw_rect(Rect2(x,y-1,9,2),color)
		c.draw_rect(Rect2(x+8,y-2+tail,2,4),color)
		c.draw_rect(Rect2(x+1,y-2,3,1),LIGHT)
		return
	c.draw_rect(Rect2(x+2,y-h,w,h*2),color)
	c.draw_rect(Rect2(x,y-h+1,w+6,2*h-2),color)
	c.draw_rect(Rect2(x+3,y-h-1,w-4,2*h+2),color)
	c.draw_rect(Rect2(x+w+4,y-h+tail,3,h),color)
	c.draw_rect(Rect2(x+w+7,y-h-2+tail,3,3),color)
	if k<3:
		c.draw_rect(Rect2(x+6,y+3,5,1),AIR)
		c.draw_rect(Rect2(x+9,y+4,9,1),AIR)

static func planetarium(c: Node2D,t: float,x: int,y: int):
	# Split each orbital path at its near plane to pass in front of the sun.
	for j in 2:
		if j==1:
			puff(c,x,y,9,Color("d87540"))
			puff(c,x-1,y-1,8,GOLD)
			puff(c,x-3,y-3,4,LIGHT)
		for k in 2:
			var prev:=Vector2.ZERO
			for i in 25:
				var a: float=(i/24.0+j)*PI
				var px:=cos(a)*(28 if k==0 else 21)
				var py:=sin(a)*(8 if k==0 else 13)
				var pos:=Vector2(x,y)+Vector2(px,py).rotated(.31+t*.094 if k==0 else -1.03+t*.19).round()
				if i>0: c.draw_line(prev,pos,Color("ac5d42") if j==1 else GOLD,2)
				if i>0: c.draw_line(prev,pos,LIGHT if j==1 else Color("d27b36"))
				prev=pos

static func distant(c: Node2D,i: int,t: float,pan: float,local_only:=false):
	var u:=roundi(pan*4)
	match i:
		1:
			for n in 8:
				var x:=156-u+n*7+roundi(sin(t+n)*4)
				c.draw_rect(Rect2(x,121+n*2,10,1),Color("ffd89d89"))
		4:
			var px:=127+roundi(27*sin(t*.17))-u
			var py:=54+roundi(6*cos(t*.49))
			c.draw_texture_rect_region(MAP,Rect2(px-19,py-18,38,59),Rect2(322,522,38,59))
		5:
			cog(c,142-u,68,t)
			cog(c,339-u,77,-t)
			for x in [92,349,403]:
				for j in 4:
					var a:=fposmod(t*.7+.25*j+x*.074,1.0)
					var y0:=62 if x==403 else (33 if x==349 else 35)
					puff(c,x+roundi(9*a)-u,y0-roundi(a*23),3+int(a*4),Color(1.,.53,.31,.71*(1.-a)))
		6:
			var pos:=fposmod(t*.192,TAU)
			var wx:=roundi(141*cos(pos))-u+176
			var wy:=65+roundi(5*sin(pos*4))
			var frame:=posmod(floori(t*5.),8)
			var forward:=pos<PI
			c.draw_texture_rect_region(MAP,Rect2(wx,wy-20,128 if forward else -128,48),Rect2(frame%4*128,616+frame/4*48,128,48))
			for n in 3: shoal(c,wx+(105+n*23 if forward else -n*23),wy-17+n%2*9,t,n)
			for n in 9: shoal(c,497-posmod(roundi(t*25)+n*11,560),91-roundi(7*cos(n+t)),t,n+4)
		7:
			c.draw_rect(Rect2(142-u,82,7,38),Color("d59057"))
			c.draw_rect(Rect2(144-u,82,2,38),GOLD)
			c.draw_rect(Rect2(130-u,115,31,4),GOLD)
			planetarium(c,t,145-u,78)
	var delta:=fposmod(t-Rail.FIRST+12.,Rail.INTERVAL)-12.
	var x:=roundi(39.-delta*53)-u
	var guest:=i+(0 if local_only or Rail.local_service(t-delta) else 8)
	loco(c,i,x,PLATFORM[i],t,guest if delta<0 else -1)

# Keep the ticket in world space between the carriage and gate. The crest
# is attached to the summoned unit, so a rider or a flight cannot outrun it.
static func greeting(c: Node2D,b,pan: float,calm: bool):
	if b.result!=0: return
	var dt: float=b.arrival-b.elapsed
	var age: float=b.elapsed-b.welcomed
	var pos: Vector2
	var frame:=0
	if dt>0 and dt<.61 and Rail.available(b) and not calm:
		var fraction:=1.-dt/.61
		var origin:=Vector2(118-roundi(pan*4),PLATFORM[b._stage]-12)
		pos=(origin.lerp(Vector2(53,139),fraction)-Vector2(0,20*sin(PI*fraction))).round()
		frame=posmod(int(fraction*8),4)
		for i in 3:
			var t:=maxf(fraction-.054*(i+1),0)
			var q:=(origin.lerp(Vector2(53,139),t)-Vector2(0,20*sin(PI*t))).round()
			c.draw_rect(Rect2(q,Vector2(2,2)),GOLD if i==0 else LIGHT)
	elif age>=0. and age<1.34:
		var u=b._living.get(b.passenger_id)
		if u==null or u.hp<=0: return
		var high:=41 if Rail.R.heavy(u.kind) else (32 if Rail.R.soaring(u.kind) else 29)
		pos=Vector2(roundi(u.draw_x),roundi(u.draw_y)-high)
		frame=5
		if not calm:
			frame=4+posmod(int(age*9),2)
			pos.y-=roundi(7*smoothstep(1.,1.34,age)+sin(age*6))
	else: return
	var alpha:=1.-smoothstep(1.1,1.34,age) if frame>=4 else 1.
	c.draw_texture_rect_region(MAP,Rect2(pos-Vector2(14,9),Vector2(28,18)),Rect2(224+frame*28,712,28,18),Color(1.,1.,1.,alpha))

static func details(c: Node2D,i: int,t: float,pan: float):
	var u:=roundi(pan*8)
	match i:
		2:
			Sea.spray(c,239-u,125,3,16,t)
			Sea.spray(c,215-u,135,52,13,t)
		3:
			var frame:=posmod(floori(t*11),12)
			c.draw_texture_rect_region(Sea.CHART,Rect2(123-u,111,42,42),Rect2(frame*42,309,42,42),Color(1,.94,.9,.86))
		6:
			for j in 15:
				var a:=fposmod(t*.22+j*.318,1.)
				var x:=posmod(j*131,477)+roundi(sin(a*7)*4)
				var y:=roundi(145-122*a)
				var w:=2+j%3
				c.draw_rect(Rect2(x,y,w,w),Color(AIR,.43+.2*sin(a*7)),false)
		7:
			for j in 3:
				var f:=fposmod(t*.34+j*.253,1.)
				if f>.18: continue
				var x:=133+130*j-roundi(420*f)
				var y:=32+roundi(190*f)
				c.draw_line(Vector2(x,y),Vector2(x+12,y-5),Color(PEACH,.5))
				c.draw_rect(Rect2(x,y,2,1),LIGHT)
	for j in (38 if i==4 else 14):
		var x:=posmod(119*j+roundi(t*(j%5+6)),481)
		var y:=posmod(57*j+roundi(t*(j%8+6)),121)+35
		if i>=5: y=183-y
		var col: Color=MOTES[i]
		col.a=.49+.36*sin(t*2+j)
		c.draw_rect(Rect2(x,y,1+j%2,1),col)
		if i==3: c.draw_rect(Rect2(x-1,y-1,2,1),GOLD)

static func emblem(c: Node2D,x: int,y: int,i: int,t: float,damage: int):
	if damage==2: return
	match i:
		0:
			Sea.face(c,41+x,y+93,11,t)
			for j in 4:
				var age:=fposmod(t*.71+j*.25,1.)
				puff(c,56+x-roundi(9*age),36+y-roundi(age*14),2+int(3*age),Color(LIGHT,.9*(1.-age)))
		1:
			if fposmod(t,3.84)>.3 and fposmod(t,3.84)<.46:
				for k in [27,55]:
					puff(c,k+x,y+62,5,Color("bedb4c"))
					c.draw_rect(Rect2(k-4+x,y+63,9,2),BLUE)
		2,6,7:
			var px:=41+x+roundi(6*sin(t))
			var py:=y+(63 if i==2 else (77 if i==6 else 74))+roundi(4*sin(t*1.4))
			var e:=roundi(maxf(0,cos(t*3))*4)
			if e>0:
				c.draw_rect(Rect2(px-e,py,2*e+1,1),LIGHT)
				c.draw_rect(Rect2(px,py-e,1,e*2+1),LIGHT)
		3:
			for k in 3:
				var a:=fposmod(t+float(k)/3,1.)
				c.draw_rect(Rect2(x+45+roundi(3*sin(a*5)),y+88-roundi(8*a),2,2),Color(LIGHT,1.-a))
		4:
			c.draw_rect(Rect2(x+40,y+93,3,3),Color(PEACH,.53+.34*sin(t*3)))
		5:
			for k in [29,53]:
				c.draw_rect(Rect2(k-4+x,y+78,9,5),Color(1.,.6,.12,.21+.18*cos(t*4)))
