extends SceneTree
## Independent inverse of the packing pass. Restore the full original cell
## with its anchor and compare both colour and silhouette, for both armies.
const A=preload("res://game/actors.gd")
const BANKS=["legions","auxiliaries","tide","amber","grove","steam","sky","revel","guardians"]
var images:={}
var faults:=0
var checks:=0
var actor:=A.new()

func read(name: String) -> Image:
	if not images.has(name):
		var raw:=Image.new()
		if raw.load_png_from_buffer(FileAccess.get_file_as_bytes("res://art/units/"+name+".png"))!=OK:
			push_error("Missing sheet "+name)
			faults+=1
			return null
		raw.convert(Image.FORMAT_RGBA8)
		images[name]=raw
	return images[name]

func _initialize():
	for k in 58:
		var bank:=k/6 if k<48 else (1 if k==48 else 8)
		var local:=k%6 if k<48 else (6 if k==48 else k-49)
		var h:=32 if k<5 else 52
		var raw:=read(BANKS[bank])
		var page:=read(actor._sheet(k).resource_path.get_file().get_basename())
		if not raw or not page:
			quit(1)
			return
		for team in 2:
			var side:=1 if team==0 else -1
			for f in (68 if k==1 else 48):
				var rect:=Rect2i(f%16*64,(k*192 if k<6 else local*312)+(f/16+team*3)*h,64,h)
				if f>=48:
					var j:=f-48+20*team
					rect.position=Vector2i(j%16*64,1272+(j/16)*32)
				var packed:=Rect2i(actor._cell(k,side,f))
				var offset:=Vector2i(32+actor._offset(k,side,f),0)
				for channel in 2:
					var back:=Image.create(64,h,false,Image.FORMAT_RGBA8)
					back.blit_rect(page,packed,offset)
					var ref:=raw.get_region(rect)
					# Invisible RGB may differ in trimmed margins.
					if back.get_used_rect()!=ref.get_used_rect() or ref.get_region(ref.get_used_rect()).get_data()!=back.get_region(back.get_used_rect()).get_data():
						faults+=1
						if faults<4: push_error("Wrong pixel or anchor %s"%str([k,side,f,channel]))
					rect.position.x+=1024
					packed.position.x+=2048
					checks+=1
	for j in 9:
		var raw:=read(BANKS[j])
		var bank:=read("muster0")
		if raw.get_region(Rect2i(0,raw.get_height()-20,1024,20)).get_data()!=bank.get_region(Rect2i(j%2*1024,A.Cells.BASE+(j/2)*20,1024,20)).get_data(): faults+=1
		checks+=1
	print("Packing checks=",checks," errors=",faults)
	quit(1 if faults else 0)
