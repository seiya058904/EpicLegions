extends RefCounted
## A boss commits to a position at the start of its tell. The hero can fall,
## run through the marked area, or brace for it without retargeting the blow.
const R:=preload("res://game/roster.gd")
const High:=preload("res://game/high_guards.gd")
const WELL:=31.0
const CHARGE:=27.0
const HORN:=17.0
const SWEEP:=30.0
const PRISM:=30.0
const ANVIL:=24.0
const STAR:=23.0
const FALL:=[.42,.61,.80]
const REPRISE:=.69

static func next_strike(u,ahead:=0) -> float:
	if u.state!="attack" or u.pulse<0: return -1.
	var pulse: int=u.pulse+ahead
	if pulse==0: return .42
	if u.kind==R.ASTRAL:
		if pulse==1 or (pulse==2 and u.charged): return FALL[pulse]
	elif pulse==1 and u.charged:
		if u.kind==R.ROOK: return High.SECOND
		if u.kind==R.KING or u.kind==R.TURTLE or u.kind==R.SMITH: return REPRISE
	return -1.

static func pending(u) -> int:
	if u.hp<=0 or next_strike(u)<0: return 0
	if u.kind==R.SMITH and u.chill>0: return 1
	if next_strike(u,1)<0: return 1
	return 3 if next_strike(u,2)>=0 else 2

static func warning(u) -> float:
	var hit:=next_strike(u)
	if hit<0: return -1.
	var start: float=FALL[u.pulse-1] if u.pulse>0 else 0.
	return clampf((u.phase-start)/(hit-start),0.,1.)

static func followup(b,u):
	var hit:=next_strike(u)
	if hit<0 or u.phase<hit: return
	match u.kind:
		R.ASTRAL: comet(b,u,u.pulse)
		R.ROOK: High.stamp(b,u,1)
		_: echo(b,u)

static func prepare(b,u,v):
	u.aim_x=v.x if v else b.GATE[1-u.team]
	u.charged=u.awake
	if u.kind>=R.ROOK:
		High.prepare(b,u,v)
	elif u.kind==R.BULL:
		u.aim_y=u.y
		u.aim_x=clampf(u.x+u.side*maxf(HORN,(u.aim_x-u.x)*u.side),b.GATE[0],b.GATE[1])
	elif u.kind==R.KING:
		u.aim_x=clampf(u.x+u.side*28,b.GATE[0],b.GATE[1])
		u.aim_y=u.y
	elif u.kind==R.TURTLE and u.charged:
		# An awakened bell also catches the troops advancing into its wake.
		u.aim_x=clampf(u.aim_x+u.side*8,b.GATE[0],b.GATE[1])
	elif u.kind==R.MOTH:
		u.shield=maxi(u.shield,roundi(u.power*(1.85 if u.charged else 1.24)))
	elif u.kind==R.SMITH:
		u.mark=Vector2(clampf(u.aim_x+u.side*24,b.GATE[0],b.GATE[1]),u.aim_y)
	elif u.kind==R.ASTRAL:
		# Use visible positions, including the width of a deployed line of archers.
		# Lock all three sites together. A moving regiment can leave a site vacant.
		if v: u.aim_x=v.line_x
		var best:=32.0
		u.mark=Vector2(clampf(u.aim_x+u.side*48,b.GATE[0],b.GATE[1]),u.aim_y)
		for other in b.units:
			if other.hp<=0 or other.team==u.team: continue
			var depth: float=(other.line_x-u.aim_x)*u.side
			if depth>best and depth<100:
				best=depth
				u.mark=Vector2(other.line_x,other.y)
	b._event("tell",u,u.aim_x,u.aim_y,int(u.charged))

static func advance(b,u,delta: float):
	if u.pulse!=0: return
	var lead=b._front[1-u.team]
	var space: float=(u.aim_x-u.x)*u.side-HORN
	if lead and lead.hp>0:
		var gap: float=(lead.x-u.x)*u.side
		space=minf(space,gap-HORN)
		if lead.kind==R.PIKE and gap<=35:
			u.pulse=-1
			u.exposed=maxf(u.exposed,1.55)
			b._event("brace",lead,u.x,u.y,1,u.draw_x)
			b._damage(lead,u,lead.power*2,0)
			return
	u.x+=clampf(space,0,delta*147)*u.side

