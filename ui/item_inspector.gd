extends Control
## Pure visual inspection: no recipe suggestions or combination controls.
signal done
signal changed
const P=preload("res://ui/palette.gd")
var model
var item_id:=""
var side:="front"
var zoomed:=false
var panel_root:Control
var image:TextureRect
var flipping:=false
func setup(state,id:String,viewport:Vector2):
	model=state;item_id=id;size=viewport;mouse_filter=Control.MOUSE_FILTER_IGNORE
	model.inspect_item(id,side)
	_render()
func _render():
	for c in get_children():remove_child(c);c.queue_free()
	var info:Dictionary=model.data.items[item_id]
	var reveal:Dictionary=info.get("reveal",{})
	var revealed:bool=not reveal.is_empty() and side==reveal.get("side","back") and model.flags.has(reveal.get("flag",""))
	var dim=Vector2(660,470)
	var at=(size-dim)/2
	panel_root=P.panel(self,at,dim,Color("#1d2a33"),P.GOLD)
	var title=P.label(panel_root,info.name+" · "+("正面" if side=="front" else "背面"),Vector2(20,6),Vector2(620,38),29,P.GOLD)
	title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	var face:String=item_id if side=="front" else info.get("back",item_id)
	if revealed:face=reveal.art
	var image_size=Vector2(425,278) if zoomed else Vector2(330,225)
	image=P.texture(panel_root,load("res://assets/items/"+face+".svg"),Vector2((660-image_size.x)/2,47+(258-image_size.y)/2),image_size)
	image.pivot_offset=image_size/2
	var desc:String=info.description if side=="front" else info.get("back_description",info.description)
	if revealed:desc=reveal.description
	var l=P.label(panel_root,desc,Vector2(28,311),Vector2(604,62),22)
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	P.button(panel_root,"翻面",Vector2(24,394),Vector2(136,54),23).pressed.connect(_flip)
	P.button(panel_root,"缩小" if zoomed else "放大",Vector2(174,394),Vector2(136,54),23).pressed.connect(func():zoomed=not zoomed;_render())
	P.button(panel_root,"返回",Vector2(490,394),Vector2(145,54),23).pressed.connect(func():done.emit())
func _flip():
	if flipping:return
	flipping=true
	var tw=create_tween();tw.tween_property(image,"scale:x",.05,.15);await tw.finished
	side="back" if side=="front" else "front";model.inspect_item(item_id,side);changed.emit();_render()
	image.scale.x=.05
	tw=create_tween();tw.tween_property(image,"scale:x",1.0,.18);await tw.finished
	flipping=false
