extends SceneTree
## Compare the same orders with alternative escorts and intervals in each guardian fight.
const B=preload("res://game/battle.gd")
const R=B.R
const UPGRADES=[[3,2,2,2,1,1],[4,3,3,3,2,2],[4,4,3,3,2,2]]
const PLANS=["0543101","01031501430121","010543101","616471","01","03741"]

class Trial extends B:
	var option: String
	func _formation()->String:
		var wave:=super._formation()
		if option=="former":
			if wave.contains(R.CODES[R.BULL]): return "3000"
			if wave.contains(R.CODES[R.KING]): return "542"
			if wave.contains(R.CODES[R.TURTLE]): return "011"
		if option=="bow" and wave.contains(R.CODES[R.BULL]): return R.CODES[R.BULL]+"1"
		if option=="guard" and wave.contains(R.CODES[R.BULL]): return R.CODES[R.BULL]+"0"
		return wave

func run_match(label: String,stage: int,seq: String,n: int) -> Array:
	var b:=Trial.new()
	b.option=label
	b.setup(stage,R.ranks(UPGRADES[[3,6,7].find(stage)]),0,n)
	var next:=0
	var pool:=""
	for c in seq:
		if R.CODES.find(c)<b.unlocked: pool+=c
	var connected:=0
	var born:=0.0
	var duration:=0.0
	var timers:=0.0
	for f in 14400:
		if f%18==0:
			if b.summon(R.CODES.find(pool[next%pool.length()])): next+=1
		b.step(1./60.)
		for event in b.events:
			if not R.guardian(event.kind): continue
			if event.type=="spawn":
				born=b.elapsed
				if label=="interval": b.next_wave+=1.55
				if label=="armor":
					b.boss.max_hp=roundi(b.boss.hp*.89)
					b.boss.hp=b.boss.max_hp
			elif event.type=="ram" or event.type in ["eclipse","well"] and event.value==0: connected+=1
			elif event.type=="death": duration=b.elapsed-born
		if b.boss: timers+=1./60.
		b.events.clear()
		if b.result: break
	return [int(b.result==1),b.elapsed,connected,duration if duration>0 else timers,int(b.result==0)]

func _initialize():
	var args=OS.get_cmdline_user_args()
	var cases=Array(args).slice(2)
	if cases.is_empty(): cases=["base"]
	var samples:=int(args[0])
	var stage:=int(args[1])-1
	for label in cases:
		for plan in PLANS:
			var summary:=[0,0.,0.,0.,0]
			if stage==3 and (plan=="0543101" or plan=="010543101"): continue
			for n in samples:
				var result=run_match(label,stage,plan,n+1)
				for j in summary.size(): summary[j]+=result[j]
			print("%s %s W%d/%d s%.1f attacks %.1f duration %.1f timeout %d"%[label,plan,summary[0],samples,summary[1]/samples,summary[2]/samples,summary[3]/samples,summary[4]])
	quit()
