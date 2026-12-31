extends RefCounted
## PixelFX is baked at game resolution, colour and additive light share an atlas.
## No runtime sprite nodes or emitters. All motion is computed on the battle clock.
const GuardianFX:=preload("res://game/guardian_effects.gd")
const DARTS = preload("res://art/ordnance.png")
const ACCENTS=preload("res://art/fx/afterglow.png")
const LATE_SMOKE:={"burst":.20,"dust":.08,"ruin":.27,"powder":.19,"poof":.18,"slam":.29,"land":.27}
const MOTIFS:={"block":0,"parry":0,"burst":1,"powder":1,"frost":2,"bolt":3,"zap":3,"ruin":6,"cut":7,"red":7}
const DATA = preload("res://game/atlas.gd").DATA
const R = preload("res://game/roster.gd")
const WARM := Color("ffb13e")
const SKY := Color("50eeff")
const COOL := Color("92ff9b")

class Burst:
	var name: String
	var x: int
	var y: int
	var side: int
	var age: float
	var life: float
	var weight: float
	var axis: Vector2
	var settle: float
	var motif: int
	var packed:=false

var revel:=preload("res://game/revel_effects.gd").new()
var sky:=preload("res://game/sky_effects.gd").new()
var steam:=preload("res://game/steam_effects.gd").new()
var grove:=preload("res://game/grove_effects.gd").new()
var amber:=preload("res://game/amber_effects.gd").new()
var tide:=preload("res://game/tide_effects.gd").new()
var pool: Array[Burst] = []
var active := 0
var labels := []
var contacts:=PackedFloat32Array()
var debris := []
var glow: Texture2D
var shake := 0.0
var shadow := 0.0
var lamps:=preload("res://game/radiance.gd").new()

var waves := []
var spent: Array[Vector4] = []
var since := [0.0,0.0]
var last_hp := [1.0,1.0]
var rng := RandomNumberGenerator.new()
var calm := false
var highlight := PackedFloat32Array()
var coin_age := 0.0
var clock := 0.0
var color_pass := true

func _init():
	highlight.resize(R.COUNT)
	contacts.resize(34)
	rng.seed = 4002
	var image := Image.create(64,64,false,Image.FORMAT_RGBA8)
	for y in 64:
		for x in 64:
			var radius := Vector2(x-31.5,y-31.5).length()/32.0
			var falloff := snappedf(pow(maxf(0.0,1.0-radius),2.3),.035)
			image.set_pixel(x,y,Color(1,1,1,falloff))
	glow = ImageTexture.create_from_image(image)
	for i in 160: pool.append(Burst.new())

func reset():
	clock = 0
	shake = 0
	shadow = 0
	lamps.count=0
	waves.clear()
	spent.clear()
	tide.arcs.clear()
	grove.reset()
	revel.reset()
	sky.reset()
	steam.reset()
	amber.seals.clear()
	active = 0
	labels.clear()
	debris.clear()
	highlight.fill(0.0)
	since.fill(0.0)
	last_hp.fill(1.0)
	coin_age = 0

func play(key: String,x: float,y: float,side:=1,weight:=1.0,delay:=0.0,axis:=Vector2.ZERO):
	if active==pool.size():
		if key not in ["bolt","ruin","slam","dust"]: return
		active-=1
	var b := pool[active]
	active+=1
	b.name=key
	b.settle=LATE_SMOKE.get(key,2.)
	b.motif=MOTIFS.get(key,-1)
	b.packed=key in ["hit","parry","cut","red","crack","claw","block","shell","zap"]
	b.axis=axis
	b.x=roundi(x)
	b.y=roundi(y)
	b.side=side
	b.weight=weight
	b.life=.37 if key=="feathers" else DATA[key][8]
	b.age=-delay

