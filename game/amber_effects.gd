extends RefCounted
## Short clock dials and solar seals. The two hands turn in opposite directions.
const R:=preload("res://game/roster.gd")
const INK:=Color("241633")
const JADE:=Color("55fbf6")
const SEA:=Color("155883")
const LIT:=Color("fffce0")
const AMBER:=Color("ffbb32")
const HONEY:=Color("fff478")
const EDGE:=Color("d45624")
var seals: Array[Vector4]=[]

func tick(dt: float):
	for i in range(seals.size()-1,-1,-1):
		seals[i].w+=dt
		if seals[i].w>.47: seals.remove_at(i)

func event(f,e):
	var x: float=e.draw_tx
	var y: float=e.ty
	var s: int=e.side
	match e.type:
		"horn":
			f.play("cut",e.draw_x,e.y,s,.81)
			if e.value>=8:
				f.play("parry",x,y-7,s,.8)
				f._rubble(x,y-7,3,s)
		"turn": f.play("spark",x,y+10,s,.67)
		"drill": f.play("poof",e.draw_x,e.y,s,.73,.24)
		"breach":
			f.play("land",x,y,s,.98)
			f._rubble(x,y,12,s)
			f.shake=maxf(f.shake,1.39)
		"reverse":
			if seals.size()<32: seals.append(Vector4(x,y,-1,0))
			f.flare(x,JADE,.44,53)
		"claws": f.play("claw",x-7*s,y,s,.9)
		"aegis":
			if seals.size()<32: seals.append(Vector4(x,y-(37 if R.heavy(e.kind) else 22),1,0))
		"sunpaw":
			f.play("land",x,y,s,1)
			f.shock(x,y,AMBER,68)
			f.flare(x,AMBER,.82,94)
			f.shake=maxf(f.shake,1.96)
			if seals.size()<32: seals.append(Vector4(x,y-17,2,0))
		"sunrise": f.flare(e.draw_x,AMBER,.41,67)

func draw(c: Node2D,quiet: bool):
	for seal in seals:
		var radius:=24 if seal.z>1 else (14 if seal.z<0 else 12)
		var number:=12 if seal.z<0 else 8
		var r:=radius*(.28+.72*smoothstep(0,.14,seal.w)+.18*smoothstep(.25,.47,seal.w))
		var pos:=Vector2(seal.x,seal.y).round()
		var alpha: float=(1.0-smoothstep(.24,.47,seal.w))*(.69 if quiet else 1.)
		var ink:=Color(SEA if seal.z<0 else EDGE,alpha*.9)
		var rim:=Color(JADE if seal.z<0 else HONEY,alpha)
		if seal.z==1:
			pos.y-=roundi(seal.w*13)
			c.draw_rect(Rect2(pos-Vector2(2,2),Vector2(5,5)),ink)
			c.draw_rect(Rect2(pos-Vector2.ONE,Vector2(3,3)),rim)
			for i in 4:
				var ray:=Vector2.from_angle(i*PI*.5)
				var start:=(pos+ray*(4+.15*r)).round()
				c.draw_line(start,start+ray*2,rim)
			continue
		var w:=3 if seal.z>1 else 2
		for j in number:
			var direction:=Vector2.from_angle(TAU*j/number)
			var v:=(direction*r+pos).round()
			var next:=(Vector2.from_angle(TAU*(j+1)/number)*r+pos).round()
			if seal.z>=0:
				c.draw_line(v,next,ink,3)
				c.draw_line(v,next,rim)
				c.draw_line(v,(v+direction*(5 if seal.z>1 else 2)).round(),rim,w)
			else:
				var end:=(v-direction*(4 if j%3==0 else 1)).round()
				c.draw_line(v,end,ink,4)
				c.draw_line(v,end,rim,2)
		if seal.z<0:
			for i in 2:
				var hand:=(pos+Vector2.from_angle(-seal.w*(14.0 if i==0 else 7.0)+i*1.3)*r*(.77-i*.33)).round()
				c.draw_line(pos,hand,ink,3)
				c.draw_line(pos,hand,Color(LIT,alpha))

func unit(c: Node2D,u,x: int,y: int,clock: float):
	if u.kind==R.SCARAB and u.carapace>=8:
		for j in mini(3,1+u.carapace/15):
			var pos:=Vector2(x+(8+j*3)*u.side,y-10-roundi(1.5*sin(clock*12+j)))
			c.draw_rect(Rect2(pos,Vector2(2,2)),HONEY)
	if u.kind==R.LION and u.state=="attack" and u.phase<.42 and u.swings%3==0:
		for j in 6:
			var turn:=Vector2.from_angle(clock*3+j*TAU/6)
			var p: Vector2=(Vector2(x+7*u.side,y-26)+turn*(23-u.phase*22)).round()
			c.draw_line(p,(p+turn*3).round(),HONEY,2)

