extends Control
## Close-up tactile puzzle boards: rendered locally from the actual simulation.
signal changed(id:String,progress:Dictionary)
signal completed(id:String,progress:Dictionary)
signal closed
const P=preload("res://ui/palette.gd")
const M=preload("res://core/puzzles_1314.gd")
const DIM=Vector2(920,490)
const WOOD=Color("#644c39")
const BRASS=Color("#b39a69")
const DARK=Color("#343c3a")
const WATER=Color("#79b2c0")
var id:String=""
var progress:Dictionary={}
var board:Control
var status:Label
var offset:=Vector2.ZERO
var zoom:=1.0
var locked:=false

func setup(puzzle_id:String,viewport:Vector2,saved:Dictionary,_context:Dictionary):
	id=puzzle_id
	size=viewport
	mouse_filter=Control.MOUSE_FILTER_STOP
	zoom=minf(1.0,minf(viewport.x/DIM.x,viewport.y/DIM.y))
	offset=(viewport-DIM*zoom)*0.5
	progress=M.initial(id) if saved.is_empty() else saved.duplicate(true)
	if id=="rainflow" and M.flow(progress).is_empty():progress=M.initial(id)
	if id=="workbench":
		var a:Variant=progress.get("jaws",[])
		if not M._valid_int_array(a,3,[4,4,4]) or int(a[0])+int(a[1])+int(a[2])!=6:progress=M.initial(id)
	_rebuild()

func _rebuild():
	for c in get_children():remove_child(c);c.queue_free()
	board=Control.new();board.position=offset;board.size=DIM;board.scale=Vector2.ONE*zoom;board.mouse_filter=Control.MOUSE_FILTER_IGNORE;add_child(board)
	P.label(board,"后院水渠" if id=="rainflow" else "旧锁闩工作台",Vector2(23,7),Vector2(430,40),27,P.GOLD)
	P.label(board,"转动闸片，观察水流去向。" if id=="rainflow" else "移动滑轨，留意相邻滑轨如何联动。",Vector2(380,9),Vector2(510,35),20)
	if id=="rainflow":
		for i in 3:
			var bpos:Array=[Vector2(145,194),Vector2(408,100),Vector2(407,316)]
			P.button(board,"转闸片",bpos[i],Vector2(112,45),20).pressed.connect(_turn.bind(i))
	else:
		for i in 3:
			var y:=125.0+i*105.0
			P.button(board,"‹",Vector2(63,y),Vector2(53,48),32).pressed.connect(_slide.bind(i,-1))
			P.button(board,"›",Vector2(124,y),Vector2(53,48),32).pressed.connect(_slide.bind(i,1))
	status=P.label(board,"",Vector2(20,402),Vector2(880,31),20,P.PALE)
	status.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	P.button(board,"返回",Vector2(20,442),Vector2(130,39),20).pressed.connect(func():closed.emit())
	P.button(board,"复位",Vector2(385,442),Vector2(150,39),20).pressed.connect(_reset)
	P.button(board,"检验水路" if id=="rainflow" else "试取锁闩",Vector2(730,442),Vector2(170,39),20).pressed.connect(_submit)
	queue_redraw()

func _turn(i:int):
	if locked:return
	progress=M.gate(progress,i);_mutation()

func _slide(i:int,delta:int):
	if locked:return
	var nxt:Dictionary=M.move(progress,i,delta)
	if nxt==progress:
		status.text="滑轨已经抵住限位。";return
	progress=nxt;_mutation()

func _reset():
	if locked:return
	progress=M.initial(id);_mutation()

func _mutation():
	status.text=""
	queue_redraw()
	changed.emit(id,progress.duplicate(true))

func _submit():
	if locked:return
	if not M.check(id,progress):
		status.text="水路尚未符合此前的痕迹。" if id=="rainflow" else "锁闩仍被卡住。"
		return
	locked=true
	completed.emit(id,progress.duplicate(true))

func _rect(x:float,y:float,w:float,h:float,c:Color):
	draw_rect(Rect2(x,y,w,h),c)

func _edge(x:float,y:float,w:float,h:float,c:Color,thickness:float=2):
	draw_rect(Rect2(x,y,w,h),c,false,thickness)

func _poly(points:Array,c:Color):
	draw_colored_polygon(PackedVector2Array(points),c)

func _line(a:Vector2,b:Vector2,c:Color,w:float=2):
	draw_line(a,b,c,w,true)

