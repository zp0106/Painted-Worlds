extends Control
signal changed(id:String,progress:Dictionary)
signal completed(id:String,progress:Dictionary)
signal closed
const M=preload("res://core/puzzles_1922.gd")
const P=preload("res://ui/palette.gd")
const FRAME=Vector2(970,526)
const INK=Color("#ded2b9")
const SUB=Color("#bab6a0")
var puzzle_id:String
var progress:Dictionary
var root:Control
var feedback:=""
var finished:=false
func setup(id:String,viewport:Vector2,saved:Dictionary,_context:Dictionary):
 puzzle_id=id;size=viewport;mouse_filter=Control.MOUSE_FILTER_STOP
 progress=M.initial(id)
 for k in progress:
  if saved.has(k):progress[k]=saved[k]
 if (id=="truth" and not M.valid_truth(progress)) or (id=="exitlight" and M.projection(progress).size()!=2):progress=M.initial(id)
 feedback="";finished=false;_render()
func _label(parent,t:String,pos:Vector2,dim:Vector2,fs:=20,col:=INK):
 var l=P.label(parent,t,pos,dim,fs,col);l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;return l
func _btn(parent,t:String,pos:Vector2,dim:Vector2,fs:int,key:String,action:Callable,selected:=false):
 var b=P.button(parent,t,pos,dim,fs);b.name=key
 if selected:b.add_theme_stylebox_override("normal",P.style(Color("#625a40"),P.GOLD,5,2))
 b.pressed.connect(action);return b
func _notify():
 feedback="";changed.emit(puzzle_id,progress.duplicate(true));_render()
func _reset():
 progress=M.initial(puzzle_id);_notify()
func _submit():
 if finished:return
 if M.check(puzzle_id,progress):
  finished=true;completed.emit(puzzle_id,progress.duplicate(true))
 else:
  feedback="这些证据不能同时支持两项判断。重新核对细节。" if puzzle_id=="truth" else "投在木框上的两道光痕还没有合上旧刻痕。"
  _render()
func _claim(i:int):
 progress.claim=i;_notify()
func _attach(id:String):
 var a:Array=progress.assignments;var i:int=progress.claim
 if a[i].has(id):a[i].erase(id)
 else:
  if a[i].size()>=2:
   feedback="这一项已放两份证据，点击其中一份可以撤回。";_render();return
  for j in 2:a[j].erase(id)
  a[i].append(id)
 _notify()
func _remove(i:int,id:String):
 progress.claim=i;_attach(id)
func _move(k:String,d:int):
 progress=M.mutate(puzzle_id,progress,k,d);_notify()
func _render():
 if not is_inside_tree():return
 for c in get_children():remove_child(c);c.queue_free()
 root=Control.new();root.size=FRAME;var scale_factor=minf(1.,minf((size.x-14)/FRAME.x,(size.y-14)/FRAME.y))
 root.scale=Vector2(scale_factor,scale_factor);root.position=(size-FRAME*scale_factor)/2;add_child(root)
 P.panel(root,Vector2.ZERO,FRAME,Color("#243139"),Color("#b59b71"),8)
 _label(root,"雨夜 · 让证据说话" if puzzle_id=="truth" else "画框 · 两道月光",Vector2(22,9),Vector2(758,39),27,P.GOLD)
 _btn(root,"返回场景",Vector2(824,10),Vector2(126,39),19,"return",func():closed.emit())
 if puzzle_id=="truth":_truth()
 else:_light()
 _label(root,feedback,Vector2(24,468),Vector2(610,48),18,P.GOLD)
 _btn(root,"复原",Vector2(658,478),Vector2(108,37),19,"reset",_reset)
 _btn(root,"核对证据" if puzzle_id=="truth" else "确认光痕",Vector2(778,478),Vector2(172,39),20,"submit",_submit)
