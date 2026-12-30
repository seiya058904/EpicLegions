extends "res://tests/trials.gd"
## Distinguish a late unit's damage from unused recruiting time. In the second
## column, a free shield or archery card may be pressed during a long cooldown.
func compare(stage: int,tier: int,seed_value: int,seq: String,reserve: bool) -> Array:
	var b=B.new()
	var levels=R.ranks([])
	levels.fill(4)
	b.setup(stage,levels,tier,seed_value)
	b.unlocked=R.COUNT
	var k:=0
	var missed:=0
	var extra:=0
	var born:=0
	var egg:=0
	var fallen:=0
	for n in 18000:
		if n%18==0:
			var unit:=R.CODES.find(seq[k%seq.length()])
			if b.summon(unit):
				k+=1
			elif b.cooldowns[unit]>0. and b.gold>=R.COST[R.GUARD]:
				missed+=1
				if reserve and b.cooldowns[unit]>1.4:
					var backup: int=R.GUARD if extra%2==0 else R.BOW
					if b.summon(backup): extra+=1
		b.step(1./60.)
		for e in b.events:
			if e.kind!=R.PHOENIX or e.side!=1: continue
			if e.type=="ashes": egg+=1
			if e.type=="rebirth": born+=1
			if e.type=="death": fallen+=1
		b.events.clear()
		if b.result: break
	return [int(b.result==1),b.elapsed,k,extra,missed*.3,b.gold,egg,born,fallen,int(b.result==0)]

func _initialize():
	var args:=OS.get_cmdline_user_args()
	var samples:=int(args[0])
	for key in Array(args).slice(1):
		for backup in [false,true]:
			var sums:=[0.,0.,0.,0.,0.,0.,0.,0.,0.,0.]
			for region in [[6,4],[7,4],[5,4],[7,2]]:
				for n in samples:
					var a:=compare(region[0],region[1],n+1,PLANS[key],backup)
					for j in a.size(): sums[j]+=a[j]
					if a[-1]>0: errors+=1
			var count:=4*samples
			print("%-11s %d %02d/%02d time%.1f orders%.1f extra%.1f wait%.1fs wallet%.0f eggs%d hatch%d lost%d timeout%d"%[
				key,int(backup),sums[0],count,sums[1]/count,sums[2]/count,sums[3]/count,sums[4]/count,sums[5]/count,sums[6],sums[7],sums[8],sums[9]])
	print("Wing trials=",8*samples*(args.size()-1)," timeouts=",errors)
	quit(int(errors>0))
