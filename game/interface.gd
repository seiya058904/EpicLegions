extends RefCounted
const FONT = preload("res://art/fusion-pixel-10px-proportional-zh_hans.otf.woff2")
const TABS:=preload("res://art/bookmarks.png")
const BAND=preload("res://art/band.png")
const SIGNS=preload("res://art/units/wind_magic.png")
const CRESTS = preload("res://art/heraldry.png")
const ROUTE := [Vector2i(36,100),Vector2i(91,137),Vector2i(146,96),Vector2i(203,134),Vector2i(260,98),Vector2i(318,137),Vector2i(375,98),Vector2i(437,130)]
const FOREST := Color("1b6267")
const BRONZE := Color("9d5033")
const RUST := Color("6f3841")
const TITLE = preload("res://art/wordmark.png")
const B = preload("res://game/battle.gd")
const INK := Color("271c36")
const PAPER := Color("fff0c1")
const CREAM := Color("fff9dc")
const GOLD := Color("ffce49")
const MAPLE := Color("ca7140")
const TEAL := Color("278897")
const SKY := Color("53d9fe")
const RED := Color("ed5a5e")
const DIM := Color("291f43a1")
const R=preload("res://game/roster.gd")
const NAMES := R.NAMES
const ROLES := R.ROLES
const Clouds:=preload("res://game/clouds.gd")
const HighRoad:=preload("res://game/court_draw.gd")
const Voyage:=preload("res://game/voyage.gd")
const Railway:=preload("res://game/railway.gd")
const RailDraw:=preload("res://game/rail_draw.gd")
const Sea:=preload("res://game/sea_draw.gd")
const LANDS := ["晴风谷","金穗原","赤枫渡","雨幕湖","霜月岭","星辉湾","灰烬关","蚀日王座"]+Voyage.NAMES+Railway.NAMES+Clouds.NAMES
const INTEL := ["盾卫在前，弓手在后。","敌方弓手集结，先用盾卫挡箭。","猪骑突袭，用盾卫拦住它们。","火球来袭，派骑士快速突进。","敌军有祭司，试试成片的火球。","岩泰坦现身，弓手的齐射很有效。","骑兵与法师夹攻，记得留钱补前排。","守住第一波，集结泰坦攻城。"]
const COAST_INTEL := ["蟹钳拦箭，用火球打穿前线。","爆弹落地稍迟，骑兵能冲过去。","铁锚会钩后排，派骑士近身。","琴声能加速，派隼骑手俯冲。","电弧会跳跃，试试耐打的巨兽。","敌军会炸开密集的前排。","巨兽也怕铁锚，分批投入主力。","鲸舟三连轰，集结弓手先打巨兽。"]
const TIERS := ["远征","精英","王冠","远航","星轨","云庭"]
const DESK=preload("res://art/insignia.png")
# The mark describes the unit's main job, independently of army or level.
const JOBS=["前卫","射手","突袭","术法","支援","巨兽","攻城"]
const DUTY=[
	0,1,2,3,4,5, 0,3,2,6,4,5, 0,1,4,0,3,5, 0,1,6,1,4,5,
	0,2,1,4,3,5, 0,4,3,4,1,5, 4,3,2,4,6,5, 0,1,2,3,4,5]
var g
var c: Node2D
var p
var targets := {}
var hover := ""
var last_press := ""
var pressed_at := -1.0
var entered := 0.0
var examined := 0.0
var recon := {}
var scouting_key:=""
var studied:=""
var edition := "v"+str(ProjectSettings.get_setting("application/config/version"))

func press(key: String):
	last_press=key
	pressed_at=g.t
	if key.begins_with("pick_") or key in ["page","backpage","buy"]: examined=g.t
	if key.begins_with("tier_") or key.begins_with("stage_"):
		studied=""
		examined=g.t

func _init(game,canvas):
	g=game
	c=canvas
	p=g.profile

func hit(pos: Vector2) -> String:
	for key in targets:
		if targets[key].has_point(pos): return key
	return ""

func _r(x: int,y: int,w: int,h: int,col: Color):
	if w>0 and h>0: c.draw_rect(Rect2(x,y,w,h),col)

func _box(x: int,y: int,w: int,h: int,col: Color,r:=2):
	_r(x+r,y,w-2*r,h,col)
	_r(x,y+r,r,h-2*r,col)
	_r(x+w-r,y+r,r,h-2*r,col)
	if r>=2:
		_r(x+1,y+1,r-1,r-1,col)
		_r(x+w-r,y+1,r-1,r-1,col)
		_r(x+1,y+h-r,r-1,r-1,col)
		_r(x+w-r,y+h-r,r-1,r-1,col)

func _word(s: String,x: int,y: int,col:=INK,size:=10,outline:=false):
	var left:=x-roundi(FONT.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x/2)
	var at:=Vector2(left,y+roundi(size*.36))
	if outline:
		for v in [Vector2.UP,Vector2.DOWN,Vector2.LEFT,Vector2.RIGHT,Vector2(0,2)]:
			c.draw_string(FONT,at+v,s,HORIZONTAL_ALIGNMENT_LEFT,-1,size,INK)
	c.draw_string(FONT,at,s,HORIZONTAL_ALIGNMENT_LEFT,-1,size,col)

func _num(val: int,x: int,y: int,color: Color,k:=1):
	var s:=str(val)
	var left:=x-(s.length()*6-1)*k/2
	for ch in s:
		c.draw_texture_rect_region(DESK,Rect2(left,y-3*k,5*k,7*k),Rect2(int(ch)*6,16,5,7),color)
		left+=6*k

func _piece(x: int,y: int,u: int,v: int,w: int,h: int,flip:=false,tint:=Color.WHITE):
	c.draw_texture_rect_region(DESK,Rect2(x,y,-w if flip else w,h),Rect2(u,v,w,h),tint)

func _sigil(k: int,x: int,y: int):
	_piece(x,y,DUTY[k]*16,0,13,15)

func _pinions(x: int,y: int,w: int):
	var f:=posmod(floori(g.t*(10 if hover=="start" else 5)),6) if p.shake else 0
	_piece(x-25,y-1,f*30,104,30,26)
	_piece(x+w-5,y-1,f*30,104,30,26,true)

func _coin(x: int,y: int):
	_box(x-4,y-4,9,9,INK)
	_box(x-3,y-3,7,7,Color("d17727"),1)
	_box(x-3,y-3,6,6,GOLD,1)
	_r(x-1,y-2,2,4,Color("ed9d2d"))
	_r(x-2,y-2,1,3,CREAM)
	_r(x-1,y-3,2,1,CREAM)

func _medal(x: int,y: int):
	_r(x-3,y,3,7,Color("b73844"))
	_r(x+1,y,3,7,RED)
	_coin(x,y-1)
	_r(x-1,y-2,3,3,CREAM)

func _star(x: int,y: int,lit: bool):
	_piece(x-4,y-4,68 if lit else 80,16,9,10)

func _lock(x: int,y: int):
	_box(x-5,y-8,10,11,INK)
	_box(x-4,y-7,8,9,Color("d8cdb8"),1)
	_box(x-2,y-5,4,6,Color("7f6270"),1)
	_box(x-7,y-1,14,10,INK)
	_box(x-6,y,12,8,Color("c2a598"),1)
	_r(x-5,y,10,2,Color("eee0c4"))
	_r(x-1,y+2,3,3,INK)
	_r(x,y+5,1,2,INK)

func _flag(x: int,y: int,blue: bool):
	var dir:=1 if blue else -1
	var col:=Color("208edb") if blue else Color("dd384f")
	_r(x-1,y-8,3,18,INK)
	_r(x,y-8,1,16,Color("efa94e"))
	_r(x-1,y-10,3,3,INK)
	_r(x,y-10,1,2,GOLD)
	for i in 15:
		var yy:=y-7+roundi(sin(i*.35+g.world_time*5))
		var h:=9 if i<11 else 9-2*(i-10)
		var xx:=x+dir*(i+1)
		_r(xx,yy,1,h+2,INK)
		_r(xx,yy+1,1,h,col)
		_r(xx,yy+1,1,1,SKY if blue else Color("ffb176"))
		if i in [4,5,6,7,8]: _r(xx,yy+4,1,2,CREAM)
		if i in [6,7]: _r(xx,yy+2,1,6,CREAM)

