extends Control
signal changed(id:String,progress:Dictionary)
signal completed(id:String,progress:Dictionary)
signal closed
const M=preload("res://core/puzzles_130.gd")
const P=preload("res://ui/palette.gd")
const FRAME=Vector2(970,526)
var root:Control
var puzzle_id:String
var progress:Dictionary
var feedback:=""
var done=false
func setup(id:String,viewport:Vector2,saved:Dictionary,_context:Dictionary):
 puzzle_id=id;size=viewport;mouse_filter=Control.MOUSE_FILTER_STOP
 progress=saved.duplicate(true) if M.valid(id,saved) else M.initial(id)
 _render()
func _label(parent,t:String,pos:Vector2,dim:Vector2,fs:int=20,color:Color=Color("#ded2b9")):
 var l=P.label(parent,t,pos,dim,fs,color);l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;return l
func _button(parent,t:String,pos:Vector2,dim:Vector2,fs:int,key:String,cb:Callable,selected=false):
 var b=P.button(parent,t,pos,dim,fs);b.name=key
 if selected:b.add_theme_stylebox_override("normal",P.style(Color("#625a40"),P.GOLD,5,2))
 b.pressed.connect(cb);return b
func _choose(row:int,j:int):
 progress=M.change(puzzle_id,progress,row,j);feedback=""
 changed.emit(puzzle_id,progress.duplicate(true));_render()
func _reset():
 progress=M.initial(puzzle_id);feedback="";changed.emit(puzzle_id,progress.duplicate(true));_render()
func _submit():
 if done:return
 if M.check(puzzle_id,progress):done=true;completed.emit(puzzle_id,progress.duplicate(true))
 else:feedback=M.CASES[puzzle_id].feedback;_render()
func _render():
 for c in get_children():remove_child(c);c.queue_free()
 root=Control.new();root.size=FRAME;var k=minf(1.,minf((size.x-14)/FRAME.x,(size.y-14)/FRAME.y));root.scale=Vector2.ONE*k;root.position=(size-FRAME*k)/2;add_child(root)
 P.panel(root,Vector2.ZERO,FRAME,Color("#243139"),Color("#b59b71"),8)
 var cfg:Dictionary=M.CASES[puzzle_id]
 _label(root,cfg.title,Vector2(22,9),Vector2(758,39),27,P.GOLD)
 _button(root,"返回场景",Vector2(824,10),Vector2(126,39),19,"return",func():closed.emit())
 var left=P.panel(root,Vector2(18,62),Vector2(365,390),Color("#40372f"),Color("#857256"))
 _label(left,"已知事实",Vector2(15,8),Vector2(330,34),23,P.GOLD)
 var img=load("res://art/cabinet.jpg" if puzzle_id=="deposit_deduction" else "res://art/c1_path.jpg")
 P.texture(left,img,Vector2(15,46),Vector2(335,125))
 for i in 3:
  _label(left,cfg.facts[i],Vector2(15,174+i*68),Vector2(330,65),19)
 for i in 2:
  var y=62+i*196
  var card=P.panel(root,Vector2(397,y),Vector2(554,186),Color("#30404a"),Color("#857256"))
  _label(card,cfg.questions[i][0],Vector2(13,5),Vector2(528,34),21,P.GOLD)
  for j in 3:
   _button(card,cfg.questions[i][1][j],Vector2(13,43+j*44),Vector2(528,39),20,"choice_%s_%s"%[i,j],_choose.bind(i,j),progress.choices[i]==j)
 _label(root,feedback,Vector2(22,468),Vector2(610,48),18,P.GOLD)
 _button(root,"复原",Vector2(658,478),Vector2(108,37),19,"reset",_reset)
 _button(root,"核对判断",Vector2(778,478),Vector2(172,39),20,"submit",_submit)
