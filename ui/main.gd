extends Control
const State = preload("res://core/story_state.gd")
const SaveStore = preload("res://core/save_store.gd")
const ART_POS := Vector2(20,76)
const ART_SIZE := Vector2(920,515)
const ART_SCALE := Vector2(0.92,0.92)
const GOLD := Color("#e9c58a")
const PALE := Color("#e5e1d4")
var state = State.new()
var art: TextureRect
var hotspots: Control
var state_marks: Control
var inv: GridContainer
var title_label: Label
var progress_label: Label
var story_text: Label
var detail_text: Label
var hint_button: Button
var end_panel: Panel
var hints := false
func style(fill: Color, border: Color, radius := 7, width := 1) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fill
	s.border_color = border
	s.set_border_width_all(width)
	s.set_corner_radius_all(radius)
	return s
func label(parent: Node, value: String, pos: Vector2, dim: Vector2, fontsize := 22, color := PALE) -> Label:
	var n := Label.new()
	n.text = value
	n.position = pos
	n.size = dim
	n.add_theme_font_size_override("font_size",fontsize)
	n.add_theme_color_override("font_color",color)
	n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(n)
	return n
func panel(parent: Node,pos:Vector2,dim:Vector2,color:Color,border:= Color("#53616b"),radius:=7) -> Panel:
	var n := Panel.new()
	n.position=pos
	n.size=dim
	n.add_theme_stylebox_override("panel",style(color,border,radius))
	n.mouse_filter=Control.MOUSE_FILTER_IGNORE
	parent.add_child(n)
	return n
func button(parent: Node, value: String, pos:Vector2,dim:Vector2,fs:=20) -> Button:
	var n := Button.new()
	n.text=value
	n.position=pos
	n.size=dim
	n.add_theme_font_size_override("font_size",fs)
	n.add_theme_color_override("font_color",GOLD)
	n.add_theme_stylebox_override("normal",style(Color("#182b3e"),Color("#776544")))
	n.add_theme_stylebox_override("hover",style(Color("#304860"),GOLD))
	n.add_theme_stylebox_override("pressed",style(Color("#475369"),GOLD))
	n.add_theme_stylebox_override("focus",style(Color(0,0,0,0),GOLD,7,2))
	parent.add_child(n)
	return n
func _ready():
	var t := Theme.new()
	t.default_font = load("res://font/NotoSerifSC_subset.otf")
	t.default_font_size = 20
	theme = t
	state.setup("res://content/mvp.json")
	SaveStore.load_into(state)
	var bg := ColorRect.new()
	bg.color = Color("#101b2a")
	bg.size = Vector2(1280,640)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	title_label = label(self,"",Vector2(20,13),Vector2(860,43),29,GOLD)
	progress_label = label(self,"",Vector2(960,20),Vector2(300,34),17)
	progress_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	var reset_btn := button(self,"重来",Vector2(1111,313),Vector2(148,46),21)
	reset_btn.pressed.connect(_confirm_reset)
	hint_button = button(self,"提示",Vector2(960,313),Vector2(144,46),21)
	hint_button.pressed.connect(_hint)
	panel(self,ART_POS-Vector2(4,4),ART_SIZE+Vector2(8,8),Color("#182738"),Color("#aa8750"),3)
	art = TextureRect.new()
	art.position=ART_POS
	art.size=ART_SIZE
	art.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode=TextureRect.STRETCH_SCALE
	art.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(art)
	state_marks=Control.new();state_marks.position=ART_POS;state_marks.size=Vector2(1000,560);state_marks.scale=ART_SCALE;state_marks.mouse_filter=Control.MOUSE_FILTER_IGNORE;add_child(state_marks)
	hotspots=Control.new();hotspots.position=ART_POS;hotspots.size=Vector2(1000,560);hotspots.scale=ART_SCALE;hotspots.mouse_filter=Control.MOUSE_FILTER_IGNORE;add_child(hotspots)
	panel(self,Vector2(960,76),Vector2(299,227),Color("#162638"),Color("#3f5265"))
	story_text=label(self,"",Vector2(973,88),Vector2(273,201),23)
	story_text.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	story_text.vertical_alignment=VERTICAL_ALIGNMENT_TOP
	detail_text=label(self,"",Vector2(967,492),Vector2(284,119),20,Color("#8cabc0"))
	detail_text.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	inv=GridContainer.new();inv.columns=2;inv.position=Vector2(960,373);inv.size=Vector2(299,112);inv.add_theme_constant_override("h_separation",7);inv.add_theme_constant_override("v_separation",6);add_child(inv)
	_render()
func _clear(parent: Node):
	for child in parent.get_children():
		parent.remove_child(child)
		child.queue_free()
