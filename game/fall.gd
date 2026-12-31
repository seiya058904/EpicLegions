extends RefCounted
## Destruction is a function of the fixed-step battle clock. The last intact
## roof, regional keystone, bouncing pieces and embers have independent timing.
const PARTS:=preload("res://art/land/fragments.png")
const KEEPS:=preload("res://art/land/keeps.png")
const ROOFS:=[3,1,1,0,4,3,5,3,0,1,1,5,3,1,4,5,1,1,3,1,4,5,3,5,1,1,3,1,3,3,5,5]
const TOP:=[64,67,62,78,68,70,73,57,62,64,74,67,72,92,69,75,56,59,83,76,92,76,80,77,58,77,79,81,93,94,82,78]
const CRACK:=[Vector2(53,168),Vector2(57,151),Vector2(53,142),Vector2(62,133),Vector2(49,126),Vector2(53,119),Vector2(39,109),Vector2(43,101),Vector2(37,91)]

static func part(c: Node2D,row: int,step: int,x: int,y: int,col: Color):
	c.draw_texture_rect_region(PARTS,Rect2(x-16,y-16,32,32),Rect2((step&15)*32,row*32,32,32),col)

static func split(c: Node2D,x: int,y: int,stage: int,team: int,damage: int,tint: Color,age: float):
	var src:=team*320+80*damage+(stage/12)*640
	# Masonry has interleaved vertical joints. A whole central course holds
	# up the crest after the arch has started to fail.
	var sign_x:=1-2*team
	for row in 7:
		var top:=27+22*row
		var offset: int=[4,13,8,2,11,6,14][row]
		for col in 5:
			var a:=maxi(0,20*col-offset)
			var b:=mini(80,20*(col+1)-offset)
			var seed:=(row*7+col*13+stage*3)%17
			var t:=maxf(0.0,age-.086-(6-row)*.038-seed*.002)
			var dx:=roundi((col*12-19+seed-8-sign_x*5)*t)
			var dy:=roundi(545*t*t-(12+seed*2)*t)
			var h:=mini(22,181-top-dy)
			if h<=0: continue
			var color:=tint.darkened(minf(.47,t*.9))
			color.a=1.0-smoothstep(.40,.60,t)
			if row<=2 and a<50 and b>30:
				color.a*=1.0-smoothstep(.22,.315,age)
			c.draw_texture_rect_region(KEEPS,Rect2(x+a+dx,y+top+dy,b-a,h),Rect2(src+a,184*(stage%12)+top,b-a,h),color)

static func fissure(c: Node2D,x: int,y: int,team: int,age: float,calm: bool):
	if age<0 or age>.225: return
	var center:=Vector2(x+team*79,y)
	var sign_x:=1-2*team
	var power:=.52 if calm else 1.0
	var gold:=Color("ff952b")
	var white:=Color("fff9cc")
	gold.a=power
	white.a=power
	for i in mini(8,1+int(age*77)):
		var p: Vector2=center+CRACK[i]*Vector2(sign_x,1)
		var q: Vector2=center+CRACK[i+1]*Vector2(sign_x,1)
		c.draw_line(p,q,gold,3)
		c.draw_line(p,q,white)
	if age<.068: return
	var t:=(age-.068)/.157
	var size:=roundi(1.0+sin(t*PI)*58.0)
	var point:=center+Vector2(42*sign_x,141)
	for axis in 2:
		var dy:=Vector2(0,1) if axis==0 else Vector2(1,0)
		c.draw_line(point-dy*size,point+dy*size,gold,3)
		c.draw_line(point-dy*size,point+dy*size,white)

static func marker(stage: int,team: int,age: float) -> Vector3i:
	# The keystone is dislodged separately. It bounces twice and remains in the pile.
	var direction:=1-2*team
	var t:=clampf(age-.28,0.0,1.03) if age>=0 else 1.03
	var step:=mini(15,roundi(t*23.5))
	var x:=team*400+40-direction*roundi(20.0*smoothstep(0,.89,t)-17.*sin(PI*minf(t/.63,1.)))
	var top: int=TOP[stage] if team else 74
	var y:=160.
	if t<.63:
		var a:=t/.63
		y=lerpf(top,160.,a)-4.*a*(1.-a)*46.
	elif t<.89:
		var a:=(t-.63)/.26
		y-=4.*a*(1.-a)*14.
	elif t<1.03:
		var a:=(t-.89)/.14
		y-=4.*a*(1.-a)*3.
	return Vector3i(x,roundi(y),step*direction)