func tick(dt: float):
	clock+=dt
	tide.tick(dt)
	grove.tick(dt)
	revel.tick(dt)
	sky.tick(dt)
	steam.tick(dt)
	amber.tick(dt)
	for i in range(spent.size()-1,-1,-1):
		spent[i].w+=dt
		if spent[i].w>.48: spent.remove_at(i)
	for i in range(active-1,-1,-1):
		var b := pool[i]
		b.age+=dt
		if b.age>=b.life:
			active-=1
			pool[i]=pool[active]
			pool[active]=b
	for i in range(labels.size()-1,-1,-1):
		labels[i][2]+=dt
		if labels[i][2]>=.83: labels.remove_at(i)
	for i in range(debris.size()-1,-1,-1):
		var p=debris[i]
		p[0]+=p[2]*dt
		p[3]+=320*dt
		p[1]+=p[3]*dt
		if p[1]>p[5]:
			if p[6]>0:
				p[6]-=1
				p[1]=p[5]
				p[3]*=-.39
				p[2]*=.72
			else: debris.remove_at(i)
	shake=maxf(0,shake-dt*10)
	shadow=maxf(0,shadow-dt*3)
	lamps.fade(dt)
	for i in range(waves.size()-1,-1,-1):
		waves[i].age+=dt
		if waves[i].age>.74: waves.remove_at(i)
	for i in 2: since[i]=maxf(0,since[i]-dt*5)
	for i in highlight.size(): highlight[i]=maxf(0,highlight[i]-dt*4)
	coin_age=maxf(0,coin_age-dt*3.5)

func _rubble(x: float,y: float,num: int,side: int):
	for i in mini(140-debris.size(),num):
		debris.append([x+rng.randf_range(-9,9),y+rng.randf_range(-11,4),rng.randf_range(-34,93)*side,
			rng.randf_range(-98,-26),rng.randi_range(1,4),rng.randf_range(170,193),1])

func flare(x: float,hue: Color,power: float,reach: float):
	lamps.add(x,hue,power,reach)

func shock(x: float,y: float,hue: Color,reach: float):
	if waves.size()>=6: waves.pop_front()
	waves.append({"x":roundi(x),"y":roundi(y),"color":hue,"reach":reach,"age":0.0})

func _float_text(x: float,y: float,value: int,gold: bool):
	for label in labels:
		if label[4]==gold and label[2]<.15 and absf(label[0]-x)<22:
			label[3]+=value
			return
	if labels.size()<18:
		labels.append([roundi(x),roundi(y)-20-rng.randi_range(1,6),0.0,value,gold])