func _ornament(x: int,y: int,u: int,v: int,w: int,h: int,shade:=Color.WHITE):
	c.draw_texture_rect_region(CRESTS,Rect2(x,y,w,h),Rect2(u,v,w,h),shade)

func _trim(x: int,y: int,w: int,h: int):
	for sx in [-1,1]:
		for sy in [-1,1]:
			c.draw_set_transform(Vector2(x+(w if sx<0 else 0),y+(h if sy<0 else 0)),0,Vector2(sx,sy))
			_ornament(0,0,408,826,15,15)
	c.draw_set_transform(Vector2.ZERO)

func _banner(s: String,x: int,y: int,w: int,red:=false):
	var sy:=855 if red else 822
	_ornament(x-w/2-20,y-11,0,sy,36,29)
	c.draw_texture_rect_region(CRESTS,Rect2(x-w/2+16,y-11,w-32,29),Rect2(36,sy,1,29))
	_ornament(x+w/2-16,y-11,220,sy,36,29)
	_word(s,x,y-1,CREAM)

func _spark(x: int,y: int,t: float):
	var a:=roundi(3.0*maxf(0,cos(t)))
	if a<1: return
	_r(x-a,y,2*a+1,1,GOLD)
	_r(x,y-a-1,1,2*a+3,GOLD)
	_r(x-a+1,y,2*a-1,1,CREAM)
	_r(x,y-a,1,2*a+1,CREAM)

func _seal(x: int,y: int,blue: bool):
	var age: float=g.t-entered
	var bounce:=roundi(3*sin(PI*clampf(age/.21,0.,1.))) if p.shake else 0
	_piece(x-14,y-11-bounce,28 if blue else 0,135,28,28)
	_spark(x+7,y-7,g.t*2.5)

func _rule(x: int,y: int,w: int):
	_r(x,y,w,1,Color("d29760"))
	_r(x+1,y+1,w-2,1,CREAM)
	for end in [x,x+w-1]:
		_r(end-1,y,3,1,RUST)
		_r(end,y-1,1,3,RUST)
		_r(end,y,1,1,GOLD)

func _page(x: int,y: int,w: int,h: int):
	_box(x,y+4,w,h,Color("261932be"),4)
	_box(x,y+2,w,h,INK,4)
	_box(x+1,y+1,w-2,h,BRONZE,3)
	_box(x,y,w,h,INK,4)
	_box(x+2,y+2,w-4,h-4,Color("c57d4b"),3)
	_box(x+3,y+3,w-6,h-8,PAPER)
	_r(x+6,y+3,w-12,2,CREAM)
	_r(x+5,y+h-6,w-10,1,Color("f6d296"))
	_r(x+3,y+7,1,h-16,CREAM)
	_r(x+w-4,y+7,1,h-16,Color("eaba77"))
	for i in range(10,w-9,6):
		_r(x+i,y+7,3,1,Color("e8b976"))
		_r(x+i,y+h-10,3,1,Color("e8b976"))

func _button(key: String,s: String,x: int,y: int,w: int,h:=23,style:=0):
	var area:=Rect2(x,y,w,h+2)
	var over: bool=area.has_point(g.pointer)
	targets[key]=area
	var down: bool=last_press==key and g.t-pressed_at<.104
	if over: y-=1
	if down: y+=2
	# Stretch only the grain between the bevels. All edge texels remain 1:1.
	var src:=style*30
	var tint:=Color(1.09,1.14,1.2) if over else Color.WHITE
	if down: tint=Color(.89,.89,.96)
	for i in 3:
		var left:=x+(0 if i==0 else (8 if i==1 else w-8))
		var u: int=src+[0,8,20][i]
		var width:=w-16 if i==1 else 8
		var uw:=12 if i==1 else 8
		for j in 3:
			var top:=y+(0 if j==0 else (8 if j==1 else h-7))
			var v: int=926+[0,8,19][j]
			var height:=h-15 if j==1 else (8 if j==0 else 9)
			var vh:=11 if j==1 else height
			c.draw_texture_rect_region(CRESTS,Rect2(left,top,width,height),Rect2(u,v,uw,vh),tint)
	if style in [1,2,5] and s!="" and w>=50 and p.shake:
		var age: float=g.t-examined if g.screen in ["camp","map"] else g.t-entered
		var t: float=fposmod(age,4.8) if style==1 else age
		if t<.5:
			var sheen:=x+7+roundi((w-25)*smoothstep(.0,.47,t))
			_r(sheen,y+2,8,1,Color("fffdd3d1"))
			_r(sheen+3,y+3,6,1,Color("ffffde83"))
			_r(sheen-2,y+4,4,1,Color("fffcd858"))
	if s!="": _word(s,x+w/2,y+h/2-1,CREAM if style==5 else INK)
	if style==1 and w>=92 and s.length()<=5:
		_sprig(x+15,y+h/2,1)
		_sprig(x+w-15,y+h/2,-1)
	if over and not down and style!=4 and w>=54: _spark(x+w-6,y+4,g.t*7)

func _sprig(x: int,y: int,dir: int):
	c.draw_set_transform(Vector2(x,y),0,Vector2(-dir,1))
	_ornament(-5,-8,225,932,11,16)
	c.draw_set_transform(Vector2.ZERO)

func _ribbon(s: String,x: int,y: int,width: int):
	_box(x-width/2,y-9,width,18,INK)
	_box(x-width/2+1,y-8,width-2,15,Color("463356"),1)
	_word(s,x,y-1,CREAM)

func _title():
	var dy:=5+(roundi(sin(g.t*2)*1.5) if p.shake else 0)
	var ready:=hover=="start"
	var peek:=roundi(7*pow(maxf(0,sin(g.t*1.14)),8)) if not ready else 5
	_ornament(48,8+dy,0,710,384,112)
	c.draw_set_transform(Vector2(240,46+dy+peek),0,Vector2(2,2))
	g.actors.paint(c,0,1,0,0,"victory" if ready else "idle",0,g.t)
	c.draw_set_transform(Vector2.ZERO)
	c.draw_texture(TITLE,Vector2(130,33+dy))
	_word("E P I C   L E G I O N S",240,96+dy,CREAM)
	_flag(113,74+dy,true)
	_flag(366,74+dy,false)
	_spark(145,45+dy,g.t*1.7)
	_spark(342,79+dy,g.t*1.7+3.2)
	var caption:="踏上征途" if p.cleared(0)==0 else "继续出征"
	_button("start",caption,173,198,134,30,1)
	_pinions(173,201,134)
	var items:=["map","camp","settings"] if g.web else ["map","camp","settings","quit"]
	for i in items.size():
		var key: String=items[i]
		var x:=110+i*66+(33 if g.web else 0)
		_button(key,"",x,232,62,23,5)
		var y:=232-int(hover==key)+2*int(last_press==key and g.t-pressed_at<.104)
		_piece(x+9,y+3,16*i,86,16,15)
		_word(["选关","军营","设置","退出"][i],x+38,y+11,CREAM)
	for s in [-1,1]:
		_r(240+s*21-1,261,3,3,INK)
		_r(240+s*21,262,1,1,GOLD)
	_word(edition,240,262,PAPER,10,true)

func _head():
	for j in 2:
		var x:=24 if j==0 else 294
		var color:=Color("2385d7") if j==0 else Color("e73859")
		_box(x,8,162,16,INK,3)
		_box(x+1,9,160,13,GOLD,3)
		_r(x+5,9,152,1,CREAM)
		_box(x+2,10,158,11,Color("4d2945"),2)
		var w:=ceili(154*g.gate_hp[j])
		var start:=x+4+(0 if j==0 else 154-w)
		_r(start,11,w,9,color)
		_r(start,11,w,2,Color("92feff") if j==0 else Color("ffb477"))
		_r(start,13,w,2,SKY if j==0 else RED)
		_r(start,18,w,2,Color("174d9a") if j==0 else Color("a21b47"))
		for i in 9:
			_r(x+19+i*15,11,1,9,Color("241b3759"))
		_word("%d / %d"%[g.sim.castle_hp[j],g.sim.castle_max[j]],x+81,15,CREAM,10,true)
		_ornament(3 if j==0 else 445,1,j*32,893,32,29)
	_ribbon("%02d  %s"%[p.stage+1,LANDS[p.scenery()]],240,15,93)
	_word("%d:%02d"%[int(g.sim.elapsed/60),int(g.sim.elapsed)%60],240,32,CREAM,10,true)
	if g.sim.regrouping() and not g.sim.boss:
		_banner("敌军重整  趁势进攻",240,49,111,true)
	elif g.sim.siege_bonus()>0 and not g.sim.boss:
		_word("破城增伤 +%d%%"%roundi(g.sim.siege_bonus()*100),240,45,GOLD,10,true)

