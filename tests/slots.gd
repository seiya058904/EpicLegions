extends RefCounted
## Windows may recycle a process ID during a single test suite. Pick an unused
## pair before the scene opens either slot, including in extracted source builds.
static func fresh(label: String) -> String:
	var stem:="res://build/%s-%d-%d-"%[label,OS.get_process_id(),int(Time.get_unix_time_from_system()*1000)]
	var prefix:=stem
	var n:=0
	while FileAccess.file_exists(prefix+"0.sav") or FileAccess.file_exists(prefix+"1.sav"):
		n+=1
		prefix=stem+str(n)+"-"
	return prefix