func crescent(c: Node2D,end: Vector2,angle: float,dir: int):
	# Forked moon. Three discrete strokes and a white leading edge.
	for thickness in [4,2]:
		var center:=end+Vector2.from_angle(angle)*2
		for a in [-1,1]:
			var v:=end+Vector2.from_angle(angle+a*1.42)*3
			var tip:=end+Vector2.from_angle(angle+a*2.22)*5
			c.draw_line(center.round(),v.round(),INK if thickness==4 else AMBER,thickness)
			c.draw_line(v.round(),tip.round(),INK if thickness==4 else HONEY,thickness)
	c.draw_rect(Rect2(end+Vector2(2*dir,0),Vector2(2,1)),LIT)

func projectile(c: Node2D,f,s,ink: bool):
	var v:=Vector2(s.draw_x,s.draw_y).round()
	var dir: int=s.side
	if not ink:
		if s.kind!=R.HIVE: f._light(c,v.x,v.y,16,JADE if s.kind==R.SAND else AMBER,.49)
		return
	if s.kind==R.FOX:
		if s.returned: dir=-dir
		for j in range(1,6):
			var t: float=s.phase-j*.047
			if t<0: break
			var at: Vector2=s.trace(t).round()
			c.draw_rect(Rect2(at,Vector2(4 if j<3 else 2,1)),LIT if j<3 else AMBER)
		crescent(c,v,f.clock*22,dir)
	elif s.kind==R.HIVE:
		if s.pulses>0:
			var t: float=PI*s.volley+f.clock*11
			v+=Vector2(cos(t)*11,sin(t)*8).round()
		c.draw_rect(Rect2(v-Vector2(3,2),Vector2(7,5)),INK)
		c.draw_rect(Rect2(v-Vector2(2,1),Vector2(5,3)),AMBER)
		c.draw_rect(Rect2(v-Vector2(0,1),Vector2(1,3)),INK)
		for j in [-1,1]:
			var at:=v+Vector2(j*2,-4+(int(f.clock*27)%2))
			c.draw_rect(Rect2(at-Vector2.ONE,Vector2(3,3)),INK)
			c.draw_rect(Rect2(at,Vector2(2,2)),LIT)
	else:
		for i in range(7):
			var t: float=f.clock*15-i
			c.draw_rect(Rect2(v+Vector2(-dir*(2*i),roundi(2*sin(t))),Vector2(2,2)),HONEY if i%2 else JADE)
		if s.returned: f._dart(c,v.x,v.y,s.draw_angle,s.side,1)
		else:
			c.draw_rect(Rect2(v-Vector2(2,3),Vector2(5,6)),SEA)
			c.draw_rect(Rect2(v-Vector2(1,2),Vector2(3,4)),LIT)

func study(c: Node2D,k: int,t: float):
	# The book is drawn at integer magnification. Keep every small accompanying
	# projectile inside the same native cell as the sprite preview.
	if k==R.FOX and t>=.42 and t<.84:
		var f: float=(t-.42)/.42
		var x:=12+roundi(10*sin(PI*f))
		var y:=-10-roundi(6*sin(TAU*f))
		crescent(c,Vector2(x,y),f*TAU,1)
	elif k==R.HIVE and t>=.42 and t<.835:
		var f: float=(t-.42)/.415
		for j in 2:
			var a:=TAU*f+j*PI
			var pos:=Vector2(roundi(19+5*cos(a)),roundi(-19+6*sin(a)))
			c.draw_rect(Rect2(pos-Vector2(2,1),Vector2(5,3)),INK)
			c.draw_rect(Rect2(pos-Vector2(1,0),Vector2(3,1)),AMBER)
			c.draw_rect(Rect2(pos,Vector2(1,1)),INK)
			c.draw_rect(Rect2(pos-Vector2(1,2),Vector2(2,1)),LIT)
	elif k==R.SAND and t>=.42 and t<.78:
		for j in 12:
			var at:=Vector2(16,-16)+Vector2.from_angle(j*PI/6)*9
			c.draw_rect(Rect2(at.round(),Vector2(1,1)),HONEY if j%3==0 else JADE)
		c.draw_line(Vector2(16,-16),Vector2(16,-16)+(Vector2.from_angle(-t*TAU*3)*6).round(),JADE)
	elif k==R.MOLE and t>=.38 and t<.68:
		for j in 9:
			var f:=t-.38
			var z:=f*((32+j%3*12)-159*f)
			var pos:=Vector2(roundi((j-4)*(3+f*6)),mini(1,roundi(-z-1)))
			c.draw_rect(Rect2(pos,Vector2(2,2)),INK)
			c.draw_rect(Rect2(pos,Vector2(1,1)),AMBER)
