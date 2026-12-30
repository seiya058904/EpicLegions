extends "res://tests/trials.gd"
## Compare fixed spending limits after the actual first-win rewards. Do not lend
## late cards to a player who could not yet have earned them.
const Profile=preload("res://game/profile.gd")
const Slots=preload("res://tests/slots.gd")
const BUDGET=30
const GROUPS=[
	["first","01031501430121","013425"],
	["skies","01808721","018273"],
	["thaw","067301","067312"],
	["flank","016780193A16B1","0167839AB"],
	["new","676896A76B","6789AB"],
]
func check(ok: bool,message:String):
	if not ok:
		push_error(message)
		errors+=1

func spend(p,priority: String):
	var start: int=p.seals
	check(start>=BUDGET,"Premature budget")
	while true:
		var pick:=-1
		for c in priority:
			var i:=R.CODES.find(c)
			if p.levels[i]>=5 or i>=p.unlocked(): continue
			if pick<0 or p.levels[i]<p.levels[pick]: pick=i
		if pick<0 or Profile.PRICES[p.levels[pick]]+start-p.seals>BUDGET: break
		if not p.buy(pick):
			check(false,"Buy failed")
			break
	return start-p.seals

func _initialize():
	var args:=OS.get_cmdline_user_args()
	var samples:=int(args[0]) if args.size()>0 else 1
	var games:=0
	for reached in [7,10]:
		for col in GROUPS:
			var p=Profile.new(Slots.fresh("budget"))
			for k in reached:
				p.tier=k/8
				p.stage=k%8
				p.finish(true,.72,24,75)
			if col[0] in ["new","flank"] and reached<10: continue
			if col[0] in ["skies","thaw"] and reached>7: continue
			for c in col[1]: check(R.CODES.find(c)<p.unlocked(),"Plan uses a locked card")
			var paid=spend(p,col[2])
			check(paid<=BUDGET and paid>BUDGET-5 and not p.failed,"Unbalanced spending")
			for route in ([[0,7]] if reached==7 else [[1,2],[3,0],[0,7]]):
				check(p.has_route(route[0]) and p.cleared(route[0])>=route[1],"Plan uses a locked stage")
				var wins:=0
				var time:=0.
				var taps:=0
				for seed_value in range(1,samples+1):
					var r:=run_trial(route[1],route[0],p.levels,col[1],seed_value)
					games+=1
					wins+=r[0]
					time+=r[1]
					taps+=r[5]
				print("Firsts%d T%d S%d %-8s cost%d ranks%s wins%d/%d time%.1f taps%.1f"%[
					reached,route[0],route[1]+1,col[0],paid,str(p.levels.slice(0,p.unlocked())),wins,samples,time/samples,float(taps)/samples])
				check(wins>0,"No working seed for "+col[0])
	print("Progress games=",games," errors=",errors)
	quit(int(errors>0))
