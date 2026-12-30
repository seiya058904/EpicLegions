extends "res://tests/rail_trials.gd"
## Compare one-off arrivals against a fixed set of seeds, without changing the campaign.
## Stop (1..8), wave (1..), sample count, a space-separated list of formations.
class Lineup extends "res://game/battle.gd":
	var test_wave:=0
	var test_group:=""
	func _formation() -> String:
		if wave_index==test_wave: return test_group
		return super._formation()

var wave:=0
var batch:=""

func new_battle():
	var sim:=Lineup.new()
	sim.test_wave=wave
	sim.test_group=batch
	return sim

func _initialize():
	var args:=OS.get_cmdline_user_args()
	var stop_id:=int(args[0])-1
	wave=int(args[1])-1
	var count:=int(args[2])
	var modes:=["riders","bridge","cove","slow","rookie","first"]
	var ranks:=R.ranks(RANKS)
	for k in stop_id:
		ranks[18+k]=R.join_level(18+k)
		ranks[[3,2,7,8,12,17,13][k]]+=1
	var total:=0
	for group in Array(args).slice(3):
		batch=group
		var rows:=[]
		for mode in modes:
			var lv=ranks.duplicate()
			if mode=="rookie":
				for j in R.unlocks(16+stop_id): lv[j]=maxi(R.join_level(j),mini(3,lv[j]))
			var won:=0
			var hp:=0
			var sec:=0.
			for n in count:
				var seq: String=PLAN[mode]
				var a=casual(stop_id,lv,seq,n+1,mode) if mode in ["rookie","slow"] else run_trial(stop_id,4,lv,seq,n+1)
				won+=a[0]
				sec+=a[1]
				hp+=a[4]
				total+=1
			rows.append("%s %d/%d %.1fs %d%%"%[mode,won,count,sec/count,hp/count])
		print("Service ",stop_id+1," #",wave+1," ",group,": "," | ".join(rows))
	print("Service tests=",total," timeouts=",errors)
	quit(int(errors>0 or total==0))
