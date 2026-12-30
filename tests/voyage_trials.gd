extends "res://tests/trials.gd"
## Start immediately after the credits with affordable ranks and no grind.
const RANKS=[4,4,3,3,2,2,2,2,1,1]
const COAST:={"first":"01031501430121","new":"061710618769","bridge":"067301","riders":"0201012","cheap":"01","elite":"C031C7G1","varied":"0167109301781","barrage":"1690301"}

func _initialize():
	var args=OS.get_cmdline_user_args()
	var seeds:=int(args[0]) if args.size() else 6
	var plans=Array(args).slice(1) if args.size()>1 else COAST.keys()
	var count:=0
	for name in plans:
		var totals:=0
		var stages:=[]
		for i in 8:
			var wins:=0
			var duration:=0.
			var enemy:=0
			var levels=R.ranks(RANKS)
			for k in i:
				levels[[6,1,3,5,6,7,0][k]]+=1
			var seq: String=""
			for code in COAST[name]:
				if R.CODES.find(code)<R.unlocks(8+i): seq+=code
			for seed_value in seeds:
				var val=run_trial(i,3,levels,seq,seed_value+1)
				duration+=val[1]
				enemy+=val[4]
				count+=1
				wins+=val[0]
			totals+=wins
			stages.append("%d/%d %.0fs %d%%"%[wins,seeds,duration/seeds,enemy/seeds])
		print("Voyage ",name," ",totals,"/",8*seeds,"  "," | ".join(stages))
	print("Voyages ",count," timeouts=",errors)
	quit(int(errors>0))