func event(e: Dictionary,sim,stage: int,sound):
	sound.event(e)
	var s: int = e.side
	var x: float=e.draw_x
	var y: float=e.y
	var tx: float=e.draw_tx
	var ty: float=e.ty
	match e.type:
		"guest":
			play("spark",x+4,y-11,s,1.2)
			lamps.add(x,Color("ffe169"),.64,52)
		"spawn":
			if s>0 and e.kind<R.COUNT: highlight[e.kind]=1
			if e.kind==R.SPROUT:
				play("leaf",x,y,s,.86)
			elif R.heavy(e.kind):
				play("gate",x,y,s,.94)
				play("land",x,y,s,1,.13)
				shake=maxf(shake,1.65)
			elif s>0:
				play("spark",x+2,y+7,s,.8)
		"attack":
			if e.kind==0: play("cut" if s==1 else "red",x-2*s,y,s,.92)
			else:
				play("lance",x,y,s)
				if e.value==1:
					play("land",tx,ty,s,.78)
					shake=maxf(shake,1.1)
		"ram","well","fracture","eclipse","prism","facet","meteor","anvil","quench",\
		"chess","lantern","disperse","clap","jam": GuardianFX.event(self,e)
		"charge": play("poof",x-9*s,y+5,s,.5)
		"hit": play("hit",x,y - (11 if R.heavy(e.kind) else 0),-s,.79)
		"thrust": play("lance",x+5*s,y,s,.86)
		"brace":
			play("parry",tx,ty,s)
			_rubble(tx,ty-6,4,s)
			shake=maxf(1.26,shake)
		"bud": play("hit",tx,ty,-s,.6)
		"dive":
			play("claw",tx-8*s,ty,s,.95)
			play("poof",tx,ty+3,s,.54,.08)
		"freeze":
			play("frost",tx-5*s,ty,s,.86)
			flare(tx,SKY,.48,57)
		"shatter":
			play("crack",tx,ty,s,.89)
			play("frost",tx,ty,-s,.75)
		"breath":
			if e.value==0:
				var axis:=Vector2(maxf(17.,(tx-x)*s-19.),(ty-y+5.)*s)
				axis=axis.normalized()*clampf(axis.length()/52.,.67,1.55)
				play("breath",x+19*s,y-14,s,.96,0.,axis)
				shake=maxf(shake,1.2)
			flare(lerpf(x,tx,.66),WARM,.51,63)
		"gong","muffle","twirl","flutter","saucer","tiger","rake","bubble","lotus","pageant","pearl": revel.event(self,e)
		"pennant","salute","hold","snow","stomp","snip","stitch","unravel","cork","feather","ashes","rebirth": sky.event(self,e)
		"express","looking","tether","refraction","weld","spike","starshot","repair","jet","tusk": steam.event(self,e)
		"tongue","siphon","venom","fan","scatter","bloom","chime","bough","root": grove.event(self,e)
		"horn","turn","drill","breach","reverse","claws","aegis","sunpaw","sunrise": amber.event(self,e)
		"shell","pinch","snag","expose","chorus","arc","powder","plume": tide.event(self,e)
		"shoot":
			if e.kind==R.ROCKET and e.value<0: play("poof",x+10*s,y,s,.6)
			if e.kind==R.WHALE:
				play("splash",x+17*s,y-28,s,.69)
			if e.kind==R.ENGINE:
				play("crack",x+16*s,y,s,.7)
				play("poof",x-8*s,y+2,-s,.66)
				shake=maxf(shake,1.12)
		"deflect","shaft":
			if spent.size()<32:
				spent.append(Vector4(tx,ty,e.value*(1 if e.type=="deflect" else 2),0))
		"block":
			play("block",x,y,s,.9)
			if stage==4 and e.kind==0:
				play("frost",x+7*s,y,s,.73)
				sound.play("ice-1",-15,.64)
		"heal":
			play("heal",tx,ty,s)
			_float_text(tx,ty,e.value,false)
			flare(tx,COOL,.32,42)
		"fire":
			play("burst",tx,ty,s,.84)
			flare(tx,WARM,.43,62)
		"slam":
			play("slam",tx,ty,s,.85)
			shake=maxf(shake,2.3)
			_rubble(tx,ty-6,7,s)
		"thunder":
			play("bolt",tx,ty,s,.87)
			shadow=.4
			flare(tx,SKY,.74,115)
			shock(tx,ty,SKY,58)
		"death":
			play("poof",x-8*s,y+2,s,.7,.27)
			if R.heavy(e.kind):
				play("burst",x,y-8,s)
				_rubble(x,y-30,14,-s)
		"gold":
			_float_text(x,y,e.value,true)
			coin_age=1.0
		"siege":
			var k := 1 if s>0 else 0
			var hp: float = float(sim.castle_hp[k])/sim.castle_max[k]
			if since[k]<.56:
				since[k]=1.0
				play("hit",tx,ty-rng.randf_range(3,18),s)
				_rubble(tx,ty-25,4,-s)
			for threshold in [.65,.32]:
				if hp<=threshold and last_hp[k]>threshold:
					shake=maxf(shake,1.7)
					play("burst",tx,121,s)
					flare(tx,WARM,.65,84)
					_rubble(tx,102,17,-s)
					sound.play("earth-1",-7,.2)
			last_hp[k]=hp
		"win":
			shake=3.55
			shock(x,175,WARM,138)
			flare(x,Color("ff9543"),1.14,151)
			_rubble(x,92,24,-s)
			play("ruin",x,175,s,.84,.18)
			play("burst",x+13*s,123,-s,.96,.11)
			play("burst",x-16*s,150,s,.76,.40)
			play("dust",x-18*s,178,-s,.88,.54)
			play("land",x,175,s,.92,.71)

func offset() -> Vector2:
	if calm or shake<=.01: return Vector2.ZERO
	return Vector2(roundf(sin(109*clock)*shake),roundf(cos(87*clock)*shake*.8))

