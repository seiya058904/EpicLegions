extends RefCounted
## Grove combat. Every thorn and rocket has an owning shot, never a timer
## node. A fresh shot or a healer can therefore cancel an old poison safely.
const R:=preload("res://game/roster.gd")

static func priority(u,v,weight: float) -> float:
	match u.kind:
		R.FROG:
			if v.shield>0 or (v.kind==R.CRAB and v.carapace>0): return weight-49
		R.DART:
			if v.thorn!=0 or v.darts>0: return weight+155
			if R.heavy(v.kind): return weight-87
			return weight-minf(v.max_hp*.09,26)
		R.ROCKET:
			if R.airborne(v.kind): return weight-115
	return weight

static func release(b,u,v,tx: float,ty: float,draw_tx: float):
	match u.kind:
		R.FROG:
			var loot:=0
			if v:
				loot=mini(v.shield,u.power*2)
				v.shield-=loot
				if v.kind==R.CRAB and v.carapace>0:
					v.carapace-=1
					loot+=u.power
				elif v.kind==R.GUARD and v.guarded%3==0:
					v.guarded+=1
					loot+=roundi(u.power*.65)
				u.shield=maxi(u.shield,mini(u.shield+loot,u.power*3))
			b._event("tongue",u,tx,v.draw_y if v else ty,loot,draw_tx)
			if v: b._damage(u,v,u.power,0)
			else: b._siege(u,u.power)
		R.BAT:
			var gain:=0
			if v:
				var before: int=v.hp
				b._damage(u,v,u.power,0)
				gain=mini(u.max_hp-u.hp,roundi((before-v.hp)*.5))
				u.hp+=gain
			b._event("siphon",u,tx,v.draw_y if v else ty,gain,draw_tx)
			if not v: b._siege(u,u.power)
		R.DART:
			b._launch(u,v,u.power,0)
		R.FAN:
			_wind(b,u,v,tx,ty,draw_tx)
		R.ROCKET:
			b._launch(u,v,u.power,-1)
		R.ENT:
			_roots(b,u,v,tx,ty,draw_tx)

static func _wind(b,u,v,tx: float,ty: float,draw_tx: float):
	var cuts:=0
	for i in range(b.shots.size()-1,-1,-1):
		var s=b.shots[i]
		if s.side==u.side or s.phase>=1 or s.kind not in [R.BOW,R.DART]: continue
		var dx: float=(s.x-u.x)*u.side
		if dx< -6 or dx>u.reach+17 or absf(s.y-u.line_y+15)>38: continue
		var recipient=b._living.get(s.target)
		if recipient: release_claim(s,recipient)
		b._event("scatter",u,s.x,s.draw_y,s.side,s.draw_x)
		b.shots.remove_at(i)
		cuts+=1
		if cuts==3: break
	b._event("fan",u,tx,v.draw_y if v else ty,cuts,draw_tx)
	if not v:
		b._siege(u,u.power)
		return
	b._damage(u,v,u.power,1)
	var n:=1
	for foe in b.units:
		if foe.side==u.side or foe==v or foe.hp<=0: continue
		var dx: float=(foe.x-u.x)*u.side
		if dx< -4 or dx>u.reach+13 or absf(foe.line_y-ty)>13+dx*.17: continue
		b._damage(u,foe,roundi(u.power*.74),1)
		n+=1
		if n>=3: break

static func _bind(b,u,v,power: int):
	if not R.airborne(v.kind) and not R.guardian(v.kind):
		v.bound=maxf(v.bound,.67 if R.heavy(v.kind) else 1.57)
		if v.kind==R.BOAR:
			v.travel=0
			v.charged=false
		b._event("root",u,v.x,v.floor_y,0,v.draw_x)
	b._damage(u,v,power,0)

