extends RefCounted
## A small, reversible drill on the title screen. All poses and parabolic shots
## sample the menu clock, with no access to combat events, currency or RNG.
const A:=preload("res://art/overture.png")
const R:=preload("res://game/roster.gd")
const MUSIC:=preload("res://game/sound.gd")
const THEME:=[0,1,1,5,2,3,6,3,5,4,0,1,3,4,2,8,0,0,4,1,2,8,7,3,5,1,2,4,3,7,6,2]
const WAVES:=[
	[R.DRAGON,R.TITAN],[R.BOAR,R.ENGINE],[R.LION,R.ENT],[R.STAG,R.DRAGON],
	[R.CRAB,R.WHALE],[R.HARP,R.HOOK],[R.FROG,R.ROCKET],[R.MAMMOTH,R.SCOPE],
	[R.MIRAGE,R.MAMMOTH],[R.HIVE,R.SCARAB],[R.BELL,R.SAND],[R.FAN,R.FOX],
	[R.BANNER,R.RAM],[R.SNOW,R.MILL],[R.SHEARS,R.PHOENIX],[R.PHOENIX,R.MAMMOTH],
	[R.GONG,R.PLATE],[R.PARASOL,R.PUPPET],[R.KOI,R.DANCE]]
const INK:=Color("221631")
const WHITE:=Color("fffbe0")
const YELLOW:=Color("ffec68")
const GOLD:=Color("ffa133")
const BLUE:=Color("1865c9")
const RED:=Color("e43943")
const PERIOD:=32.
const OFFSET:=4.

static func _star(c: Node2D,x: int,y: int,age: float,salt: int,calm: bool):
	if age<0 or age>1.62: return
	var n:=maxi(1,roundi((1.-smoothstep(.13,.91,age))*(6 if calm else 11)))
	if age<.91:
		for i in range(-n,n+1):
			var w:=maxi(int(abs(i)<2)*n,roundi(n*.68/(1+.4*abs(i))))
			c.draw_rect(Rect2(x-w,y+i,w*2+1,1),GOLD)
			if w>=2 and abs(i)<n: c.draw_rect(Rect2(x-w+1,y+i,w*2-1,1),WHITE if abs(i)<4 else YELLOW)
	if calm: return
	for j in 9:
		var ray:=Vector2.from_angle(j*.698+salt*.96)
		var r:=5.+age*(9+(j*7)%5)
		var at:=Vector2(x,y)+Vector2(ray.x*r,ray.y*r*.8+6*age*age)
		var tail:=ray*(1.+(1.-smoothstep(.28,1.6,age))*4.)
		c.draw_line(at.round(),(at+tail).round(),GOLD if j%2==0 else YELLOW,2)
		c.draw_rect(Rect2(at.round(),Vector2(1,1)),WHITE)

static func _dust(c: Node2D,x: int,y: int,t: float,s: int):
	if t<0 or t>2.7: return
	for i in 6:
		var f: float=(t-.24*i)*.74
		if f<0. or f>=1.: continue
		var u:=x-s*roundi((i*4+29*f)+3*sin(6*f))
		var v:=y-roundi((6+i%3*3)*f*f)
		var r:=roundi(3.*sin(f*PI))
		c.draw_rect(Rect2(u-r-1,v-r+1,3+2*r,2*r),Color("91574496"))
		c.draw_rect(Rect2(u-r,v-r,1+2*r,1+2*r),Color("ffdea8e6"))
		c.draw_rect(Rect2(u-r,v-r,2*r,1+r),WHITE)

static func _flag(c: Node2D,x: int,y: int,t: float,s: int):
	var shade:=BLUE if s>0 else RED
	c.draw_rect(Rect2(x-1,y-4,3,34),INK)
	c.draw_rect(Rect2(x,y-4,1,32),GOLD)
	c.draw_rect(Rect2(x-2,y-5,5,5),INK)
	c.draw_rect(Rect2(x-1,y-4,3,3),YELLOW)
	for j in 17:
		var u:=x-s*(1+j)
		var v:=y+roundi(sin(t-j*.31)*1.36)
		var h:=13 if j<13 else 13-2*(j-12)
		c.draw_rect(Rect2(u,v,1,h),INK)
		c.draw_rect(Rect2(u,v+1,1,h-2),shade)
		c.draw_rect(Rect2(u,v+1,1,1),Color("60e0ff") if s>0 else Color("ffad62"))
		if j in [4,5,6,7,8,9,10]: c.draw_rect(Rect2(u,v+5,1,2),WHITE)
		if j in [6,7]: c.draw_rect(Rect2(u,v+3,1,7),WHITE)

