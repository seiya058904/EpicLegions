extends RefCounted
## The cloud court. Effects run on the battle clock. The egg stays in its
## original file and can be broken, so hatching never bypasses the army cap.
const R=preload("res://game/roster.gd")
const HATCH:=2.6
const FLAG_TIME:=1.72
const STITCH_TIME:=2.65
const SIEGE_REACH:=161.

static func rally(b,u):
	for other in b.units:
		if other.team==u.team and other.hp>0 and absf(u.x-other.x)<=65:
			other.banner_until=b.elapsed+FLAG_TIME
	b._event("pennant",u,u.x,u.draw_y,0,u.draw_x)

static func stitch(b,u):
	var chosen
	var best:=-INF
	for other in b.units:
		if other.team!=u.team or other.hp<=0 or other==u or other.saved: continue
		if other.kind in [R.SHEARS,R.PHOENIX] or R.guardian(other.kind): continue
		if absf(u.x-other.x)>88 or other.thread_until>b.elapsed: continue
		# Favour wounded soldiers holding the front over fresh reserves.
		var priority: float=(1.-float(other.hp)/other.max_hp)*95+(other.x-u.x)*u.side*.51
		if priority>best:
			best=priority
			chosen=other
	if chosen:
		chosen.thread_until=b.elapsed+STITCH_TIME
		chosen.thread_power=mini(u.power*2,ceili(chosen.max_hp*.45))
		b._event("stitch",u,chosen.x,chosen.draw_y-12,chosen.id,chosen.draw_x)

static func shell_hp(v) -> int:
	return ceili(v.max_hp*.22)

static func hold(b,v) -> bool:
	if v.thread_until>b.elapsed and not v.saved and v.thread_power>0:
		v.saved=true
		v.hp=v.thread_power
		v.thread_until=0.
		v.thorn=0
		v.chill=0
		v.bound=0
		b._event("unravel",v,v.x,v.draw_y,v.hp,v.draw_x)
		return true
	if v.kind!=R.PHOENIX or v.reborn: return false
	v.reborn=true
	v.hatch_height=v.hang
	v.state="egg"
	v.phase=0.
	v.hp=shell_hp(v)
	v.shield=0
	v.chill=0
	v.thorn=0
	v.air=0.
	v.push=0.
	v.lift=0.
	v.glass_end=0.
	v.hushed_until=0.
	v.tiger_until=0.
	v.claws=0
	b._event("ashes",v,v.x,v.draw_y,0,v.draw_x)
	return true

static func hatch(b,u,dt: float):
	u.phase+=dt/HATCH
	# Land with weight. A smaller rebound settles before the shell cracks.
	var fall:=minf(1.,u.phase/.126)
	var bounce:=clampf((u.phase-.126)/.062,0.,1.)
	u.hang=u.hatch_height*(1.-fall*fall+.09*sin(PI*bounce))
	if u.phase+.00001<1.: return
	u.state="idle"
	u.phase=0.
	u.wait=.18
	u.hp=roundi(u.max_hp*.64)
	u.chill=0.
	b._event("rebirth",u,u.x,u.draw_y,0,u.draw_x)
	for foe in b.units:
		if foe.team==u.team or foe.hp<=0 or absf(foe.x-u.x)>44: continue
		b._damage(u,foe,roundi(u.power*.81),1)

static func line_up(b,u,v):
	# Aim once. A withdrawn rank can escape the impact. Move the landing
	# a little way into the enemy formation if there is a second rank.
	var aim: float=v.x if v else b.GATE[1-u.team]
	var step:=0.
	if v:
		for foe in b.units:
			if foe.hp<=0 or foe.team==u.team or R.soaring(foe.kind): continue
			var gap: float=(foe.x-aim)*u.side
			if gap>0 and gap<40:
				step=maxf(step,minf(gap*.53,17.))
		aim=clampf(aim+step*u.side,b.GATE[0],b.GATE[1])
	u.mark=Vector2(aim,u.aim_y)
	u.aim_x=aim

static func jump(u):
	u.dive=smoothstep(.12,.42,u.phase)*(1.-smoothstep(.54,.92,u.phase))

static func stomp(b,u):
	b._event("stomp",u,u.mark.x,u.y,0,u.mark.x)
	if u.target==0:
		b._siege(u,u.power)
		return
	var nearest
	var distance:=INF
	for foe in b.units:
		if foe.team==u.team or foe.hp<=0 or R.soaring(foe.kind): continue
		var gap:=absf(foe.x-u.mark.x)
		if gap<=30 and gap<distance:
			nearest=foe
			distance=gap
	if not nearest: return
	b._damage(u,nearest,u.power,1)
	var left:=3
	for foe in b.units:
		if foe==nearest or foe.team==u.team or foe.hp<=0 or R.soaring(foe.kind): continue
		if absf(foe.x-u.mark.x)>28 or absf(u.y-foe.y)>23: continue
		b._damage(u,foe,roundi(u.power*.59),1)
		left-=1
		if left==0: break

