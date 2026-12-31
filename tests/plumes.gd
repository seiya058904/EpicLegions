extends "res://tests/company.gd"
## Compare colour-pass occlusion over real soldier pixels, before additive light.
## One transparent viewport contains a body mask and the two burst composites.
var canvas: Node2D
var view: SubViewport

func sample():
	for u in g.sim.painted():
		if u.hp<=0: continue
		g.actors.paint(canvas,u.kind,u.side,u.draw_x,u.draw_y,u.state,u.phase,g.world_time,
			0.,Color.WHITE,0.,0,g.actors.resolve(u,g.world_time+.297*u.id))
	canvas.draw_set_transform(Vector2(0,270))
	g.fx.draw_bursts(canvas,true,false)
	canvas.draw_set_transform(Vector2(0,540))
	g.fx.draw_bursts(canvas,true,true)

func run():
	if not render: quit(1); return
	await enter()
	g.profile.stars.fill(2)
	g._begin(13)
	g.sim.next_wave=999
	g.attempted=true
	for j in 6:
		for i in 10:
			var u=place(g.sim,[R.TITAN,R.GUARD,R.MAGE,R.DANCE,R.BOW,R.PIKE][j],1 if i<5 else -1,149+i*20)
			u.y=161+j*6
			u.row=j
			u.state="idle"
	g.fx.reset()
	view=SubViewport.new()
	view.size=Vector2i(480,810)
	view.disable_3d=true
	view.transparent_bg=true
	view.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	view.canvas_item_default_texture_filter=Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	root.add_child(view)
	canvas=Node2D.new()
	view.add_child(canvas)
	canvas.draw.connect(sample)
	var total:=0
	var before:=0.
	var after:=0.
	var early:=[0.,0.]
	for j in range(3):
		g.fx.reset()
		for i in 9:
			g.fx.play(["burst","powder","dust"][j],164+(i%5)*37,155+i*4,1,1.,(i%3)*.025)
		for frame in 50:
			g.fx.tick(DT)
			if frame%3: continue
			canvas.queue_redraw()
			await RenderingServer.frame_post_draw
			var image:=view.get_texture().get_image()
			for y in range(92,205):
				for x in range(98,380):
					if image.get_pixel(x,y).a<.5: continue
					total+=1
					var old:=image.get_pixel(x,y+270).a
					var new:=image.get_pixel(x,y+540).a
					before+=old
					after+=new
					if frame==0:
						early[0]+=old
						early[1]+=new
	expect(total>200000 and before>10000,"Empty reference")
	expect(after<before*.8 and early[1]>=early[0]-.01,"Late effects still bury troops or early contact was lost")
	print("Plume pixels=",total," coverage=",snappedf(before/total,.0001)," -> ",snappedf(after/total,.0001)," first=",early," errors=",errors)
	view.free()
	await leave()
	quit(int(errors>0))