func _sprite(c: Node2D,name: String,x: float,y: float,side: int,progress: float,weight: float):
	var d: Array=DATA[name]
	var n:=clampi(int(progress*d[6]),0,d[6]-1)
	var src:=Rect2((n%d[5])*d[1],int(n/d[5])*d[2]+(0 if color_pass else d[7]),d[1],d[2])
	var dest:=Rect2(roundi(x)-(d[3] if side==1 else d[1]-d[3]),roundi(y)-d[4],d[1]*side,d[2])
	var emission:=.28 if calm else .71
	if shadow>0.0 and name in ["slam","hit","bolt"]:
		emission*=.52
		if name!="bolt": weight*=.67
	var tint:=Color(1,1,1,weight*(1.0 if color_pass else emission))
	c.draw_texture_rect_region(d[0],dest,src,tint)

func _light(c: Node2D,x: float,y: float,r: int,col: Color,k: float):
	col.a=k*(.36 if calm else 1.0)
	c.draw_texture_rect(glow,Rect2(roundi(x)-r,roundi(y)-r,r*2,r*2),false,col)

func _dart(c: Node2D,x: float,y: float,angle: float,side: int,k: int):
	var step:=posmod(roundi(angle*(32.0/TAU)),32)
	var u: int=48*(step%16)
	var v: int=k*192+(96 if side<0 else 0)+48*(step/16)
	c.draw_texture_rect_region(DARTS,Rect2(roundi(x)-24,roundi(y)-24,48,48),Rect2(u,v,48,48))

func _blessing(c: Node2D,u,x: int,y: int):
	# A quiet chain of leaves traces a successful heal to its recipient.
	var start:=Vector2(x+u.side*11,y-19)
	var end:=Vector2(u.aim_x,u.aim_y-12)
	var travel: float=(u.phase-.42)*2.55
	for i in 7:
		var t:=travel+.03-i*.086
		if t<=0 or t>=1: continue
		var p:=start.lerp(end,t)
		p.y-=sin(t*PI)*18
		p=p.round()
		if i%3==0:
			c.draw_rect(Rect2(p-Vector2(1,0),Vector2(3,1)),COOL)
			c.draw_rect(Rect2(p-Vector2(0,1),Vector2(1,3)),Color("fffac6"))
		else:
			c.draw_rect(Rect2(p,Vector2(2,1)),Color("6fe486") if i<5 else Color("a3f589a8"))

