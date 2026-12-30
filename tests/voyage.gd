extends "res://tests/company.gd"
## Branching campaign, ordered stage gates, cross-route ranks and replay.
const PLAN:="01031501430121"
const RANKS:=[4,4,3,3,2,2,2,2,1,1]

func run():
	await enter()
	await press("map")
	await press("tier_3")
	expect(g.profile.tier==0 and g.profile.stage==0 and g.scenery==0,"Unqualified voyage")
	await leave()
	var p=Profile.new(base)
	for i in 8: p.stars[i]=2
	p.levels=R.ranks(RANKS)
	p.song=false
	p.sounds=false
	p.seals=8
	expect(p.save(),"Could not load expedition credit")
	await enter()
	await press("map")
	await press("tier_3")
	expect(g.scenery==8 and g.profile.stage==0 and g.profile.tier==3,"Missing first landing")
	await press("stage_2")
	expect(g.profile.stage==0,"Skipped a port")
	g.ttl=0
	g.world_time=3.41
	await record("voyage-map")
	await press("start")
	for stage in 8:
		expect(g.profile.stage==stage and g.scenery==8+stage and g.screen=="fight","Route index lost")
		g._begin(3)
		var idx:=0
		var prior: int=g.profile.unlocked()
		var checked:=false
		while g.sim.result==0 and g.ticks<14400:
			if g.ticks%18==0:
				var k:=int(PLAN[idx%PLAN.length()])
				if g.sim.can_summon(k):
					key(KEY_1+k)
					idx+=1
			g._tick()
			g.t+=DT
			if g.ticks in [485,1050,1480]:
				await record("coast-%d-%d"%[stage,g.ticks])
			if g.ticks==807 and stage in [1,5,7]:
				await press("pause")
				var previous=state()
				await leave()
				await enter()
				expect(g.profile.stage==stage and g.scenery==stage+8 and g.screen=="pause" and previous==state(),"Voyage replay changed")
				await press("resume")
				checked=true
			if g.ticks%180==0: await process_frame
		print("Island ",stage+1," win=",g.sim.result," seconds=",snappedf(g.sim.elapsed,.1)," troops=",idx)
		if g.sim.result!=1:
			expect(false,"Voyage stopped")
			await leave()
			quit(1)
			return
		if stage in [1,5,7]: expect(checked,"Replay not exercised")
		expect(g.profile.stars[stage+24]>0 and g.profile.cleared(1)==0 and g.profile.completed()==9+stage,"Branch changed original campaign")
		expect(g.reward.new_unit==(prior if prior<R.COUNT else -1),"Wrong island unlock")
		while g.screen=="fight": g._tick()
		g.t+=1.
		await draw()
		if stage==7:
			await record("voyage-win")
			await press("rail")
			expect(g.profile.tier==4 and g.screen=="map" and g.profile.stage==0,"Missed railway connection")
			await press("tier_3")
			break
		expect(g.ui.targets.has("next"),"Next island missing")
		if stage in [1,3,5]:
			await press("camp")
			while g.selected>=R.PAGE: await press("backpage")
			var k: int=[0,1,0,3,0,5][stage]
			await press("pick_"+str(k))
			await press("buy")
			await press("map")
			await press("start")
		else: await press("next")
	await leave()
	await enter()
	expect(g.profile.cleared(3)==8 and g.profile.cleared(0)==8 and g.profile.cleared(2)==0,"Cross route completion failed")
	await press("map")
	await record("voyage-end")
	await press("tier_1")
	expect(g.scenery==0 and g.profile.stage==0,"Return to elite")
	var expected: String=g.ui.map_reward()
	if g.profile.unlocked()<R.COUNT:
		expect(expected.contains(R.NAMES[g.profile.unlocked()]),"Cross-route reward preview")
	else: expect(expected.contains("勋章"),"Merit offer")
	await press("tier_3")
	await press("stage_2")
	expect(g.scenery==10 and g.ui.map_reward().contains("最快"),"Record lost")
	await leave()
	print("Voyage checks=",checks," errors=",errors)
	quit(int(errors>0))
