extends Control
## Reusable independent full-panel puzzle interactions.
signal changed(id:String,progress:Dictionary)
signal completed(id:String,progress:Dictionary)
signal closed
const M=preload("res://core/puzzles_0910.gd")
const P=preload("res://ui/palette.gd")
const FRAME=Vector2(970,526)
const INK=Color("#d8c8ab")
const SUB=Color("#abac98")
const WOOD=Color("#412e25")
const SELECT=Color("#57503d")
var puzzle_id:String
var progress:Dictionary
var ctx:Dictionary
var root:Control
var feedback:=""
var finished:=false
var _focus_key:=""
var _focus_next:Control
func setup(id:String,viewport:Vector2,saved:Dictionary,context:Dictionary):
	puzzle_id=id;ctx=context;size=viewport;mouse_filter=Control.MOUSE_FILTER_STOP
	progress=M.initial(id)
	for k in progress:
		if saved.has(k):progress[k]=saved[k]
	if id=="testimony":
		var a:Variant=progress.get("assignments")
		if not a is Array or a.size()!=2 or not a[0] is Array or not a[1] is Array:
			progress=M.initial(id)
		else:progress=progress.duplicate(true)
		progress.claim=clampi(int(progress.get("claim",0)),0,1)
	else:
		if not M.trace(progress).get("valid",false):progress=M.initial(id)
	feedback="";finished=false
	_render()
func _ready():
	if not puzzle_id.is_empty():_render()
func _paint_panel(parent:Node,pos:Vector2,dim:Vector2,color:Color,border:Color)->Panel:
	return P.panel(parent,pos,dim,color,border,6)
func _label(parent:Node,t:String,pos:Vector2,dim:Vector2,fs:int=20,col:Color=INK)->Label:
	var l=P.label(parent,t,pos,dim,fs,col)
	l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	return l
func _button(parent:Node,t:String,pos:Vector2,dim:Vector2,fs:int,key:String,action:Callable,selected:=false)->Button:
	var b=P.button(parent,t,pos,dim,fs)
	b.name=key
	b.add_theme_stylebox_override("normal",P.style(SELECT if selected else Color("#26343b"),P.GOLD if selected else Color("#806c4d"),5,2 if selected else 1))
	b.add_theme_stylebox_override("focus",P.style(Color(0,0,0,0),P.GOLD,6,2))
	b.pressed.connect(func():_focus_key=key;action.call())
	if key==_focus_key:_focus_next=b
	return b
func _set_notice(text:String):
	feedback=text;_render()
func _notify():
	feedback="";changed.emit(puzzle_id,progress.duplicate(true));_render()
func _reset():
	progress=M.initial(puzzle_id);_notify()
func _submit():
	if finished:return
	if M.check(puzzle_id,progress):
		finished=true
		completed.emit(puzzle_id,progress.duplicate(true))
	else:
		_set_notice("这些线索还无法共同解释她的说法。" if puzzle_id=="testimony" else "视野与旧窗扣的磨痕尚不能互相印证。")
func _render():
	if not is_inside_tree():return
	for child in get_children():remove_child(child);child.queue_free()
	_focus_next=null
	root=Control.new();root.size=FRAME
	var scale_factor:float=min(size.x/FRAME.x,size.y/FRAME.y)
	root.scale=Vector2(scale_factor,scale_factor);root.position=(size-FRAME*scale_factor)/2
	add_child(root)
	_paint_panel(root,Vector2.ZERO,FRAME,Color("#192831"),Color("#ac9060"))
	_label(root,"壁炉前 · 把说法与证据相印证" if puzzle_id=="testimony" else "窗扇 · 还原等待方向",Vector2(20,9),Vector2(772,35),27,P.GOLD)
	_button(root,"返回场景",Vector2(824,10),Vector2(126,39),19,"return",func():closed.emit())
	if puzzle_id=="testimony":_testimony()
	else:_sight()
	_label(root,feedback,Vector2(24,473),Vector2(606,40),18,P.GOLD)
	_button(root,"清空",Vector2(658,476),Vector2(108,36),18,"reset",_reset)
	_button(root,"核对证据" if puzzle_id=="testimony" else "确认视野",Vector2(778,475),Vector2(172,39),20,"submit",_submit)
	if is_instance_valid(_focus_next):_focus_next.grab_focus.call_deferred()
func _claim(i:int):
	progress.claim=i;_notify()
