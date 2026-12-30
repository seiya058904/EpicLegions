extends RefCounted
## Fixed-step special attacks for the six recruits of the Amber coast.
const R:=preload("res://game/roster.gd")
const Grove:=preload("res://game/grove.gd")
const MIRROR:=[R.BOW,R.ENGINE,R.MAGE,R.PRIEST,R.OWL,R.STAG,R.HARP,R.DART,R.POST,R.RAVEN]

static func burrowed(u) -> bool:
	if u.kind!=R.MOLE or u.state!="attack": return false
	return (u.phase>=.168 and u.phase<.336) or (u.phase>=.669 and u.phase<.834)

static func animate(u):
	if u.kind==R.MOLE:
		# The drill erupts at its marked location, even if the archer has moved.
		u.dive=smoothstep(.145,.375,u.phase)*(1.0-smoothstep(.61,.86,u.phase))
	elif u.kind==R.LION:
		u.dive=smoothstep(.26,.43,u.phase)*(1.0-smoothstep(.56,.93,u.phase))*.58

static func prepare(b,u,v):
	if u.kind==R.MOLE:
		var ahead: float=(b.GATE[1-u.team]-u.x)*u.side
		var distance: float=minf(ahead,u.reach+10)
		# At the foot of a keep, undermine the gate under its defenders.
		if v and ahead>u.reach+10:
			distance=clampf((v.x-u.x)*u.side+(0 if R.heavy(v.kind) else 9),0,distance)
		u.aim_x=u.x+u.side*distance
		u.aim_y=v.y if v else 178
		b._event("drill",u,u.aim_x,u.aim_y)
	elif u.kind==R.LION and u.swings%3==0:
		b._event("sunrise",u,u.aim_x,u.aim_y)

static func deflect(b,v,power: int) -> int:
	# A carapace stores part of an impact until the next upswing.
	var stored:=mini(v.power*2-v.carapace,roundi(power*.37))
	if stored>0:
		v.block=1
		v.carapace+=stored
		b._event("gild",v,v.x,v.y,stored,v.draw_x)
	return power-stored

static func release(b,u,v,tx: float,ty: float,draw_tx: float):
	match u.kind:
		R.SCARAB:
			var bonus: int=u.carapace
			u.carapace=0
			b._event("horn",u,tx,v.draw_y if v else ty,bonus,draw_tx)
			if v: b._damage(u,v,u.power+bonus,1 if bonus>=8 else 0)
			else: b._siege(u,u.power+bonus)
		R.FOX:
			b._launch(u,v,u.power,0)
		R.MOLE:
			b._event("breach",u,u.aim_x,u.aim_y)
			b._blast(u,u.aim_x,u.aim_y,u.power,26,1)
		R.HIVE:
			var alt=v
			var closest:=INF
			for foe in b.units:
				if foe.side==u.side or foe==v or foe.hp<=0: continue
				var d: float=absf(foe.x-tx)+absf(foe.line_y-ty)*.5
				if d<closest and d<=47 and absf(foe.x-u.x)<=u.reach+32:
					alt=foe
					closest=d
			b._launch(u,v,u.power,0)
			b._launch(u,alt,u.power,1)
		R.SAND:
			# Turn up to two hostile shots back, once. The normal sand bolt
			# remains available if there are no projectiles to counter.
			var n:=0
			for s in b.shots:
				if s.side==u.side or s.kind not in MIRROR or s.returned or s.phase>=1: continue
				if absf(s.x-u.x)>111 or s.origin.hp<=0: continue
				var victim=b._living.get(s.target)
				if victim: Grove.release_claim(s,victim)
				s.promise=0
				var shooter=s.origin
				s.target=shooter.id
				s.origin=u
				s.returned=true
				s.side=u.side
				s.kind=R.SAND
				s.draw_ox=s.draw_x
				s.ox=s.x
				s.oy=s.line_y
				s.start_shift=s.shift
				s.end_shift=shooter.dy
				s.loft=0.
				s.rise=0.
				s.massed=false
				s.y=s.oy
				s.tx=shooter.x
				s.draw_tx=shooter.draw_x
				s.ty=shooter.line_y-9
				s.duration=.15+absf(s.x-shooter.x)/278.0
				s.phase=0.0
				s.arc=9
				s.power=clampi(s.power,u.power,roundi(u.power*1.63))
				b._event("reverse",u,s.x,s.draw_y,s.power,s.draw_ox)
				n+=1
				if n>=2: break
			if n==0: b._launch(u,v,u.power,0)
		R.LION:
			var solar: bool=u.swings%3==1
			if solar:
				for ally in b.units:
					if ally.side!=u.side or ally.hp<=0 or absf(ally.x-u.x)>72: continue
					var old: int=ally.shield
					ally.shield=maxi(old,roundi(u.power*.48))
					if ally.shield>old: b._event("aegis",ally,ally.x,ally.draw_y,ally.shield-old,ally.draw_x)
			b._event("sunpaw" if solar else "claws",u,tx,v.draw_y if v else ty,0,draw_tx)
			b._blast(u,tx,ty,u.power,44 if solar else 24,1 if solar else 0)

static func launch(b,s,u):
	if s.kind==R.FOX:
		# Separate depth and travel extents: fly through the front before curving.
		s.tx=clampf(u.x+u.side*(u.reach+26),b.GATE[0],b.GATE[1])
		s.draw_tx=s.tx
		s.oy=u.y-10
		s.arc=8
		s.duration=.23+absf(s.tx-s.ox)/335
	elif s.kind==R.HIVE:
		s.oy=u.y-23
		s.arc=13+s.volley*6
		s.duration=.14+absf(s.tx-s.ox)/221+s.volley*.14

static func crescent(b,s,prev: float):
	# Swept segment, up to three bodies on each leg. A gate only takes damage
	# when deliberately aimed at, and only on the outgoing leg.
	var dir: int=-s.side if s.returned else s.side
	if s.pierced.size()<3:
		for v in b.units:
			if v.hp<=0 or v.side==s.side or v.id in s.pierced: continue
			var r: float=b._radius(v)+3
			if (v.x-prev)*dir< -r or (v.x-s.x)*dir>r: continue
			if v.id!=s.target and absf(v.line_y-12-s.y)>19: continue
			s.pierced.append(v.id)
			b._damage(s.origin,v,roundi(s.power*(.76 if s.returned else 1.0)),0)
			if s.pierced.size()>=3: break
	if s.phase<1 or s.returned: return
	if s.target==0:
		b._siege(s.origin,s.power)
		if b.result!=0: return
	b._event("turn",s.origin,s.x,s.draw_y,0,s.draw_tx)
	s.returned=true
	s.pierced.clear()
	s.phase=0.0
	s.ox=s.x
	s.oy=s.y
	s.start_shift=s.end_shift
	s.draw_ox=s.draw_tx
	s.arc=-6

static func sting(b,s,v,dt: float):
	if s.phase<1: return
	if not v:
		if s.target==0: b._siege(s.origin,s.power*2)
		s.land_time=0
		return
	s.land_time=maxf(0,s.land_time-dt)
	if s.land_time>0: return
	b._event("sting",s.origin,v.x,v.draw_y,s.volley,v.draw_x)
	b._damage(s.origin,v,s.power if s.pulses==0 else roundi(s.power*.54),0)
	s.pulses+=1
	if s.pulses<3 and v.hp>0: s.land_time=.23
