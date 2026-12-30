extends "res://tests/company.gd"
const Fall=preload("res://game/fall.gd")
const Lighting=preload("res://game/radiance.gd")

func check_light():
	var l:=Lighting.new()
	l.add(86,Color.CYAN,.7,82)
	l.add(347,Color.ORANGE,.6,77)
	l.add(350,Color.YELLOW,.45,40)
	expect(l.count==2 and l.colors[int(l.sample(344,false).z)]==Color.ORANGE,"Nearby sparkle obscured spell")
	expect(l.colors[int(l.sample(92,false).z)]==Color.CYAN and l.sample(220,false).y==0,"Left light leaked")
	expect(is_equal_approx(l.sample(86,true).y/l.sample(86,false).y,.28),"Calm setting ignored")
	for x in range(120,311,33): l.add(x,Color.PURPLE,.32,49)
	expect(l.count==l.LIMIT and l.sample(86,false).y>.68,"Unbounded lights")
	l.add(285,Color.WHITE,.9,170)
	expect(l.sample(285,false).y>.88,"Brighter light lost")
	l.fade(.3)
	expect(l.count==1,"Retired lights remained")
	l.fade(.4)
	expect(l.count==0 and l.sample(235,false).y==0,"Stale glow")

func check_chunks():
	var extreme:=0
	for stage in Fall.TOP.size():
		for team in 2:
			var bottom:=0
			var first:=Fall.marker(stage,team,.28)
			var lowest:=first.y
			for j in 118:
				var m:=Fall.marker(stage,team,j*DT)
				lowest=mini(lowest,m.y)
				bottom=maxi(bottom,m.y)
				if m.y>160 or m.x<15 or m.x>465: extreme+=1
				for n in 8:
					var q:=Fall.trajectory(stage*17+n,team,j*DT)
					if q.y<18 or q.y>187: extreme+=1
			expect(bottom==160 and lowest<first.y-3 and Fall.marker(stage,team,-1.)==Fall.marker(stage,team,1.6),"Bad cap drop")
	expect(extreme==0,"Regalia or rubble out of bounds "+str(extreme))

func run():
	check_light()
	check_chunks()
	await enter()
	g.profile.stars.fill(3)
	g.profile.song=false
	g.profile.sounds=false
	for stage in Fall.TOP.size():
		g.profile.stage=stage%8
		g.profile.tier=0 if stage<8 else 2+stage/8
		for team in 2:
			g.profile.shake=team>0
			g._begin(stage*10+team)
			g.sim.next_wave=900.
			g.attempted=true
			expect(g.land.collapse==[-1.,-1.] and g.fx.lamps.count==0,"Previous stage retained collapse")
			var side: int=2*team-1
			var attacker=place(g.sim,R.GUARD,side,B.GATE[team]-side*30)
			place(g.sim,R.TITAN,side,B.GATE[team]-side*118)
			place(g.sim,R.BOW,side,240)
			place(g.sim,R.BOAR,side,B.GATE[team]-side*74)
			var damage: int=(stage+team)%3
			g.gate_hp[team]=[1.0,.54,.15][damage]
			g.sim.castle_hp[team]=int(g.sim.castle_max[team]*g.gate_hp[team])
			g.sim._siege(attacker,100000)
			for j in 117:
				g._tick()
				if j==1:
					expect(g.sim.result==side and g.land.broken_from[team]==damage,"Wrong side or damage")
					expect(g.fx.calm==(team==0) and g.land.calm==g.fx.calm,"Lighting settings")
				if j in [7,16,29,43,60,96]:
					if stage in [3,7,8,13,14,15] and (team==1 or stage==14):
						await record("ruin-%d-%d-%d"%[stage,team,j])
					elif render: await draw()
				if j==36 and stage==13 and team==1 and render:
					await draw()
					var a=root.get_texture().get_image().get_data()
					await draw()
					expect(root.get_texture().get_image().get_data()==a,"Painting the same tick moved debris")
			expect(g.screen=="result" and g.land.collapse[team]>1.9,"No result after destruction")
	g.profile.stage=5
	g.profile.tier=0
	g._begin(31)
	g.sim.next_wave=900
	g.attempted=true
	for side in [-1,1]:
		var x: int=240-95*side
		place(g.sim,R.GUARD,side,x+side*20)
		place(g.sim,R.BOAR,-side,x-side*8)
		place(g.sim,R.PRIEST,side,x+48*side)
		place(g.sim,R.OWL,-side,x-side*43)
	g.fx.play("bolt",145,172,1,.91)
	g.fx.play("burst",335,174,-1,.81)
	for j in 5: g.fx.tick(DT)
	g.fx.flare(145,Color("76ffff"),.72,99)
	g.fx.flare(335,Color("ff8b26"),.88,87)
	await record("lights")
	g.fx.calm=true
	await record("lights-low")
	await leave()
	print("Siege checks=",checks," errors=",errors)
	quit(int(errors>0))
