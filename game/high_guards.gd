extends RefCounted
## Wind Court. Telegraphs are sampled from actor phase, including while chilled.
const R=preload("res://game/roster.gd")
const TILE:=21
const SECOND:=.715
const CLAP:=39.
const FIST_START:=.14
const FIST_BACK:=.42+.58*6./11.
const ARCHERS:=[R.BOW,R.DART,R.SCOPE,R.ROCKET,R.ENGINE]

static func ground_target(v) -> bool:
	return not R.airborne(v.kind) or v.state=="egg"

static func lead(b,u):
	var best=null
	for v in b.units:
		if v.team==u.team or v.hp<=0 or not ground_target(v): continue
		if best==null or (v.x-best.x)*u.side<0: best=v
	return best

static func prepare(b,u,v):
	if v:
		u.aim_x=v.line_x
		u.aim_y=v.y
	else:
		u.aim_y=178
	match u.kind:
		R.ROOK:
			u.aim_x=roundf(u.aim_x)
		R.RAVEN:
			u.flock=3 if u.charged else 2
		R.MONARCH:
			# A little way past the front so both hands have room to close.
			if v: u.aim_x=clampf(u.aim_x+u.side*13,b.GATE[0],b.GATE[1])

static func release(b,u):
	match u.kind:
		R.ROOK: stamp(b,u,0)
		R.RAVEN: lantern(b,u)
		R.MONARCH: clap(b,u)

static func stamp(b,u,parity: int):
	# Nearest marked column, bounded on both sides. The two attacks never
	# overlap on a stationary soldier, even at the exact border of a tile.
	u.pulse=parity+1
	var hits:=0
	b._event("chess",u,u.aim_x,178,parity)
	for v in b.units:
		if v.hp<=0 or v.side==u.side or not ground_target(v) or v.air>5: continue
		var column:=floori((v.line_x-u.aim_x)/TILE+.5)
		if absi(column)>2 or (column&1)!=parity: continue
		hits+=1
		b._damage(u,v,u.power if parity==0 else roundi(u.power*.78),1)
	if parity==0 and u.target==0 and absf(b.GATE[1-u.team]-u.aim_x)<TILE*.5:
		b._siege(u,u.power)
	elif hits==0:
		u.exposed=maxf(u.exposed,.95)

static func ember(u,slot: int) -> Vector2:
	# Each visible light corresponds to one extra shot. Its latest position
	# is also the origin of the scattering feathers or the released crow.
	var t: float=u.phase/.42
	var x: float=19+slot*15-13*smoothstep(.26,.95,t)
	var y: float=32+sin(t*TAU+slot)*4+minf(1.,t*4)*16
	return Vector2(u.draw_x+u.side*x,u.draw_y-y)

static func scatter(b,u):
	if u.state!="attack" or u.phase>=.42 or u.flock<=0: return
	u.flock-=1
	var at:=ember(u,u.flock)
	b._event("disperse",u,at.x,at.y,u.flock)
	if u.flock==0: u.exposed=maxf(u.exposed,1.1)

static func lantern(b,u):
	# An amber lantern calls two or three shadows. Each picks a separate
	# backliner if one is available. There is always one ordinary strike.
	var count: int=u.flock
	u.flock=0
	var target=b._living.get(u.target)
	b._event("lantern",u,u.aim_x,u.aim_y,count)
	if u.target==0:
		b._siege(u,u.power)
		return
	if target: b._launch(u,target,u.power,0)
	var marked: Array[int]=[]
	for i in count:
		var far:=0.
		var next=null
		for v in b.units:
			if v.side==u.side or v.hp<=0 or v.id in marked: continue
			var distance: float=(v.line_x-u.line_x)*u.side
			if distance>170 or distance< -15: continue
			var score:=distance+16+(17 if v.reach>70 else 0)
			if score>far:
				next=v
				far=score
		if not next: break
		b._launch(u,next,roundi(u.power*.62),i+1)
		marked.append(next.id)

static func flight(s,u):
	var at:=ember(u,s.volley-1) if s.volley>0 else Vector2(u.draw_x+u.side*19,u.draw_y-19)
	s.oy=at.y
	s.y=s.oy
	s.ox=u.x+at.x-u.draw_x
	s.x=s.ox
	s.draw_ox=at.x
	s.arc=15.+7.*s.volley
	s.duration=.36+absf(s.tx-s.ox)/370.+s.volley*.089

static func brace(v) -> bool:
	return v.state!="egg" and not R.airborne(v.kind) and R.heavy(v.kind)

static func clap(b,u):
	var radius:=CLAP+(8. if u.charged else 0.)
	var held=null
	var group: Array=[]
	# Evaluate the line before resolving damage. A lethal hit to its
	# anchor still protects the other soldiers, independent of row order.
	for v in b.units:
		if v.team==u.team or v.hp<=0 or absf(v.line_x-u.aim_x)>radius: continue
		group.append(v)
		if brace(v) and (not held or v.id<held.id): held=v
	if held:
		u.pulse=-1
		u.mark=Vector2(held.draw_x,held.draw_y)
		held.block=1.
		u.exposed=maxf(u.exposed,1.85)
		b._event("jam",u,held.draw_x,held.draw_y-12)
		b._damage(u,held,roundi(u.power*.44),0)
		return
	b._event("clap",u,u.aim_x,u.aim_y,int(u.charged))
	for v in group:
		var weight:=1.-.35*absf(v.line_x-u.aim_x)/radius
		b._damage(u,v,roundi(u.power*weight*(1.19 if u.charged else 1.)),2)
	if u.target==0 and absf(u.aim_x-b.GATE[1-u.team])<=radius:
		b._siege(u,u.power)
	elif group.is_empty():
		u.exposed=maxf(u.exposed,1.3)
