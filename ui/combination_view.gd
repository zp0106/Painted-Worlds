extends Control
## Neutral two-slot workbench. Recipe data is never inspected by the UI.
signal done
signal changed
signal combined(item:String)
const P=preload("res://ui/palette.gd")
const DIM=Vector2(720,430)
var model
var picked:Array=[]
var root_panel:Control
var message:=""
var locked:=false
var outcome:Dictionary={}
func setup(state,viewport:Vector2):
	model=state;size=viewport;mouse_filter=Control.MOUSE_FILTER_IGNORE
	_render()
func _tex(id:String)->Texture2D:
	var path="res://assets/items/"+id+".svg"
	return load(path) if ResourceLoader.exists(path) else null
func _render():
	for child in get_children():remove_child(child);child.queue_free()
	root_panel=P.panel(self,(size-DIM)/2,DIM,Color("#1d2c36"),P.GOLD)
	P.label(root_panel,"组合道具",Vector2(20,9),Vector2(250,37),28,P.GOLD)
	P.label(root_panel,"自行选择两件物品",Vector2(250,10),Vector2(445,35),22)
	var strip=ScrollContainer.new();strip.position=Vector2(20,60);strip.size=Vector2(680,82);strip.vertical_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED;root_panel.add_child(strip)
	var row=HBoxContainer.new();row.add_theme_constant_override("separation",12);strip.add_child(row)
	var compact:bool=model.inventory.size()==5
	for obj in model.inventory:
		var id:String=obj
		var b=Button.new();b.custom_minimum_size=Vector2(124 if compact else 152,68);b.add_theme_stylebox_override("normal",P.style(Color("#4c4b3be9") if picked.has(id) else Color("#192835ed"),P.GOLD if picked.has(id) else Color("#9e8052"),8,2 if picked.has(id) else 1));row.add_child(b)
		P.texture(b,_tex(id),Vector2(5,5),Vector2(48 if compact else 62,56))
		var label=P.label(b,model.data.items[id].name,Vector2(53 if compact else 72,3),Vector2(69 if compact else 77,60),19);label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		b.pressed.connect(_pick.bind(id))
	if outcome.get("ok",false):
		var reveal:String=outcome.get("reveal_item","")
		var gain:Array=outcome.get("gain",[])
		var image_id=reveal if not reveal.is_empty() else (str(gain[0]) if not gain.is_empty() else "")
		if not reveal.is_empty():
			var view:Dictionary=model.data.items[reveal].get("reveal",{})
			image_id=view.get("art",reveal)
		if not image_id.is_empty():P.texture(root_panel,_tex(image_id),Vector2(190,150),Vector2(340,175))
		var l=P.label(root_panel,outcome.text,Vector2(30,326),Vector2(660,44),23,P.GOLD);l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		P.button(root_panel,"继续组合",Vector2(22,379),Vector2(170,42)).pressed.connect(func():outcome={};picked.clear();message="";_render())
	else:
		for i in 2:
			var x=120+i*320
			P.panel(root_panel,Vector2(x,154),Vector2(160,125),Color("#13212b"),Color("#907858"),10)
			if picked.size()>i:
				P.texture(root_panel,_tex(picked[i]),Vector2(x+14,155),Vector2(132,102))
				var l=P.label(root_panel,model.data.items[picked[i]].name,Vector2(x,245),Vector2(160,32),20);l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
			else:
				var l=P.label(root_panel,"选择物品",Vector2(x,188),Vector2(160,40),20);l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		var plus=P.label(root_panel,"+",Vector2(327,182),Vector2(66,62),42,P.GOLD);plus.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		var note=P.label(root_panel,message,Vector2(25,279),Vector2(670,42),22);note.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		var button=P.button(root_panel,"组合",Vector2(270,326),Vector2(180,48),24);button.disabled=picked.size()!=2;button.pressed.connect(_combine)
	P.button(root_panel,"返回背包",Vector2(530,379),Vector2(170,42)).pressed.connect(func():if not locked:done.emit())
func _pick(id:String):
	if locked:return
	if not outcome.is_empty():outcome={};picked.clear()
	if picked.has(id):picked.erase(id)
	elif picked.size()<2:picked.append(id)
	else:picked[1]=id
	message="";_render()
func _combine():
	if locked or picked.size()!=2:return
	var result:Dictionary=model.combine_pair(picked[0],picked[1])
	if not result.ok:
		message=result.text;_render();return
	locked=true;changed.emit()
	var a=P.texture(root_panel,_tex(picked[0]),Vector2(120,154),Vector2(160,125))
	var b=P.texture(root_panel,_tex(picked[1]),Vector2(440,154),Vector2(160,125))
	var tw=create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE)
	tw.tween_property(a,"position",Vector2(280,155),.4);tw.tween_property(b,"position",Vector2(280,155),.4)
	await tw.finished
	tw=create_tween().set_parallel(true)
	tw.tween_property(a,"modulate:a",0.0,.22);tw.tween_property(b,"modulate:a",0.0,.22)
	await tw.finished
	combined.emit(str(picked[0]));outcome=result;picked.clear();locked=false;_render()
