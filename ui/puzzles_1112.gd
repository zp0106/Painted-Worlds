extends Control
## Two tactile/deduction closeups. No candidate grading or solution display.
signal changed(id:String,progress:Dictionary)
signal completed(id:String,progress:Dictionary)
signal closed
const M=preload("res://core/puzzles_1112.gd")
const P=preload("res://ui/palette.gd")
const DIM=Vector2(930,500)
const INK=Color("#594a35")
const PAPER=Color("#cbbb91")
const PALE_PAPER=Color("#e2d3ad")
var puzzle_id:=""
var draft:Dictionary={}
var selected:=-1
var locked:=false
var note:=""
var frame_root:Control

func setup(id:String,viewport:Vector2,progress:Dictionary,_context:Dictionary):
 puzzle_id=id
 draft=progress.duplicate(true) if M.valid_progress(id,progress) else M.initial(id)
 # Only actual fields are stored in save, not transient selection or UI feedback.
 if id=="postmark":
  draft={"pieces":draft.pieces.duplicate(),"turns":draft.turns.duplicate()}
 elif id=="ledger":
  draft={"dates":draft.dates.duplicate(),"times":draft.times.duplicate()}
 size=viewport
 mouse_filter=MOUSE_FILTER_STOP
 selected=-1;locked=false;note=""
 _render()

func _clear_children():
 for child:Node in get_children():
  remove_child(child)
  child.queue_free()

func _label(parent:Node,value:String,pos:Vector2,dim:Vector2,fs:int,colour:Color,wrap:=false)->Label:
 var l:Label=P.label(parent,value,pos,dim,fs,colour)
 if wrap:
  l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
  l.vertical_alignment=VERTICAL_ALIGNMENT_TOP
 return l

func _render():
 _clear_children()
 var shade=ColorRect.new()
 shade.color=Color(0.03,0.045,0.05,.76)
 shade.size=size;shade.mouse_filter=MOUSE_FILTER_IGNORE;add_child(shade)
 var s:float=minf(1.0,minf((size.x-14.0)/DIM.x,(size.y-14.0)/DIM.y))
 frame_root=P.panel(self,(size-DIM*s)/2,DIM,Color("#283936"),Color("#c3ab77"),10)
 frame_root.scale=Vector2(s,s)
 if puzzle_id=="postmark":
  _postmark()
 elif puzzle_id=="ledger":
  _ledger()
 else:
  _label(frame_root,"没有可查看的记录。",Vector2(25,30),Vector2(800,42),25,P.PALE,false)
  P.button(frame_root,"返回",Vector2(25,445),Vector2(145,40),22).pressed.connect(func():closed.emit())

