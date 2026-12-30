extends "res://tests/trials.gd"
## Sixteen first clears if the player goes directly from the coast to rail.
## Pre-training through the eighteenth soldier leaves part of the campaign purse.
const PLAN:={"first":"01031501430121","joint":"0167109301781","bridge":"067301","riders":"0201012","cheap":"01","cove":"C031C7G1","mixed":"C1F081HAE2","pike":"676896A76B","ark":"1C3D1EH9","royal":"OQOP1SO","slow":"01031501430121","random":"0","rookie":"01031501430121"}
const RANKS=[5,5,4,4,3,3,4,3,3,3,2,2,2,2,2,2,2,3]
func casual(i: int,levels: Array,seq: String,seed_value: int,mode: String):
	var b=new_battle()
	b.setup(i,levels,4,seed_value)
	var rng:=RandomNumberGenerator.new()
	rng.seed=seed_value*100+i
	var n:=0
	var later:=0
	for tick in 14400:
		if tick>=later:
			var kind:=R.CODES.find(seq[n%seq.length()])
			if mode=="random": kind=rng.randi_range(0,b.unlocked-1)
			if b.summon(kind): n+=1
			later=tick+(rng.randi_range(36,85) if mode=="random" else rng.randi_range(55,108))
		b.step(1./60)
		b.events.clear()
		if b.result!=0: break
	if b.result==0: errors+=1
	return [int(b.result==1),b.elapsed,b.kills,0,roundi(100.0*b.castle_hp[1]/b.castle_max[1]),n]

func _initialize():
	var args=OS.get_cmdline_user_args()
	var seeds:=int(args[0]) if args.size() else 6
	var plans=Array(args).slice(1) if args.size()>1 else PLAN.keys()
	var stages_to_play:=range(8)
	if plans.has("terminus"):
		plans.erase("terminus")
		stages_to_play=[7]
	var count:=0
	for name in plans:
		var totals:=0
		var stages:=[]
		for i in stages_to_play:
			var wins:=0
			var duration:=0.
			var enemy:=0
			var levels=R.ranks(RANKS)
			for k in i:
				levels[18+k]=R.join_level(18+k)
				levels[[3,2,7,8,12,17,13][k]]+=1
			var seq: String=""
			for code in PLAN[name]:
				if R.CODES.find(code)<R.unlocks(16+i) or name=="royal":
					seq+=code
					if name=="royal": levels[R.CODES.find(code)]=4
			if name=="rookie":
				for id in R.unlocks(i+16): levels[id]=maxi(R.join_level(id),mini(3,levels[id]))
			for seed_value in seeds:
				var val=casual(i,levels,seq,seed_value+1,name) if name in ["slow","random","rookie"] else run_trial(i,4,levels,seq,seed_value+1)
				duration+=val[1]
				enemy+=val[4]
				count+=1
				wins+=val[0]
			totals+=wins
			stages.append("%d/%d %.0fs %d%%"%[wins,seeds,duration/seeds,enemy/seeds])
		print("Rail ",name," ",totals,"/",stages_to_play.size()*seeds,"  "," | ".join(stages))
	print("Journeys ",count," timeouts=",errors)
	quit(int(errors>0))