func _truth():
 _label(root,"选择一句判断，再联系支持它的两份事实。完成后统一核对。",Vector2(22,47),Vector2(925,34),19,SUB)
 for i in 2:
  var y=89+i*188
  var panel=P.panel(root,Vector2(20,y),Vector2(350,176),Color("#40372f"),P.GOLD if progress.claim==i else Color("#857256"))
  _btn(panel,M.CLAIMS[i][0],Vector2(10,8),Vector2(330,38),21,"claim"+str(i),_claim.bind(i),progress.claim==i)
  _label(panel,M.CLAIMS[i][1],Vector2(13,49),Vector2(322,63),21)
  var a:Array=progress.assignments[i]
  for k in 2:
   var pos=Vector2(10+k*168,120)
   if k<a.size():_btn(panel,M.EVIDENCE[str(a[k])][0],pos,Vector2(160,43),18,"remove"+str(i)+str(k),_remove.bind(i,str(a[k])),true)
   else:
    P.panel(panel,pos,Vector2(160,43),Color("#273236"),Color("#8b785c"),3)
    _label(panel,"待联系的事实",pos+Vector2(9,0),Vector2(141,43),17,SUB)
 var ids=["photo","seal","cup","fragment","print","grain"]
 for j in ids.size():
  var key=ids[j];var x=385+(j%2)*286;var y=89+int(j/2)*122
  var assigned:=false
  for i in 2:assigned=assigned or progress.assignments[i].has(key)
  var card=P.panel(root,Vector2(x,y),Vector2(275,112),Color("#30404a"),Color("#8c7854"),4)
  _btn(card,M.EVIDENCE[key][0]+(" · 已联系" if assigned else ""),Vector2(7,7),Vector2(261,37),19,"evidence_"+key,_attach.bind(key),assigned)
  _label(card,M.EVIDENCE[key][1],Vector2(12,43),Vector2(250,65),17,INK)
class BeamView extends Control:
 var progress:Dictionary
 func setup(p:Dictionary):
  progress=p;mouse_filter=Control.MOUSE_FILTER_IGNORE
 func _draw():
  # Physical timber jamb and two worn notches on its lower ledge.
  draw_rect(Rect2(0,0,596,390),Color("#343c42"))
  draw_rect(Rect2(13,12,570,362),Color("#694e36"))
  draw_rect(Rect2(29,25,538,335),Color("#98764e"))
  draw_rect(Rect2(52,45,492,232),Color("#2b435a"))
  for i in range(24):
   var x=56+float(i)*20
   draw_line(Vector2(x,74+sin(i)*8),Vector2(x+18,64+sin(i)*9),Color("#4b6b80"),2,true)
  draw_circle(Vector2(110,77),18,Color("#e0d0a5"))
  draw_line(Vector2(175,137),Vector2(301,137),Color("#493f32"),13,true)
  for i in 5:
   var x=182+i*28
   draw_line(Vector2(x,130),Vector2(x,145),Color("#ae9670"),2)
  var points=M.plate_points(progress);var q=M.projection(progress)
  if points.size()!=2:return
  var c=M.plate_center(progress);draw_circle(c,18,Color("#6e8a92"))
  draw_line(points[0],points[1],Color("#bfdded"),9,true)
  draw_circle(points[0],4,Color("#e7e0bf"));draw_circle(points[1],4,Color("#e7e0bf"))
  draw_line(Vector2(110,77),c,Color(.91,.84,.60,.35),3,true)
  for i in 2:
   draw_line(points[i],q[i],Color(.74,.87,1,.43),4,true)
   draw_circle(q[i],8,Color(.79,.91,1,.75))
   var target:Vector2=M.TARGET_POINTS[i]
   draw_arc(target,10,0,TAU,25,Color("#4c392b"),3,true)
   draw_arc(target,12,0,TAU,25,Color("#d0af73"),1.4,true)
  draw_line(M.TARGET_POINTS[0],M.TARGET_POINTS[1],Color("#75583d"),1.25,true)
func _light():
 _label(root,"旧框的两处磨痕曾接住月光。移动并转动框上玻璃，使两道投影分别落进磨痕。",Vector2(22,47),Vector2(925,37),19,SUB)
 var model=BeamView.new();model.position=Vector2(18,88);model.size=Vector2(596,390);model.setup(progress);root.add_child(model)
 var side=P.panel(root,Vector2(628,92),Vector2(321,353),Color("#373b36"),Color("#8b7554"))
 _label(side,"框上玻璃的卡槽",Vector2(12,13),Vector2(297,36),24,P.GOLD)
 _label(side,"沿木轨平移玻璃",Vector2(12,67),Vector2(297,32),21)
 _btn(side,"左移",Vector2(17,108),Vector2(136,49),22,"slide_left",_move.bind("slide",-1))
 _btn(side,"右移",Vector2(169,108),Vector2(136,49),22,"slide_right",_move.bind("slide",1))
 _label(side,"转动玻璃的边缘",Vector2(12,181),Vector2(297,32),21)
 _btn(side,"向左转",Vector2(17,220),Vector2(136,49),21,"turn_left",_move.bind("angle",-1))
 _btn(side,"向右转",Vector2(169,220),Vector2(136,49),21,"turn_right",_move.bind("angle",1))
 _label(side,"玻璃不会消耗。光线会跟随真实位置与角度变化。",Vector2(15,285),Vector2(292,63),18,SUB)