func draw(c: Node2D,sim,ink: bool):
	color_pass=ink
	if not ink: lamps.ground(c,glow,calm)

	for j in 2:
		var hp: float = float(sim.castle_hp[j])/sim.castle_max[j]
		if hp<=0: continue
		var side:=1 if j==0 else -1
		var gx:=48 if j==0 else 432
		if hp<=.65: _sprite(c,"torch",gx+17*side,157,side,fmod(clock*.81,1),1)
		if hp<=.32: _sprite(c,"torch",gx+5*side,117,side,fmod(clock*.81+.45,1),1)
		if not ink:
			_light(c,gx,151,48,WARM,.28+.045*sin(clock*13))
	for u in sim.units:
		if u.hp<=0 or (not ink and u.kind!=R.TITAN and u.state!="cast"): continue
		var x:=roundi(u.draw_x)
		var y:=roundi(u.draw_y)
		if ink and u.state=="cast" and u.phase>.08 and u.phase<.47:
			var p: float=(u.phase-.08)/.39
			var hue:=WARM if u.kind in [R.MAGE,R.DRAGON] else (SKY if u.kind in [R.OWL,R.BELL,R.HARP] else COOL)
			var radius:=roundi(14.*(1.-p)+1)
			for i in 4:
				var a:=p*3.7+i*PI*.5
				c.draw_rect(Rect2(x+u.side*10+roundi(radius*cos(a)),y-16+roundi(radius*sin(a)),2,1),hue)
		if ink and (u.tiger_until>sim.elapsed or u.hushed_until>sim.elapsed or u.kind==R.DANCE):
			revel.unit(c,u,x,y,sim.elapsed)
		if ink and (u.thread_until>sim.elapsed or u.banner_until>sim.elapsed or u.kind in [R.RAM,R.PHOENIX,R.MILL]):
			sky.unit(c,u,x,y,sim.elapsed)
		if ink and u.glass_end>sim.elapsed and u.glass_budget>0: steam.link(c,sim,u,x,y,clock)
		if ink and (u.kind==R.CRAB or u.kind==R.HOOK or u.beat>0 or u.exposed>0): tide.unit(c,sim,u,x,y,clock)
		if ink and (u.thorn>0 or u.bound>0): grove.unit(c,u,x,y,clock)
		if ink and (u.kind==R.LION or u.kind==R.SCARAB): amber.unit(c,u,x,y,clock)
		if ink and u.kind==R.PRIEST and u.state=="cast" and u.pulse>0: _blessing(c,u,x,y)
		if ink and u.chill>0:
			for i in 3:
				var k:=x-7+i*6
				var v:=y-2-(i%2)*2
				c.draw_rect(Rect2(k,v,3,3),Color("3ba6f6"))
				c.draw_rect(Rect2(k+1,v-2,1,4),Color("a2fcff"))
		if ink and u.kind==R.HAWK and u.dive>.05 and u.dive<.94:
			for i in 3:
				var q:=1 if u.phase<.42 else -1
				var tip:=Vector2(x-u.side*q*(8+i*3),y-6-i*3)
				c.draw_line(tip,tip-Vector2(u.side*q*9,4),Color("fffad386"))
		if ink and u.shield>0:
			for i in 5:
				var a:=clock*3.3+i*1.256
				c.draw_rect(Rect2(x+roundi(cos(a)*10),y-8+roundi(sin(a)*6),2,2),COOL)
		if not ink:
			if u.kind==5:
				_light(c,x,y-19,27,SKY if u.side>0 else WARM,.32+.1*sin(clock*6))
			elif u.state=="cast":
				var hue:=WARM if u.kind in [R.MAGE,R.DRAGON] else (SKY if u.kind in [R.OWL,R.BELL,R.HARP] else COOL)
				_light(c,x+u.side*9,y-15,21,hue,.45+.16*sin(u.phase*PI))
	if ink and not revel.strokes.is_empty(): revel.draw(c,calm)
	if ink and not sky.strokes.is_empty(): sky.draw(c,calm)
	if ink and not steam.strokes.is_empty(): steam.draw(c,calm)
	if ink and not grove.strokes.is_empty(): grove.draw(c,calm)
	if ink and not amber.seals.is_empty(): amber.draw(c,calm)
	if ink and not tide.arcs.is_empty(): tide.draw(c,calm)
	for s in sim.shots:
		if s.kind in [R.PLATE,R.PUPPET,R.KOI,R.DANCE]:
			revel.projectile(c,self,s,ink)
			continue
		if s.kind==R.RAVEN:
			GuardianFX.HighFx.projectile(c,s,self,ink)
			continue
		if s.kind in [R.SNOW,R.MILL,R.PHOENIX]:
			sky.projectile(c,self,s,ink)
			continue
		if s.kind==R.POST:
			if ink: steam.mail(c,Vector2(s.draw_x,s.draw_y).round(),s.side)
			continue
		if s.kind==R.ROCKET or s.kind==R.DART:
			grove.projectile(c,self,s,ink)
		elif s.kind in [R.FOX,R.HIVE,R.SAND]:
			amber.projectile(c,self,s,ink)
		elif s.kind in [R.HARP,R.BOMB,R.WHALE]:
			tide.projectile(c,self,s,ink)
		elif s.kind==3:
			_sprite(c,"fire",s.draw_x,s.draw_y,s.side,fmod(clock*1.35,1),1)
			if not ink: _light(c,s.draw_x,s.draw_y,23,WARM,.46)
		elif s.kind==R.OWL:
			_sprite(c,"shard",s.draw_x,s.draw_y,s.side,fmod(clock*1.8,1),1)
			if not ink: _light(c,s.draw_x,s.draw_y,19,SKY,.45)
		elif s.kind==R.STAG:
			if ink:
				var tail:=Vector2(s.draw_x,s.draw_y).round()
				c.draw_rect(Rect2(tail-Vector2(3,2),Vector2(6,5)),Color("1b5749"))
				c.draw_rect(Rect2(tail-Vector2(1,1),Vector2(4,3)),Color("cbff58"))
				c.draw_rect(Rect2(tail-Vector2(s.side*5,3),Vector2(3,2)),COOL)
			else: _light(c,s.draw_x,s.draw_y,13,COOL,.56)
		elif s.kind==R.ENGINE:
			if ink:
				_dart(c,s.draw_x,s.draw_y,s.draw_angle,s.side,2)

			else: _light(c,s.draw_x,s.draw_y,19,WARM,.54)
		elif s.kind==4:
			if ink:
				for i in 6:
					c.draw_rect(Rect2(roundi(s.draw_x)-s.side*2*i,roundi(s.draw_y+sin(i*1.3)*2),3,2),Color("fff282"))
				c.draw_circle(Vector2(s.draw_x,s.draw_y).round(),2,Color.WHITE)
			else: _light(c,s.draw_x,s.draw_y,18,COOL,.75)
		elif ink:
			var end:=Vector2(s.draw_x,s.draw_y).round()
			var dir:=Vector2.from_angle(s.draw_angle)
			if s.volley>0 and s.phase>.08 and s.phase<.97 and s.kind==R.BOW:
				var last: Vector2=s.trace(s.phase-.048)
				c.draw_line(last.round(),(end-dir*6.).round(),Color("ffd07b85"))
				c.draw_rect(Rect2(last.round(),Vector2(2,1)),Color("fffbb2"))
			if s.massed and s.volley>0 and s.phase>.11 and s.phase<.86:
				for i in range(1,4):
					var t: float=s.phase-i*.034
					var at: Vector2=s.trace(t)
					c.draw_rect(Rect2(at.round(),Vector2(2,1)),Color("ffda7e9b"))
			elif s.volley>0 and s.phase>.12 and s.phase<.8:
				for i in 2: c.draw_rect(Rect2((end-dir*(14+i*4)).round(),Vector2(2,1)),Color("ffe6a9"))
			_dart(c,end.x,end.y,s.draw_angle,s.side,1 if s.volley>0 else (4 if s.massed else 0))
	if ink:
		for arrow in spent:
			if absf(arrow.z)>1: continue
			var t:=arrow.w
			var s:=signi(roundi(arrow.z))
			var y:=arrow.y-88*t+220*t*t
			_dart(c,arrow.x-s*(6+41*t),y,s*(.7+t*12),s,3)
	draw_bursts(c,ink,true)
	if sim.boss: GuardianFX.paint(c,sim.boss,self,ink)

