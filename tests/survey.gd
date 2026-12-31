extends "res://tests/trials.gd"
## Matched-seed sandbox, full roster. Compare a fixed deck with a single card
## exchanged, then each of eight companies in its own six-card rotation.
## Progression and affordable opening armies are tested separately.
const COMPANIES:=["0102030405","6768696A6B","CDCECFCDCGCH","IJIJKILIMN","OPOQOROSOT","UVUWUXUYUZ","abacadaeaf","ghigjgkl"]
const BASE:=["0101","01031501430121","0101101"]
var count:=0

func _initialize():
	var args:=OS.get_cmdline_user_args()
	var repeats:=maxi(1,int(args[0])) if args.size() else 1
	var levels:=R.ranks([])
	var out:=FileAccess.open("res://build/survey-%d.csv"%repeats,FileAccess.WRITE)
	out.store_line("route,stage,rank,plan,seed,won,seconds,kills,hp,enemy,orders,cost,peak")
	var plans:=BASE+COMPANIES
	for k in R.COUNT: plans.append("0101"+R.CODES[k]+"01")
	for sample in repeats:
		for route in 6:
			for stage in 8:
				# Bracket the difficulty around the expected training level.
				var rank:=clampi([2,3,4,3,4,4][route]+(sample%3)-1,1,5)
				levels.fill(rank)
				for idx in plans.size():
					var result:=run_trial(stage,route,levels,plans[idx],101+sample)
					out.store_line("%d,%d,%d,%d,%d,%d,%.3f,%d,%d,%d,%d,%d,%d"%([route,stage,rank,idx,101+sample]+result))
					count+=1
			out.flush()
			print("Seed ",sample," route ",route," games ",count," timeouts ",errors)
	out.close()
	print("Survey games=",count," errors=",errors)
	quit(int(errors>0))