static func release(b,u,v,tx: float,ty: float,draw_tx: float):
	match u.kind:
		R.BANNER:
			rally(b,u)
			b._event("salute",u,tx,ty-9,0,draw_tx)
		R.SNOW:
			b._launch(u,v,u.power,0)
			return
		R.SHEARS:
			stitch(b,u)
			b._event("snip",u,tx,ty-10,0,draw_tx)
		R.MILL:
			u.wait=maxf(.45,u.wait-u.heat*.52)
			u.heat=mini(3,u.heat+1)
			b._launch(u,v,u.power,0)
			return
		R.PHOENIX:
			for i in 3: b._launch(u,v,u.power,i)
			return
	if v: b._damage(u,v,u.power,0)
	else: b._siege(u,u.power)

static func launch(b,s,u,v):
	var gate: float=b.GATE[1-u.team]
	if u.kind==R.SNOW:
		s.oy=u.line_y-5
		s.ty=s.oy
		s.arc=0
		s.tx=clampf(u.x+(u.reach+33.)*u.side,b.GATE[0],b.GATE[1])
		s.draw_tx=s.tx
		s.duration=maxf(.14,absf(s.tx-s.ox)/148.)
	elif u.kind==R.MILL:
		s.oy=u.line_y-10
		s.arc=3.
		s.duration=maxf(.12,absf(s.tx-s.ox)/232.)
	else:
		var delta: float=[0.,21.,-21.][s.volley]*u.side
		s.tx=clampf(s.tx+delta,b.GATE[0],b.GATE[1])
		s.draw_tx=clampf(s.draw_tx+delta,b.GATE[0],b.GATE[1])
		s.oy=u.line_y-22
		s.ty=(v.line_y-8 if v else u.y-4)
		if not v and s.volley>0:
			s.tx=gate-u.side*(14.+17.*s.volley)
			s.draw_tx=s.tx
		s.arc=[28.,18.,38.][s.volley]
		s.duration=.51+.12*s.volley
	s.y=s.oy

static func distance_gain(s) -> float:
	return clampf(absf(s.x-s.ox)/88.,0.,1.)

static func roll(b,s,prev: float):
	var scale:=distance_gain(s)
	for foe in b.units:
		if foe.hp<=0 or foe.side==s.side or R.soaring(foe.kind) or foe.id in s.pierced: continue
		if (foe.x-prev)*s.side< -6 or (foe.x-s.x)*s.side>4.+4.*scale: continue
		if absf(foe.y-s.y-5)>18 and foe.id!=s.target: continue
		foe.chill=maxf(foe.chill,1.42)
		var power:=roundi(s.power*(.69+1.05*scale)*pow(.71,s.pierced.size()))
		b._damage(s.origin,foe,power,1 if scale>.6 and s.pierced.is_empty() else 0)
		s.pierced.append(foe.id)
		b._event("snow",s.origin,foe.x,foe.draw_y-6,0,foe.draw_x)
		if s.pierced.size()==3:
			s.phase=1.
			return
	if s.phase>=1 and s.target==0:
		b._siege(s.origin,roundi(s.power*(.69+1.05*scale)))

static func impact(b,s,v,dt: float):
	if s.phase<1.: return
	if s.kind==R.MILL:
		b._event("cork",s.origin,s.tx,s.draw_y,0,s.draw_tx)
		if v: b._damage(s.origin,v,s.power,0)
		elif s.target==0: b._siege(s.origin,s.power)
		return
	if s.pulses==1:
		s.land_time=maxf(s.land_time-dt,0.)
		if s.land_time>0.: return
	var strength:=.9 if s.volley==0 else .46
	if s.pulses==0:
		b._event("feather",s.origin,s.tx,s.draw_y,0,s.draw_tx)
		s.land_time=.52
	else: strength*=.45
	s.pulses+=1
	for foe in b.units:
		if foe.hp<=0 or foe.side==s.side or absf(foe.x-s.tx)>15: continue
		if absf(foe.line_y-9-s.ty)>21 and foe.id!=s.target: continue
		b._damage(s.origin,foe,roundi(s.power*strength),0)
	if s.target==0 and s.volley==0 and s.pulses==1: b._siege(s.origin,s.power)
