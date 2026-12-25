extends Control
## Scene close-ups: physical live projection and causal rain memory.
signal changed(id:String,progress:Dictionary)
signal completed(id:String,progress:Dictionary)
signal closed
const Rules=preload("res://core/puzzles_1516.gd")
const P=preload("res://ui/palette.gd")
const EVENT_NAMES={"wait":"在窗前等候","delivery":"门响 · 收下包裹","darken":"吹熄灯火","stop":"令钟停下"}
var puzzle_id:String=""
var data:Dictionary={}
var canvas:Control
var view:PaintedStage
var status:Label
var history:Label
var clock_readout:Label
var values:Dictionary={}
var buttons:Dictionary={}
func setup(id:String,viewport:Vector2,progress:Dictionary,context:Dictionary)->void:
	puzzle_id=id
	data=Rules.initial(id)
	data.merge(progress.duplicate(true),true)
	for child in get_children():remove_child(child);child.queue_free()
	mouse_filter=Control.MOUSE_FILTER_STOP
	size=viewport
	P.panel(self,Vector2.ZERO,viewport,Color("#101c27"),Color("#101c27"),0)
	canvas=Control.new()
	add_child(canvas)
	var k:float=minf(viewport.x/1000.0,viewport.y/560.0)
	canvas.scale=Vector2(k,k)
	canvas.position=(viewport-Vector2(1000,560)*k)*.5
	canvas.size=Vector2(1000,560)
	P.panel(canvas,Vector2(12,12),Vector2(976,536),Color("#17252c"),Color("#826c51"),10)
	var title:String="月光的影子" if id=="shadow" else "那一夜 · 记忆复原"
	P.label(canvas,title,Vector2(34,19),Vector2(610,43),29,P.GOLD)
	P.button(canvas,"返回",Vector2(859,22),Vector2(105,44),20).pressed.connect(func():closed.emit())
	view=PaintedStage.new()
	view.puzzle_id=id
	view.data=data
	view.position=Vector2(30,75)
	view.size=Vector2(590,385)
	view.mouse_filter=Control.MOUSE_FILTER_IGNORE
	canvas.add_child(view)
	P.panel(canvas,Vector2(635,77),Vector2(330,382),Color("#1e3037"),Color("#756247"),7)
	if id=="shadow":_build_shadow()
	else:_build_memory()
	status=P.label(canvas,"",Vector2(30,470),Vector2(668,54),17,P.PALE)
	status.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	P.button(canvas,"复原",Vector2(720,479),Vector2(104,46),19).pressed.connect(_reset)
	P.button(canvas,"确认",Vector2(836,479),Vector2(128,46),20).pressed.connect(_verify)
	_refresh()
func _build_shadow()->void:
	var intro:=P.label(canvas,"移动两块遮板，再改变窗帘开口；月光会随之落在墙上。",Vector2(650,85),Vector2(298,60),18)
	intro.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	_control_row("横移遮板","x",153)
	_control_row("升降遮板","y",248)
	_control_row("窗帘开合","aperture",343)
func _control_row(title:String,key:String,y:float)->void:
	P.label(canvas,title,Vector2(650,y),Vector2(298,27),19,P.GOLD)
	P.button(canvas,"−",Vector2(650,y+30),Vector2(74,49),27).pressed.connect(func():_mutate(key,-1))
	var l:=P.label(canvas,"",Vector2(736,y+30),Vector2(113,49),19,P.PALE)
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	values[key]=l
	P.button(canvas,"＋",Vector2(861,y+30),Vector2(74,49),25).pressed.connect(func():_mutate(key,1))