func _make_mark(value:String,pos:Vector2,dim:Vector2,fill:=Color("#253447")):
	panel(state_marks,pos,dim,fill,GOLD,5)
	var n:=label(state_marks,value,pos,dim,20,GOLD)
	n.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
func _render():
	var s: Dictionary=state.current()
	title_label.text="绘境解谜  /  "+str(s.get("title",""))
	progress_label.text="V0.1 · 序章试玩"
	var tex = load("res://art/"+str(s.get("art","station.jpg")))
	art.texture=tex
	story_text.text="老妇人的声音从画中传来。序章最小试玩完成。" if state.flags.has("complete") else state.notice
	_clear(hotspots);_clear(state_marks);_clear(inv)
	if state.scene=="station" and state.flags.has("letter_seen"):
		_make_mark("鸢尾花",Vector2(155,144),Vector2(122,38))
	if state.scene=="cabinet" and state.flags.has("deposit"):
		_make_mark("已打开",Vector2(418,324),Vector2(138,52),Color("#304f48"))
	if state.scene=="street" and state.flags.has("signs"):
		for x in [365,570,804]:
			var v := "11" if x==365 else ("17" if x==570 else "21")
			_make_mark(v,Vector2(x,245 if x!=570 else 231),Vector2(52,36))
	if state.scene=="studio":
		_make_mark("色盘 %s/3"%state.sequence.size() if not state.flags.has("painting_ready") else "画框已解锁",Vector2(160,345),Vector2(240,38))
	if state.scene=="painting" and state.flags.has("complete"):
		_painting_end()
	for object in s.get("hotspots",[]):
		if state.flags.has("complete") and state.scene=="painting":
			continue
		var r: Array=object.rect
		var b := button(hotspots,"",Vector2(r[0],r[1]),Vector2(r[2],r[3]),18)
		b.tooltip_text=object.label
		b.add_theme_stylebox_override("normal",style(Color(0.06,0.10,0.16,.04),Color(GOLD,.24),9,1))
		b.add_theme_stylebox_override("hover",style(Color(0.09,0.14,0.21,.28),Color(GOLD,.85),9,2))
		b.add_theme_stylebox_override("pressed",style(Color(.24,.33,.43,.42),GOLD,9,2))
		var width = minf(maxf(92,19*str(object.label).length()+20),r[2]-6)
		var tag_pos = Vector2(3,r[3]-30)
		var tag:=panel(b,tag_pos,Vector2(width,27),Color("#182839"),Color(0,0,0,0),3)
		var tag_text:=label(tag,object.label,Vector2(3,0),Vector2(width-6,27),17,GOLD)
		tag_text.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		b.pressed.connect(_click.bind(str(object.id)))
	for id in state.inventory:
		var item:Dictionary=state.data.items.get(id,{})
		var entry:=button(inv,str(item.get("symbol","?"))+"  "+str(item.get("name",id)),Vector2.ZERO,Vector2(145,49),20)
		entry.custom_minimum_size=Vector2(145,49)
		if state.selected==id:
			entry.add_theme_stylebox_override("normal",style(Color("#476276"),GOLD,7,2))
		entry.pressed.connect(_select.bind(str(id)))
	if not state.selected.is_empty():
		var item:Dictionary=state.data.items.get(state.selected,{})
		detail_text.text="选中："+str(item.get("name",""))+" · "+str(item.get("description",""))
	else:
		detail_text.text="背包 · 点击物品选中，再点击场景使用。"
	if hints:
		detail_text.text="提示："+str(s.get("hint",""))
func _click(id: String):
	state.act(id)
	hints=false
	SaveStore.save(state)
	_render()
func _select(id: String):
	state.select(id)
	hints=false
	_render()
func _hint():
	hints=not hints
	_render()
func _confirm_reset():
	var d:=ConfirmationDialog.new()
	d.title="重新开始"
	d.dialog_text="清除这一试玩版的进度，返回车站？"
	d.ok_button_text="重新开始"
	d.cancel_button_text="取消"
	add_child(d)
	d.confirmed.connect(func():state.reset();hints=false;SaveStore.save(state);_render();d.queue_free())
	d.canceled.connect(d.queue_free)
	d.popup_centered()
func _painting_end():
	panel(state_marks,Vector2(202,157),Vector2(596,253),Color(.035,.07,.12,.91),GOLD,9)
	var l:=label(state_marks,"「你终于回来了，埃利亚斯。」",Vector2(220,191),Vector2(560,53),28,GOLD)
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	l=label(state_marks,"我从未告诉她我的名字。",Vector2(220,250),Vector2(560,35),20)
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	l=label(state_marks,"序章 · 最小试玩完成",Vector2(220,322),Vector2(560,50),23,GOLD)
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
