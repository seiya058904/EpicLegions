extends "res://tests/voyage_trials.gd"
## Vary escort order separately from income, ranks, RNG seed and timing.
var case:=0
const CASES=["start","powder","harp","whale","swap","stagger"]
class Challenge extends B:
	var option:=0
	func _formation()->String:
		var idx:=wave_index%6
		if idx==1 and option in [0,2,3]: return "D71"
		match option:
			1:
				if idx==1: return "D7"
			2:
				if idx==2: return "0E"
			3:
				if wave_index==6: return "H"
			4:
				if idx==1: return "0E1"
				if idx==2: return "D71"
			5:
				if idx==1: return "D7"
				if wave_index==6: return "H"
		return super._formation()

func new_battle():
	var b=Challenge.new()
	b.option=case
	return b

func _initialize():
	var args=OS.get_cmdline_user_args()
	var n:=int(args[0]) if args.size() else 8
	var levels=R.ranks(RANKS)
	for k in [6,1,3,5,6]: levels[k]+=1
	var total:=0
	for c in CASES.size():
		case=c
		var counts:=[]
		var secs:=0.0
		for key in COAST:
			var seq:=""
			for code in COAST[key]:
				if R.CODES.find(code)<R.unlocks(13): seq+=code
			var wins:=0
			for i in n:
				var result:=run_trial(5,3,levels,seq,i+1)
				wins+=result[0]
				secs+=result[1]
				total+=1
			counts.append(wins)
		print("Port ",CASES[c]," ",counts," mean time ",roundi(secs/(COAST.size()*n)))
	print("Trials ",total," timeout=",errors)
	quit(int(errors>0))