static func _volley(c: Node2D,origin: int,s: int,t: float,index: int,calm: bool):
	# Fire in three slightly staggered pairs. Each arrow meets the raised shield.
	if t<0: return
	var end:=240+s*(44+index*3)
	var flight:=2.54+.22*(2-index)
	if t>=flight:
		_star(c,end,172,t-flight,index,true)
		return
	var a:=t/flight
	var bow:=30-index*3
	var at:=Vector2(lerpf(origin,end,a),lerpf(149.,172.,a)-bow*4*a*(1-a))
	var dir:=Vector2(end-origin,23.-bow*4*(1.-2.*a)).normalized()
	var q:=at.round()
	if not calm:
		c.draw_line((q-dir*27).round(),(q-dir*12).round(),Color("fffbe48c"))
	c.draw_line((q-dir*10).round(),q,INK,3)
	c.draw_line((q-dir*9).round(),q,WHITE)
	c.draw_rect(Rect2(q-Vector2(1,1),Vector2(3,3)),YELLOW)
	var fletch:=(q-dir*8).round()
	c.draw_rect(Rect2(fletch.x-2,fletch.y-2,5,5),INK)
	c.draw_rect(Rect2(fletch.x-1,fletch.y-1,3,3),BLUE if s>0 else RED)

static func _visit(g,k: int,s: int,phase: float,clock: float):
	var move:=clampf(minf(phase,PERIOD-phase)/4.,0.,1.)
	var x:=240-s*(209-roundi(move*67))
	var y:=158
	var state:="idle"
	var f:=0.
	var slot:=-1
	if move<1.:
		state="walk"
		slot=6+posmod(floori(move*67*8*R.WALK_HZ[k]/R.SPEED[k]),8)
	elif phase>=24. and phase<28.:
		state="victory"
	elif phase>=8. and phase<17.:
		state="attack"
		f=(phase-8.)/9.
	g._shadow(x,y,R.SHADOW[k])
	g.actors.paint(g,k,-s if phase>=28. else s,x,y,state,f,clock,0.,Color.WHITE,0.,0,slot)
	if state=="attack" and k>=R.GONG and k<=R.DANCE:
		g.draw_set_transform(Vector2(x,y),0,Vector2(s,1))
		g.fx.revel.study(g,k,f)
		g.draw_set_transform(Vector2.ZERO)

static func _champion(g,s: int,phase: float,clock: float,calm: bool):
	var p:=phase
	var offset:=0.
	var lift:=0.
	var pose:="idle"
	var f:=0.
	var slot:=-1
	var y:=184
	# A crossed cut, rebound and shorter second lunge. Contact at ticks 8 and 12.
	if p>=3. and p<8.:
		var u:=clampf((p-3.)/4.,0.,1.)
		offset=37.*u
		pose="walk"
		slot=6+posmod(floori(offset*.64),8)
	elif p>=8. and p<12.:
		offset=37.-16.*smoothstep(8.18,9.85,p)+16.*smoothstep(10.,11.86,p)
		lift=3.*sin(PI*smoothstep(8.22,9.86,p))
	elif p>=12. and p<16.5:
		offset=37.-37.*smoothstep(12.14,15.7,p)
		lift=7.*sin(PI*smoothstep(12.20,15.68,p))
		pose="hit"
		f=clampf((p-13.1)/3.4,0.,.99)
	elif p>=19. and p<23.:
		pose="block"
		f=clampf((p-19.)/4.,0.,.99)
	elif p>=24. and p<28.:
		pose="victory"
	for at in [8.,12.]:
		if p>at-1.54 and p<at+1.2:
			pose="attack"
			slot=-1
			if p<=at: f=.42*smoothstep(at-1.54,at,p)
			elif p<at+.28: f=.44
			else: f=lerpf(.46,.98,smoothstep(at+.28,at+1.28,p))
	var x:=240-s*(54-roundi(offset))
	if not calm:
		_dust(g,x-s*9,y,phase-4.5,s)
		_dust(g,226 if s>0 else 254,y,phase-8.24,s)
		_dust(g,226 if s>0 else 254,y,phase-12.26,s)
	g._shadow(x,y,9)
	g.actors.paint(g,R.GUARD,s,x,y-roundi(lift),pose,f,clock,0.,Color.WHITE,0.,0,slot)

