extends SceneTree
## Rapid startup, deployment, then two close requests in one frame.
## Verification also rejects a leak or a missing completion marker after quit.
const Main=preload("res://main.tscn")
const Profile=preload("res://game/profile.gd")

func _initialize():
	call_deferred("run")

func run():
	var g=Main.instantiate()
	g.test_mode=true
	g.save_path=preload("res://tests/slots.gd").fresh("exit")
	root.add_child(g)
	g.set_process(false)
	g.activate("start")
	g.activate("army_0")
	for i in 6: g._tick()
	var start:=Time.get_ticks_msec()
	var before: int=g.profile.generation
	g.notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	g.notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	var copy=Profile.new(g.save_path)
	if not g.exiting or copy.generation!=before+1 or copy.resume.get("tick")!=6 or copy.resume.input.size()!=1:
		push_error("Duplicate or missing checkpoint on shutdown")
		quit(1)
		return
	await process_frame
	# Check while the audio thread is still draining, on the wall clock.
	while Time.get_ticks_msec()-start<55:
		await process_frame
	print("Close requests=2 checkpoints=1 orders=1 driver=",AudioServer.get_driver_name()," elapsed=",Time.get_ticks_msec()-start)
