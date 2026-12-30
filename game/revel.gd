extends RefCounted
## The Hundred Acts. Pick targets in simulation space. Keep only IDs across
## ticks so a second bounce or a returning lantern cannot revive a lost unit.
const R:=preload("res://game/roster.gd")
const PROJECTILES:=[R.PLATE,R.PUPPET,R.KOI,R.DANCE]
const MUFFLE:=1.76
const SHADOW:=3.24
const COMPANY_REACH:=92.

static func company(b,u) -> int:
	var kinds:=0
	var n:=0
	for v in b.units:
		if v.side!=u.side or v.hp<=0 or v.kind==R.DANCE or v.state=="egg": continue
		if absf(v.x-u.x)>COMPANY_REACH or kinds&(1<<v.kind): continue
		kinds|=1<<v.kind
		n+=1
		if n==3: break
	return n

static func tumble(u):
	u.dive=.88*smoothstep(.14,.40,u.phase)*(1.-smoothstep(.53,.92,u.phase))

static func dodge(b,u,v) -> bool:
	if R.guardian(u.kind) or v.state!="attack" or v.phase<.235 or v.phase>.61: return false
	if not v.pulse:
		v.pulse=1
		b._event("flutter",v,v.x,v.draw_y-14,0,v.draw_x)
	return true

static func soften(b,u,power: int) -> int:
	u.hushed_until=0.
	b._event("muffle",u,u.x,u.draw_y-11,0,u.draw_x)
	return roundi(power*(.8 if R.guardian(u.kind) else .5))

static func rake(b,u,v) -> int:
	if u.id==v.tiger_id or v.claws<=0 or v.state=="egg": return 0
	v.claws-=1
	b._event("rake",u,v.x,v.draw_y-10,v.claws,v.draw_x)
	if v.claws==0: v.tiger_until=0.
	return v.tiger_power

static func nearest(b,u,x: float,reach: float,skip: Array):
	var chosen
	var best:=INF
	for foe in b.units:
		if foe.hp<=0 or foe.side==u.side or foe.id in skip: continue
		var gap:=absf(foe.x-x)
		if gap<=reach and gap<best:
			chosen=foe
			best=gap
	return chosen

static func release(b,u,v,tx: float,ty: float,draw_tx: float):
	match u.kind:
		R.GONG:
			b._event("gong",u,tx,ty-10,0,draw_tx)
			if v:
				var stunned:=[v.id]
				v.hushed_until=b.elapsed+MUFFLE
				for j in 2:
					var neighbour=nearest(b,u,tx,32.,stunned)
					if not neighbour: break
					stunned.append(neighbour.id)
					neighbour.hushed_until=b.elapsed+MUFFLE
		R.PARASOL:
			b._event("twirl",u,tx,ty-9,0,draw_tx)
		R.DANCE:
			b._event("pageant",u,tx,ty-12,u.pearls,draw_tx)
			var aimed:=[]
			for j in u.pearls:
				var chosen=v
				if v:
					var rival=nearest(b,u,tx,53.,aimed)
					if rival:
						chosen=rival
						aimed.append(rival.id)
				b._launch(u,chosen,roundi(u.power*.34),j)
		_:
			b._launch(u,v,u.power,0)
			return
	if v: b._damage(u,v,u.power,1 if u.kind==R.DANCE else 0)
	else: b._siege(u,u.power)

static func launch(s,u):
	var tip:=16
	var height:=15
	match s.kind:
		R.PLATE:
			height=17
			s.arc=8.
		R.PUPPET:
			tip=22
			height=19
			s.arc=13.
		R.KOI:
			tip=19
			height=16
			s.arc=6.
		R.DANCE:
			tip=24
			height=21
			s.arc=10.+9.*s.volley
	s.oy=u.line_y-height
	s.draw_ox=u.draw_x+u.side*minf(tip,maxf(0.,(s.draw_tx-u.draw_x)*u.side-1.))
	s.y=s.oy
	s.duration=clampf(absf(s.tx-s.ox)/218.,.21,.58)+s.volley*.12

static func hop(s,v,arc: float):
	s.ox=s.tx
	s.draw_ox=s.draw_tx
	s.oy=s.ty
	s.target=v.id
	s.tx=v.x
	s.start_shift=s.end_shift
	s.end_shift=v.dy
	s.ty=v.line_y-(18 if R.heavy(v.kind) else 9)
	s.draw_tx=v.draw_x
	s.phase=0.
	s.arc=arc
	s.duration=clampf(.13+absf(s.tx-s.ox)*.003,.18,.47)

static func rescue(b,u):
	var patient
	var best:=0.
	for v in b.units:
		if u==v or v.side!=u.side or v.hp<=0 or v.state=="egg" or absf(u.x-v.x)>98.: continue
		var weight: float=(1.-float(v.hp)/v.max_hp)+(.55 if v.chill>0 else 0.)
		if weight>best:
			patient=v
			best=weight
	return patient

static func impact(b,s,v):
	var u=s.origin
	if s.returned:
		if v and v.side==s.side and v.state!="egg":
			var heal:=mini(v.max_hp-v.hp,roundi(s.power*1.07))
			v.hp+=heal
			v.chill=0
			b._event("lotus",u,v.x,v.draw_y-10,heal,v.draw_x)
		return
	# A star that loses its target can skip to a nearby foe once. It
	# never transfers to the keep and cannot chase a second fallen foe.
	if s.kind==R.DANCE and s.target and not v and s.pulses==0:
		var next=nearest(b,u,s.tx,44.,[])
		if next:
			s.pulses=1
			hop(s,next,8.)
			return
	if v: b._damage(u,v,s.power,0)
	elif s.target==0: b._siege(u,s.power)
	if b.result!=0: return
	match s.kind:
		R.PLATE:
			b._event("saucer",u,s.tx,s.draw_y,s.pierced.size(),s.draw_tx)
			if not s.target or s.pierced.size()>=2: return
			s.pierced.append(s.target)
			var next=nearest(b,u,s.tx,54.,s.pierced)
			if next:
				s.power=roundi(u.power*(1.+.30*s.pierced.size()))
				hop(s,next,12.+3.*s.pierced.size())
		R.PUPPET:
			b._event("tiger",u,s.tx,s.draw_y,0,s.draw_tx)
			if v and v.hp>0 and v.state!="egg":
				v.tiger_id=u.id
				v.tiger_power=roundi(s.power*.48)
				v.tiger_until=b.elapsed+SHADOW
				v.claws=3
		R.KOI:
			b._event("bubble",u,s.tx,s.draw_y,0,s.draw_tx)
			var ally=rescue(b,u)
			if ally:
				s.returned=true
				hop(s,ally,19.)
		R.DANCE: b._event("pearl",u,s.tx,s.draw_y,s.volley,s.draw_tx)