func _postmark():
 _label(frame_root,"收信篮里的残纸",Vector2(24,9),Vector2(460,48),29,P.GOLD)
 _label(frame_root,"邮戳复原",Vector2(680,15),Vector2(225,35),22,P.PALE)
 # A dark wooden/linen backing for the actual paper pieces. No numbered slots.
 var mat:Panel=P.panel(frame_root,Vector2(24,66),Vector2(416,409),Color("#24302c"),Color("#816f4c"),8)
 P.panel(mat,Vector2(9,9),Vector2(398,391),Color("#303e35"),Color("#4c4f3d"),5)
 var origin=Vector2(46,37)
 for j:int in 4:
  var i:int=int(draft.pieces[j])
  var path:String="res://assets/puzzles/postmark_piece_"+str(i)+".svg"
  var tex:Texture2D=load(path) as Texture2D
  var pos:Vector2=origin+Vector2(float(j%2)*150.0,float(floori(float(j)/2.0))*150.0)
  # Original piece center stays 87,87 when rotated.
  var piece:TextureRect=P.texture(mat,tex,pos,Vector2(174,174))
  piece.pivot_offset=Vector2(87,87)
  piece.rotation_degrees=90.0*float(draft.turns[j])
  piece.mouse_filter=MOUSE_FILTER_IGNORE
 # Input hit rectangles do not move with torn tabs; they stay predictable and
 # large enough for touch while overlaying all four real texture pieces.
 for j:int in 4:
  var q=origin+Vector2(12.0+float(j%2)*150.0,12.0+float(floori(float(j)/2.0))*150.0)
  var b=Button.new();b.position=q;b.size=Vector2(150,150)
  b.focus_mode=Control.FOCUS_NONE
  b.add_theme_stylebox_override("normal",P.style(Color(0,0,0,0),Color("#e4ce92") if selected==j else Color(0,0,0,0),3,2 if selected==j else 0))
  b.add_theme_stylebox_override("hover",P.style(Color(.9,.8,.5,.05),Color("#a99b6b"),3,1))
  b.add_theme_stylebox_override("pressed",P.style(Color(.9,.8,.5,.10),P.GOLD,3,2))
  mat.add_child(b);b.pressed.connect(choose_post_slot.bind(j))
 # An original handwritten instruction note: teaches mechanics, not final answer.
 var guide=P.panel(frame_root,Vector2(459,71),Vector2(447,182),Color("#b8a47e"),Color("#85704d"),5)
 _label(guide,"一张信纸，四块碎片。",Vector2(14,12),Vector2(418,32),24,INK,false)
 _label(guide,"先点一块纸片，再点另一块交换。也可转动选中的纸片。",Vector2(14,54),Vector2(419,54),21,INK,true)
 _label(guide,"让撕裂边缘、墨迹和邮戳连成原样，最后确认整张纸。",Vector2(14,115),Vector2(419,57),20,INK,true)
 var select_msg="尚未选中纸片" if selected<0 else "已选中纸片：可转动，也可交换"
 _label(frame_root,select_msg,Vector2(472,267),Vector2(418,34),22,P.GOLD,false)
 var left=P.button(frame_root,"向左转",Vector2(471,307),Vector2(197,52),23)
 var right=P.button(frame_root,"向右转",Vector2(684,307),Vector2(208,52),23)
 left.disabled=selected<0 or locked;right.disabled=left.disabled
 left.pressed.connect(rotate_post.bind(-1));right.pressed.connect(rotate_post.bind(1))
 var message=_label(frame_root,note,Vector2(469,366),Vector2(433,43),20,P.PALE,true)
 message.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
 P.button(frame_root,"重置",Vector2(468,425),Vector2(114,45),21).pressed.connect(reset_puzzle)
 P.button(frame_root,"确认复原",Vector2(595,425),Vector2(172,45),23).pressed.connect(submit)
 P.button(frame_root,"离开",Vector2(782,425),Vector2(112,45),21).pressed.connect(func():closed.emit())

func _ledger_cell(parent:Control,pos:Vector2,dim:Vector2,label_text:String,is_selected:bool,row:int,key:String,value:int):
 var b=Button.new()
 b.position=pos;b.size=dim;b.text=label_text;b.focus_mode=Control.FOCUS_NONE
 b.add_theme_font_size_override("font_size",20)
 b.add_theme_color_override("font_color",Color("#f6e8c6") if is_selected else INK)
 b.add_theme_color_override("font_hover_color",Color("#f6e8c6") if is_selected else INK)
 b.add_theme_color_override("font_pressed_color",Color("#f6e8c6"))
 var fill=Color("#786b48") if is_selected else Color("#e0d0aa")
 var edge=Color("#564b33") if is_selected else Color("#b19b70")
 b.add_theme_stylebox_override("normal",P.style(fill,edge,3,2 if is_selected else 1))
 b.add_theme_stylebox_override("hover",P.style(Color("#b9a77e"),edge,3,1))
 b.add_theme_stylebox_override("pressed",P.style(Color("#786b48"),edge,3,2))
 parent.add_child(b)
 b.pressed.connect(assign_ledger.bind(row,key,value))

func _clue(parent:Control,n:int,value:String,y:float,h:float):
 var circle=P.panel(parent,Vector2(12,y+2),Vector2(25,25),Color("#8c7850"),Color("#69583e"),10)
 var digit=_label(circle,str(n),Vector2.ZERO,Vector2(25,25),17,PALE_PAPER,false)
 digit.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
 _label(parent,value,Vector2(47,y),Vector2(322,h),20,INK,true)