func _insignia(k: int,x: int,y: int,mirrored:=false):
	c.draw_texture_rect_region(SIGNS,Rect2(x-8,y-8,-16 if mirrored else 16,16),Rect2(k*16,256,16,16))

func _boss(u):
	var x:=240
	var y:=50
	var progress:=B.Guardians.warning(u)
	var tell:=progress>=0.
	var crest: int=u.kind-R.TURTLE
	var tag: String="破甲" if u.exposed>0 else ("狂怒" if u.awake else "")
	var paper:=Color("56203e") if not u.awake else Color("84233a")
	if tell:
		tag=["涌泉","冲锋","挥斩","翼盾","挥锤","星雨","棋阵","鸦群","合拳"][crest]
		if u.pulse>0:
			match u.kind:
				R.SMITH: tag="追锤"
				R.KING: tag="回斩"
				R.ROOK: tag="翻格"
		if u.kind==R.MOTH and not u.shield: tag="破盾"
		if u.kind==R.RAVEN: tag="鸦群"+str(u.flock) if u.flock>0 else "驱散"
	if u.kind==R.SMITH and u.chill>0: tag="冷却"
	var broken:=tag in ["破甲","破盾","驱散","冷却"]
	_box(x-60,y-11,121,22,INK,4)
	_box(x-59,y-10,119,19,paper,3)
	_r(x-54,y+9,109,1,BRONZE)
	_r(x-42,y-10,85,1,Color("9a4556"))
	if tell:
		var half:=roundi(progress*42)
		for d in [-1,1]:
			var start:=x-42 if d<0 else x+43-half
			_r(start,y-10,half,2,GOLD)
			if half: _r(x+d*(43-half)-1,y-10,3,2,CREAM)
	_r(x-42,y+3,85,5,INK)
	var w:=ceili(83.*u.hp/u.max_hp)
	_r(x-41,y+4,w,3,Color("d6204a"))
	_r(x-41,y+4,w,2,RED)
	_r(x-41,y+4,w,1,GOLD if u.awake else Color("ffb97e"))
	_r(x,y+3,1,5,GOLD)
	_insignia(crest,x-51,y)
	_insignia(9 if broken else crest,x+50,y,not broken)
	var label: String=NAMES[u.kind]
	if not tag:
		_word(label,x,y-3,CREAM)
		return
	var left:=roundi(FONT.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,10).x*.5)
	var right:=roundi(FONT.get_string_size(tag,HORIZONTAL_ALIGNMENT_LEFT,-1,10).x*.5)
	_word(label,x-right-3,y-3,CREAM)
	_word(tag,x+left+3,y-3,SKY if broken else GOLD)

func _chief_arrival(kind: int):
	var slide:=0
	if p.shake: slide=roundi(163*(1.-smoothstep(0.,.19,minf(1.65-g.announce,g.announce))))
	var x:=382+slide
	var y:=44
	_box(x-57,y-11,116,22,INK,3)
	_box(x-56,y-10,114,20,Color("b52a45"),2)
	_r(x-55,y-10,112,1,GOLD)
	_r(x-55,y+9,112,1,BRONZE)
	_r(x-25,y-7,72,14,Color("49233f"))
	_box(x-53,y-13,29,26,INK)
	_box(x-52,y-12,27,24,GOLD)
	_box(x-51,y-11,25,22,Color("73314c"))
	g.actors.portrait(c,kind,-1,x-38,y)
	_word("首领  "+NAMES[kind],x+11,y-1,CREAM)
	_insignia(10,x+53,y)

static func cooldown(seconds: float) -> String:
	return "%.1f"%(ceilf(seconds*10.0-1.e-8)*.1 if seconds>.1 else .1)

func _corner(x: int,y: int,number: int,pinned: bool):
	# A folded corner leaves the portrait clear, even on the smallest cards.
	var base:=Color("164897") if pinned else Color("ffce69")
	var edge:=Color("269cc8") if pinned else Color("fff2a4")
	for row in 14:
		var w:=14-maxi(0,row-3)
		_r(x,y+row,w+1,1,INK)
		_r(x+1,y+row,w-1,1,edge if row<=1 else base)
	_r(x,y,3,1,INK)
	_r(x,y+1,1,2,INK)
	_num(number,x+6,y+6,CREAM if pinned else INK)

func _bookmark(sim):
	var quick: bool=g.squad_page()==g.page
	var area:=Rect2(60,211,25,54)
	var over:=area.has_point(g.pointer)
	if sim.result==0 and g.screen=="fight": targets["quick"]=area
	var x:=72
	var y:=214-(2 if over else 0)
	for j in range(-10,11):
		var h:=40+absi(j)/2
		_r(x+j,y+1,1,h+2,INK)
		if abs(j)<10:
			_r(x+j,y+3,1,h-2,GOLD if quick else TEAL)
			_r(x+j,y+5,1,h-6,Color("164487") if quick else Color("644469"))
	_box(x-12,y,25,5,INK)
	_r(x-11,y+1,23,2,GOLD)
	_r(x-10,y+1,21,1,CREAM)
	_r(x-9,y+3,19,2,BRONZE)
	_word("常",x,y+15,GOLD if quick else PAPER)
	_word("用",x,y+26,GOLD if quick else PAPER)
	_r(x-2,y+35,5,1,GOLD)
	_r(x,y+33,1,5,GOLD)
	_r(x,y+35,1,1,CREAM)
	if quick: _spark(x,y+35,g.t*4)
	if over and sim.result==0 and g.screen=="fight" and g.ttl<=0 and not g.index_open:
		_ribbon("F  返回"+g.page_title(g.last_company) if quick else "F  切到常用队",79,195,107)

func _purse(sim):
	var custom: bool=g.squad_page()!=-1
	var w:=55 if custom else 77
	_box(5,212,w,52,INK,3)
	_box(6,213,w-2,50,Color("a65436"))
	_box(7,214,w-4,48,Color("312849"))
	_r(10,217,w-10,1,Color("93604e"))
	_coin(14 if custom else 17,231-roundi(3*g.fx.coin_age))
	_num(sim.gold,38 if custom else 50,230,GOLD,2 if sim.gold<1000 else 1)
	_word("+%d / 秒"%int(sim.income),5+w/2,250,PAPER)
	_r(11,242,w-12,1,Color("71424e"))
	if custom: _bookmark(sim)

func _tray(k: int,open: bool):
	var hint: String="点下方位置，编入"+NAMES[k] if open else R.requirement(k)
	if open and k in g.draft: hint="点下方位置，调换"+NAMES[k]
	_word(hint,350,161,FOREST if open else RUST)
	_box(254,169,192,35,INK,4)
	_box(255,170,190,33,Color("17437e"),3)
	_r(260,171,180,1,GOLD)
	for j in R.PAGE:
		var x:=257+j*31
		var id: int=g.draft[j]
		var key:="place_"+str(j)
		var box:=Rect2(x,169,31,36)
		targets[key]=box
		var hot:=box.has_point(g.pointer)
		var lift:=int(hot)
		var flashing: bool=g.placed==j and last_press==key and g.t-pressed_at<.18
		if flashing: lift+=roundi(2*sin((g.t-pressed_at)*PI/.18))
		_box(x+1,172-lift,29,30,GOLD if k==id or hot else INK,2)
		_box(x+2,173-lift,27,28,Color("ffe6a5") if k==id or hot else CREAM,2)
		_r(x+2,172-lift,27,9,GOLD if k==id else Color("252548"))
		_num(j+1,x+15,176-lift,INK if k==id else CREAM)
		g.actors.portrait(c,id,1,x+15,191-lift)
		if flashing: _spark(x+23,182,g.t*6)
	_button("restore","还原",258,208,51,21)
	_button("cancel","取消",313,208,51,21)
	_button("accept","完成",368,207,73,23,1)

