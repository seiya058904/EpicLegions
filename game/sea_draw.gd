extends RefCounted
## Clock-based details live between their actual landscape planes. All take
## points on the native grid; pausing or replaying cannot add extra emitters.
const CHART=preload("res://art/land/chart.png")
const FOAM:=Color("ceffff")
const HONEY:=Color("ffdc6d")
const SKY:=Color("84eff1")
const NAVY:=Color("291837")
const RED:=Color("ff4356")
const SAND:=Color("ffe78a")
const PINK:=Color("ffa4b4")
const LEAVES:=[FOAM,PINK,HONEY,SAND,SKY,HONEY,FOAM,HONEY]

static func ship(c: Node2D,k: int,x: int,y: int,time: float):
	y+=roundi(sin(time*2.7+k))
	c.draw_texture_rect_region(CHART,Rect2(x-26,y-34,54,42),Rect2(k*54,256,54,42))
	for n in 4:
		var dx:=roundi(sin(time*3+n)*3)
		var col:=HONEY if k==1 else FOAM
		col.a=.45-.07*n
		c.draw_rect(Rect2(x-9+dx+n,y+6+n*2,18-n*3,1),col)

static func face(c: Node2D,x: int,y: int,r: int,time: float):
	for j in 2:
		var a: float=time*(.072 if j==0 else .864)-1.17
		var s: float=r*(.54 if j==0 else .78)
		var from:=Vector2(x,y)
		var to:=from+Vector2(cos(a)*s,sin(a)*s).round()
		c.draw_line(from,to,NAVY,3)
		c.draw_line(from,to,HONEY,1)
	c.draw_rect(Rect2(x-1,y-1,3,3),SAND)

static func aurora(c: Node2D,t: float):
	for i in 96:
		var x:=i*3-8
		var y:=roundi(51-13*sin(i*.061+t*.37)+13*sin(i*.103-t*.34)-i*.16)
		var h:=roundi(7+4*cos(i*.09-t*.33))
		var a: float=sin(i*PI/96)*(.62+.22*cos(t*.6+i*.13))
		var high:=7+h+(i%5)
		c.draw_rect(Rect2(x,y-high,3,high),Color(.24,.82,1,a*.31))
		c.draw_rect(Rect2(x,y-h,3,h+4),Color(.18,.93,.79,a*.56))
		c.draw_rect(Rect2(x,y+4,3,2+i%3),Color(.53,1,.72,a*.78))

static func fireworks(c: Node2D,t: float):
	for i in 3:
		var x: int=[180,336,220][i]
		var y: int=[53,67,78][i]
		var a:=fposmod(t+i*1.64,5.7)
		if a>=1.42: continue
		if a<.32:
			c.draw_rect(Rect2(x,y+roundi((.32-a)*167),1,6),HONEY)
			continue
		a-=.32
		var r: float=(1.-pow(1.-minf(1.,a/.8),3.))*[22,13,16][i]
		for j in 13:
			var angle:=j*TAU/13+i
			var len:=r*(.74 if j%3==1 else 1.)
			var start:=Vector2(x,y+roundi(13*a*a))
			var unit:=Vector2(cos(angle),sin(angle))
			var end: Vector2=start+(unit*len).round()
			var col: Color=[RED,SKY,PINK][i]
			col.a=1.-smoothstep(.35,1.08,a)
			c.draw_line(start+(unit*(len-4.)).round(),end,col)
			c.draw_rect(Rect2(end,Vector2(2,2)),Color(HONEY,col.a))

static func sky(c: Node2D,i: int,t: float):
	match i:
		5: fireworks(c,t)
		6: aurora(c,t)
		0,1,2,3,7:
			var pos: Vector2i=[Vector2i(249,54),Vector2i(164,70),Vector2i(326,60),Vector2i(192,56),Vector2i.ZERO,Vector2i.ZERO,Vector2i.ZERO,Vector2i(163,75)][i]
			for j in 2:
				var dx:=roundi(16*sin(t*.35)+j*43)
				var start:=Vector2(pos)
				var end:=start+Vector2(dx-55,87)
				c.draw_colored_polygon(PackedVector2Array([start,end+Vector2(12,0),end-Vector2(9,0)]),Color(1,.9,.55,.083))

static func spray(c: Node2D,x: int,y: int,w: int,h: int,t: float):
	for j in 9:
		var u:=x+posmod(j*11+3,w)
		var v:=posmod(floori(t*(39+j))+j*7,h)
		c.draw_rect(Rect2(u,y+v,1,mini(6,h-v)),FOAM)
		var a:=fposmod(t*2+j*.19,1.)
		c.draw_rect(Rect2(u+roundi(8*a)-4,y+h-roundi(sin(a*PI)*4),2,2),Color(FOAM,1.-a))

