extends "res://tests/trials.gd"
## Inspect what counters really bought in a normal game.
func measure(stage: int,rank: int,seq: String,n: int) -> Array:
	var levels=R.ranks([])
	levels.fill(rank)
	var b=B.new()
	b.setup(stage,levels,5,n)
	b.unlocked=R.COUNT
	var called:=0
	var tells:=0
	var done:=0
	var denials:=0
	var reverts:=0
	var hp:=0.
	var life:=0.
	var first:=-1.
	var damage:=0
	var king=null
	var started:=0
	var charged:=false
	var enough:=false
	var full:=0
	var repeats:=0
	for tick in 14400:
		if tick%18==0:
			var k:=R.CODES.find(seq[called%seq.length()])
			if b.summon(k): called+=1
		b.step(1./60.)
		if b.boss:
			if not king:
				king=b.boss
				started=tick
			life+=1./60.
			if king.charged: charged=true
			if king.kind==R.ROOK and king.pulse==2 and king.phase>=.81: full=n
		for e in b.events:
			if e.kind!=R.MONARCH and e.kind!=R.ROOK and e.kind!=R.RAVEN: continue
			match e.type:
				"tell": tells+=1
				"clap","jam","chess","lantern":
					done+=1
					if king.charged: enough=true
					if e.type=="chess" and e.value==1: repeats=1
					if first<0.: first=(tick-started)/60.
					if e.type=="jam" or e.type=="lantern" and e.value==0: denials+=1
				"disperse": reverts+=1
				"hit": damage+=e.value
		b.events.clear()
		if b.result: break
	hp=100.*b.castle_hp[0]/b.castle_max[0]
	if not b.result: errors+=1
	return [int(b.result==1),b.elapsed,hp,tells,done,denials,reverts,life,damage,maxf(first,0.),int(done>0),int(charged),int(enough),full,repeats]

func _initialize():
	var args:=OS.get_cmdline_user_args()
	var n:=int(args[0])
	var stage:=int(args[1])-1
	var rank:=int(args[2])
	var count:=0
	for key in Array(args).slice(3):
		var sums:=[0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,-1.,0.]
		for i in n:
			var row=measure(stage,rank,PLANS.get(key,key),i+1)
			for j in 13: sums[j]+=row[j]
			if row[13]>0 and sums[13]<0: sums[13]=row[13]
			sums[14]+=row[14]
			count+=1
		for j in [1,2,7,8,9]: sums[j]/=n
		print("S%d L%d %-12s %d/%d time%.1f hp%.1f signals%d attacks%d stopped%d chased%d life%.1f dmg%.1f first%.1f cast%d rage%d release%d secondSeed%d repeat%d"%[stage+1,rank,key,sums[0],n,sums[1],sums[2],sums[3],sums[4],sums[5],sums[6],sums[7],sums[8],sums[9],sums[10],sums[11],sums[12],sums[13],sums[14]])
	print("Guard trials=",count," timeouts=",errors)
	quit(int(errors>0))