func accent(c: Node2D,index: int,x: int,y: int,s: int,t: float,col: Color):
	if t<0 or t>=1: return
	if calm: col.a*=.56
	col.a*=1.-smoothstep(.69,1.,t)
	c.draw_texture_rect_region(ACCENTS,Rect2(x-40,y-65,s*80,80),Rect2(int(t*12.)*80,index*80,80,80),col)

func ground(c: Node2D,sim):
	# Turn the spent cloud into a backdrop, keeping the entire colour strip
	# and its original emission, including every plume in stacked knockouts.
	color_pass=true
	for i in active:
		var b:=pool[i]
		if b.settle>1. or b.age<b.life*b.settle: continue
		var progress:=b.age/b.life
		_sprite(c,b.name,b.x,b.y,b.side,progress,b.weight*(1.-smoothstep(.7,1.,progress)))
		if b.motif==1: accent(c,1,b.x,b.y+10,b.side,progress,Color(1.,1.,1.,b.weight))
	for u in sim.units:
		if u.hp<=0:
			if R.heavy(u.kind): accent(c,6,roundi(u.draw_x),roundi(u.draw_y),u.side,u.phase,Color.WHITE)
			continue
		var k: int=u.kind
		if u.fly_shift!=0 and u.hang>.4:
			var down:=fposmod(clock*(1.75 if R.heavy(k) else 2.5)+u.id*.73,1.)
			accent(c,5,roundi(u.draw_x),roundi(u.floor_y),u.side,down,Color(.64,.91,1.,.53))
		elif u.state=="walk" and (R.heavy(k) or k in [R.BOAR,R.RAM,R.ENGINE]):
			var footfall:=fposmod(u.travel*2.*R.WALK_HZ[k]/R.SPEED[k]+u.id*.75,1.)
			accent(c,4,roundi(u.draw_x)-u.side*5,roundi(u.floor_y),u.side,footfall,Color.WHITE)
	steam.rails(c,sim,clock)
	if sim.boss: GuardianFX.ground(c,sim.boss)
	for arrow in spent:
		if absf(arrow.z)<2: continue
		var side:=signi(roundi(arrow.z))
		var elapsed:=minf(1,arrow.w/.12)
		var pitch:=.91+.18*sin(arrow.w*65)*(1.0-elapsed)
		_dart(c,arrow.x+side*elapsed*4,arrow.y-9+9*elapsed,pitch if side>0 else PI-pitch,side,3)
	for u in sim.units:
		if u.state!="charge": continue
		var frame:=posmod(floori(clock*21)+u.id,7)
		c.draw_texture_rect_region(DARTS,Rect2(roundi(u.draw_x)-u.side*14-12,roundi(u.draw_y)-11,24*u.side,14),Rect2(frame*24,960,24,14))

	# Project two complementary half-rings onto the ground, behind the infantry.
	for ring in waves:
		var t: float=ring.age/.74
		var r:=roundi(ring.reach*(1.0-pow(1.0-t,3.3)))
		var col: Color=ring.color
		col.a=(1-smoothstep(.21,.98,t))*(.52 if calm else .94)
		for i in 32:
			var a:=i*TAU/32
			var b:=a+TAU/32
			var p:=Vector2(ring.x+cos(a)*r,ring.y+sin(a)*r*.167).round()
			var q:=Vector2(ring.x+cos(b)*r,ring.y+sin(b)*r*.167).round()
			c.draw_line(p,q,col,1 if t>.31 else 2)
			if i%3==0:
				var y:=roundi(p.y-absf(sin(t*PI))*(i%7+3))
				c.draw_rect(Rect2(p.x,y,2,2),col)

