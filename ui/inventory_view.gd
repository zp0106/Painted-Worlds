extends Control
signal choose(id:String)
signal inspect(id:String)
const P=preload("res://ui/palette.gd")
var expanded:=false
var items:Array=[]
var selected:=""
var data:Dictionary={}
func item_icon(id:String)->Texture2D:
	return load("res://assets/items/"+id+".svg")
func sync(inventory:Array,active:String,item_data:Dictionary,edge:Vector2):
	items=inventory;selected=active;data=item_data
	position=edge
	_rebuild()
func _rebuild():
	for c in get_children(): remove_child(c);c.queue_free()
	var bag=P.button(self,"",Vector2.ZERO,Vector2(72,65))
	P.texture(bag,item_icon("bag"),Vector2(8,4),Vector2(56,56))
	bag.tooltip_text="道具栏";bag.pressed.connect(func():expanded=not expanded;_rebuild())
	if expanded:
		P.panel(self,Vector2(80,-2),Vector2(84*items.size()+10,69),Color("#15212aeb"))
		for i in items.size():
			var id:String=items[i]
			var b=P.button(self,"",Vector2(85+i*84,1),Vector2(76,63))
			P.texture(b,item_icon(id),Vector2(3,2),Vector2(70,55))
			b.tooltip_text=data[id].name
			b.pressed.connect(func():
				expanded=false;choose.emit(id))
	elif not selected.is_empty():
		var b=P.button(self,"",Vector2(80,0),Vector2(80,65))
		b.add_theme_stylebox_override("normal",P.style(Color("#4c4b3be9"),P.GOLD,8,2))
		P.texture(b,item_icon(selected),Vector2(3,1),Vector2(74,60))
		b.tooltip_text="查看所选道具";b.pressed.connect(func():inspect.emit(selected))