func _ticket(sim):
	var to_stop: float=sim.arrival-sim.elapsed
	var since: float=sim.elapsed-sim.welcomed
	if to_stop>3. and since>1.78: return
	var before:=to_stop<=3.
	var kind: int=Railway.GUESTS[p.stage] if sim.local_only else Railway.passenger(p.stage,sim.arrival if before else sim.welcomed)
	var edge:=3.-to_stop if before else 1.78-since
	var x:=26 if not p.shake else 26-roundi(156*(1.-smoothstep(0.,.18,edge)))
	var y:=30
	c.draw_texture_rect_region(RailDraw.MAP,Rect2(x,y,126,28),Rect2(0,712,126,28))
	g.actors.portrait(c,kind,1,x+18,y+14)
	if before:
		var action: String=NAMES[kind]+"到站"
		if not Railway.available(sim): action="派兵接车" if sim._count[0]==0 else "队伍已满"
		_word(action,x+66,y+14,CREAM)
		_num(clampi(ceili(to_stop),1,3),x+112,y+14,INK,2)
	else:
		_word(NAMES[kind]+"来援",x+66,y+14,GOLD)
		var j: int=1 if not p.shake else [0,1,2,1][posmod(int(since*12),4)]
		c.draw_texture_rect_region(RailDraw.MAP,Rect2(x+102,y+4,20,20),Rect2(400+20*j,712,20,20))

func _wind(sim):
	var seconds: float=sim.gust-sim.elapsed
	if not sim.tailwind and seconds>2.: return
	var left:=seconds-Clouds.INTERVAL+Clouds.DURATION if sim.tailwind else seconds
	var phase:=posmod(floori(sim.elapsed*9),6) if p.shake else 2
	var x:=25
	var y:=32
	c.draw_texture_rect_region(HighRoad.MAP,Rect2(x,y,119,21),Rect2(0,296,119,21))
	c.draw_texture_rect_region(HighRoad.MAP,Rect2(x+3,y-1,24,22),Rect2(phase*24,320,24,22))
	_word("顺风  飞兵增伤" if sim.tailwind else "顺风将至",x+67,y+9,CREAM)
	_r(x+33,y+16,75,1,INK)
	_r(x+33,y+16,clampi(ceili(75.*(left/Clouds.DURATION if sim.tailwind else 1.-left*.5)),0,75),1,GOLD if sim.tailwind else SKY)

func _battle():
	_head()
	var sim=g.sim
	# Keep the only destructible revival countdown legible above additive light.
	if sim.result==0:
		for u in sim.units:
			if u.state!="egg": continue
			var pos: Vector2=Vector2(roundi(u.draw_x),roundi(u.draw_y)-34)+g.fx.offset()
			var left:=int(pos.x)-10
			var top:=int(pos.y)
			g.fx.sky.icon(c,pos-Vector2(0,5),28)
			_box(left,top,20,6,INK,1)
			_r(left+1,top+1,mini(18,ceili(18.*u.hp/B.Court.shell_hp(u))),1,Color("77f9dc") if u.side>0 else Color("ff7356"))
			_r(left+1,top+3,18,2,RUST)
			_r(left+1,top+3,roundi(18.*u.phase),2,GOLD)
	for item in g.fx.labels:
		var y:=roundi(item[1]-item[2]*22)
		var tint:=GOLD if item[4] else Color("8effa5")
		_word("+"+str(item[3]),item[0],y,tint,10,true)
	if sim.boss and sim.result==0: _boss(sim.boss)
	if p.tier==Railway.ROUTE and sim.result==0 and g.attempted:
		_ticket(sim)
	elif p.tier==Clouds.ROUTE and sim.result==0 and g.attempted:
		_wind(sim)
	if not g.attempted and sim.result==0 and not sim.boss:
		_ribbon("点兵牌或按 1–6 出兵，攻破红方城堡",240,56,192)
	elif g.announce>0 and sim.result==0:
		if R.guardian(g.herald): _chief_arrival(g.herald)
		else: _ribbon("敌军增援  "+NAMES[g.herald],382,44,106)
	_ornament(0,205,0,956,480,65)
	_purse(sim)

	for slot in R.PAGE:
		var i: int=g.card(slot)
		var x:=87+slot*58
		var y:=212
		var locked: bool=i>=sim.unlocked
		var ready: bool=sim.can_summon(i)
		var key:="army_"+str(i)
		if sim.result==0: targets[key]=Rect2(x,209,55,58)
		var over: bool=hover==key
		if over and not locked: y-=3
		if g.fx.highlight[i]>.5: y+=2
		elif p.shake and g.page_count()>1:
			var change: float=clampf((g.t-examined-slot*.011)*7,0.,1.)
			y-=roundi(sin(change*PI)*2.)
		var state:=120 if locked else (0 if ready else 60)
		_piece(x,y,state,30,54,53,false,Color(1.10,1.11,1.09) if over and not locked else Color.WHITE)
		if locked:
			g.actors.portrait(c,i,1,x+24,y+17)
			_r(x+4,y+4,46,26,Color("82504761"))
			_lock(x+40,y+19)
			_word(R.unlock_label(i),x+27,y+39,INK)
			if over and g.ttl<=0 and sim.result==0 and not g.index_open:
				_ribbon(NAMES[i]+"  "+R.requirement(i),clampi(x+27,100,321),195,196)
			continue
		if over or g.fx.highlight[i]>0:
			_r(x+4,y+34,46,10,GOLD)
			_r(x+5,y+1,44,1,CREAM)
		_sigil(i,x+40,y+1)
		_corner(x+1,y+1,slot+1,g.page==g.squad_page())
		g.actors.portrait(c,i,1,x+27,y+17)
		for j in p.levels[i]:
			_r(x+27-p.levels[i]*2+j*4,y+29,3,2,TEAL)
		var cx:=x+16-(2 if B.COST[i]>=100 else 0)
		if sim.gold<B.COST[i]: _piece(cx-5,y+34,109,88,11,11)
		else: _coin(cx,y+39)
		_num(B.COST[i],x+33,y+39,INK if sim.gold>=B.COST[i] else Color("ac343b"))
		var fill:=roundi(46*(1.0-sim.cooldowns[i]/B.CD[i]))
		_r(x+3,y+46,48,5,INK)
		_r(x+4,y+47,fill,3,TEAL if ready else Color("35729c"))
		_r(x+4,y+47,fill,1,Color("94ffe2") if ready else SKY)
		if sim.cooldowns[i]>0:
			_r(x+3,y+3,48,29,Color("35244364"))
			var digits:=cooldown(sim.cooldowns[i])
			var width:=25 if sim.cooldowns[i]>9.9 else 20
			_box(x+51-width,y+19,width,12,Color("251c39e8"))
			_word(digits,x+51-width/2,y+24,CREAM)
			_piece(x+3,y+18,88+10*(int(g.t*2)%2),88,9,11)
		if over and sim.result==0 and g.ttl<=0 and not g.index_open:
			var left:=x+6+roundi(sin(g.t*9))
			for row in 7:
				_r(left,y+14+row,5-absi(row-3),1,INK)
			var label: String=JOBS[DUTY[i]]+" · "+NAMES[i]+"   "+ROLES[i]
			_ribbon(label,clampi(x+27,115,301 if g.page_count()>=3 else 365),195,226)
	if sim.result==0 and g.screen=="fight":
		if sim.unlocked>R.PAGE:
			_button("pause","",438,212,37,21)
			for x in [451,458]: _r(x,217,3,10,INK)
			var count: int=g.page_count()
			_button("page",g.page_title((g.page+1)%count),438,238,37,24,2)
			for j in 3: _r(468+j,247+j,1,5-2*j,INK)
			if hover=="page" and not g.index_open: _ribbon("翻页  Tab 或滚轮",355 if count>=3 else 410,195,108)
			var dot_step:=mini(8,40/count)
			for i in count: _r(457-count*dot_step/2+dot_step*i,264,dot_step-2,2,GOLD if i==g.page else INK)
		else:
			_button("pause","",438,213,36,48)
			for x in [450,458]: _r(x,229,4,13,INK)
		if not g.attempted and not g.index_open and not hover.begins_with("army_") and g.ttl<=0:
			var yy:=194+roundi(sin(g.t*6)*2)
			for i in 6:
				_r(108+i,yy+i,13-i*2,1,INK)
				if i>0: _r(109+i,yy+i,11-i*2,1,GOLD)

		if g.page_count()>=3: _company_menu(g.page_count())