static func release(b,u):
	u.swings+=1
	if u.pulse<0: return
	u.pulse=1
	var x: float=u.aim_x
	var y: float=u.aim_y
	match u.kind:
		R.TURTLE:
			b._event("well",u,x,y)
			b._blast(u,x,y,u.power,WELL,1)
		R.BULL:
			x=clampf(u.x+u.side*HORN,b.GATE[0],b.GATE[1])
			b._event("ram",u,x,u.y,int(u.charged))
			b._blast(u,x,u.y,u.power,CHARGE+(8 if u.charged else 0),2)
			u.exposed=maxf(u.exposed,.95)
		R.KING:
			b._event("eclipse",u,x,y)
			b._blast(u,x,y,u.power,SWEEP,1)
			u.exposed=maxf(u.exposed,1.18)
		R.MOTH:
			var intact: bool=u.shield>0
			u.shield=0
			if intact:
				u.pulse=2
				var gifts:=2
				for ally in b.units:
					if ally==u or ally.hp<=0 or ally.team!=u.team or absf(ally.x-u.x)>88: continue
					ally.shield=maxi(ally.shield,roundi(u.power*.72))
					b._event("facet",u,ally.draw_x,ally.draw_y)
					gifts-=1
					if gifts==0: break
			else:
				u.exposed=maxf(u.exposed,1.55)
			b._event("prism",u,x,y,int(intact))
			b._blast(u,x,y,u.power if intact else roundi(u.power*.4),PRISM,0)
		R.SMITH:
			if u.chill>0:
				u.chill=0
				u.pulse=-1
				u.exposed=maxf(u.exposed,1.7)
				b._event("quench",u,x,y)
				b._blast(u,x,y,roundi(u.power*.36),ANVIL,0)
			else:
				b._event("anvil",u,x,y)
				b._blast(u,x,y,u.power,ANVIL,2)
		R.ASTRAL: comet(b,u,0)
		R.ROOK,R.RAVEN,R.MONARCH: High.release(b,u)

static func site(u,index: int) -> Vector2:
	var start:=Vector2(u.aim_x,u.aim_y)
	if index==0: return start
	return u.mark if index==1 else start.lerp(u.mark,.5)

static func comet(b,u,index: int):
	var point:=site(u,index)
	u.pulse=index+1
	var group: Array=[]
	for v in b.units:
		if v.team==u.team or v.hp<=0: continue
		if absf(v.line_x-point.x)+absf(v.y-point.y)*.42<=STAR: group.append(v)
	b._event("meteor",u,point.x,point.y,group.size())
	if group:
		var share:=roundi(1.25*u.power/group.size())
		for v in group: b._damage(u,v,share,0)
	elif index==0 and absf(point.x-b.GATE[1-u.team])<=STAR:
		b._siege(u,u.power)

static func echo(b,u):
	u.pulse=2
	if u.kind==R.KING:
		# The outer edge of the first swing is the centre of the return cut.
		var x:=clampf(u.aim_x+u.side*23,b.GATE[0],b.GATE[1])
		b._event("eclipse",u,x,u.aim_y,1)
		b._blast(u,x,u.aim_y,roundi(u.power*.53),SWEEP*.87,0)
	elif u.kind==R.TURTLE:
		b._event("well",u,u.aim_x,u.aim_y,1)
		b._blast(u,u.aim_x,u.aim_y,roundi(u.power*.43),WELL+10,0)
	elif u.kind==R.SMITH:
		b._event("anvil",u,u.mark.x,u.mark.y,1)
		b._blast(u,u.mark.x,u.mark.y,roundi(u.power*.69),ANVIL,1)

static func awaken(b,u):
	u.awake=true
	# The second stamp has an independent warning. A rook that loses half its
	# life during the wind-up may still lay it out after the opening strike.
	if u.kind==R.ROOK and u.state=="attack" and u.phase<.42: u.charged=true
	u.exposed=maxf(u.exposed,1.27)
	b._event("fracture",u,u.x,u.y)