func _attach(id:String):
	var a:Array=progress.assignments
	var i:int=progress.claim
	# A clue may serve one argument only, and can be moved/retracted without losing it.
	if a[i].has(id):a[i].erase(id)
	else:
		if a[i].size()>=2:
			_set_notice("这一处已有两份证据。先点击其中一份撤回，或改选另一句话。");return
		for j in 2:a[j].erase(id)
		a[i].append(id)
	_notify()
func _remove(i:int,id:String):
	progress.claim=i;_attach(id)
func _testimony():
	_label(root,"选中一句话，再选最能支持或质疑它的两份事实。所有联系完成后一起核对。",Vector2(22,45),Vector2(923,33),19,SUB)
	for i in 2:
		var y=87+i*188
		var panel=_paint_panel(root,Vector2(20,y),Vector2(350,177),Color("#342f2b"),P.GOLD if int(progress.claim)==i else Color("#78674b"))
		_button(panel,"关于"+M.CLAIMS[i][0],Vector2(10,8),Vector2(330,38),21,"claim"+str(i),_claim.bind(i),int(progress.claim)==i)
		_label(panel,M.CLAIMS[i][1],Vector2(13,50),Vector2(322,57),21)
		var a:Array=progress.assignments[i]
		for k in 2:
			var pos=Vector2(10+k*168,119)
			if k<a.size():
				_button(panel,M.EVIDENCE.get(str(a[k]),["证据"])[0],pos,Vector2(160,43),18,"remove"+str(i)+str(k),_remove.bind(i,str(a[k])),true)
			else:
				_paint_panel(panel,pos,Vector2(160,43),Color("#222c30"),Color("#72654f"))
				_label(panel,"待联系的事实",pos+Vector2(9,0),Vector2(141,43),17,SUB)
	# Interleave actual and irrelevant evidence to avoid revealing the intended grouping.
	var ids=["photo","tracks","cup","threshold","clock","coat"]
	for j in ids.size():
		var key:String=ids[j]
		var x=385+(j%2)*286
		var y=87+(j/2)*122
		var assigned:=-1
		for i in 2:
			if progress.assignments[i].has(key):assigned=i
		var card=_paint_panel(root,Vector2(x,y),Vector2(275,112),Color("#25363d"),Color("#8c7854"))
		var title:String=M.EVIDENCE[key][0]+("  · 已联系" if assigned>=0 else "")
		_button(card,title,Vector2(7,7),Vector2(261,37),19,"evidence_"+key,_attach.bind(key),assigned>=0)
		_label(card,M.EVIDENCE[key][1],Vector2(12,48),Vector2(250,57),17,INK)
func _set_view(x:int,y:int):
	progress.view_x=x;progress.view_y=y;_notify()
func _aim(a:int):
	progress.aim=a;_notify()
func _angle(a:int):
	progress.angle=a;_notify()