func _intel() -> String:
	if p.tier==Clouds.ROUTE: return Clouds.INTEL[p.stage]
	if p.tier==Railway.ROUTE: return Railway.INTEL[p.stage]
	if p.tier==Voyage.ROUTE and p.stage==5 and p.unlocked()>R.ENT: return "先铺盾弓，古钟树跟上缠根疗伤。"
	if p.tier==Voyage.ROUTE: return Voyage.INTEL[p.stage]
	match p.stage:
		3: return "渊钟龟会定点召泉，骑士能冲出水圈。"
		6: return "熔炉牛刨地猛冲，用长戟卫截停它。"
		7: return "蚀日王半血后会回斩，重剑落地后易受伤。"
	if p.tier==2 or p.tier==1 and p.stage in [2,3,4,5,6]: return COAST_INTEL[p.stage]
	return INTEL[p.stage]

func _scout(k: int,x: int,ally:=false):
	var key:="scout_%d_%d"%[k,x]
	var area:=Rect2(x-14,188,28,26)
	targets[key]=area
	var active: bool=area.has_point(g.pointer) or studied==key
	if area.has_point(g.pointer): scouting_key=key
	_box(x-14,189,28,24,TEAL if ally else (RUST if active else Color("cf8a60")),3)
	_box(x-13,190,26,22,GOLD if active else CREAM,2)
	_r(x-11,190,22,1,Color.WHITE)
	g.actors.portrait(c,k,1 if ally else -1,x,201-int(active))

func _map():
	var voyage: bool=p.tier==Voyage.ROUTE
	var rail: bool=p.tier==Railway.ROUTE
	var sky: bool=p.tier==Clouds.ROUTE
	if sky:
		HighRoad.chart(c,g.world_time,p.shake)
	elif rail:
		RailDraw.chart(c,g.world_time)
	elif voyage:
		c.draw_texture_rect_region(Sea.CHART,Rect2(0,0,480,188),Rect2(0,0,480,188))
		var px:=posmod(roundi(g.world_time*13)+73,534)-27
		Sea.ship(c,0,px,166,g.world_time)
	else: _ornament(0,0,0,0,480,188)
	for i in (0 if rail or sky else 18):
		var x:=posmod(roundi(g.world_time*6)+57*i,480)
		var y:=157+(17*i)%21
		_r(x,y,3+i%6,1,Color("ffefcd87"))
		if i%3==1: _spark(x,y,g.t*3+i*2)
	_button("title","返回",8,7,53,23,5)
	_button("camp","军营",419,7,53,23,2)
	for i in TIERS.size():
		_button("tier_"+str(i),TIERS[i],69+i*58,7,53,23,1 if p.tier==i else (4 if not p.has_route(i) else 5))
	var cleared: int=p.cleared(p.tier)
	for i in 8:
		var x: int=ROUTE[i].x
		var y: int=ROUTE[i].y
		var available: bool=i<=cleared
		var current: bool=i==p.stage
		var key:="stage_"+str(i)
		targets[key]=Rect2(x-26,y-48,52,74)
		var lift:=0
		if current: lift=2+(roundi(sin(g.t*4)*1.5) if p.shake else 0)
		elif available and hover==key: lift=2
		var mark:=Color.WHITE if available else Color(.81,.79,.87,1)
		if rail or voyage or sky:
			var chart:=HighRoad.MAP if sky else (RailDraw.MAP if rail else Sea.CHART)
			c.draw_texture_rect_region(chart,Rect2(x-27,y-46-lift,54,56),Rect2(i*54,192,54,56),mark)
		else: _ornament(x-27,y-46-lift,i*54,192,54,56,mark)
		if current:
			_box(x-21,y+7,42,18,INK,4)
			_box(x-20,y+8,40,16,GOLD,4)
			_flag(x-16,y-38-lift,true)
			_spark(x+13,y-20,g.t*5)
		elif i<cleared: _flag(x-14,y-37,true)
		if not available:
			_lock(x,y-19)
		_box(x-9,y-5,19,14,INK,3)
		_box(x-7,y-4,15,11,GOLD if current else (PAPER if available else Color("706278")),2)
		_num(i+1,x,y+1,INK if available else PAPER)
		if i<cleared or current:
			_box(x-19,y+9,38,14,INK,3)
			for k in 3: _star(x-12+k*12,y+15,p.stars[p.tier*8+i]>k)
	_r(0,188,480,82,INK)
	_page(4,177,472,89)
	_trim(4,177,472,89)
	var idx: int=p.tier*8+p.stage
	if not recon.has(idx): recon[idx]=B.scouts(p.stage,p.tier)
	var scouting: Array=recon[idx]
	scouting_key=""
	_rule(24,215,298)
	_r(330,188,1,67,Color("d49462"))
	_r(331,188,1,67,CREAM)
	if rail:
		_word(LANDS[p.scenery()],62,201,INK,20)
		_word("敌军",124,201,RUST)
		for j in scouting.size():
			_scout(scouting[j],151+j*28)
		c.draw_texture_rect_region(RailDraw.MAP,Rect2(229,188,94,26),Rect2(128,712,94,26))
		_word("来援",245,201,INK)
		_scout(Railway.GUESTS[p.stage],274,true)
		_scout(Railway.SPECIALISTS[p.stage],302,true)
	else:
		_seal(28,198,true)
		_word(LANDS[p.scenery()],94,201,INK,20)
		_word("留意敌军",184,201,RUST)
		for j in scouting.size():
			_scout(scouting[j],228+j*32)
	var choice:=studied if scouting_key.is_empty() else scouting_key
	var focus:=-1 if choice.is_empty() else int(choice.get_slice("_",1))
	if focus<0: _word(_intel(),171,226,INK)
	else: _word(NAMES[focus]+"   "+ROLES[focus],171,226,FOREST)
	_word("三星  城防 65%%  ·  %d 秒内取胜"%p.goal(),97,245,BRONZE)
	_word(map_reward(),248,245,FOREST)
	_button("start","出  征",339,207,116,32,1)
	_word(TIERS[p.tier]+"  第 %d 关"%(p.stage+1),397,196,RUST)
	if p.stars[idx]: _word("重战  +2 勋章",397,249,FOREST)
	elif R.unlocks(p.completed()+1)>p.unlocked(): _word("首胜  +%d 勋章"%p.first_reward(),397,249,FOREST)
	else: _word("点击出征",397,249,BRONZE)

func map_reward() -> String:
	var best: int=p.best[p.tier*8+p.stage]
	if best>0: return "最快 %d 秒"%best
	var idx: int=p.tier*8+p.stage
	if p.stars[idx]==0 and R.unlocks(p.completed()+1)>p.unlocked():
		return "胜利解锁  "+NAMES[p.unlocked()]
	return "首胜   +%d 勋章"%p.first_reward()

static func framing(k: int) -> Vector2i:
	var zoom:=2 if R.heavy(k) or k in [R.HAWK,R.ENGINE,R.STAG,R.BOMB,R.HOOK,R.POST,R.BANNER,R.RAM,R.MILL,R.SHEARS,R.PLATE,R.PARASOL,R.PUPPET,R.KOI] else 3
	var shift: int={R.TITAN:10,R.HAWK:-9,R.WHALE:8,R.BELL:3,R.LION:10,R.HIVE:6,R.FOX:4,R.SAND:7,R.MOLE:7,R.FAN:3,R.ROCKET:7,R.ENT:6,R.POST:-6,R.MIRAGE:4,R.WELDER:3,R.MAMMOTH:10,R.BANNER:3,R.SNOW:1,R.RAM:1,R.SHEARS:0,R.MILL:5,R.PHOENIX:6,R.GONG:2,R.PLATE:1,R.PARASOL:6,R.KOI:7,R.DANCE:6}.get(k,0)
	return Vector2i(zoom,shift)

