extends Control
## Reusable visual inspection of front/back, zoom and tool overlays.
signal done
signal changed
signal combined(tool:String)
const P=preload("res://ui/palette.gd")
var model
var item_id:=""
var side:="front"
var zoomed:=false
var panel_root:Control
var image:TextureRect
var flipping:=false
var feedback:=""
func setup(state,id:String,viewport:Vector2):
	model=state;item_id=id;size=viewport;mouse_filter=Control.MOUSE_FILTER_IGNORE
	model.inspect_item(id,side)
	_render()
func _render():
	for c in get_children():remove_child(c);c.queue_free()
	var info:Dictionary=model.data.items[item_id]
	var combo:Dictionary=info.get("combination",{})
	var revealed:bool=side=="back" and not combo.is_empty() and model.flags.has(combo.get("flag",""))
	var dim=Vector2(660,470)
	var at=(size-dim)/2
	panel_root=P.panel(self,at,dim,Color("#1d2a33"),P.GOLD)
	var title=P.label(panel_root,info.name+" · "+("正面" if side=="front" else "背面"),Vector2(20,6),Vector2(620,38),29,P.GOLD)
	title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	var face:String=item_id if side=="front" else info.get("back",item_id)
	if revealed:face=combo.art
	var image_size=Vector2(425,278) if zoomed else Vector2(330,225)
	image=P.texture(panel_root,load("res://assets/items/"+face+".svg"),Vector2((660-image_size.x)/2,47+(258-image_size.y)/2),image_size)
	image.pivot_offset=image_size/2
	var desc:String=info.description if side=="front" else info.get("back_description",info.description)
	if revealed:desc=combo.description
	elif not feedback.is_empty():desc=feedback
	elif not combo.is_empty() and model.selected==combo.tool:desc+="\n已选"+str(model.data.items[combo.tool].name)+"，点击物件进行对照。"
	var l=P.label(panel_root,desc,Vector2(28,311),Vector2(604,62),22)
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	P.button(panel_root,"翻面",Vector2(24,394),Vector2(136,54),23).pressed.connect(_flip)
	P.button(panel_root,"缩小" if zoomed else "放大",Vector2(174,394),Vector2(136,54),23).pressed.connect(func():zoomed=not zoomed;_render())
	if not combo.is_empty() and model.has_item(item_id) and model.has_item(combo.tool) and not revealed:
		var chosen:bool=model.selected==combo.tool
		var b=P.button(panel_root,"对照" if chosen else "选用",Vector2(324,394),Vector2(136,54),23)
		P.texture(b,load("res://assets/items/"+combo.tool+".svg"),Vector2(3,5),Vector2(45,44))
		b.pressed.connect(func():
			if model.selected==combo.tool:_combine()
			else:
				model.select(combo.tool);feedback="";changed.emit();_render())
		if chosen:
			var target=P.button(panel_root,"",image.position,image.size)
			var clear_style=P.style(Color(0,0,0,0),Color(0,0,0,0),0,0)
			target.add_theme_stylebox_override("normal",clear_style)
			target.add_theme_stylebox_override("hover",P.style(Color(.3,.7,.8,.055),Color(.65,.8,.82,.35),5,1))
			target.add_theme_stylebox_override("pressed",P.style(Color(.3,.7,.8,.1),Color(.65,.8,.82,.5),5,1))
			target.tooltip_text="使用所选道具";target.pressed.connect(_combine)
	P.button(panel_root,"返回",Vector2(490,394),Vector2(145,54),23).pressed.connect(func():done.emit())
func _flip():
	if flipping:return
	flipping=true
	var tw=create_tween();tw.tween_property(image,"scale:x",.05,.15);await tw.finished
	side="back" if side=="front" else "front";feedback="";model.inspect_item(item_id,side);changed.emit();_render()
	image.scale.x=.05
	tw=create_tween();tw.tween_property(image,"scale:x",1.0,.18);await tw.finished
	flipping=false
func _combine():
	if flipping:return
	var combo:Dictionary=model.data.items[item_id].get("combination",{})
	var result:Dictionary=model.combine_items(item_id,combo.get("tool",""),side)
	if not result.ok:
		feedback=result.text;_render();return
	flipping=true
	var glass=P.texture(panel_root,load("res://assets/items/"+combo.tool+".svg"),Vector2(344,325),Vector2(210,158))
	glass.modulate.a=.83
	var tw=create_tween().set_trans(Tween.TRANS_SINE)
	tw.tween_property(glass,"position",Vector2(215,98),.38)
	tw.tween_property(glass,"modulate:a",0.0,.43)
	await tw.finished
	glass.queue_free();feedback="";changed.emit();combined.emit(combo.tool);_render();flipping=false
