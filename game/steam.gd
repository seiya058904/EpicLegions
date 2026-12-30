extends RefCounted
## Star line. All ongoing effects resolve against the simulation clock and live
## IDs, so they survive a checkpoint and cannot point to a freed companion.
const R=preload("res://game/roster.gd")
const RAIL_TIME:=5.4
const RELAY_TIME:=2.32
const JET:=86.0

static func repair(b,u):
	var team: int=u.team
	var gain:=mini(3*u.power,b.castle_max[team]-b.castle_hp[team])
	if gain<=0: return
	b.castle_hp[team]+=gain
	b._event("repair",u,b.GATE[team],148,gain)

static func priority(v,dx: float) -> float:
	# Look past the shield line for a rear archer, healer or airborne scout.
	var weight: float=-dx
	if R.soaring(v.kind): weight-=76
	elif v.reach>60: weight-=31
	if v.incoming>=v.hp+v.shield: weight+=220
	return weight

static func _post(b,u):
	var best
	var wait:=.58
	for ally in b.units:
		if ally.team!=u.team or ally.hp<=0 or ally.kind==R.POST or ally.express_until>b.elapsed: continue
		if absf(ally.x-u.x)>94 or ally.wait<=wait: continue
		# Skip the active frames. Mail only shortens the recovery between swings.
		var left: float=(1.-ally.phase)*R.SWING[ally.kind] if ally.state in ["attack","cast"] else 0.
		if ally.wait-left<=wait: continue
		best=ally
		wait=ally.wait-left
	if best:
		best.wait-=minf(wait,1.05)
		best.express_until=b.elapsed+2.7
		b._event("express",u,best.draw_x,best.draw_y-15,best.id)

static func link(b,u,v):
	var back
	var length:=-1.
	for other in b.units:
		if other.team==u.team or other.hp<=0 or other==v: continue
		var gap: float=(other.x-v.x)*u.side
		if gap>length and gap<=89:
			length=gap
			back=other
	if not back:
		b._damage(u,v,roundi(u.power*1.4),0)
		return
	v.glass_id=back.id
	v.glass_end=b.elapsed+RELAY_TIME
	v.glass_budget=u.power*3
	b._event("tether",v,back.draw_x,back.draw_y-11,back.id)
	b._damage(u,v,u.power,0)

static func transfer(b,u,v,suffered: int):
	var other=b._living.get(v.glass_id)
	if not other or other.hp<=0 or other.team!=v.team or other==v:
		v.glass_budget=0
		return
	var amount:=mini(v.glass_budget,roundi(suffered*.55))
	v.glass_budget-=amount
	b._event("refraction",v,other.draw_x,other.draw_y-11,amount)
	b._damage(u,other,amount,0,true)

static func release(b,u,v,tx: float,ty: float,draw_tx: float):
	var power: int=u.power
	match u.kind:
		R.LAYER:
			var team: int=u.team
			if b.track_until[team]<=b.elapsed or (u.x-b.track_tip[team])*u.side>0:
				b.track_tip[team]=u.x
			b.track_until[team]=b.elapsed+RAIL_TIME
			b._event("spike",u,tx,ty,0,draw_tx)
		R.POST:
			_post(b,u)
			b._launch(u,v,power,0)
			return
		R.MIRAGE:
			b._event("looking",u,tx,ty-11,0,draw_tx)
			if v:
				link(b,u,v)
				return
		R.WELDER:
			var id: int=v.id if v else -1
			u.heat=mini(3,u.heat+1) if u.focus_id==id else 0
			u.focus_id=id
			power=roundi(power*(1.+.41*u.heat))
			b._event("weld",u,tx,ty-10,u.heat,draw_tx)
		R.SCOPE:
			if v and (R.soaring(v.kind) or v.reach>=65): power=roundi(power*1.38)
			b._event("starshot",u,tx,ty-(16 if not v or R.heavy(v.kind) else 10),0,draw_tx)
		R.MAMMOTH:
			var vent: bool=u.heat==3
			u.pulse=2 if vent else 1
			if vent:
				u.heat=0
				var tip:=clampf(u.x+u.side*JET,b.GATE[0],b.GATE[1])
				b._event("jet",u,tip,u.draw_y-12,1)
				for target in b.units:
					if target.hp<=0 or target.team==u.team or target==v: continue
					var dx: float=(target.x-u.x)*u.side
					if dx>=-6 and dx<=JET and absf(target.line_y-u.line_y)<18+dx*.16:
						b._damage(u,target,roundi(power*.74),2)
				power=roundi(power*1.34)
			else:
				b._event("tusk",u,tx,ty-6,0,draw_tx)
	if v and v.hp>0: b._damage(u,v,power,2 if u.kind==R.MAMMOTH and u.pulse==2 else 0)
	elif not v: b._siege(u,power)