func _diorama(k: int):
	var kind:=int([0,0,1,1,3,2,0,2,1,2,3,1,0,1,3,2,3,0][k] if k<R.SCARAB else (k-R.SCARAB)%6)
	var x:=30
	var y:=51
	var age: float=g.t-examined
	var cd: float=B.SWING[k]
	var cycle:=fposmod(age,cd+2.36)
	var state:="idle"
	var phase:=0.0
	var offset:=0
	var frame:=framing(k)
	var zoom:=frame.x
	var ground:=y+84
	var base_y:=ground+frame.y
	_box(x-3,y-3,198,108,INK,3)
	_box(x-2,y-2,196,106,GOLD,2)
	if k>=R.SCARAB:
		c.draw_texture_rect_region(Sea.CHART,Rect2(x,y,192,102),Rect2(kind%2*192,(384+(k-R.SCARAB)/6*306)+kind/2*102,192,102))
	else: _ornament(x,y,kind%2*192,500+kind/2*102,192,102)
	if k>=R.GONG and p.shake: g.fx.revel.scenery(c,k,x,y,g.t)
	for j in (3 if k>=R.GONG else 8):
		_spark(x+10+(j*67)%166,y+15+(j*31)%52,g.t*2.5+j*4.1)
	if cycle>=1.02 and cycle<cd+1.02:
		state="attack"
		phase=(cycle-1.02)/cd
		offset=roundi(6*sin(PI*phase)*sin(PI*(1.4*phase-.35)))
		if k==R.HAWK: base_y+=roundi(8*sin(PI*phase))
	if k==R.PIKE: offset-=6
	if k==R.PUPPET or k==R.DANCE:
		offset-=7
		if state=="attack": offset-=roundi(13.*smoothstep(.07,.36,phase)*(1.-smoothstep(.78,.98,phase)))
	var shadow: int=R.SHADOW[k]*zoom
	var foot:=125+(offset if k==R.PUPPET or k==R.DANCE else 0)
	_box(foot-shadow,ground-3,shadow*2,6,Color("6c35476b"),3)
	_r(foot+2-shadow,ground-1,shadow*2-3,3,Color("33173886"))
	c.draw_set_transform(Vector2(126+offset,base_y),0,Vector2(zoom,zoom))
	g.actors.paint(c,k,1,0,0,state,phase,g.t)
	if k>=R.GONG and state=="attack": g.fx.revel.study(c,k,phase)
	if k>=R.BANNER and k<=R.PHOENIX and state=="attack": g.fx.sky.study(c,k,phase)
	if k>=R.LAYER and k<=R.MAMMOTH and state=="attack": g.fx.steam.study(c,k,phase)
	if k>=R.FROG and k<=R.ENT and state=="attack": g.fx.grove.study(c,k,phase)
	if k>=R.SCARAB and k<=R.LION and state=="attack": g.fx.amber.study(c,k,phase)
	if k==R.HOOK and state=="attack":
		g.fx.tide.draw_anchor(c,Vector2(6,-7),Vector2(36,-11),phase,1)
	c.draw_set_transform(Vector2.ZERO)
	_trim(x-3,y-3,198,108)
	g.fx.draw_bursts(c,true)

func _book_tabs(band: int):
	var count:=R.TITLES.size()
	var step:=mini(28,200/count)
	var first:=134-(step*(count-1))/2
	var owned: int=p.unlocked()
	for i in count:
		var y:=first+step*i
		var key:="company_"+str(i)
		var area:=Rect2(450,y-step/2,29,step)
		targets[key]=area
		var hot:=area.has_point(g.pointer)
		var picked:=i==band
		var trained:=clampi(owned-i*R.PAGE,0,R.PAGE)
		var style:=1 if picked else (2 if trained==0 else 0)
		var x:=454 if hot or picked else 450
		c.draw_texture_rect_region(TABS,Rect2(x,y-12,26,26),Rect2(i*26,26*style,26,26))
		if picked:
			for j in 6:
				_r(x-6+j,y-j,1,1+2*j,INK)
				if j>0: _r(x-6+j,y-j+1,1,2*j-1,Color("ea3150"))
			_r(x-3,y-1,2,1,CREAM)
			if p.shake: _spark(x+19,y-8,g.t*4.+.6)
		if hot and g.ttl<=0:
			_ribbon("F%d  %s    入队 %d/%d"%[i+1,R.TITLES[i],trained,R.PAGE],385,12,130)

func _badge(i: int,x: int,y: int):
	var id:=R.TITLES.size() if i==g.squad_page() else i
	c.draw_texture_rect_region(TABS,Rect2(x-8,y-8,16,16),Rect2(id*26,78,16,16))

func _company_menu(count: int):
	# Keep the six original card targets and next-page button at their old positions.
	# A single tab sits just above the rail. Only its open state covers the near verge.
	var tab:=Rect2(420,186,57,23)
	var hot:=tab.has_point(g.pointer)
	targets["companies"]=tab
	var y:=187-(1 if hot else 0)
	_box(420,y,57,22,INK,3)
	_box(421,y+1,55,20,GOLD if hot or g.index_open else BRONZE)
	_box(422,y+2,53,18,Color("254e89"))
	_r(425,y+3,47,1,Color("3b7fbe"))
	_badge(g.page,431,y+11)
	_word(g.page_title(g.page),451,y+10,CREAM)
	for j in 4:
		_r(466-j,y+(12-j if g.index_open else 9+j),2+2*j,1,GOLD)
	if not g.index_open:
		if hot and g.ttl<=0: _ribbon("跳到任一队   F1~F%d"%count,352,195,122)
		return
	var step:=mini(48,410/count)
	var first:=417-count*step
	var rise:=1. if not p.shake else smoothstep(0.,.098,g.t-g.index_at)
	_box(first-3,181,count*step+5,28,INK,3)
	_box(first-2,182,count*step+3,26,GOLD,2)
	_box(first-1,183,count*step+1,24,Color("211d43"),1)
	for i in count:
		var x:=first+i*step
		var key:="company_"+str(i)
		var over:=Rect2(x,182,step,27).has_point(g.pointer)
		var active: bool=i==g.page
		var dy:=184+roundi((1.-rise)*2.)-(1 if over else 0)
		targets[key]=Rect2(x,182,step,27)
		if active or over:
			_box(x,dy,step-1,21,GOLD if active else Color("7be9ce"))
			_r(x+3,dy+1,step-7,1,CREAM)
			_r(x+3,dy+19,step-7,1,MAPLE if active else TEAL)
		elif i>0: _r(x-1,187,1,16,Color("64517d"))
		_badge(i,x+11,dy+10)
		_word(g.page_title(i),x+step-14,dy+10,INK if active or over else CREAM)
		if over:
			_ribbon("F%d  %s"%[i+1,g.page_title(i)],x+step/2,169,58)

func _camp():
	_r(0,0,480,270,Color("1a194065"))
	_ornament(12,11,0,250,456,248)
	var band: int=g.selected/R.PAGE
	var k: int=g.selected
	var open: bool=k<p.unlocked()
	var level: int=p.levels[k] if open else R.join_level(k)
	_banner("军 团 图 鉴",126,33,110)
	_button("backpage","<",260,29,28,19,2)
	_word(R.TITLES[band]+"  %d/%d"%[band+1,R.COUNT/R.PAGE],325,39)
	_button("page",">",362,29,28,19,2)
	_medal(404,38)
	_word(str(p.seals),427,38,RUST)
	_diorama(k)
	_book_tabs(band)
	_sigil(k,38,163)
	_word(JOBS[DUTY[k]],65,172,RUST)
	_word(NAMES[k],126,172,INK,20)
	_piece(173,164,88+10*(int(g.t*2)%2),88,9,11)
	_word(str(B.CD[k])+" 秒",201,171,RUST)
	_word(ROLES[k],126,191,FOREST)
	var scale: float=1+.1*(level-1)
	var stats: Array=[roundi(B.HP[k]*scale),roundi(B.POWER[k]*scale),B.COST[k]]
	for i in 3:
		var x:=65+61*i
		if i==2: _coin(x-12,209)
		else: _piece(x-16,205,65 if i==0 else 76,90,8,8)
		_word(["生命","攻击","花费"][i],x+5,209,RUST)
		_num(stats[i],x,222,INK)
		if i<2: _r(x+30,205,1,20,Color("e0aa72"))
	for slot in R.PAGE:
		var id:=slot+R.PAGE*band
		var x:=258+63*(slot%3)
		var y:=57+49*(slot/3)
		var locked: bool=id>=p.unlocked()
		_button("pick_"+str(id),"",x,y,57,44,1 if k==id else (4 if locked else 0))
		var list: Array=p.squad if g.draft.is_empty() else g.draft
		var pin:=list.find(id)
		if pin>=0: _corner(x+1,y+1,pin+1,true)
		else: _sigil(id,x+2,y+1)
		if k==id: _spark(x+49,y+32,g.t*6)
		var py:=y+15-(1 if hover=="pick_"+str(id) else 0)
		g.actors.portrait(c,id,1,x+28,py)
		if locked:
			_word("未解锁",x+28,y+33,RUST)
			_box(x+43,y+5,8,8,INK,1)
			_r(x+45,y+7,4,4,GOLD)
		else:
			_word("%d 级"%p.levels[id],x+28,y+33)
			if p.levels[id]<5 and p.seals>=p.PRICES[p.levels[id]]:
				_box(x+42,y+2,13,12,FOREST)
				_word("+",x+48,y+7,CREAM)
	if not g.draft.is_empty():
		_tray(k,open)
		return
	_rule(264,157,172)
	if open:
		var text: String="满级  ·  生命和攻击 +40%" if level==5 else "下一级  生命 %d   攻击 %d"%[roundi(B.HP[k]*(scale+.1)),roundi(B.POWER[k]*(scale+.1))]
		_word(text,350,169,FOREST)
		if level<5: _button("buy","升级   %d 勋章"%p.PRICES[level],281,178,138,23,2 if p.seals>=p.PRICES[level] else 4)
		else:
			for j in 5: _star(314+j*18,190,true)
	else:
		_word(R.requirement(k),350,174,FOREST)
		_word("入队 %d 级"%level,350,192,RUST)
	if p.unlocked()>R.PAGE:
		_button("map","选关",258,207,51,23)
		_button("arrange","编队",313,207,51,23,5)
		_button("start","出征",368,206,73,25,1)
	else:
		_button("map","选关",260,207,73,23)
		_button("start","出征",339,206,101,25,1)