func _circle(p:Vector2,r:float,c:Color):
	draw_circle(p,r,c)

func _channel(points:Array,wet:bool):
	var arr:=PackedVector2Array(points)
	draw_polyline(arr,Color("#3a3e39"),27,true)
	draw_polyline(arr,Color("#aa9877"),23,true)
	draw_polyline(arr,Color("#615e50"),14,true)
	if wet:
		draw_polyline(arr,Color("#4c8698"),12,true)
		draw_polyline(arr,WATER,5,true)
		for i in range(1,arr.size()):
			var a:Vector2=arr[i-1];var b:Vector2=arr[i]
			for n in 3:
				var q:Vector2=a.lerp(b,(n+1)*0.24)
				var t:Vector2=(b-a).normalized()
				_line(q-t*5,q+t*5,Color("#a8cbd0"),1.2)

func _pivot(p:Vector2,index:int,mode:int):
	_circle(p,19,DARK);_circle(p,16,BRASS);_circle(p,12,Color("#74634c"))
	var angle:float=0.0
	if index==0:angle=[-0.68,0.0,0.68][mode]
	else:angle=0.65 if mode==0 else -0.35 if index==1 else 0.0
	var v:=Vector2.RIGHT.rotated(angle)
	_line(p-v*15,p+v*15,Color("#dfc48f"),7)
	_circle(p,4,Color("#514638"))

func _draw():
	draw_rect(Rect2(Vector2.ZERO,size),Color("#0b1520e8"))
	draw_set_transform(offset,0,Vector2.ONE*zoom)
	_rect(0,0,920,490,Color("#263433"))
	_edge(0,0,920,490,BRASS,2)
	_rect(16,52,888,345,Color("#6d6857") if id=="rainflow" else WOOD)
	_edge(16,52,888,345,Color("#bca984"),2)
	if id=="rainflow":_rain()
	else:_bench()

func _rain():
	var f:Dictionary=M.flow(progress)
	if f.is_empty():return
	# The masonry bed: a roof spout feeds a descending Y-channel system.
	for i in 14:
		var x:float=20+i*66
		_line(Vector2(x,54),Vector2(x+12,391),Color("#656050"),1)
	for y in [85,154,221,289,356]:
		_line(Vector2(19,y),Vector2(900,y+3),Color("#77705c"),1)
	# all routes have a real downhill outlet; adjacent well paths never cross.
	var src:=Vector2(83,94);var split:=Vector2(254,166)
	var upper:=Vector2(462,175);var lower:=Vector2(462,282)
	var barrel:=Vector2(795,207);var well:=Vector2(795,285);var cloth:=Vector2(795,369)
	_channel([src,Vector2(158,114),split],true)
	_channel([split,Vector2(345,169),upper],f.upper)
	_channel([split,Vector2(332,254),lower],f.lower)
	_channel([upper,Vector2(631,183),barrel],f.barrel)
	_channel([upper,Vector2(583,227),well],f.upper_well)
	_channel([lower,Vector2(618,282),well],f.lower_well)
	_channel([lower,Vector2(625,333),cloth],f.cloth)
	# Roof downpipe spout, wet wood, sediment at actual outlet.
	_rect(51,59,66,28,Color("#4e5148"));_edge(51,59,66,28,BRASS,2)
	_rect(72,68,22,35,Color("#5b645e"));_edge(72,68,22,35,Color("#9c967e"))
	_circle(src,7,WATER)
	# Barrel: elliptical rim and staves; wet surface changes with actual flow.
	_rect(793,184,65,48,Color("#876744"))
	_poly([Vector2(791,195),Vector2(860,195),Vector2(853,240),Vector2(798,240)],Color("#8f6b45"))
	draw_ellipse_emulated(Vector2(825,195),35,12,Color("#433b2b"))
	draw_ellipse_emulated(Vector2(825,196),28,8,WATER if f.barrel else Color("#68523e"))
	for x in [801,813,825,837,849]:_line(Vector2(x,207),Vector2(x,236),Color("#664b33"),2)
	_rect(797,221,57,5,Color("#a89576"))
	# Well stone apron, dark interior stays dry if both runoff branches avoid it.
	draw_ellipse_emulated(Vector2(826,285),43,24,Color("#95907b"))
	draw_ellipse_emulated(Vector2(826,285),34,15,Color("#343f3c"))
	if f.well:draw_ellipse_emulated(Vector2(826,287),29,11,WATER)
	for n in 10:
		var a:=TAU*n/10.0;var t:=Vector2(cos(a)*40,sin(a)*22)
		_line(Vector2(826,285)+t,Vector2(826,285)+t*.77,Color("#605d52"),1.4)
	# Folded cloth on the ground. Cloth fibres change saturation with dampness.
	_poly([Vector2(786,351),Vector2(851,345),Vector2(873,377),Vector2(816,389)],Color("#608e99") if f.cloth else Color("#b8ae8e"))
	for n in 6:_line(Vector2(796+n*10,356),Vector2(817+n*8,381),Color("#88a8af") if f.cloth else Color("#d1c8ac"),1.2)
	_pivot(split,0,int(progress.gates[0]));_pivot(upper,1,int(progress.gates[1]));_pivot(lower,2,int(progress.gates[2]))

