extends RefCounted
## The train always passes. A player with troops in the field can meet one
## travelling ally at the gate, regardless of the active six-card company.
const R=preload("res://game/roster.gd")
const ROUTE:=4
const FIRST:=13.0
const INTERVAL:=23.0
const NAMES:=["云桥原","荷灯泽","琉璃庭","狸茶町","雪邮镇","赤铜炉","鲸落湾","银河总站"]
const GUESTS:=[R.FROG,R.ENT,R.BAT,R.FAN,R.ROCKET,R.MOLE,R.DART,R.LION]
# The first train brings the local guide, the second a specialist from
# the Star Line. Missing one train does not delay the next service.
const SPECIALISTS:=[R.LAYER,R.POST,R.MIRAGE,R.SCOPE,R.POST,R.WELDER,R.MAMMOTH,R.SCOPE]
const INTEL:=[
	"派兵接车，冠蛙卫和铺轨兵轮流来援。",
	"竹针有毒，派祭司解毒。飞邮鹈为友军加速。",
	"集火击破蝶后翼盾，镜蝶使能把伤害传给后排。",
	"扇姬挡箭时，派骑士突击远处的望星狐。",
	"隼骑手和飞邮鹈来袭，派弓手对空。",
	"雪鸮师能冻住追锤，炉焊匠下车时会修城。",
	"汽笛象受伤蓄汽，掩护斥候用毒针对付它。",
	"集结分担落星伤害，日轮狮来援时趁势反攻。"]
const WAVES:=[
	["02","6J1","Q1","710","20J","6S"],
	["OQ","0A1","FQ0","1P1","O7","04R"],
	["IR","70J","O1","E0P","M1","6L0"],
	["P60","J1R","204","OQ0","1S","IP4"],
	["81","O70","1S8","M60","0GE","8A0"],
	["K2","I1Q","6D0","P9","K2L","0H"],
	["C1F","G0Q","0D","F4O","H1","6E7"],
	["I0L","87F","O1S","0M1","K6P","A4G"]]
const RESERVE:=["881","OQ","EM0","6PJ","817","I9","HD","T1"]
const TEMPO:=[
	[6.2,6.6,6.8,7.1,6.2,7.0],
	[6.4,7.2,6.3,6.4,7.6,7.0],
	[6.7,6.2,7.7,7.0,6.8,7.4],
	[6.1,7.0,6.8,6.0,7.8,7.0],
	[6.9,6.9,6.4,7.4,6.7,7.2],
	[6.3,6.2,8.2,7.0,7.6,8.4],
	[7.2,6.5,7.0,7.3,8.2,7.0],
	[6.6,7.2,7.3,11.2,7.4,7.5]]
const SUPPLY:=[12.8,13.1,13.1,13.5,13.7,14.0,14.5,14.7]
const DEFEND:=[1980,2050,2130,2210,2280,2330,2420,2550]
const WALL:=[2070,2180,2210,2390,2520,2610,2720,3230]
const SCALE:=[1.03,1.065,1.085,1.115,1.15,1.19,1.21,1.245]
const GOALS:=[54,55,57,60,65,64,78,77]

static func local_service(at: float) -> bool:
	return roundi((at-FIRST)/INTERVAL)%2==0

static func passenger(stage: int,at: float) -> int:
	return GUESTS[stage] if local_service(at) else SPECIALISTS[stage]

static func available(b) -> bool:
	return b._count[0]>0 and b._count[0]<b.LIMIT

static func formation(stage: int,index: int) -> String:
	# The last stop leaves one charge window before the boss. The rocket
	# returns when the ordinary six-wave sequence cycles.
	if stage==7 and index==2: return "O1"
	# One distinct visiting formation per station. A defender repairing a
	# gate, a siege elephant and a long-range sniper must not loop forever.
	if stage==0 and index==4: return "2U0"
	if stage==1 and index==1: return "0V1"
	if stage==2 and index==2: return "W0"
	if stage==3 and index==2: return "2Y4"
	if stage==4 and index==1: return "UV"
	if stage==5 and index==4: return "X2L"
	if stage==6 and index==4: return "Z1"
	if stage==7 and index==5: return "AYG"
	return local_wave(stage,index)

static func local_wave(stage: int,index: int) -> String:
	if stage==1 and index==4: return R.CODES[R.TURTLE]
	if stage==2 and index==3: return R.CODES[R.MOTH]+"1"
	if stage==3 and index==4: return "T"
	if stage==4 and index==3: return "8B"
	if stage==5 and index==2: return R.CODES[R.SMITH]+"1"
	if stage==6 and index==2: return R.CODES[R.TURTLE]+"C"
	if stage==7 and index==3: return R.CODES[R.ASTRAL]+"1"
	if stage==7 and index==6: return "N0"
	var wave: String=WAVES[stage][index%6]
	if index>=15 and index%4==1: wave+="01"
	return wave

static func board(b,dt:=0.):
	# One call on the crossing, even after restoring a replay on the boundary.
	# The train is audible even if the platform is empty. Only an actual
	# guest gets the separate ticket sound.
	var notice: float=b.arrival-1.25
	if b.elapsed-dt+.00001<notice and b.elapsed+.00001>=notice:
		var express: bool=not b.local_only and not local_service(b.arrival)
		b._signal_event("approach",SPECIALISTS[b._stage] if express else GUESTS[b._stage],1,48,int(express))
	if b.elapsed+.00001<b.arrival: return
	var kind: int=GUESTS[b._stage] if b.local_only else passenger(b._stage,b.arrival)
	b.arrival+=INTERVAL
	if not available(b): return
	var u=b._spawn(kind,1,null,3)
	b._event("guest",u,u.x,u.draw_y)
	b.passenger_id=u.id
	b.arrivals+=1
	b.welcomed=b.elapsed
