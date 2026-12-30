extends SceneTree
## The world presentation clock must be repeatable at any pose. No player save.
const Land=preload("res://game/land.gd")
var land:=Land.new()
var canvas:=Node2D.new()
var stage:=24
var seconds:=0.
var pan:=0.
var forts:=-1.
var checks:=0
var errors:=0

func _initialize():
	DirAccess.make_dir_recursive_absolute("res://build/review")
	canvas.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	canvas.draw.connect(draw)
	root.add_child(canvas)
	call_deferred("run")

func draw():
	land.paint(canvas,stage,seconds,pan,forts,forts)
	land.foreground(canvas,stage,seconds,pan)

func frame(t: float,p: float) -> Image:
	seconds=t
	pan=p
	canvas.queue_redraw()
	await process_frame
	await RenderingServer.frame_post_draw
	return root.get_texture().get_image()

func expect(ok: bool,label: String):
	checks+=1
	if ok: return
	errors+=1
	push_error("Skyline "+str(stage)+" "+label)

func snap(img: Image,name: String):
	expect(img.save_png("res://build/review/"+name+str(stage-24)+".png")==OK,"save frame")

func run():
	var skipping: bool=OS.get_cmdline_user_args().has("--scenery-only")
	for i in 8:
		stage=24+i
		forts=-1.
		var t:=.13 if i!=5 else 6.88
		var one: Image=await frame(t,0.)
		snap(one,"vista-")
		var two: Image=await frame(1.283,0.)
		expect(two.get_data()!=one.get_data(),"frozen")
		var paused: Image=await frame(t,0.)
		expect(paused.get_data()==one.get_data(),"movement without clock")
		for drift in [1.,-1.]:
			for f in range(12):
				var image: Image=await frame(7.+f/8.,drift)
				expect(image.get_size()==Vector2i(480,270),"source resolution")
		if not skipping:
			forts=1.
			snap(await frame(t,0.),"gate-")
			forts=.26
			snap(await frame(t,0.),"crack-")
			forts=0.
			snap(await frame(t,0.),"ruin-")
	print("Skyline checks=",checks," errors=",errors)
	quit(int(errors>0))
