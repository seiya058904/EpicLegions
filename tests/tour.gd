extends "res://tests/flow.gd"
## Two possible campaign orders. Never grant credit, ranks, stars or cards.
## Example: --script tests/tour.gd -- 24 4
const STRINGS=["01031501430121","0101","0101K01","016780193A16B1","0101E01","0101S01","0101d01","0101k01"]
var gap:=24
var sample_count:=1
var hosts:={}
var fields:={}
var fastest:=9999
var slowest:=0
var battles:=0
var victories:=0
var record: FileAccess
var total_stars:=0
const R=preload("res://game/roster.gd")

func _initialize():
	var args:=OS.get_cmdline_user_args()
	if args.size(): gap=clampi(int(args[0]),12,90)
	if args.size()>1: sample_count=clampi(int(args[1]),1,12)
	record=FileAccess.open("res://build/tours-%d.csv"%gap,FileAccess.WRITE)
	record.store_line("sample,route,stage,rank,attempt,seq,seed,win,seconds,stars,orders,hp,medals,unlocked")
	call_deferred("run")

func buy():
	var p=g.profile
	# Only spend first-win and consolation rewards available in this save.
	for i in 5:
		var funded:=false
		for k in [1,0,3,2,5,4,6,7,8,9,20,14,28,39,46]:
			if k>=p.unlocked() or p.levels[k]>=5 or p.seals<p.PRICES[p.levels[k]]: continue
			var before: int=p.levels[k]
			key(KEY_F1+k/6)
			await click("pick_"+str(k))
			await click("buy")
			expect(p.levels[k]==before+1 and not p.failed,"Purchase failed")
			funded=true
		if not funded: break

func play(sample: int,attempt: int,plan: int):
	var seq: String=STRINGS[plan]
	var n:=0
	var p=g.profile
	var start: int=p.unlocked()
	var rank: int=p.levels[0]
	var summons:=0
	fields[g.scenery]=true
	while g.screen=="fight" and g.ticks<14400:
		if g.sim.result==0 and g.ticks%gap==0:
			var k: int=R.CODES.find(seq[n%seq.length()])
			while k>=g.sim.unlocked:
				n+=1
				k=R.CODES.find(seq[n%seq.length()])
			if g.sim.can_summon(k):
				if g.page!=k/6: key(KEY_F1+k/6)
				key(KEY_1+k%6)
				n+=1
				summons+=1
		g._tick()
		g.t+=g.STEP
		if g.sim.boss: hosts[g.sim.boss.kind]=true
		if g.ticks%240==0:
			g.sound.tick(4.,false)
			await process_frame
	if g.screen!="result":
		expect(false,"Stall past 240 seconds")
		return false
	var stars: int=g.reward.stars
	var seconds:=ceili(g.sim.elapsed)
	battles+=1
	fastest=mini(fastest,seconds)
	slowest=maxi(slowest,seconds)
	expect(g.orders.size()==summons and not p.failed,"Order or write rejected")
	total_stars+=stars
	record.store_line("%d,%d,%d,%d,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d"%[sample,p.tier,p.stage,rank,attempt,seq,g.seed_value,int(g.sim.result==1),seconds,stars,summons,g.sim.castle_hp[0],p.seals,start])
	return g.sim.result==1

func run():
	for sample in sample_count:
		base=preload("res://tests/slots.gd").fresh("tour")
		seed(560041+701*sample)
		await mount()
		expect(g.profile.completed()==0,"Not a fresh campaign")
		await click("settings")
		await click("music")
		await click("sound")
		await click("close")
		var order: Array=[0,1,2,3,4,5] if sample%2==0 else [0,3,4,5,1,2]
		var planned:=0
		for route in order:
			await click("map")
			await click("tier_"+str(route))
			for stage in 8:
				await click("camp")
				await buy()
				await click("start")
				expect(g.profile.tier==route and g.profile.stage==stage and g.screen=="fight","Broken campaign path")
				var won:=false
				for attempt in 4:
					var plan: int=(sample/2)%2
					if sample>=4 and sample%4>=2:
						plan=[3,4,2,5,6,7][route]
					if attempt>=1: plan=1 if attempt%2 else 0
					if await play(sample,attempt,plan):
						won=true
						victories+=1
						break
					if attempt<3: await click("retry")
				if not won:
					expect(false,"No victory "+str([sample,route,stage]))
					quit(1)
					return
				planned+=1
				expect(g.profile.completed()==planned,"Missing first win")
				if stage!=7:
					await click("map")
					await click("stage_"+str(stage+1))
			await remount()
			expect(g.profile.completed()==planned and g.profile.cleared(route)==8 and g.screen=="title","Reload at chapter end")
			record.flush()
		expect(g.profile.unlocked()==48,"Lost cards at the end")
		print("Tour ",sample," complete, total battles=",battles," stars=",total_stars," seals=",g.profile.seals)
		g.sound.stop()
		await create_timer(.12).timeout
		g.queue_free()
		await process_frame
	record.close()
	expect(hosts.size()==9 and fields.size()==32,"Missing live encounter "+str(hosts))
	print("Campaign wins=",victories," battles=",battles," bosses=",hosts.size()," fields=",fields.size()," duration=",fastest,"..",slowest," checks=",checks," errors=",problems)
	quit(int(problems>0))