static func keystone(c: Node2D,stage: int,team: int,age: float):
	var m:=marker(stage,team,age)
	part(c,stage+team*TOP.size(),m.z,m.x,m.y,Color.WHITE)

static func trajectory(seed: int,team: int,t: float) -> Vector3i:
	# Ballistic motion is evaluated directly so seek, pause and replay agree.
	var upward:=75.+(seed*31)%110
	var high:=94.+(seed*43)%57
	var floor_y:=173+(seed*27)%15
	var hit:=(upward+sqrt(upward*upward+1160.*(floor_y-high)))/580.
	var bounce:=.19+(seed%4)*.026
	var left:=t-hit
	var dy:=high-upward*t+290.*t*t
	if left>=0:
		var arc:=clampf(left/bounce,0,1)
		dy=floor_y-4.*arc*(1.-arc)*(6+seed%9)
	var direction:=1-2*team
	var speed:=float(15+seed*31%111)
	if seed%4==0: speed=-28.
	var dx:=roundi(speed*(minf(t,hit)+clampf(left,0,bounce)*.45))
	return Vector3i(40+team*400+direction*(dx+(seed*37)%25-12),roundi(dy),roundi(minf(t,hit+bounce)*(14+seed%12))*direction)

static func fragments(c: Node2D,stage: int,team: int,age: float):
	if age<.14 or age>1.86: return
	for j in 8:
		var seed:=j+stage*17
		var t:=age-.145-(seed%5)*.044
		if t<0 or t>1.33: continue
		var p:=trajectory(seed,team,t)
		var col:=Color.WHITE
		col.a=1-smoothstep(1.04,1.33,t)
		var material: int=ROOFS[stage] if team else 2
		if j%3==0: material=3 if team else 0
		elif j%4==0: material=1
		var shadow_color:=Color("25163164")
		shadow_color.a*=col.a
		c.draw_rect(Rect2(p.x-5,176+seed%8,10,2),shadow_color)
		part(c,TOP.size()*2+material,p.z,p.x,p.y,col)
	# The largest piece stays visible above the plume, then lodges behind the army.
	if age>=.28 and age<.91: keystone(c,stage,team,age)

# A blue standard rises from the wreck only after the keystone settles.
# The pole plants first, then the cloth unfurls in a wave from the hoist.
static func capture(c: Node2D,age: float,calm: bool):
	if age<.75: return
	var t:=age-.75
	var h:=roundi(66.*smoothstep(0.,.41,t))
	var top:=163-h
	if h<2: return
	c.draw_rect(Rect2(429,top,3,h),Color("22172f"))
	c.draw_rect(Rect2(430,top,1,h),GOLD)
	var n:=roundi(28.*smoothstep(.28,.66,t))
	for i in n:
		var wave:=roundi(1.7*sin(i*.29-t*10.)+i*.04)
		var x:=431+i
		var y:=top+3+wave
		var span:=17-maxi(0,i-19)
		c.draw_rect(Rect2(x,y,1,span),Color("211734"))
		c.draw_rect(Rect2(x,y+1,1,span-2),Color("1266c4") if i<15 else Color("22458c"))
		c.draw_rect(Rect2(x,y+1,1,1),Color("71dcff"))
		c.draw_rect(Rect2(x,y+span-2,1,1),GOLD)
		var r:=absi(9-i)
		if r<5: c.draw_rect(Rect2(x,y+4+r,1,9-r*2),Color("fff4b0"))
	c.draw_rect(Rect2(428,top-2,5,4),GOLD)
	c.draw_rect(Rect2(429,top-3,2,3),Color("fffddb"))
	if calm: return
	for i in 23:
		var u:=t-.02*(i%7)
		if u<=0: continue
		var x:=430+roundi((i*37%153-90)*u)
		var y:=137+roundi(115*u*u-(98+i*11%99)*u)
		if y>=177: continue
		c.draw_rect(Rect2(x,y,1+int(sin(u*22+i)>0),3),GOLD if i%3 else Color("84fbff"))

const GOLD:=Color("ffb941")

static func embers(c: Node2D,team: int,age: float):
	if age<.51: return
	var x:=40+400*team
	for i in 17:
		var t:=fposmod(age*.94+i*.117,1.)
		var px:=x+roundi(6*sin(7*t+i*.73)+((i*71)%68-32))
		var py:=165-roundi(t*(25+i%6*8))
		var col:=Color("ff9447") if t>.32 else Color("fff5a7")
		col.a=1-smoothstep(.53,.98,t)
		c.draw_rect(Rect2(px,py,1+int(t<.44),2+int(t<.26)),col)
