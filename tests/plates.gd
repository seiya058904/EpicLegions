extends "res://tests/company.gd"
## Draw each entire camp preview (including skills) in isolation. A pose may
## fit its own cell and still send a spark over the book or the next button.
var view: SubViewport
var canvas: Node2D
var panel
var selected:=0
var failures:={}
var largest:={}

func _initialize():
	base=preload("res://tests/slots.gd").fresh("plates")
	call_deferred("run")

func paint():
	panel._diorama(selected)

func run():
	await enter()
	view=SubViewport.new()
	view.size=Vector2i(310,193)
	view.transparent_bg=true
	view.disable_3d=true
	view.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	view.canvas_item_default_texture_filter=Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	root.add_child(view)
	canvas=Node2D.new()
	view.add_child(canvas)
	canvas.draw.connect(paint)
	panel=g.Interface.new(g,canvas)
	panel.examined=0.
	var plate:=Rect2i(27,48,198,108)
	for k in R.COUNT:
		selected=k
		var area:=Rect2i()
		for sample in range(-6,51):
			g.t=(sample+6)/6. if sample<0 else 1.02+minf(.999,sample*.02)*B.SWING[k]
			canvas.queue_redraw()
			await RenderingServer.frame_post_draw
			var shape:=view.get_texture().get_image().get_used_rect()
			checks+=1
			if sample== -6: area=shape
			else: area=area.merge(shape)
			if not plate.encloses(shape) or shape.size.x<192 or shape.size.y<102:
				failures[k]=failures.get(k,0)+1
		largest[k]=area
	for k in failures: expect(false,"Book plate %d (%s), %d poses, occupied %s"%[k,R.NAMES[k],failures[k],str(largest[k])])
	view.free()
	await leave()
	print("Plate checks=",checks," errors=",errors)
	quit(int(errors>0))