class Plan extends Control:
	var model:Dictionary
	const M=preload("res://core/puzzles_0910.gd")
	func setup(p:Dictionary):
		model=p;mouse_filter=Control.MOUSE_FILTER_IGNORE
	func _draw():
		# Diagram drawn in the chapter palette. Room, angled sash, physical obstructions.
		draw_rect(Rect2(0,0,560,330),Color("#3c5550"))
		draw_rect(Rect2(0,185,560,145),Color("#7d6650"))
		for y in range(205,330,31):draw_line(Vector2(0,y),Vector2(560,y),Color("#5d4e40"),1.2)
		# field paths: crossing and worn paired shoe approach
		draw_colored_polygon(PackedVector2Array([Vector2(302,0),Vector2(393,0),Vector2(380,52),Vector2(351,93),Vector2(337,145),Vector2(309,181),Vector2(265,181),Vector2(310,126),Vector2(323,67)]),Color("#b6a06d"))
		draw_colored_polygon(PackedVector2Array([Vector2(42,0),Vector2(120,0),Vector2(146,57),Vector2(175,110),Vector2(197,178),Vector2(167,178),Vector2(130,111),Vector2(90,41)]),Color("#777a66"))
		for t in range(6):
			var q=Vector2(345-t*3,10+t*24)
			draw_circle(q,2,Color("#725e42"));draw_circle(q+Vector2(9,4),2,Color("#725e42"))
		for i in M.BLOCKERS.size():
			var side:Rect2=M.BLOCKERS[i]
			draw_rect(side,Color("#514839"))
			draw_rect(side,Color("#b9ac85"),false,2)
			for y in range(int(side.position.y)+8,int(side.end.y),13):draw_line(Vector2(side.position.x+3,y),Vector2(side.end.x-3,y-3),Color("#83704b"),3)
		for seg in [Vector2(0,120),Vector2(230,340),Vector2(465,560)]:
			draw_line(Vector2(seg.x,182),Vector2(seg.y,182),Color("#d5c2a2"),9)
		draw_line(Vector2(120,182),Vector2(230,182),Color("#89a6a3"),4)
		draw_line(Vector2(340,182),Vector2(465,182),Color("#bfc5b0"),3)
		draw_line(M.HINGE,M.sash_tip(model),Color("#b99a61"),6,true)
		draw_circle(M.HINGE,5,Color("#d3bb88"))
		# The rubbing on the hinge's wood follows the ink arc. It is environmental evidence.
		draw_arc(M.HINGE,24,PI*.98,PI*.98-PI*.51,20,Color("#73654b"),2.5,true)
		draw_line(M.HINGE+Vector2(-25,23),M.HINGE+Vector2(-31,29),Color("#ead6ab"),3,true)
		var tr:Dictionary=M.trace(model)
		if tr.get("valid",false):
			var a:Vector2=tr.start;var end:Vector2=tr.end;var stop:Vector2=tr.stop
			var unit:Vector2=(end-a).normalized();var normal=Vector2(-unit.y,unit.x)
			draw_colored_polygon(PackedVector2Array([a,stop+normal*8,stop-normal*8]),Color(.97,.81,.48,.14))
			draw_line(a,stop,Color("#eac282"),3,true);draw_circle(a,7,Color("#d0b477"));draw_circle(stop,4,Color("#e1c497"))
			if stop.distance_to(end)>2:
				draw_dashed_line(stop,end,Color(.76,.73,.63,.4),1.5,5.0,true)
func _sight():
	_label(root,"从屋内选一处观察位置，调整窗扇和视线。对照田埂方向与旧木上的磨痕，而不是猜方向。",Vector2(22,45),Vector2(923,33),19,SUB)
	var plan=Plan.new();plan.position=Vector2(22,92);plan.size=Vector2(560,330);plan.setup(progress);root.add_child(plan)
	_label(root,"田埂",Vector2(327,111),Vector2(65,24),16,INK)
	_label(root,"矮棚",Vector2(277,173),Vector2(65,26),15,INK)
	_label(root,"草垛",Vector2(418,184),Vector2(54,26),15,INK)
	_label(root,"窗扇",Vector2(476,243),Vector2(73,23),15,INK)
	# On-map aim controls at upper border and actual viewpoint controls on the floor.
	for a in M.AIM_X.size():
		_button(root,"↑",Vector2(22+M.AIM_X[a]-22,78),Vector2(44,34),18,"aim"+str(a),_aim.bind(a),progress.aim==a)
	for yy in M.VIEW_Y.size():
		for x in M.VIEW_X.size():
			_button(root,"◉",Vector2(22+M.VIEW_X[x]-23,92+M.VIEW_Y[yy]-18),Vector2(46,36),17,"view"+str(x)+"_"+str(yy),_set_view.bind(x,yy),progress.view_x==x and progress.view_y==yy)
	var side=_paint_panel(root,Vector2(604,86),Vector2(344,365),Color("#2e3634"),Color("#8d7b56"))
	_label(side,"窗框的旧木",Vector2(13,9),Vector2(316,33),23,P.GOLD)
	_label(side,"右侧轴下，两道短磨痕止于内开的位置。窗外田路有旧脚印，两处遮挡却会截断视线。",Vector2(13,45),Vector2(316,84),19)
	_label(side,"窗扇开角",Vector2(13,138),Vector2(316,29),20,P.GOLD)
	for i in 3:
		_button(side,["合上","半扇开","完全开"][i],Vector2(12+i*108,171),Vector2(105,48),18,"angle"+str(i),_angle.bind(i),progress.angle==i)
	var tr=M.trace(progress)
	_label(side,"当前视线："+str(tr.get("reason","未知")),Vector2(13,234),Vector2(315,34),20,INK)
	_label(side,"光线到哪，就只能看到哪。点窗前的不同位置也能改变视线。",Vector2(13,275),Vector2(315,65),18,SUB)
	_label(root,"点击上沿改变视线方向 · 点击屋内两排圆点移动观察位置",Vector2(23,425),Vector2(568,29),17,SUB)