static func greeter(kind: int) -> int:
	# Heavy creatures have a full-size portrait in the reveal panel.
	return R.BOW if kind<0 or R.heavy(kind) or kind in [R.PIKE,R.STAG,R.BOMB,R.FOX,R.ROCKET,R.POST,R.BANNER,R.RAM,R.MILL,R.PUPPET,R.KOI,R.PARASOL] else kind

func _rank_flag(x: int,y: int,rank: int,t: float):
	# A folded pennant unfurls beside the portrait. Gold stitches reveal the
	# actual starting rank. The number is also given in text, always visible.
	var reach:=roundi(39*smoothstep(.06,.37,t))
	var cloth:=Color("264298") if rank>=4 else TEAL
	var pleat:=Color("1a295d") if rank>=4 else Color("125578")
	_r(x-12,y-1,29,4,INK)
	_r(x-10,y,26,1,GOLD)
	_box(x-14,y-3,7,7,INK,2)
	_box(x-13,y-2,5,5,GOLD,1)
	_r(x-12,y-1,2,2,CREAM)
	if reach<6: return
	for dx in range(-9,10):
		var h:=reach-4+absi(dx)/2
		_r(x+dx,y+2,1,h,INK)
		if absi(dx)<9:
			_r(x+dx,y+3,1,h-2,pleat if dx>=5 or dx<=-7 else cloth)
			_r(x+dx,y+4,1,1,SKY)
			_r(x+dx,y+h-2,1,1,GOLD)
	for j in rank:
		var v:=y+9+(4-rank)*3+6*j
		if v>y+reach-10: break
		for n in range(-5,6):
			var y1:=v+absi(n)/2
			_r(x+n,y1+1,1,3,INK)
			_r(x+n,y1,1,2,GOLD)
			if n<1: _r(x+n,y1,1,1,CREAM)

func _result():
	var win: bool=g.sim.result==1
	var last: bool=win and p.stage==7
	var r: Dictionary=g.reward
	var age: float=g.t-entered
	var seconds:=ceili(g.sim.elapsed)
	var castle:=roundi(g.gate_hp[0]*100)
	_page(93,39,294,193)
	_trim(93,39,294,193)
	for j in 2:
		_piece(68 if j==0 else 382,41,71 if win else 103,166,30,40,j==1)
		if r.new_unit<0:
			var span:=68 if win else 42
			_piece(104 if j==0 else 376-span,133,(p.tier%2)*80,212+(p.tier/2)*48,span,46,j==1,Color.WHITE if last and r.fresh else Color(1,1,1,.6))
	# Stagger highlights so the number of stars is legible even on the first frame.
	if win:
		for i in 56:
			var x:=30+(i*137)%420+roundi(sin(g.t*2+i)*7)
			var y:=int(age*(22+i%16)+i*57)%226
			if x>=93 and x<=387 and y>25: continue
			_r(x,y,2+i%2,2+i%3,[TEAL,RED,GOLD,PAPER,SKY][i%5])
		for j in 2:
			_piece(165 if j==0 else 289,55,0,166,26,29,j==1)
		for j in 3:
			var x:=208+j*32
			var t:=clampf((age-j*.12)*4,0,1)
			var y:=69-roundi(6*sin(PI*t)) if j<r.stars else 69
			_ornament(x-13,y-13,71+(0 if j<r.stars else 30),894,26,26)
			if j<r.stars: _spark(x+8,y-7,-2*t+g.t*4+j*3)
		for i in 2:
			var x:=134 if i==0 else 346
			var k: int=R.GUARD if i==0 else greeter(r.new_unit)
			_r(x-16,82,32,3,Color("d7985c"))
			# The right-hand celebrant faces inward while wearing allied colours.
			c.draw_set_transform(Vector2(x,0),0,Vector2(1 if i==0 else -1,1))
			g.actors.paint(c,k,1,0,82-roundi(absf(sin(g.t*4+i)*3)),"victory",0,g.t+.4*i)
			c.draw_set_transform(Vector2.ZERO)
	else:
		_ornament(224,52,32,893,32,29)
		_word("城防耗尽",166,68,RUST)
		_word("收兵再战",314,68,RUST)
	_banner((TIERS[p.tier]+"凯旋" if last else "攻 城 胜 利") if win else "城 堡 失 守",240,36,192,not win)
	if last:
		_piece(175,27,34,166,29,17)
		_piece(277,27,34,166,29,17)
		_spark(199,30,g.t*3)
		_spark(301,30,g.t*3+PI)
	_word("%s    %d 秒    击败 %d    城防 %d%%"%[LANDS[p.scenery()],seconds,g.sim.kills,castle],240,97)
	_rule(121,107,238)
	_seal(366,222,win)
	_medal(192,119)
	_word(("首胜  " if r.fresh else "")+"勋章 +%d"%r.reward,251,119,RUST)
	if r.new_unit>=0:
		_rank_flag(125,131,p.levels[r.new_unit],age)
		_box(139,128,60,48,BRONZE,3)
		_box(140,129,58,46,GOLD,3)
		_box(142,131,54,42,Color("ffe4a4"),2)
		c.draw_set_transform(Vector2(169,152),0,Vector2(2,2))
		g.actors.portrait(c,r.new_unit,1,0,0)
		c.draw_set_transform(Vector2.ZERO)
		_spark(141,130,g.t*5)
		_spark(198,174,g.t*5-3)
		_word("解锁  %s  %d 级"%[NAMES[r.new_unit],p.levels[r.new_unit]],273,140,FOREST)
		_word(ROLES[r.new_unit],268,156,RUST)
		if last and p.tier==0: _word("精英与远航已开启",268,171,INK)
		elif last and p.tier==Voyage.ROUTE: _word("星轨列车已到站",268,171,INK)
		elif last and p.tier==Railway.ROUTE: _word("飞艇已到，云庭开启",268,171,INK)
		elif last and p.tier==Clouds.ROUTE: _word("云海平定，全军凯旋",268,171,INK)
		elif r.new_unit==R.GONG: _word("抢先敲锣，削弱敌人重击",268,171,INK)
		elif r.new_unit==R.PLATE: _word("等敌军聚到一起再出手",268,171,INK)
		elif r.new_unit==R.PARASOL: _word("小心，首领仍能打中她",268,171,INK)
		elif r.new_unit==R.PUPPET: _word("配合弓兵快攻，触发虎爪",268,171,INK)
		elif r.new_unit==R.KOI: _word("让鱼灯紧跟受伤的前排",268,171,INK)
		elif r.new_unit==R.DANCE: _word("集齐三种战友，点亮三星",268,171,INK)
		elif r.new_unit==R.PHOENIX: _word("冷却时补盾弓，护卵等重生",268,171,INK)
		elif r.new_unit==R.BANNER: _word("护住旗手，冲到城下",268,171,INK)
		elif r.new_unit==R.SNOW: _word("放在后排，配法师融冰",268,171,INK)
		elif r.new_unit==R.RAM: _word("敌人聚到一起时出骑兵",268,171,INK)
		elif r.new_unit==R.SHEARS: _word("每位战友只能续命一次",268,171,INK)
		elif r.new_unit==R.MILL: _word("稳住阵线，风车堡越打越快",268,171,INK)
		elif r.new_unit==R.MAMMOTH: _word("铺轨加速，先补盾弓再出象",268,171,INK)
		elif r.new_unit==R.MIRAGE: _word("配合弓手，隔阵打后排",268,171,INK)
		elif r.new_unit==R.POST: _word("急件能帮重弩车提早开火",268,171,INK)
		elif r.new_unit==R.WELDER: _word("连烧巨兽，也能融冰",268,171,INK)
		elif r.new_unit==R.ENT: _word("先稳住前排，再让古树跟上",268,171,INK)
		elif r.new_unit==R.WHALE: _word("先出前排，留钱再造鲸舟",268,171,INK)
		elif r.new_unit==R.BAT: _word("先让盾卫挡箭，蝠刃跟进",268,171,INK)
		elif r.new_unit>=R.PAGE: _word("军营能编队，战斗可换队",268,171,INK)
		else: _word(["","","留出助跑距离，撞开前排","敌人扎堆时，让火球开花","盾卫挂彩后，派祭司同行","攒够 125 金币，重拳破城"][r.new_unit],268,171,INK)
	elif last and r.fresh:
		var ending: String=["精英与远航已开启","解锁新难度  王冠","王冠到手！全军凯旋","八岛平定，星轨已开启","飞艇已到，云庭开启","云海平定，全军凯旋"][p.tier]
		_word(ending,240,151,FOREST)
	elif not win:
		_word(_intel(),240,146,FOREST)
		_word("可在军营提升兵种等级" if p.seals>=2 else "击败敌兵也能获得勋章",240,164,RUST)
	else:
		_word("三星达成" if r.stars==3 else ("还需保留 65% 城防" if r.stars==1 else "再快 %d 秒可得三星"%(seconds-r.get("goal",p.goal()))),240,147,FOREST)
		_word("本关最快  %d 秒"%p.best[p.tier*8+p.stage],240,164,RUST)
	_button("map","选关",118,186,62,25)
	_button("camp","军营",187,186,65,25,2)
	if last and p.tier==Voyage.ROUTE: _button("rail","登上星轨",259,184,102,29,1)
	elif last and p.tier==Railway.ROUTE: _button("sky","飞往云庭",259,184,102,29,1)
	elif last and p.tier>=2: _button("title","返回主画面",259,184,102,29,1)
	else: _button("next" if win else "retry",("新征途" if last else "下一关") if win else "再战一次",259,184,102,29,1)

