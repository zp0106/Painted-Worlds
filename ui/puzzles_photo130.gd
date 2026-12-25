extends Control
signal changed(id:String,progress:Dictionary)
signal completed(id:String,progress:Dictionary)
signal closed
const P=preload("res://ui/palette.gd")
const M=preload("res://core/puzzles_photo130.gd")
const FRAME=Vector2(970,526)
const PIECES=["photo_decoy_a","photo_right","photo_decoy_c"]
var id:String
var progress:Dictionary
var root:Control
var feedback=""
var done=false
func setup(puzzle_id:String,viewport:Vector2,saved:Dictionary,_context:Dictionary):
 id=puzzle_id;size=viewport;mouse_filter=Control.MOUSE_FILTER_STOP
 progress=saved.duplicate(true) if M.valid(saved) else M.initial(id)
 _render()
func _label(t:String,pos:Vector2,dim:Vector2,fs:int=20):
 var l=P.label(root,t,pos,dim,fs);l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;return l
func _btn(t:String,pos:Vector2,dim:Vector2,key:String,cb:Callable,sel=false):
 var b=P.button(root,t,pos,dim,20);b.name=key;b.pressed.connect(cb)
 if sel:b.add_theme_stylebox_override("normal",P.style(Color("#625a40"),P.GOLD,5,2))
 return b
func _change(k:String,v:int):
 progress[k]=v;feedback="";changed.emit(id,progress.duplicate(true));_render()
func _submit():
 if done:return
 if M.check(id,progress):done=true;completed.emit(id,progress.duplicate(true))
 else:feedback="纸边或画面没有吻合。不要强行拼接。";_render()
func _render():
 for c in get_children():remove_child(c);c.queue_free()
 root=Control.new();root.size=FRAME;var k=minf(1.,minf((size.x-14)/FRAME.x,(size.y-14)/FRAME.y));root.scale=Vector2.ONE*k;root.position=(size-FRAME*k)/2;add_child(root)
 P.panel(root,Vector2.ZERO,FRAME,Color("#243139"),P.GOLD,8)
 _label("相册 · 找回缺失的一半",Vector2(22,9),Vector2(750,36),27)
 _btn("返回场景",Vector2(824,10),Vector2(126,39),"return",func():closed.emit())
 _label("从三张残片挑出能补上撕边和画面的一张，转到正确方向。",Vector2(22,49),Vector2(925,36),20)
 P.panel(root,Vector2(22,92),Vector2(562,359),Color("#3e342c"),Color("#857256"))
 var anchor=Vector2(78,103);var dim=Vector2(450,337.5)
 var left=P.texture(root,load("res://assets/items/photo_left.svg"),anchor,dim);left.mouse_filter=Control.MOUSE_FILTER_IGNORE
 var right=P.texture(root,load("res://assets/items/"+PIECES[int(progress.piece)]+".svg"),anchor,dim)
 right.pivot_offset=dim/2;right.rotation=float(progress.turn)*PI/2;right.mouse_filter=Control.MOUSE_FILTER_IGNORE
 # Clip the rotated preview to the real workspace.
 var cp=Control.new();cp.position=Vector2(22,92);cp.size=Vector2(562,359);cp.clip_contents=true;cp.mouse_filter=Control.MOUSE_FILTER_IGNORE
 root.add_child(cp);root.move_child(cp,root.get_child_count()-3)
 left.reparent(cp);right.reparent(cp);left.position=anchor-cp.position;right.position=anchor-cp.position
 _label("相册中的三张残片",Vector2(601,90),Vector2(347,32),22)
 for i in 3:
  var x=602+i*115
  var b=_btn("",Vector2(x,129),Vector2(109,122),"piece_"+str(i),_change.bind("piece",i),progress.piece==i)
  var t=P.texture(b,load("res://assets/items/"+PIECES[i]+".svg"),Vector2(2,5),Vector2(105,89));t.mouse_filter=Control.MOUSE_FILTER_IGNORE
  var l=P.label(b,["甲","乙","丙"][i],Vector2(2,88),Vector2(105,28),19);l.mouse_filter=Control.MOUSE_FILTER_IGNORE
 _btn("向左转",Vector2(605,277),Vector2(162,47),"turn_left",func():_change("turn",(int(progress.turn)+3)%4))
 _btn("向右转",Vector2(784,277),Vector2(162,47),"turn_right",func():_change("turn",(int(progress.turn)+1)%4))
 _label("同时看撕裂的边缘、四格窗与桌线。",Vector2(605,344),Vector2(330,83),20)
 _label(feedback,Vector2(22,468),Vector2(610,48),18)
 _btn("复原",Vector2(658,478),Vector2(108,37),"reset",func():progress=M.initial(id);feedback="";changed.emit(id,progress.duplicate(true));_render())
 _btn("拼合照片",Vector2(778,478),Vector2(172,39),"submit",_submit)