static func _roots(b,u,v,tx: float,ty: float,draw_tx: float):
	if u.swings%2==1:
		b._event("chime",u,u.x,u.draw_y,0,u.draw_x)
		var patient=null
		for ally in b.units:
			if ally.side!=u.side or ally==u or ally.hp<=0 or ally.hp==ally.max_hp or ally.state=="egg": continue
			if absf(ally.x-u.x)>87: continue
			if patient==null or ally.hp*patient.max_hp<patient.hp*ally.max_hp: patient=ally
		if patient:
			var amount:=mini(patient.max_hp-patient.hp,roundi(u.power*.78))
			patient.hp+=amount
			b._event("heal",u,patient.x,patient.draw_y,amount,patient.draw_x)
	b._event("bough",u,tx,v.draw_y if v else ty,0,draw_tx)
	if not v:
		b._siege(u,u.power)
		return
	_bind(b,u,v,u.power)
	var n:=1
	for foe in b.units:
		if foe.side==u.side or foe==v or foe.hp<=0 or R.airborne(foe.kind): continue
		if absf(foe.x-tx)>30 or absf(foe.y-ty)>22: continue
		_bind(b,u,foe,roundi(u.power*.63))
		n+=1
		if n>=3: break

static func release_claim(s,recipient):
	recipient.incoming-=s.promise
	if s.kind==R.DART and s.pulses==0: recipient.darts=maxi(0,recipient.darts-1)

static func launch(s,u):
	if s.kind==R.DART:
		s.oy=u.line_y-11
		s.arc=2
		s.duration=maxf(.08,absf(s.tx-s.ox)/288)
	elif s.volley<0:
		# The launch tube aims at a fixed point. The three sparks acquire
		# targets at the apex, after the rabbit has already recoiled.
		s.ox=u.x+9*u.side
		s.draw_ox=u.draw_x+9*u.side
		s.oy=u.line_y-15
		s.tx=s.ox+17*u.side
		s.draw_tx=s.draw_ox+17*u.side
		s.ty=s.oy-49
		s.arc=5
		s.duration=.30
	s.x=s.ox
	s.y=s.oy

static func _split(b,s,v):
	b._event("bloom",s.origin,s.tx,s.draw_y,-1,s.draw_tx)
	var aims: Array=[]
	if s.target==0:
		aims.append(null)
	else:
		if v: aims.append(v)
		for height in [true,false]:
			for foe in b.units:
				if foe.side==s.side or foe.hp<=0 or foe in aims: continue
				if R.airborne(foe.kind)!=height: continue
				var dx: float=(foe.x-s.ox)*s.side
				if dx< -17 or dx>s.origin.reach+8: continue
				aims.append(foe)
				if aims.size()>=3: break
			if aims.size()>=3: break
	for i in aims.size():
		var victim=aims[i]
		var power:=roundi(s.power*(1.48 if aims.size()==1 else (1.2 if aims.size()==2 else 1.0)))
		b._launch(s.origin,victim,power,i)
		var spark=b.shots.back()
		spark.ox=s.tx
		spark.draw_ox=s.draw_tx
		spark.oy=s.ty
		spark.start_shift=s.end_shift
		spark.x=s.tx
		spark.y=s.ty
		spark.arc=12-i*9
		spark.duration=.27+absf(spark.tx-s.tx)/421+i*.061

static func impact(b,s,v,dt: float):
	if s.phase<1: return
	if s.kind==R.ROCKET:
		if s.volley<0:
			_split(b,s,v)
			return
		b._event("bloom",s.origin,s.tx,s.draw_y,s.volley,s.draw_tx)
		if v: b._damage(s.origin,v,s.power,0)
		elif s.target==0: b._siege(s.origin,s.power)
		return
	if not v or (s.pulses>0 and v.thorn!=s.id):
		s.land_time=0
		if s.target==0: b._siege(s.origin,s.power*2)
		return
	s.land_time=maxf(0,s.land_time-dt)
	if s.land_time>0: return
	var dose:=roundi(s.power*.39+minf(s.power*.71,v.max_hp*.016))
	var damage: int=dose
	if s.pulses==0:
		release_claim(s,v)
		# A refreshed poison never stacks. Convert just one pending pulse into
		# damage now, so rapid darts cannot keep resetting the entire clock.
		damage=s.power+(dose if v.thorn!=0 else 0)
	b._event("venom",s.origin,v.x,v.draw_y,s.pulses,v.draw_x)
	b._damage(s.origin,v,damage,0)
	s.pulses+=1
	if s.pulses<=4 and v.hp>0:
		v.thorn=s.id
		s.land_time=.6
	else:
		v.thorn=0
