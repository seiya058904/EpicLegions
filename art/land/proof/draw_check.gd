extends SceneTree
## Exercise stage/weather, damage and invisible-keep paths without opening a save.

const SCENE := preload("res://game/land.gd")
const VALUES := [1.0, 0.65, 0.32, 0.0, -1.0]
var art := SCENE.new()
var world := Node2D.new()
var frames := 0
var iterations := 0


func _initialize() -> void:
	world.draw.connect(_paint)
	root.add_child(world)


func _paint() -> void:
	var count:=SCENE.FIELDS.size()
	var stage := frames % count
	var pan := 1.0 if frames >= count*5 else -1.0
	var i := int(frames / count) % 5
	var t := 3.28 * frames
	art.impact[0] = 1.0
	art.impact[1] = 0.7
	art.paint(world, stage, t, pan, VALUES[i], VALUES[4-i])
	art.foreground(world, stage, t, pan)
	frames += 1


func _process(_dt: float) -> bool:
	iterations += 1
	if frames >= SCENE.FIELDS.size()*10:
		print("Landscape draw paths OK, %d stages x 5 castle states x 2 pan directions"%SCENE.FIELDS.size())
		return true
	if iterations > SCENE.FIELDS.size()*10+40:
		push_error("Landscape draw check stalled")
		quit(1)
		return false
	world.queue_redraw()
	return false