func draw_ellipse_emulated(center:Vector2,rx:float,ry:float,c:Color):
	var points:Array=[]
	for i in 36:points.append(center+Vector2(cos(TAU*i/36.0)*rx,sin(TAU*i/36.0)*ry))
	_poly(points,c)

func _bench():
	# Wood grain and iron rails, with visible linkage behind the three rack bars.
	for i in 16:
		var y:=61.0+i*21
		_line(Vector2(19,y),Vector2(900,y+sin(i)*5),Color("#775843"),1.3)
	_rect(226,76,559,308,Color("#4a4439"));_edge(226,76,559,308,BRASS,2)
	# Frame-mounted U-link returns bottom rack motion to the top; inner gears
	# connect adjacent racks and are fixed to the same plate.
	_line(Vector2(255,119),Vector2(255,336),BRASS,6)
	_line(Vector2(255,119),Vector2(298,119),BRASS,6)
	_line(Vector2(255,336),Vector2(298,336),BRASS,6)
	for y in [177,282]:
		_circle(Vector2(288,y),19,Color("#242d2b"));_circle(Vector2(288,y),15,Color("#9e875a"))
		for k in 12:
			var a:=TAU*k/12.0;_line(Vector2(288,y)+Vector2.from_angle(a)*12,Vector2(288,y)+Vector2.from_angle(a)*20,BRASS,4)
		_circle(Vector2(288,y),5,Color("#454339"))
	# Latch plate behind the sliders; three differently spaced slots must clear
	# its fixed pins. The part itself exposes the required physical spacing.
	_rect(523,88,23,282,Color("#9a8e72"));_edge(523,88,23,282,Color("#c8b48d"))
	var goal_positions:Array=[1,3,2]
	for i in 3:
		var y:=128.0+i*105
		_rect(299,y-6,439,54,Color("#272e2c"));_edge(299,y-6,439,54,Color("#a18c64"),2)
		for x in range(306,730,34):
			_line(Vector2(x,y+43),Vector2(x,y+49),Color("#9b926d"),1)
		var x:=312.0+int(progress.jaws[i])*34.0
		var notch:=534.0-(312.0+int(goal_positions[i])*34.0)
		# A true U-notch is cut out of the rack bar; fixed pin is visible when
		# aligned, otherwise the metal overlaps it and prevents release.
		var r:=231.0
		_poly([Vector2(x,y),Vector2(x+notch-10,y),Vector2(x+notch-10,y+29),Vector2(x+notch+10,y+29),Vector2(x+notch+10,y),Vector2(x+r,y),Vector2(x+r,y+40),Vector2(x,y+40)],Color("#a28e68"))
		_line(Vector2(x,y+38),Vector2(x+r,y+38),Color("#d1b983"),2)
		for k in 6:_line(Vector2(x+9+k*14,y+40),Vector2(x+9+k*14,y+46),Color("#bca475"),4)
		_circle(Vector2(x+17,y+19),6,Color("#514d3e"))
		# fixed latch pins; overlap visually is blocked, clear notch is a gap.
		_circle(Vector2(534,y+11),8,Color("#4a4740"));_circle(Vector2(534,y+11),5,Color("#c0ac81"))
		_line(Vector2(534,y-15),Vector2(534,y+1),Color("#a48c65"),3)
	# Unfinished latch tongue and grip remain visible on the right.
	_rect(759,125,25,249,Color("#74664c"));_edge(759,125,25,249,BRASS)
	_circle(Vector2(771,145),7,DARK);_circle(Vector2(771,354),7,DARK)
