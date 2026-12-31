extends "res://tests/company.gd"
## All stems are under res://build/. Real player files are never test inputs.
func write_slot(path: String,bytes: PackedByteArray):
	var f:=FileAccess.open(path,FileAccess.WRITE)
	f.store_buffer(bytes)
	f.close()

func run():
	var older:=base+"first-"
	var prior:=base+"second-"
	var target:=base+"third-"
	var first=Profile.new(older)
	first.seals=31
	expect(first.save(),"Seed older generation")
	var old=Profile.new(prior)
	old.stars.fill(3)
	old.best.fill(79)
	old.levels.fill(4)
	old.squad=[47,39,1,8,14,12]
	old.tier=5
	old.stage=7
	old.seals=194
	expect(old.save(),"Seed v2")
	old.resume={"tick":24,"seed":3,"page":8,"return_page":1,"rules":3,"input":[0,1]}
	expect(old.save(),"Suspend v2")
	for n in 2:
		var path:=prior+str(n)+".sav"
		var schema: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(path))
		schema.version=6
		write_slot(path,JSON.stringify(schema).to_utf8_buffer())
	var good:=FileAccess.get_file_as_bytes(prior+"0.sav")
	var earlier:=FileAccess.get_file_as_bytes(prior+"1.sav")
	var p=Profile.new(target,[prior,older])
	expect(p.migrated and p.generation==2 and p.squad==old.squad and p.seals==194 and p.stars==old.stars,"v2 priority")
	expect(p.save(),"Migrate")
	g=Game.instantiate()
	g.test_mode=true
	g.save_path=target
	root.add_child(g)
	g.set_process(false)
	expect(g.screen=="pause" and g.ticks==24 and g.orders==[0,1] and g.page==8 and g.last_company==1,"Replay v2 campaign")
	g.activate("resume")
	g._tick()
	g.activate("pause")
	var restored=Profile.new(target,[prior,older])
	expect(restored.goal()==83 and restored.resume.old_clock,"Lost the previous time limit on second pause")
	expect(restored.generation==4 and not restored.migrated and restored.resume.tick==25,"Rotate resume")
	expect(FileAccess.get_file_as_bytes(prior+"0.sav")==good and FileAccess.get_file_as_bytes(prior+"1.sav")==earlier,"Prior profile changed")
	expect(not p.save() and p.conflict and p.failed,"Stale writer replaced profile")
	expect(Profile.new(target).resume.tick==25,"Stale write changed progress")
	var truncated:=good.slice(0,43)
	write_slot(target+"0.sav",truncated)
	var back=Profile.new(target,[prior,older])
	expect(back.generation==3 and back.recovered and not back.migrated and back.save(),"Rollback to v3")
	expect(FileAccess.get_file_as_bytes(target+"recovery-0-00.bak")==truncated,"Recovery bytes differ")
	write_slot(target+"0.sav",truncated)
	write_slot(target+"1.sav",PackedByteArray())
	back=Profile.new(target,[prior,older])
	expect(back.generation==2 and back.recovered and back.migrated and back.save(),"Both invalid")
	expect(FileAccess.file_exists(target+"recovery-1-00.bak"),"Empty input overwritten")
	var later: Dictionary=JSON.parse_string(good.get_string_from_utf8())
	later.version=999
	var future:=JSON.stringify(later).to_utf8_buffer()
	write_slot(target+"0.sav",future)
	back=Profile.new(target)
	expect(not back.save() and back.conflict and FileAccess.get_file_as_bytes(target+"0.sav")==future,"Future record overwritten")
	var opposite:=base+"opposite-"
	write_slot(opposite+"1.sav",good)
	back=Profile.new(opposite)
	expect(back.save() and FileAccess.get_file_as_bytes(opposite+"1.sav")==good and Profile.new(opposite).generation==3,"Restored odd slot not protected")
	var alt:=base+"last-"
	var stale=Profile.new(alt)
	var current=Profile.new(alt)
	current.seals=6
	expect(current.save(),"First writer")
	stale.seals=60
	expect(not stale.buy(0) and stale.levels[0]==1 and stale.seals==60 and Profile.new(alt).seals==6,"Refused purchase not rolled back")
	write_slot(prior+"0.sav",truncated)
	write_slot(prior+"1.sav",truncated)
	back=Profile.new(base+"chain-",[prior,older])
	expect(back.seals==31 and back.save(),"Oldest fallback")
	for i in 100:
		back.seals+=1
		expect(back.save() and Profile.new(back.base).seals==back.seals,"Repeated rotation "+str(i))
	# Let the mixer receive the queued starts before testing shutdown.
	await create_timer(.12).timeout
	g._exit_game()
	expect(g.exit_warning>g.t and g.profile.failed and g.screen=="pause","Silent exit on write conflict")
	await leave()
	print("Recovery checks=",checks," errors=",errors)
	quit(int(errors>0))