func _build_memory()->void:
	var l:=P.label(canvas,"让房间重演那一夜。
事件会留下痕迹，可撤回再试。",Vector2(650,84),Vector2(296,63),16)
	l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	for i in 4:
		var key:String=["darken","wait","stop","delivery"][i]
		P.button(canvas,EVENT_NAMES[key],Vector2(650,152+i*48),Vector2(300,43),18).pressed.connect(func():_mutate(key))
	P.button(canvas,"−",Vector2(650,352),Vector2(65,43),22).pressed.connect(func():_mutate("hour",-1))
	clock_readout=P.label(canvas,"",Vector2(721,352),Vector2(150,43),18,P.GOLD)
	clock_readout.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	P.button(canvas,"＋",Vector2(885,352),Vector2(65,43),22).pressed.connect(func():_mutate("hour",1))
	P.button(canvas,"撤回上一步",Vector2(650,402),Vector2(300,44),18).pressed.connect(func():_mutate("undo"))
	P.panel(canvas,Vector2(40,418),Vector2(568,38),Color("#192831dd"),Color("#74654b"),4)
	history=P.label(canvas,"",Vector2(48,418),Vector2(551,37),15,P.PALE)
	history.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
func _refresh()->void:
	if puzzle_id=="shadow":
		values["x"].text=str(int(data.x))
		values["y"].text=str(int(data.y))
		values["aperture"].text=str(int(data.aperture))
	else:
		clock_readout.text="钟面 · "+str(12 if int(data.hour)==0 else int(data.hour))+" 时"
		var seq:PackedStringArray=[]
		for e in data.get("events",[]):seq.append(EVENT_NAMES.get(e.get("kind",""),"回忆"))
		history.text="记忆顺序："+("、".join(seq) if not seq.is_empty() else "尚未重演")
	view.data=data
	view.queue_redraw()
func _mutate(key:String,step:int=0)->void:
	data=Rules.mutate(puzzle_id,data,key,step)
	status.text=""
	_refresh()
	changed.emit(puzzle_id,data.duplicate(true))
func _reset()->void:
	data=Rules.initial(puzzle_id)
	status.text=""
	_refresh()
	changed.emit(puzzle_id,data.duplicate(true))
func _verify()->void:
	if Rules.check(puzzle_id,data):
		completed.emit(puzzle_id,data.duplicate(true))
	else:
		status.text="光影还没有复原完整。" if puzzle_id=="shadow" else "这段记忆还不能与留下的痕迹互相印证。"
		changed.emit(puzzle_id,data.duplicate(true))

class PaintedStage extends Control:
	var puzzle_id:String=""
	var data:Dictionary={}
	func poly(pts:Array,color:Color)->void:
		draw_colored_polygon(PackedVector2Array(pts),color)
	func r(x:float,y:float,w:float,h:float,c:String)->void:
		draw_rect(Rect2(x,y,w,h),Color(c))
	func stroke(a:Vector2,b:Vector2,c:String,w:float=1.0)->void:
		draw_line(a,b,Color(c),w,true)
	func dtext(value:String,where:Vector2,fs:int=16,c:String="#ebd4a9")->void:
		draw_string(get_theme_default_font(),where,value,HORIZONTAL_ALIGNMENT_LEFT,-1,fs,Color(c))
	func _draw()->void:
		r(0,0,590,385,"#333c3d")
		var rng:=RandomNumberGenerator.new();rng.seed=1516
		for i in 690:
			var x:=rng.randf_range(4,586);var y:=rng.randf_range(4,341)
			var col:=Color("#56605b") if i%2==0 else Color("#71705e")
			col.a=.13
			draw_line(Vector2(x,y),Vector2(minf(588.0,x+rng.randf_range(2,16)),clampf(y-rng.randf_range(-4,4),2.,343.)),col,2.0)
		r(0,324,590,61,"#4e4438")
		for i in 8:stroke(Vector2(290,325),Vector2(clampf(float(i*100-100),1.,589.),383),"#302e29",1.8)
		if puzzle_id=="shadow":_shadow()
		else:_memory()
		draw_rect(Rect2(1,1,588,383),Color("#9b815c"),false,2)
	func _window(x:float,y:float,w:float,h:float,rain:bool=false)->void:
		r(x-8,y-8,w+16,h+16,"#6c533c");r(x,y,w,h,"#20394c")
		if rain:
			for i in 22:
				var xx:float=x+fmod(i*23.0,w)
				var yy:float=y+fmod(i*31.0,h-16.0)
				stroke(Vector2(xx,yy),Vector2(xx-4,yy+14),"#577f95",1.3)
		else:
			draw_circle(Vector2(x+w*.70,y+h*.22),16,Color("#d6c998"))
		r(x+w*.5-3,y,6,h,"#7b6246");r(x,y+h*.5-3,w,6,"#7b6246")
		r(x-12,y+h,w+24,10,"#8b6d4d")
	func _shadow()->void:
		_window(24,49,120,190)
		# Actual movable shutter opening and sightline rays towards wall plane.
		var xx:=float(data.get("x",0));var yy:=float(data.get("y",0));var ap:=float(data.get("aperture",1))
		var origin:=Vector2(84+xx*4,145+yy*6)
		var opening:=8.0+ap*7
		r(24,49,60+xx*4-opening,190,"#4e3f34")
		r(84+xx*4+opening,49,60-xx*4-opening,190,"#4e3f34")
		for i in 6:
			stroke(Vector2(27,60+i*30),Vector2(84+xx*4-opening,60+i*30),"#897258",2)
			stroke(Vector2(84+xx*4+opening,60+i*30),Vector2(142,60+i*30),"#897258",2)
		r(24,49,120,maxf(12,origin.y-49-53),"#665441")
		r(24,origin.y+53,120,239-origin.y-53,"#665441")
		# Wall surface, faded old four corner marks and prior window shadow print.
		r(208,44,354,258,"#555b55")
		draw_rect(Rect2(208,44,354,258),Color("#796e58"),false,3)
		var shape:=Rules.projection(data)
		var target:=Rules.projection(Rules.TARGET_SHADOW)
		for i in 4:
			var q:Vector2=target[i]
			var h:Vector2=target[posmod(i+1,4)]-q
			var v:Vector2=target[posmod(i-1,4)]-q
			stroke(q,q+h.normalized()*14,"#a99e85",2.5)
			stroke(q,q+v.normalized()*14,"#a99e85",2.5)
			draw_circle(q,2.5,Color("#332f2c"))
		poly([origin+Vector2(-opening,-53),shape[0],shape[3],origin+Vector2(-opening,53)],Color(0.91,0.81,0.49,.09))
		poly([origin+Vector2(opening,-53),shape[1],shape[2],origin+Vector2(opening,53)],Color(.95,.86,.57,.09))
		draw_colored_polygon(shape,Color(.78,.80,.65,.68))
		# Mullion shadow is part of the actual projection, not a static selected target.
		var t:Vector2=(shape[0]+shape[1])*.5;var b:Vector2=(shape[2]+shape[3])*.5
		stroke(t,b,"#383d39",7)
		stroke((shape[0]+shape[3])*.5,(shape[1]+shape[2])*.5,"#383d39",7)
		for i in 4:
			var q:Vector2=shape[i]
			stroke(q,shape[(i+1)%4],"#c7c1a0",1.2)
		dtext("遮板",Vector2(48,275),16)
		dtext("旧墙上的褪色印痕",Vector2(332,293),16)
	func _memory()->void:
		_window(33,42,156,183,true)
		var kinds:Array=[]
		var stop_hour:int=int(data.get("hour",7))
		for entry in data.get("events",[]):
			kinds.append(entry.get("kind",""))
			if entry.get("kind","")=="stop":stop_hour=int(entry.get("hour",7))
		# One continuous room, changing with the actions instead of grading each answer.
		r(226,52,133,274,"#72604c");r(233,62,119,264,"#493d34")
		r(243,78,99,226,"#5f4f40");draw_circle(Vector2(328,198),5,Color("#d3b07b"))
		if kinds.has("wait"):
			draw_circle(Vector2(136,139),20,Color("#26313a"))
			poly([Vector2(114,155),Vector2(158,155),Vector2(179,241),Vector2(107,241)],Color("#25333a"))
		if kinds.has("delivery"):
			r(260,284,73,40,"#b59d75");r(291,284,8,40,"#745c3e")
			stroke(Vector2(260,299),Vector2(333,299),"#745c3e",3)
		r(389,256,177,15,"#926f4c");r(401,270,8,57,"#564332");r(547,270,8,57,"#564332")
		var lamp_on:bool=not kinds.has("darken")
		if lamp_on:
			for i in range(12,0,-1):draw_circle(Vector2(483,213),i*7,Color(.99,.76,.39,.018))
		r(450,244,65,10,"#786046")
		poly([Vector2(461,197),Vector2(505,197),Vector2(514,241),Vector2(452,241)],Color("#daba7d") if lamp_on else Color("#554d40"))
		r(457,191,51,6,"#6e553b")
		# Clock is a visible stateful object; hour hand records where it stopped.
		var c:=Vector2(482,107)
		draw_circle(c,50,Color("#6e533b"));draw_circle(c,43,Color("#c9b28a"))
		for i in 12:
			var a:=TAU*i/12.0-PI*.5
			stroke(c+Vector2.from_angle(a)*36,c+Vector2.from_angle(a)*41,"#694f3b",2)
		stroke(c,c+Vector2(0,-33),"#47382d",3)
		stroke(c,c+Vector2.from_angle(TAU*stop_hour/12.0-PI*.5)*26,"#46372c",5)
		draw_circle(c,4,Color("#70563d"))
		if kinds.has("stop"):dtext("静止",Vector2(466,176),15)
		if not lamp_on:draw_rect(Rect2(0,0,590,340),Color(0.04,0.08,0.13,.30))
