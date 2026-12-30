extends RefCounted
## The side campaign opens after the first eight victories. Each coast has
## its own marching cadence, relief troops and one-off set piece.
const R:=preload("res://game/roster.gd")
const ROUTE:=3
const NAMES:=["白帆湾","樱瀑台","蜜轮村","金砂殿","萤菇窟","花火港","极光峡","云上钟城"]
const INTEL:=[
	"蟹钳会挡箭，派焰法师烧开缺口。",
	"隼骑手会飞过前排，多带弓手。",
	"蜂群连蛰，派焰法师烧散密集的敌阵。",
	"先出长戟卫拦住熔炉牛，再让弩车破城。",
	"电弧会沿人群跳跃，派泰坦顶住。",
	"琴声会加速后军，试试隼骑手俯冲。",
	"冰封后遇火更疼，派祭司护送骑兵。",
	"钟声一响，蚀日王出阵。重剑落地就反击。"]
const WAVES:=[
	["C0","101","D0","C10","10","210"],
	["801","11","680","71","O20","810"],
	["0A1","60L","04A","C1Q","300","210"],
	["2J0","61","20","901","160","02"],
	["0G1","F01","710","AI","0P3","10F"],
	["1C0","S7","0E1","F04","C1K","10E"],
	["170","C71","730","M20","8A1","3RG"],
	["061","A10","13D","041","0H","T1"]]
const RESERVE:=["C1","81","6A","90","G0","ED","71","4F0"]
const TEMPO:=[
	[6.3,5.8,7.3,6.7,5.6,6.3],
	[6.2,4.6,8.3,6.2,6.8,6.1],
	[7.6,5.8,7.9,7.5,5.8,6.5],
	[5.7,5.9,9.3,6.8,5.4,6.1],
	[6.3,7.8,5.6,7.3,7.1,6.4],
	[5.5,7.9,7.8,5.8,8.5,6.8],
	[6.7,7.9,6.5,6.8,8.0,6.4],
	[6.8,7.4,7.6,9.1,7.6,6.6]]
const SUPPLY:=[11.8,12.0,12.4,12.8,13.2,13.4,13.8,14.0]
const DEFEND:=[1610,1730,1840,2000,2060,2150,2210,2380]
const WALL:=[1620,1790,1920,2140,2280,2420,2560,2770]
const SCALE:=[.91,.95,.98,1.025,1.045,1.07,1.12,1.165]

static func formation(stage: int,index: int) -> String:
	if stage==1 and index==3: return R.CODES[R.TURTLE]
	if stage==3 and index==2: return R.CODES[R.BULL]
	if stage==5 and index==6: return "H1"
	if stage==6 and index==3: return "B0"
	if stage==7 and index==6: return "N"
	if stage==7 and index==3: return R.CODES[R.KING]+"0"
	var wave: String=WAVES[stage][index%6]
	if index>=15 and index%4==1: wave+="01"
	return wave
