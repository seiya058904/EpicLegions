extends "res://tests/trials.gd"
## Paired counterfactuals share every seed and player decision. Suppress the
## weather only before the first step. No balance switches in the shipped game.
class Still extends "res://game/battle.gd":
	func setup(stage: int, levels: Array, tier: int = 0, seed_value: int = 1, legacy := false, old_service:=false):
		super.setup(stage,levels,tier,seed_value,legacy,old_service)
		gust=INF

var calm:=false

func new_battle():
	return Still.new() if calm else B.new()

func _initialize():
	var args:=OS.get_cmdline_user_args()
	var samples:=int(args[0])
	var start:=int(args[1])-1
	var stop:=int(args[2])
	var levels:=R.ranks([])
	levels.fill(int(args[3]))
	var total:=0
	for stage in range(start,stop):
		for nickname in Array(args).slice(4):
			var plan: String=PLANS.get(nickname,nickname)
			var msg:="Stage%d %s "%[stage+1,nickname]
			for test in [true,false]:
				calm=test
				var wins:=0
				var seconds:=0.
				var health:=0.
				for i in samples:
					var result:=run_trial(stage,5,levels,plan,1+i)
					wins+=result[0]
					seconds+=result[1]
					health+=result[3]
					total+=1
				msg+=" %d/%d %.1fs hp%.1f"%[wins,samples,seconds/samples,health/samples]
			print(msg)
	print("Wind pairs=",total/2," timeouts=",errors)
	quit(int(errors>0))