static func distant(c: Node2D,stage: int,t: float,pan: float):
	var drift:=roundi(4*pan)
	match stage:
		8:
			ship(c,0,213-drift+roundi(sin(t*.12)*43),121,t)
		9:
			spray(c,178-drift,86,17,33,t)
			spray(c,250-drift,101,16,20,t)
			spray(c,203-drift,118,26,18,t)
		12:
			for j in 11:
				var x:=237-drift+posmod(29*j+roundi(t*7),67)-35
				var y:=125+j*2
				c.draw_rect(Rect2(x,y,6,1),Color(.43,.95,1,.45+.3*sin(t*4+j)))
		13:
			ship(c,1,279-drift+roundi(sin(t*.19)*12),126,t)
		14:
			ship(c,2,169-drift+roundi(sin(t*.1)*29),122,t)
		15: face(c,310-drift,72,22,t)

static func kite(c: Node2D,x: int,y: int,col: Color,t: float):
	y+=roundi(sin(t*1.1)*3)
	x+=roundi(cos(t*.43)*11)
	for j in 9:
		var v:=y+6+j+roundi(1.9*sin(j*.6+t*4))
		c.draw_rect(Rect2(x-3*j-3,v,4,1),col if j%2 else HONEY)
	for n in range(-4,7):
		var w:=4-absi(n) if n<0 else roundi((6-n)*.7)
		c.draw_rect(Rect2(x-w,y+n,2*w+1,1),NAVY)
		c.draw_rect(Rect2(x-w+1,y+n,w,1),HONEY)
		c.draw_rect(Rect2(x,y+n,w,1),col)

static func details(c: Node2D,stage: int,t: float,pan: float):
	var drift:=roundi(pan*8.)
	match stage:
		9:
			kite(c,111-drift,56,RED,t)
			kite(c,142-drift,47,Color("ff8e31"),t+1)
		10:
			var frame:=posmod(floori(t*14),12)
			c.draw_texture_rect_region(CHART,Rect2(299-drift-20,92,42,42),Rect2(frame*42,310,42,42))
			spray(c,290-drift,123,18,12,t)
			for j in 4:
				var a:=t*(1.6+j*.16)+j
				var u:=157-drift+roundi(sin(a)*18)
				var v:=96+roundi(sin(a*2.2)*10)
				c.draw_rect(Rect2(u-2,v-1,5,3),NAVY)
				c.draw_rect(Rect2(u,v-1,1,2),HONEY)
				c.draw_rect(Rect2(u-1,v-2-j%2,3,1),FOAM)
		11:
			for j in 5:
				var x:=160-drift+posmod(floori(t*28)+47*j,202)
				c.draw_rect(Rect2(x,133+j*3,13,1),Color("ffebae94"))
				c.draw_rect(Rect2(x-5,133+j*3,3,1),Color("fff8be77"))
		13:
			for j in 9:
				var x:=197+posmod(floori(14*t)+j*19,104)-drift
				c.draw_rect(Rect2(x,131+2*j,4,1),Color("ffae6588"))
	var i:=stage-8
	var count:=37 if i==6 else 16
	for j in count:
		var u:=posmod(j*109+floori(t*(4+j%8)),484)-2
		var y:=posmod(j*43+floori(t*(9+j%7)),133)+28
		if i==4 or i==5 or i==7: y=188-y
		var color: Color=LEAVES[i]
		color.a=.62+.27*sin(t*2+j)
		var w:=2 if j%3 else 1
		c.draw_rect(Rect2(u,y,w,1),color)
		if i==1 or i==6: c.draw_rect(Rect2(u-1,y+1,1,1),color)

static func landmark(c: Node2D,x: int,y: int,stage: int,t: float,damage: int):
	if damage>=2: return
	match stage:
		8:
			var d:=roundi(6*sin(t*1.9))
			c.draw_rect(Rect2(x+40+d,y+59,4,10),Color("fffeaff5"))
			var a:=Vector2(x+41,y+63)
			var reach:=97+roundi(34*cos(t*1.9))
			c.draw_colored_polygon(PackedVector2Array([a,a+Vector2(-reach,d-11),a+Vector2(-reach,d+11)]),Color(1,.96,.66,.09))
		10:
			c.draw_rect(Rect2(x+22,y+113+int(t*29)%10,2,3),FOAM)
		11:
			if fposmod(t,5.2)<.32:
				c.draw_rect(Rect2(x+47,y+67,7,4),Color("ffe599"))
				c.draw_rect(Rect2(x+26,y+67,7,4),Color("ffe599"))
				c.draw_rect(Rect2(x+47,y+70,7,1),NAVY)
				c.draw_rect(Rect2(x+26,y+70,7,1),NAVY)
		12,14:
			var center:=Vector2(x+41,y+62 if stage==12 else y+84)
			for j in 6:
				var a:=t*.71+TAU*j/6
				var p:=center+Vector2(24*cos(a),11*sin(a)).round()
				c.draw_rect(Rect2(p,Vector2(2,2)),FOAM)
		15: face(c,x+41,y+74,17,t)
