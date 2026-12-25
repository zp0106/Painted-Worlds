extends Control
signal choose(id:String)
signal inspect(id:String)
signal open_requested
signal close_requested
signal journal_requested
signal combine_requested
const P=preload("res://ui/palette.gd")
const SIZE=Vector2(60,56)
const DRAWER=Vector2(720,390)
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
func _row(parent:Control,list:Array,y:float,archived:bool):
	if list.is_empty():
		P.label(parent,"暂无",Vector2(24,y+17),Vector2(650,36),22);return
	# Reuse the same cards within a horizontal scroller when more than four items.
	if list.size()>5:
		var scroll=ScrollContainer.new();scroll.position=Vector2(22,y);scroll.size=Vector2(676,108 if not archived else 78);scroll.vertical_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED;parent.add_child(scroll)
		var content=Control.new();content.custom_minimum_size=Vector2(list.size()*170,102 if not archived else 65);scroll.add_child(content)
		parent=content;y=0
	for i in list.size():
		var id:String=list[i]
		var compact:=list.size()==5
		var width:=130.0 if compact else 150.0
		var x=(0 if parent.get_parent() is ScrollContainer else 22)+i*(135 if compact else 170)
		var b=P.button(parent,"",Vector2(x,y),Vector2(width,65))
		if id==selected:b.add_theme_stylebox_override("normal",P.style(Color("#4c4b3be9"),P.GOLD,7,2))
		P.texture(b,item_icon(id),Vector2(6,5),Vector2(48 if compact else 63,53))
		var label=P.label(b,data[id].name,Vector2(54 if compact else 69,0),Vector2(width-(57 if compact else 71),63),19)
		label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		b.pressed.connect(func():
			if archived:inspect.emit(id)
			else:choose.emit(id))
		if not archived:
			P.button(parent,"查看",Vector2(x,y+70),Vector2(width,32),19).pressed.connect(func():inspect.emit(id))
func populate(parent:Control,viewport:Vector2):
	var at=(viewport-DRAWER)/2
	var panel=P.panel(parent,at,DRAWER,Color("#1b2934"),P.GOLD)
	P.label(panel,"道具栏",Vector2(20,7),Vector2(250,36),27,P.GOLD)
	P.button(panel,"组合道具",Vector2(275,7),Vector2(205,42),22).pressed.connect(func():combine_requested.emit())
	P.button(panel,"线索笔记",Vector2(520,7),Vector2(175,42),22).pressed.connect(func():journal_requested.emit())
	P.label(panel,"当前道具",Vector2(22,53),Vector2(650,30),23,P.GOLD)
	_row(panel,items,88,false)
	P.label(panel,"已完成的线索 · 仅回看",Vector2(22,206),Vector2(650,30),23,P.GOLD)
	_row(panel,retired,242,true)
	if not selected.is_empty():
		P.button(panel,"取消选中",Vector2(342,333),Vector2(165,42)).pressed.connect(func():choose.emit(selected))
	P.button(panel,"返回场景",Vector2(525,333),Vector2(171,42)).pressed.connect(func():close_requested.emit())
