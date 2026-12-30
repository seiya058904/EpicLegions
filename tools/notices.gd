extends SceneTree

func _initialize():
	var engine = FileAccess.open("res://licenses/Godot-LICENSE.txt",FileAccess.WRITE)
	engine.store_string(Engine.get_license_text())
	var other = FileAccess.open("res://licenses/Godot-THIRDPARTY.txt",FileAccess.WRITE)
	for component in Engine.get_copyright_info():
		other.store_line(component.name)
		for part in component.parts:
			other.store_line("Files: " + ", ".join(part.files))
			other.store_line("License: " + part.license)
			for item in part.copyright:
				other.store_line("Copyright " + item)
		other.store_line("")
	var details = Engine.get_license_info()
	for label in details:
		other.store_line(label + "\n" + details[label] + "\n")
	quit()
