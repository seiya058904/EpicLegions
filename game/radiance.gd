extends RefCounted
## The nearest bright event colours one side of a sprite. Wider pools overlap
## on the field. Adjacent sparks share a source to avoid white outlines.
const LIMIT:=5
const GAP:=19.0
var points:=PackedVector3Array()
var colors:=PackedColorArray()
var count:=0

func _init():
	points.resize(LIMIT)
	colors.resize(LIMIT)

func add(x: float,hue: Color,brightness: float,reach: float):
	if brightness<=0 or reach<=4: return
	var slot:=count
	var faint:=0
	for j in count:
		if absf(x-points[j].x)<GAP:
			if points[j].y>brightness: return
			slot=j
			break
		if points[j].y<points[faint].y: faint=j
	if slot==LIMIT:
		if brightness<points[faint].y: return
		slot=faint
	elif slot==count: count+=1
	points[slot]=Vector3(x,brightness,reach)
	colors[slot]=hue

func fade(dt: float):
	for j in range(count-1,-1,-1):
		var p:=points[j]
		p.y-=dt*2.6
		if p.y<=0:
			count-=1
			points[j]=points[count]
			colors[j]=colors[count]
		else: points[j]=p

func sample(x: float,calm: bool) -> Vector3:
	var result:=Vector3(x,0,0)
	for j in count:
		var p:=points[j]
		var d:=absf(x-p.x)
		if d>=p.z or p.y<=result.y: continue
		var amount: float=(1.0-smoothstep(4.,p.z,d))*p.y
		if amount>result.y: result=Vector3(p.x,amount,j)
	if calm: result.y*=.28
	return result

func ground(c: Node2D,glow: Texture2D,calm: bool):
	for j in count:
		var p:=points[j]
		var col:=colors[j]
		var power:=p.y*(.36 if calm else 1.)
		# Separate the warm or icy floor colour from the softer air light.
		col.a=power*.33
		c.draw_texture_rect(glow,Rect2(roundi(p.x-p.z),148,p.z*2,59),false,col)
		var r:=roundi(p.z*.59)
		col.a=power*.16
		c.draw_texture_rect(glow,Rect2(roundi(p.x)-r,156-r,r*2,r*2),false,col)
		for i in 6:
			var dx:=sin((i+p.x)*2.24)*p.z*.36
			var width:=roundi(p.z*.21*(1-absf(dx)/p.z))
			col.a=power*(.23 if i%2 else .13)
			c.draw_rect(Rect2(roundi(p.x+dx)-width/2,170+i*3,width,1+(i%2)),col)
