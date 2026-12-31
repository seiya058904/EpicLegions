extends RefCounted
## A separate painter's order for the single-lane battleground. Coordinates for
## walking, aiming, damage and replay keep the original six simulation files.
const R:=preload("res://game/roster.gd")
const FLIGHT:=[R.HAWK,R.POST,R.BELL,R.KOI,R.WHALE,R.DRAGON,R.PHOENIX]
const LEVELS:=[106,136,120,143,97,126]
const SHADE:=[Color("b5b8d9"),Color("c1c4e4"),Color("d4d5f0"),Color("e8e6fe"),Color("f6f2ff"),Color.WHITE]

static func place(u):
	var row: int=u.row
	var k: int=u.kind
	u.floor_shift=[-15,-10,-6,-2,3,6][row]
	if R.guardian(k):
		u.floor_shift=0
		u.order=270
	elif k in FLIGHT:
		var goal: float=LEVELS[row]+(9 if R.heavy(k) else 0)
		if k==R.BELL or R.soaring(k): goal-=5
		u.fly_shift=goal-(u.y+u.floor_shift-u.height)
		u.order=roundi(goal)+65
	elif R.heavy(k):
		u.floor_shift=-13+row*.92
		u.order=roundi(u.y+u.floor_shift)+4
	else:
		u.order=roundi(u.y+u.floor_shift)
		if k==R.PARASOL: u.order+=10
		elif u.reach<60: u.order+=7

static func before(a,b) -> bool:
	if a.order==b.order: return a.id<b.id
	return a.order<b.order

static func tint(b,u) -> Color:
	if b.massed(u): return SHADE[u.row]
	if u.order>=201 or R.heavy(u.kind): return Color.WHITE
	return SHADE[mini(5,u.row+2)]

# A column of bits records the occupied heights in one horizontal pixel.
# Ground and air troops can use the same x. Keep a rider in their current
# opening until another figure actually covers it.
const AIR_GAPS:=[0,-25,21,-50,-75,-100]
const REAR_GAPS:=[0,-17,17,-34,-51,-68,-85]
const SMALL_GAPS:=[0,-4,4,-2,2]
const SPAN:=480

static func spread(b):
	var used: PackedInt32Array=b._depth_slots
	used.fill(0)
	var order=b.painted()
	for i in range(order.size()-1,-1,-1):
		var u=order[i]
		if u.hp<=0: continue
		var side: int=u.side
		var sky: bool=u.fly_shift!=0. and u.state!="egg"
		var big:=R.heavy(u.kind)
		var rear: bool=u.reach>=60
		var width:=18 if big else (16 if sky else (15 if u.kind>=R.GONG else (13 if rear else 10)))
		var height:=15 if big or sky else 9
		var mid: int=roundi(u.floor_y+u.fly_shift*u.hang)-(20 if big or sky else 12)
		var top:=clampi((mid-height-64)/5,0,29)
		var bottom:=clampi((mid+height-64)/5,top,30)
		var bit:=1<<((top+bottom)/2)
		var strip: int=(((1<<(bottom-top+1))-1)<<top)
		var origin: int=u.team*SPAN
		var pos:=clampi(roundi(u.line_x),16,463)
		var base:=pos+origin
		var original: int=u.dress_to
		var choice:=0
		var projected_boss: bool=b.boss and b.boss.kind>=R.ASTRAL and u.team==0
		if not R.guardian(u.kind) and not projected_boss and not b.massed(u) and not u.dive and not R.soaring(u.kind):
			var back:=mini(100,roundi((pos-b.GATE[u.team])*side)-4)
			var ahead:=mini(22,roundi((b.GATE[1-u.team]-pos)*side)-5)
			var options: Array=SMALL_GAPS
			if sky: options=AIR_GAPS
			elif rear: options=REAR_GAPS
			if not rear and not sky:
				# A second step cannot add another full file offset to a
				# sword stroke. Include the built-in lean before finding room.
				var home: int=R.FILE_OFFSET[u.kind][u.row]
				back=mini(back,maxi(0,4+mini(0,home)))
				ahead=mini(ahead,maxi(0,5-maxi(0,home)))
			if rear and not sky: back=mini(back,roundi(.45*u.reach))
			if u.kind==R.DRAGON: back=mini(back,25)
			if back+ahead>=0:
				choice=clampi(original,-back,ahead)
				if (used[base+side*choice]&bit) and (sky or u.state=="walk" or u.state=="charge"):
					var nearest:=999
					for gap: int in options:
						if gap< -back or gap>ahead or absi(original-gap)>=nearest: continue
						if not (used[base+side*gap]&bit):
							nearest=absi(original-gap)
							choice=gap
		u.dress_to=choice
		var seat:=base+choice*side
		for col in range(maxi(origin,seat-width),mini(origin+SPAN,seat+width+1)): used[col]|=strip