func _band():
	var frame: int=g.sound.bar_tick()
	for j in 2:
		var k:=j+2*int(g.screen=="pause")
		var cycle:=6
		match g.sound.title:
			"local":
				k=5+j
				cycle=8
			"letters": k=7+j
			"orbit":
				k=9+j
				cycle=8
			_:
				if g.sound.title in g.sound.WIND:
					var seats: Array=g.sound.WIND[g.sound.title]
					k=seats[0]+j
					cycle=seats[1]
		var column: int=(frame+j*(cycle>>1))%cycle if p.song else 0
		if cycle==8: column=[0,1,2,3,2,3,4,5][column]
		var x:=174+j*132
		c.draw_texture_rect_region(BAND,Rect2(x-16,25,32,32),Rect2(32*column,32*k,32,32))
		if p.song and column in [1,2]:
			var pos:=Vector2(154 if j==0 else 322,42-column)
			for i in 3:
				var ray:=Vector2((i%2+1)*(2*j-1),i-1)
				c.draw_line(pos+ray,pos+ray*3,BRONZE)

func _sound_panel():
	_banner("设 置",240,53,116)
	_band()
	var full: bool=g.browser.full() if g.web and g.browser else p.full
	var values: Array=[p.song,p.sounds,p.shake,full]
	for i in 4:
		var s: String=["音乐","音效","震屏强光","全屏"][i]
		var key: String=["music","sound","motion","full"][i]
		var y:=76+i*29
		var on: bool=values[i]
		var shift: int=int(last_press==key and g.t-pressed_at<.104)*2
		_button(key,"",154,y,77 if i<2 else 172,22,2 if on else 0)
		if targets[key].has_point(g.pointer): shift-=1
		c.draw_texture_rect_region(BAND,Rect2(162,y+3+shift,16,16),Rect2(i*16,128 if on else 144,16,16))
		_word(s,192 if i<2 else 214,y+10+shift)
		_word("开" if on else "关",215 if i<2 else 298,y+10+shift,FOREST if on else BRONZE)
		if i>=2:
			_box(267,y+5+shift,18,11,INK,2)
			_box(268,y+6+shift,16,9,TEAL if on else BRONZE,1)
			_box(276 if on else 269,y+7+shift,7,7,CREAM,1)
			continue
		var level: int=p.song_level if i==0 else p.sfx_level
		var prefix: String="tune_" if i==0 else "effects_"
		var touched:=0
		for j in 5:
			var button:=Rect2(236+j*18,y,18,24)
			targets[prefix+str(j+1)]=button
			if button.has_point(g.pointer): touched=j+1
		_box(236,y+1,90,21,INK,3)
		_box(237,y+2,88,18,Color("764050"),2)
		for j in 5:
			var x:=239+j*17
			var filled: bool=j<level and on
			var step:=int(touched==j+1)*2
			_box(x,y+4-step,15,15,INK,1)
			_box(x+1,y+5-step,13,13,(TEAL if i==0 else MAPLE) if filled else Color("a16c58"),1)
			_box(x+1,y+5-step,13,10,(Color("53e6c5") if i==0 else GOLD) if filled else Color("dbae83"),1)
			_r(x+3,y+6-step,9,2,CREAM if filled else Color("efcea4"))
			if touched==j+1: _spark(x+11,y+4-step,g.t*6.)
	if p.song:
		var score: String=g.sound.NAMES[g.sound.title]
		var width:=roundi(FONT.get_string_size(score,HORIZONTAL_ALIGNMENT_LEFT,-1,10).x*.5)
		c.draw_texture_rect_region(BAND,Rect2(225-width,186,16,16),Rect2(0,128,16,16))
		_word(score,247,194,FOREST)
	_button("close","返回",196,205,88,22,1)

func _modal():
	_r(0,0,480,270,Color("2617357b") if g.screen=="result" else DIM)
	targets.clear()
	if g.screen=="result":
		_result()
		return
	_page(139,28,202,214)
	_trim(139,28,202,214)
	_seal(323,231,g.screen!="confirm")
	match g.screen:
		"pause":
			_banner("休 整 中",240,53,116)
			_band()
			_button("resume","继续战斗",171,84,138,24,1)
			_button("settings","设置",171,117,138,23,2)
			_button("abandon","放弃本局",171,149,138)
			_button("quit","保存进度" if g.web else "保存并退出",171,181,138,23,5)
			_word("空格暂停  ·  数字键出兵",240,220,FOREST)
		"confirm":
			_banner("放 弃 本 局",240,67,126,true)
			_word("本局进度将丢失",240,109)
			_word("已获得的勋章和升级会保留",240,128)
			_button("keep","继续战斗",160,168,75,25,1)
			_button("map","放弃",246,168,75,25,3)
		"settings":
			_sound_panel()

func paint():
	targets.clear()
	if g.running: _battle()
	match g.screen:
		"title": _title()
		"camp": _camp()
		"map": _map()
		"fight": pass
		_: _modal()
	if p.failed:
		var note:="存档已变更，重启后读取" if p.conflict else "存档写入失败，请检查磁盘空间"
		if g.exit_warning>g.t: note="未能保存，再次退出将丢失进度"
		_ribbon(note,240,36,178)
	elif g.ttl>0: _ribbon(g.message,240,195 if g.screen=="fight" else 17,166)
	hover=hit(g.pointer)
