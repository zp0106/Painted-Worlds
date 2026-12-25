extends Control
## Shared narrative bridge: darken previous view, show the route, reveal new view.
signal advance
const P=preload("res://ui/palette.gd")
var advanced:=false
func begin(viewport:Vector2,text:String,route_art:String=""):
	size=viewport;mouse_filter=Control.MOUSE_FILTER_STOP
	var shade=ColorRect.new();shade.color=Color("#121d27");shade.size=viewport;shade.mouse_filter=Control.MOUSE_FILTER_STOP;add_child(shade)
	if not route_art.is_empty() and ResourceLoader.exists("res://art/"+route_art):
		var tex=P.texture(self,load("res://art/"+route_art),Vector2.ZERO,viewport)
		tex.modulate=Color(.85,.88,.90,.30)
	var l=P.label(self,text,Vector2((viewport.x-740)/2,viewport.y*.34),Vector2(740,125),28,P.PALE)
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER;l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	var b=P.button(self,"继续",Vector2((viewport.x-150)/2,viewport.y*.67),Vector2(150,45),22)
	modulate.a=0.0
	var tw=create_tween().set_trans(Tween.TRANS_SINE);tw.tween_property(self,"modulate:a",1.0,.28);await tw.finished
	b.pressed.connect(_proceed)
	var timer=Timer.new();timer.one_shot=true;add_child(timer);timer.timeout.connect(_proceed);timer.start(clampf(text.length()*.10,2.2,4.0))
	await advance
	timer.stop();timer.queue_free()
func _proceed():
	if advanced:return
	advanced=true;advance.emit()
func finish():
	var tw=create_tween().set_trans(Tween.TRANS_SINE);tw.tween_property(self,"modulate:a",0.0,.32);await tw.finished
	queue_free()
