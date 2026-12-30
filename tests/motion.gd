extends "res://tests/company.gd"
## Check phase to atlas mapping and use the actual OpenGL output for pose review.
const AT=preload("res://game/actors.gd")
var actors:=AT.new()
var strip:=0
var canvas:=Node2D.new()

func draw_bow():
	for i in 6:
		var side:=(-1 if i>=3 else 1)
		var foot:=36+i*45
		var unit=B.Unit.new()
		unit.side=side
		unit.kind=R.BOW
		unit.raised=i%3!=0
		unit.state="attack"
		canvas.draw_rect(Rect2(0,i*45,480,45),[Color("ffe9bd"),Color("c2d5cb"),Color("414266")][i%3])
		for j in 10:
			unit.phase=[.01,.105,.19,.25,.32,.41,.422,.59,.73,.92][j] if i%3!=2 else [.30,.34,.38,.414,.42,.46,.51,.55,.58,.63][j]
			var x:=24+j*48
			canvas.draw_rect(Rect2(x-8,foot-1,16,2),Color("23172f4f"))
			actors.paint(canvas,R.BOW,side,x,foot,"attack",unit.phase,1.,0.,Color.WHITE,0.,0,actors.resolve(unit,1.))

func sheet():
	if strip==4:
		draw_bow()
		return
	var bg:=[Color("ffe7bf"),Color("ffd9ab"),Color("eec88d"),Color("b7d9d7"),Color("a2c5d4"),Color("93a8b7")]
	for k in 6:
		var foot: int=[34,74,117,160,204,263][k]
		var top: int=[0,40,80,123,166,210][k]
		canvas.draw_rect(Rect2(0,top,480,64),bg[k])
		for j in 8:
			var kind: String="attack"
			var t: float=[.08,.255,.31,.362,.403,.424,.544,.763][j]
			var side:=1
			var phase: float=.11*j
			if strip==1:
				kind="charge" if k==2 else "walk"
				t=phase
			if strip==2:
				kind=["block","hit","death","death","death","victory","victory","victory"][j]
				t=[.11,.1,.01,.41,.68,.0,.35,.7][j]
			if strip==3: side=-1
			var x:=30+j*60
			canvas.draw_rect(Rect2(x-R.SHADOW[k],foot-1,R.SHADOW[k]*2,3),Color("241e394a"))
			actors.paint(canvas,k,side,x,foot,kind,t,(j-5)/5.0 if strip==2 else (j+.1)/(23. if k==2 else 8.*R.WALK_HZ[k]))

func check_anim():
	for k in range(R.NAMES.size()):
		var seen_frames:={}
		for n in range(1000):
			var phase:=n*.001
			var frame:=actors._frame(k,"attack",phase,phase)
			seen_frames[frame]=1
			if frame<0 or frame>=48: expect(false,"Actor outside sheet "+str(k))
			if phase<.42 and frame==27: expect(false,"Premature contact "+str(k))
		expect(actors._frame(k,"attack",.42,0)==27,"Contact shifted "+str(k))
		if (k<=R.TITAN and k!=R.BOAR) or (k>=R.LAYER and k<R.COUNT) or k>=R.ROOK: expect(seen_frames.size()==20,"Missing action keys "+str(k))
		for rate in [1.0,.56,1.34]:
			var n:=ceili(.42*B.SWING[k]/(DT*rate))
			var impact: float=n*(DT*rate)/B.SWING[k]
			expect(actors._frame(k,"attack",impact,1)==27,"Actual 60Hz release tick "+str(k))
		var b=arena()
		var u=place(b,k,1,120)
		var stride: float=R.SPEED[k]/R.WALK_HZ[k]
		u.state="walk"
		for j in 8:
			u.travel=stride*(j+.25)/8
			var keyframe:=actors.resolve(u,.33)
			expect(actors.resolve(u,.9)==keyframe,"Sliding gait when stationary")
			expect(keyframe==6+(j+u.id*3)%8,"Walk key drift")
		u.state="hit"
		u.block=1.
		expect(actors.resolve(u,.1)==37,"Block lost to stagger")
		u.state="death"
		u.phase=.23
		expect(actors.resolve(u,.1)==41,"Dead actor remained blocking")
	# Exercise the real simulation clock, not just a synthetic speed multiplier.
	for k in [R.GUARD,R.BOW,R.BOAR,R.PRIEST,R.SCARAB,R.FOX]:
		var b1=arena()
		var a=place(b1,k,1,100)
		var b2=arena()
		var d=place(b2,k,1,100)
		d.chill=2.0
		simulate(b1,14)
		simulate(b2,25)
		expect(absf(a.travel-d.travel)<.001 and actors.resolve(a,14*DT)==actors.resolve(d,25*DT),"Slow movement should track distance")

func spells():
	for side in [1,-1]:
		for k in [R.BOW,R.MAGE,R.PRIEST]:
			var b=arena()
			var shooter=place(b,k,side,240)
			shooter.air=3.0
			var enemy=place(b,R.GUARD,-side,240+side*77)
			b._launch(shooter,enemy,11,0)
			var s=b.shots[0]
			var tip: Vector2={R.BOW:Vector2(9,-9),R.MAGE:Vector2(16,-16),R.PRIEST:Vector2(11,-19)}[k]
			expect(is_equal_approx(s.draw_x,shooter.draw_x+tip.x*side) and is_equal_approx(s.y,shooter.line_y+tip.y) and is_equal_approx(s.draw_y,shooter.draw_y+tip.y),"Projectile missed its weapon")
	await enter()
	g.profile.stars.fill(1)
	g.profile.stage=3
	g._begin(17)
	g.attempted=true
	g.sim.next_wave=900
	var priest=place(g.sim,R.PRIEST,1,157)
	var patient=place(g.sim,R.HAWK,1,227)
	var guard=place(g.sim,R.GUARD,1,260)
	place(g.sim,R.BOAR,-1,329)
	place(g.sim,R.BOW,-1,363)
	patient.hp=21
	guard.hp-=5
	g.sim._prepare(priest,guard,true)
	while priest.phase<.57 and g.ticks<80: g._tick()
	expect(priest.pulse==1 and patient.hp>21 and guard.hp==guard.max_hp-5 and priest.aim_y<patient.y-20,"Priest linked to the wrong recipient")
	await record("feather")
	await leave()

func run():
	check_anim()
	await spells()
	if render:
		canvas.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
		root.add_child(canvas)
		canvas.draw.connect(sheet)
		for j in 5:
			strip=j
			canvas.queue_redraw()
			await process_frame
			await RenderingServer.frame_post_draw
			var tag: String=["strike","march","fall","rival","bow"][strip]
			expect(root.get_texture().get_image().save_png("res://build/review/pose-"+tag+".png")==OK,"Capture "+tag)
	canvas.free()
	print("Motion checks=",checks," errors=",errors)
	quit(int(errors>0))
