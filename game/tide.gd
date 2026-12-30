extends RefCounted
## Actions for the Tidebound company. Reuse the battle's damage, gate and
## projectile paths. All effect clocks and links are derived from fixed ticks.
const R:=preload("res://game/roster.gd")
const GIANT:=R.WHALE

static func clock(u,dt: float) -> float:
	if u.reel_lock>0: u.reel_lock=maxf(0,u.reel_lock-dt)
	if u.haul>0:
		var delta:=minf(u.haul,dt*164)
		u.x=clampf(u.x+delta*u.side,48,432)
		u.haul-=delta
		u.spread=move_toward(u.spread,0,dt*5)
	if u.beat>0:
		u.beat=maxf(0,u.beat-dt)
		dt*=1.34
	return dt

static func priority(u,v,dx: float,weight: float) -> float:
	if u.kind==R.HOOK:
		if v.reel_lock>0 or R.soaring(v.kind): return weight+65
		if R.heavy(v.kind): return weight-(65 if v.exposed<=.52 else 0)
		if v.reach>52: return -.68*dx-65
	elif u.kind==R.BOMB:
		if R.soaring(v.kind): return weight+160
		return absf(27-weight)*.62+absf(dx-76)*.4
	return weight

static func release(b,u,v,tx: float,ty: float,draw_tx: float):
	match u.kind:
		R.CRAB:
			u.carapace=mini(3,u.carapace+1)
			b._event("pinch",u,tx,ty,0,draw_tx)
			if v: b._damage(u,v,u.power,0)
			else: b._siege(u,u.power)
		R.BOMB:
			b._launch(u,v,u.power,0)
		R.HARP:
			var count:=0
			if u.swings%2==1:
				for ally in b.units:
					if ally.hp<=0 or ally.side!=u.side or ally.kind==R.HARP or absf(u.x-ally.x)>94: continue
					ally.beat=3.05
					count+=1
			if count>0: b._event("chorus",u,tx,ty,count,draw_tx)
			else: b._launch(u,v,u.power,0)
		R.HOOK:
			b._event("snag",u,tx,ty,0,draw_tx)
			if not v:
				b._siege(u,u.power)
				return
			b._damage(u,v,u.power,0)
			if v.hp<=0: return
			if R.heavy(v.kind):
				v.exposed=2.15
				b._event("expose",u,v.x,v.draw_y,0,v.draw_x)
				return
			if v.reel_lock>0 or R.soaring(v.kind): return
			# Stop short of the opposing front. A hooked archer keeps its next turn.
			var target: float=u.x+u.side*20
			var lead=b._front[u.team]
			if lead and lead.hp>0:
				target+=maxf(0,(lead.x-u.x)*u.side-7)*u.side
			v.haul=clampf((v.x-target)*u.side,0,67)
			if v.haul>0:
				v.push=0
				v.reel_lock=3.6
		R.BELL: chain(b,u,v)
		R.WHALE: cannon(b,u)

static func intercept(b,attacker,v,power: int) -> int:
	if R.soaring(v.kind): return power
	var best
	var d:=INF
	for crab in b.units:
		if crab.kind!=R.CRAB or crab.side!=v.side or crab.hp<=0 or crab.carapace<=0: continue
		var ahead: float=(crab.x-v.x)*v.side
		if ahead< -3 or ahead>58 or absf(crab.y-v.y)>20: continue
		if (attacker.x-crab.x)*v.side< -4: continue
		if absf(ahead)<d:
			best=crab
			d=absf(ahead)
	if not best: return power
	best.carapace-=1
	best.block=1
	b._event("shell",best,v.x,v.draw_y,power,v.draw_x)
	return roundi(power*(.31 if v==best else .45))

static func chain(b,u,v):
	if not v:
		arc(b,u,u.draw_x,u.draw_y-12,b.GATE[1-u.team],159,0)
		b._siege(u,u.power)
		return
	var seen:=PackedInt32Array()
	var x: float=u.draw_x
	var y: float=u.draw_y-12
	for n in 4:
		seen.append(v.id)
		var hit_x: float=v.draw_x
		var hit_y: float=v.draw_y-(20 if R.heavy(v.kind) else 9)
		arc(b,u,x,y,hit_x,hit_y,n)
		b._damage(u,v,roundi(u.power*pow(.78,n)),0)
		if n==3: break
		var next
		var best:=49.0
		for foe in b.units:
			if foe.side==u.side or foe.hp<=0 or foe.id in seen: continue
			var distance:=absf(foe.x-v.x)+absf(foe.line_y-v.line_y)*.54
			if distance<best:
				best=distance
				next=foe
		if not next: break
		x=hit_x
		y=hit_y
		v=next

static func arc(b,u,x: float,y: float,tx: float,ty: float,n: int):
	b._event("arc",u,tx,ty,n,tx)
	var e: Dictionary=b.events.back()
	e.draw_x=x
	e.y=y

static func cannon(b,u):
	# A three-round walking barrage. Keep firing on the marked ground if the
	# target goes down. This is an area attack, never a guided missile.
	var v=b._living.get(u.target)
	if u.pulse==0:
		u.aim_x=v.x if v else b.GATE[1-u.team]
		u.aim_y=v.y if v else 178
	b._launch(u,v,u.power,u.pulse)
	u.pulse+=1

static func lob(s,u,v,b):
	var whale: bool=u.kind==GIANT
	var x: float=u.aim_x if whale else s.tx
	var y: float=u.aim_y if whale else (v.y if v else 178)
	if whale:
		x+=u.side*int([0,-19,16][s.volley])
		y+=int([0,6,-5][s.volley])
	elif v:
		# Throw just beyond the front, where the second rank is gathering.
		x+=u.side*(10 if v.reach<52 else 0)
	s.tx=clampf(x,b.GATE[0],b.GATE[1])
	s.ty=clampf(y,162,193)-3
	s.draw_tx=s.tx
	s.oy=u.y-(31 if whale else 19)
	s.ox=u.x+u.side*(16 if whale else 10)
	s.draw_ox=u.draw_x+u.side*(16 if whale else 10)
	s.x=s.ox
	s.y=s.oy
	var distance:=absf(s.tx-s.ox)
	s.arc=minf(48,12+distance*.34)
	s.duration=.3+distance/(202 if whale else 169)
	s.land_time=.0 if whale else .31

static func impact(b,s,dt: float):
	if s.phase<1: return
	if s.land_time>0:
		# Keep a timed charge on the ground through the normal shot list.
		s.land_time=maxf(0,s.land_time-dt)
		s.y=s.ty-roundi(4*absf(sin(s.land_time*20))*s.land_time/.31)
		if s.land_time>0: return
	var whale: bool=s.kind==GIANT
	b._event("plume" if whale else "powder",s.origin,s.tx,s.ty+3,s.volley,s.draw_tx)
	b._blast(s.origin,s.tx,s.ty+3,s.power,(25.0 if whale else 36.0),1 if (not whale or s.volley==2) else 0)