func _ledger():
 _label(frame_root,"账簿里的三日",Vector2(22,9),Vector2(475,48),29,P.GOLD)
 _label(frame_root,"复原日期与时刻",Vector2(656,15),Vector2(249,37),22,P.PALE)
 # Each page is aged paper, with spine, outer edges, ruled space, and ink evidence.
 var left=P.panel(frame_root,Vector2(20,64),Vector2(385,377),Color("#d3c29b"),Color("#8e7951"),4)
 var right=P.panel(frame_root,Vector2(410,64),Vector2(500,377),Color("#d9c9a0"),Color("#8e7951"),4)
 P.panel(frame_root,Vector2(404,64),Vector2(8,377),Color("#716347"),Color("#716347"),2)
 _label(left,"可互相印证的记录",Vector2(14,8),Vector2(360,32),25,INK,false)
 _clue(left,1,"还原的邮戳是10月24日，也是信送达的日子。",48,51)
 _clue(left,2,"两人晚餐在信页之前；单份采购在信页下一日的早市。",106,62)
 _clue(left,3,"木工每日17时散工，晚餐必在散工以后。",176,51)
 _clue(left,4,"收信夜的灯，按前一日晚餐的钟点点起；蜡烛烧过两格，信才送到。每格一小时。",235,93)
 _label(left,"三件事各在不同日期，钟点也不重复。",Vector2(14,332),Vector2(360,35),18,INK,true)
 var events:Array=["两人晚餐","信件送达","单份采购"]
 var days:Array=[23,24,25]
 var hours:Array=[7,17,19,21]
 for i:int in 3:
  var yy:float=10.0+120.0*float(i)
  _label(right,str(events[i]),Vector2(14,yy),Vector2(470,25),23,INK,false)
  _label(right,"十月",Vector2(15,yy+32),Vector2(64,35),19,INK,false)
  _label(right,"时刻",Vector2(15,yy+76),Vector2(64,35),19,INK,false)
  for j:int in days.size():
   var value:int=int(days[j])
   _ledger_cell(right,Vector2(80+float(j)*113.0,yy+29),Vector2(104,39),str(value)+"日",int(draft.dates[i])==value,i,"dates",value)
  for j:int in hours.size():
   var value:int=int(hours[j])
   _ledger_cell(right,Vector2(80+float(j)*102.0,yy+72),Vector2(96,39),"%02d:00"%value,int(draft.times[i])==value,i,"times",value)
  if i<2:P.panel(right,Vector2(14,yy+117),Vector2(470,1),Color("#b5a073"),Color("#b5a073"),0)
 _label(frame_root,note,Vector2(24,446),Vector2(488,43),19,P.PALE,true)
 P.button(frame_root,"清空",Vector2(526,451),Vector2(105,39),20).pressed.connect(reset_puzzle)
 P.button(frame_root,"核对记录",Vector2(641,451),Vector2(142,39),22).pressed.connect(submit)
 P.button(frame_root,"离开",Vector2(793,451),Vector2(105,39),20).pressed.connect(func():closed.emit())

func _mutation():
 note=""
 changed.emit(puzzle_id,draft.duplicate(true))
 _render()

func choose_post_slot(slot:int):
 if locked or puzzle_id!="postmark" or slot<0 or slot>=4:return
 if selected<0:
  selected=slot;_render();return
 if slot==selected:
  selected=-1;_render();return
 var old:Variant=draft.pieces[selected]
 draft.pieces[selected]=draft.pieces[slot];draft.pieces[slot]=old
 old=draft.turns[selected]
 draft.turns[selected]=draft.turns[slot];draft.turns[slot]=old
 selected=-1;_mutation()

func rotate_post(direction:int):
 if locked or puzzle_id!="postmark" or selected<0 or abs(direction)!=1:return
 draft.turns[selected]=posmod(int(draft.turns[selected])+direction,4)
 _mutation()

func assign_ledger(row:int,key:String,value:int):
 if locked or puzzle_id!="ledger" or row<0 or row>=3:return
 if key!="dates" and key!="times":return
 if key=="dates" and not M.DAYS.has(value):return
 if key=="times" and not M.HOURS.has(value):return
 draft[key][row]=0 if int(draft[key][row])==value else value
 _mutation()

func reset_puzzle():
 if locked:return
 selected=-1;draft=M.initial(puzzle_id);_mutation()

func submit():
 if locked:return
 if not M.check(puzzle_id,draft):
  note="纸片还未复原为一张连贯的邮戳。" if puzzle_id=="postmark" else "这些日期和时刻仍有冲突，再把整页记录核对一次。"
  _render()
  return
 locked=true
 completed.emit(puzzle_id,draft.duplicate(true))
