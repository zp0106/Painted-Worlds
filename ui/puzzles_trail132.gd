extends Control
signal changed(id:String,progress:Dictionary)
signal completed(id:String,progress:Dictionary)
signal closed
const M=preload("res://core/puzzles_trail132.gd")
const P=preload("res://ui/palette.gd")
const DIM=Vector2(970,526)
const SOURCE_ART=["c1_entry.jpg","c1_fork.jpg","c1_bridge.jpg","c1_path.jpg"]
const SOURCE_RECTS=[Rect2(360,300,215,255),Rect2(430,350,180,190),Rect2(644,213,148,55),Rect2(450,312,235,235)]
var progress:Dictionary
var active:=-1
var msg:=""
var done:=false
var root:Control
func setup(id:String,viewport:Vector2,saved:Dictionary,_context:Dictionary):
 size=viewport;mouse_filter=Control.MOUSE_FILTER_STOP
 progress=saved.duplicate(true) if M.valid(saved) else M.initial(id);active=-1;done=false;msg="";_render()
func _wrap(parent,text,pos,dim,fs=17,col=P.PALE):
 var l=P.label(parent,text,pos,dim,fs,col);l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;return l
func _change(q:Dictionary):
 progress=q;changed.emit("trail_deduction",progress.duplicate(true));msg="";_render()
func _pick(i:int):active=i;msg="";_render()
func _place(i:int):
 if active<0:
  msg="先选择右边的一段痕迹，再点左边的位置。";_render();return
 var q=M.place(progress,i,active);active=-1;_change(q)
func _flip(i:int):_change(M.flip(progress,i))
func _submit():
 if done:return
 if M.check("trail_deduction",progress):done=true;completed.emit("trail_deduction",progress.duplicate(true))
 else:msg="鞋形、泥地位置或行走方向还不能组成同一条路线。再比对原先的记录。";_render()
func _render():
 for c in get_children():remove_child(c);c.queue_free()
 root=Control.new();root.size=DIM;var k=minf(1.,minf((size.x-14)/DIM.x,(size.y-14)/DIM.y));root.scale=Vector2.ONE*k;root.position=(size-DIM*k)/2;add_child(root)
 P.panel(root,Vector2.ZERO,DIM,Color("#263a3d"),Color("#ad946e"),8)
 _wrap(root,"田埂 · 重建两人的路线",Vector2(18,6),Vector2(650,37),27,P.GOLD)
 P.button(root,"返回",Vector2(831,8),Vector2(119,38),18).pressed.connect(func():closed.emit())
 _wrap(root,"从右边挑选四段一致的痕迹，放入左边四个位置；脚尖要朝行进方向。",Vector2(20,44),Vector2(930,40),18)
 for i in 4:
  var y=91+i*91
  var panel=P.panel(root,Vector2(18,y),Vector2(485,83),Color("#343a36"),Color("#7d785d"))
  var atlas=AtlasTexture.new();atlas.atlas=load("res://art/"+SOURCE_ART[i]);atlas.region=SOURCE_RECTS[i]
  P.texture(panel,atlas,Vector2(6,7),Vector2(72,68))
  _wrap(panel,M.STAGES[i],Vector2(82,0),Vector2(140,24),18,P.GOLD)
  _wrap(panel,M.FACTS[i],Vector2(82,24),Vector2(144,57),14)
  var c:int=int(progress.order[i])
  var desc="放入痕迹" if c<0 else str(M.CARDS[c][0])+" · "+("朝前" if int(M.CARDS[c][3])==int(progress.turns[i]) else "朝后")
  var slot=P.button(panel,desc,Vector2(231,12),Vector2(159,60),18);slot.pressed.connect(_place.bind(i))
  var flip=P.button(panel,"转向",Vector2(397,12),Vector2(80,60),17);flip.disabled=c<0;flip.pressed.connect(_flip.bind(i))
 for i in M.CARDS.size():
  var card:Array=M.CARDS[i];var x=518+(i%2)*218;var y=88+floori(float(i)/2)*94
  var direction="↑" if int(card[3])==0 else "↓"
  var label=direction+" "+str(card[0])+"\n"+str(card[1])+"\n"+str(card[2])
  var b=P.button(root,label,Vector2(x,y),Vector2(209,84),18)
  if active==i:b.add_theme_stylebox_override("normal",P.style(Color("#625a40"),P.GOLD,5,2))
  elif progress.order.has(i):b.add_theme_stylebox_override("normal",P.style(Color("#34453b"),Color("#9cae76"),5,2))
  b.pressed.connect(_pick.bind(i))
 _wrap(root,msg,Vector2(20,467),Vector2(650,50),17,P.GOLD)
 P.button(root,"重置",Vector2(676,470),Vector2(100,40),18).pressed.connect(func():active=-1;_change(M.initial("trail_deduction")))
 P.button(root,"核对路线",Vector2(788,470),Vector2(162,40),20).pressed.connect(_submit)
