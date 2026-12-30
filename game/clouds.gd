extends RefCounted
## The high road has a predictable wind window. The same clock runs the vane,
## flying damage bonus and footwork, including on a replay or at double speed.
const R=preload("res://game/roster.gd")
const ROUTE:=5
const FIRST:=10.
const INTERVAL:=18.
const DURATION:=5.
const PACE:=1.56
const LIFT:=1.30
const NAMES:=["云帆港","金麦岛","云棋庭","桃花渡","锦绣宫","鸦鸣钟楼","烬羽祭坛","天穹王座"]
const INTEL:=[
	"顺风时全军跑得快，飞兵伤害提高三成。",
	"风车堡会优先轰城，趁顺风派隼骑手突袭。",
	"棋堡震起相间的棋格，飞兵不怕棋阵。",
	"雪鸮师先冻住骑兵，顺风时派飞兵追击。",
	"金剪师会救下同伴，派望星狐直击后排。",
	"弓箭能驱散鸦王的黑鸦，每波先出弓手。",
	"烬羽凰会重生，集中火力打破凰卵。",
	"岩泰坦能撑开王拳，趁破甲时反攻。"]
const WAVES:=[
	["0a1","8V","621","U7","Oa4","80J"],
	["60","a12","L4","Oe","8Q0","1S"],
	["c60","1c","I0W","621","b4","7D0"],
	["P1","2b0","A6J","c1","OPR","81"],
	["0d","I4J","O1d","70Q","c8","WX0"],
	["P8","IQ1","WV0","8R1","6b","Y0P"],
	["L6","f","3a1","ID","H7","cX1"],
	["0a6","8d","QW1","b6","c1R","H0"]]
const RESERVE:=["V1","e0","6c","B1","Pd","8P0","Z1","e4"]
const TEMPO:=[
	[6.3,6.9,7.0,6.8,7.3,7.0],
	[6.1,6.9,6.4,7.4,6.6,7.1],
	[6.7,6.4,8.4,6.4,7.5,7.4],
	[6.1,6.7,7.3,6.3,7.6,6.2],
	[6.4,6.6,6.8,7.3,6.6,7.6],
	[6.1,6.6,8.6,7.0,6.8,7.5],
	[6.2,8.7,6.4,7.6,7.8,6.7],
	[6.4,6.4,7.6,10.2,6.6,7.5]]
const SUPPLY:=[13.7,13.9,14.0,14.4,14.5,14.6,14.8,15.0]
const DEFEND:=[2290,2360,2400,2460,2510,2620,2700,2840]
const WALL:=[2470,2580,2640,2750,2870,2990,3090,3460]
const SCALE:=[1.13,1.16,1.175,1.20,1.215,1.24,1.26,1.285]
const GOALS:=[58,62,66,66,71,74,79,83]

static func formation(stage: int,index: int) -> String:
	# The first six waves introduce the island. Its champion does not recur.
	if stage==0 and index==2: return "c1"
	if stage==1 and index==3: return "Ue"
	if stage==2 and index==2: return R.CODES[R.ROOK]+"6"
	if stage==3 and index==1: return "bP2"
	if stage==4 and index==3: return "dZ"
	if stage==5 and index==2: return R.CODES[R.RAVEN]+"8"
	if stage==6 and index==4: return "f1"
	if stage==7 and index==3: return R.CODES[R.MONARCH]+"a"
	if stage==7 and index==5: return "f0"
	var wave: String=WAVES[stage][index%6]
	if index>=15 and index%4==1: wave+="01"
	return wave

static func breeze(b):
	if b.gust==INF: return
	if b.elapsed+.00001>=b.gust:
		b.gust+=INTERVAL
		b._signal_event("breeze",R.HAWK,1,48,0)
	b.tailwind=(b.gust-b.elapsed-.00001)>INTERVAL-DURATION