static func drill(g):
	var beats: float=g.world_time/MUSIC.TEMPO.banner+OFFSET
	var phase:=fposmod(beats,PERIOD)
	var volley:=phase-17.5
	var row: int=posmod(floori(beats/PERIOD)+g.scenery,WAVES.size())
	var calm: bool=not g.profile.shake
	for team in 2:
		var s:=1 if team==0 else -1
		var t: float=g.world_time+team*.124
		_visit(g,WAVES[row][team],s,phase,t)
		g.land.castle(g,g.scenery,g.world_time,s,1.)
		_flag(g,240-s*107,126,t*5.3,s)
		for j in 3:
			var n:=j*26
			var x:=240-s*(103-n)
			var f:=clampf((volley-j*.32)*.28+.42,0.,1.)
			var fire:=f>0 and f<1.
			var pose:="attack" if fire else ("victory" if phase>25 and phase<28 else "idle")
			var slot: int=g.actors._frame(R.BOW,pose,f,t+j*.21)
			if fire: slot+=34
			g._shadow(x,163,6)
			g.actors.paint(g,R.BOW,s,x,163,pose,f,t+j*.21,0.,Color.WHITE,0.,0,slot)
		for j in 2:
			var x:=240-s*(115-j*33)
			var support:="block" if volley>1.6 and volley<5.1 else "idle"
			var f:=clampf((volley-1.6)/3.5,0.,1.)
			if phase>=24.+.32*j and phase<27.+.32*j: support="victory"
			g._shadow(x,180,7)
			g.actors.paint(g,R.GUARD if j!=1 else R.PIKE,s,x,180,support,f,t+j*.18)
		if phase>24. and phase<26.1 and not calm:
			var ray:=Vector2(240-s*69,136)
			for i in 3:
				var direction:=Vector2.from_angle(-PI*.69+.56*i)
				var u: float=(phase-24.)/2.1
				g.draw_line((ray+direction*(5+5*u)).round(),(ray+direction*(5+9*sin(PI*u)+5*u)).round(),YELLOW,2)
		_champion(g,s,phase,t,calm)
		for j in 3:
			_volley(g,240-s*(93-j*26),s,volley-j*.32,j,calm)
	_star(g,240,168,phase-8.,1,calm)
	_star(g,240,168,phase-12.,2,calm)

static func frame(g):
	var t: float=g.world_time
	var theme: int=THEME[g.scenery]
	var beat: float=t/MUSIC.TEMPO.banner+OFFSET
	for j in 2:
		var s:=1 if j==0 else -1
		var edge:=0 if j==0 else 480
		var drift:=roundi(g.pan*2*s)
		var band:=416+32*theme
		g.draw_set_transform(Vector2(edge,0),0,Vector2(s*2,2))
		g.draw_texture_rect_region(A,Rect2(-2+drift,-2,64,32),Rect2(128+64*j,band,64,32))
		g.draw_texture_rect_region(A,Rect2(0,103,58,32),Rect2(64*j,band,58,32))
		g.draw_set_transform(Vector2.ZERO)
		var x:=edge+s*58
		var y:=220
		if theme==3:
			var height:=12+roundi(3*sin(t*5)+2*cos(t*13))
			for i in height:
				var half:=roundi(8.-8.*i/height)
				var u:=edge+s*(18+roundi(4*sin(i*.31+t*6)*i/height))
				g.draw_rect(Rect2(u-half,229-i,1+2*half,2),Color("fb6130") if i>4 else GOLD)
				if half>2: g.draw_rect(Rect2(u-half+3,229-i,half*2-5,1),YELLOW)
		g._shadow(x,y,24)
		var i:=posmod(floori(beat*2)-4-2*j,32)
		g.draw_texture_rect_region(A,Rect2(x-64,y-96,128,104),Rect2(i%8*64,j*208+i/8*52,64,52))
