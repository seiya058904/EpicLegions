extends RefCounted
## Short-lived pixel trails. The same storage is reused across fights.
class Stroke:
	var key: String
	var a: Vector2
	var b: Vector2
	var side: int
	var value: int
	var age:=0.0
	var life:=.34

var strokes: Array[Stroke]=[]
var free: Array[Stroke]=[]

func tick(dt: float):
	for j in range(strokes.size()-1,-1,-1):
		var v:=strokes[j]
		v.age+=dt
		if v.age>=v.life:
			free.append(v)
			strokes.remove_at(j)

func reset():
	free.append_array(strokes)
	strokes.clear()

func emit_stroke(e,life: float):
	if strokes.size()>=48: return
	var v: Stroke=Stroke.new() if free.is_empty() else free.pop_back()
	v.key=e.type
	v.side=e.side
	v.a=Vector2(e.draw_x,e.y)
	v.b=Vector2(e.draw_tx,e.ty)
	v.value=e.value
	v.age=0.
	v.life=life
	strokes.append(v)