func draw_bursts(c: Node2D,ink: bool,battle:=false):
	color_pass=ink
	# Resolve competing flashes in neighboring 16-pixel columns. Keep all
	# hit frames, attack shapes and large finishers, scaling only their glare.
	if ink:
		contacts.fill(0.0)
		for i in active:
			var b:=pool[i]
			if b.age<0 or b.age>b.life*.68: continue
			var column:=clampi(b.x>>4,0,30)+1
			var gain:=.65 if b.name=="hit" else .44
			contacts[column]+=gain
			contacts[column-1]+=gain*.57
			contacts[column+1]+=gain*.57
	for i in active:
		var b:=pool[i]
		if b.age<0: continue
		var t:=b.age/b.life
		if b.name=="feathers":
			if ink: GuardianFX.HighFx.feathers(c,b.x,b.y,t,b.side)
			continue
		var weight:=b.weight*(1-smoothstep(.7,1,t))
		if b.packed:
			var density:=maxf(0,contacts[clampi(b.x>>4,0,30)+1]-.65)
			weight/=1+minf(2.7,density*(.37 if ink else .94))
		if ink and battle:
			if b.motif>=0 and (b.motif!=1 or t<b.settle):
				accent(c,b.motif,b.x,b.y+(10 if b.motif==1 else 0),b.side,t,Color(1.,1.,1.,weight))
			if b.age>=b.life*b.settle: continue
		if b.axis!=Vector2.ZERO:
			# Snap at the mouth. Both colour and light use one basis and
			# restore camera shake before drawing the next sprite.
			var camera:=offset()
			var normal:=Vector2(-b.axis.y,b.axis.x).normalized()
			c.draw_set_transform_matrix(Transform2D(b.axis,normal,Vector2(b.x,b.y)+camera))
			_sprite(c,b.name,0,0,b.side,t,weight)
			c.draw_set_transform(camera)
		else: _sprite(c,b.name,b.x,b.y,b.side,t,weight)
	if ink:
		for p in debris:
			var q:=Rect2(roundi(p[0]),roundi(p[1]),p[4],p[4])
			c.draw_rect(q,Color("3d2b43"))
			q.size.y=1
			c.draw_rect(q,Color("e4b697"))
			if p[4]>=3:
				q.position.y+=1
				q.size.x=1
				c.draw_rect(q,Color("ad6252"))
