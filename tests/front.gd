extends SceneTree
## Compare the gate assault under identical command streams and several wave timings.
## Optional CLI "N [trace]" for seed count or a one-game timeline.
const B=preload("res://game/battle.gd")
const R=preload("res://game/roster.gd")
const PLANS:=["01031501430121","01030421501302","0543101","030431","01","01808721"]
const BASE:=[4,4,3,3,2,2]
const DT:=1.0/60.0
const PAUSES:=[0.0,.7,1.3]
var trace:=false
var errors:=0

func line(b):
	var left:=0
	var right:=480
	var blue:=""
	var red:=""
	for v in b.units:
		if v.hp<=0: continue
		if v.side==1:
			blue+=R.CODES[v.kind]
			left=maxi(left,roundi(v.x))
		else:
			red+=R.CODES[v.kind]
			right=mini(right,roundi(v.x))
	print("%3ds  %d - %d   %3d|%-20s %3d..%3d  %-18s kills %d"%[roundi(b.elapsed),b.castle_hp[0],b.castle_hp[1],b.gold,blue,left,right,red,b.kills])

func contest(strategy: String,id: int,delay: float) -> Array:
	var b:=B.new()
	b.setup(7,R.ranks(BASE),0,id)
	var cursor:=0
	var breaks:=0
	for i in 14400:
		if i%18==0 and b.summon(R.CODES.find(strategy[cursor%strategy.length()])): cursor+=1
		b.step(DT)
		b.events.clear()
		if b.wave_index>breaks:
			breaks=b.wave_index
			if (breaks-1)%5 in [0,3]: b.next_wave+=delay-B.GIANT_DELAY
		if trace and i%180==179: line(b)
		if b.result: break
	if b.result==0: errors+=1
	return [b.result,ceili(b.elapsed),b.kills]

func _initialize():
	var args:=OS.get_cmdline_user_args()
	trace="trace" in args
	var n:=1 if args.size()==0 else int(args[0])
	if trace:
		for i in PAUSES: print("Trace ",i," ",contest(PLANS[0],3,i))
	else:
		for pause in PAUSES:
			for plan in PLANS:
				var wins:=0
				var seconds:=0
				var t:=""
				for i in n:
					var r:=contest(plan,i+1,pause)
					if r[0]==1:
						wins+=1
						seconds+=r[1]
					if i==2: t=str(r[0])
				print("delay ",pause," plan ",plan," W",wins,"/",n," s",seconds/maxi(1,wins)," seed3=",t)
	print("Frontline errors=",errors)
	quit(int(errors>0))
