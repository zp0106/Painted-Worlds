extends Control
signal choose(id:String)
signal inspect(id:String)
signal open_requested
signal close_requested
signal journal_requested
signal combine_requested
const P=preload("res://ui/palette.gd")
const SIZE=Vector2(60,56)
const DRAWER=Vector2(820,490)
const Pages=preload("res://ui/item_pages.gd")
var page:=0
var archive_mode:=false
var drawer:Control
var items:Array=[]
var retired:Array=[]
var selected:=""
var data:Dictionary={}
func item_icon(id:String)->Texture2D:
	return load("res://assets/items/"+id+".svg")
func sync(inventory:Array,active:String,item_data:Dictionary,edge:Vector2,archived:Array=[]):
	items=inventory.duplicate();retired=archived.filter(func(id):return item_data.get(id,{}).get("archive_visible",false));selected=active;data=item_data
	position=edge
	_rebuild()
func _rebuild():
	for c in get_children():remove_child(c);c.queue_free()
	var bag=P.button(self,"",Vector2.ZERO,SIZE)
	if selected.is_empty():
		P.texture(bag,item_icon("bag"),Vector2(6,4),Vector2(48,48))
	else:
		bag.add_theme_stylebox_override("normal",P.style(Color("#4c4b3be9"),P.GOLD,8,2))
		P.texture(bag,item_icon(selected),Vector2(5,3),Vector2(50,43))
		P.texture(bag,item_icon("bag"),Vector2(37,34),Vector2(20,20))
	bag.tooltip_text="打开道具栏"
	bag.pressed.connect(func():open_requested.emit())
func populate(parent:Control,viewport:Vector2):
	archive_mode=false
	page=clampi(page,0,Pages.count(items)-1)
	var at=(viewport-DRAWER)/2
	drawer=P.panel(parent,at,DRAWER,Color("#1b2934"),P.GOLD)
	_render_drawer()
func _change_page(value:int):
	page=clampi(value,0,Pages.count(retired if archive_mode else items)-1);_render_drawer()
func _tab(archived:bool):
	archive_mode=archived;page=0;_render_drawer()
func _render_drawer():
	if not is_instance_valid(drawer):return
	for c in drawer.get_children():drawer.remove_child(c);c.queue_free()
	P.label(drawer,"道具栏",Vector2(20,7),Vector2(190,44),27,P.GOLD)
	P.button(drawer,"组合道具",Vector2(388,9),Vector2(190,42),22).pressed.connect(func():combine_requested.emit())
	P.button(drawer,"线索笔记",Vector2(606,9),Vector2(190,42),22).pressed.connect(func():journal_requested.emit())
	var current=P.button(drawer,"当前道具 "+str(items.size()),Vector2(20,64),Vector2(245,42),20)
	var old=P.button(drawer,"已完成线索 "+str(retired.size()),Vector2(282,64),Vector2(245,42),20)
	(current if not archive_mode else old).add_theme_stylebox_override("normal",P.style(Color("#465249"),P.GOLD,6,2))
	current.pressed.connect(_tab.bind(false));old.pressed.connect(_tab.bind(true))
	var values=retired if archive_mode else items
	page=clampi(page,0,Pages.count(values)-1)
	var shown=Pages.slice_page(values,page)
	if shown.is_empty():P.label(drawer,"暂无",Vector2(24,143),Vector2(600,44),22)
	for i in shown.size():
		var id:String=shown[i]
		var at=Vector2(20+(i%4)*197,122+floori(float(i)/4)*115)
		var b=P.button(drawer,"",at,Vector2(186,72));b.name="item_"+id
		if id==selected:b.add_theme_stylebox_override("normal",P.style(Color("#4c4b3be9"),P.GOLD,7,2))
		P.texture(b,item_icon(id),Vector2(7,7),Vector2(57,56))
		var l=P.label(b,data[id].name,Vector2(68,1),Vector2(111,70),19);l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		b.pressed.connect(func():
			if archive_mode:inspect.emit(id)
			else:choose.emit(id))
		if not archive_mode:
			P.button(drawer,"查看",at+Vector2(0,77),Vector2(186,34),19).pressed.connect(func():inspect.emit(id))
	Pages.controls(drawer,values,page,Vector2(260,362),_change_page)
	if not selected.is_empty():
		P.button(drawer,"取消选中",Vector2(385,432),Vector2(190,42),19).pressed.connect(func():choose.emit(selected))
	P.button(drawer,"返回场景",Vector2(605,432),Vector2(190,42)).pressed.connect(func():close_requested.emit())
