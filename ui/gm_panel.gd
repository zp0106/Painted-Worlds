extends Control
## Internal test navigator. The mode operates exclusively on replay snapshots.
signal jump_requested(scene:String,solved:bool)
signal preview_requested(chapter:String)
signal exit_requested
signal close_requested
const P=preload("res://ui/palette.gd")
var solved_mode:=true
var scenes:Dictionary={}
var entrances:Dictionary={}
var finished:Dictionary={}
var current_scene:=""
var list:GridContainer
var selector:Button
func setup(viewport:Vector2,data:Dictionary,available:Dictionary,solved:Dictionary,current:String,free:bool):
 size=viewport;mouse_filter=Control.MOUSE_FILTER_IGNORE
 scenes=data.get("scenes",{});entrances=available;finished=solved;current_scene=current;solved_mode=free
 var dim=Vector2(minf(870.0,viewport.x-28),minf(500.0,viewport.y-28))
 var panel=P.panel(self,(viewport-dim)/2,dim,Color("#1b2934"),P.GOLD,9)
 var title=P.label(panel,"GM · 独立测试",Vector2(20,8),Vector2(dim.x-40,44),28,P.GOLD)
 title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
 var caption=P.label(panel,"不影响正式存档 · 自由选择分镜",Vector2(20,50),Vector2(dim.x-40,31),18)
 caption.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
 selector=P.button(panel,"",Vector2(18,90),Vector2(250,38),18)
 selector.pressed.connect(func():solved_mode=not solved_mode;_refresh())
 P.button(panel,"关闭",Vector2(dim.x-118,90),Vector2(100,38),18).pressed.connect(func():close_requested.emit())
 var scroll=ScrollContainer.new();scroll.position=Vector2(18,140);scroll.size=Vector2(dim.x-36,dim.y-218)
 scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED;panel.add_child(scroll)
 list=GridContainer.new();list.columns=3;list.size_flags_horizontal=Control.SIZE_EXPAND_FILL;list.add_theme_constant_override("h_separation",8);list.add_theme_constant_override("v_separation",8);scroll.add_child(list)
 var button_width=(dim.x-64)/3
 for scene in entrances:
  var label:String=str(scenes[scene].get("title",scene))
  # Include chapter identity, keep long existing location/title words clipped.
  var prefix="序 · " if str(scenes[scene].get("chapter","prologue"))=="prologue" else "一 · "
  var b=P.button(list,prefix+label,Vector2.ZERO,Vector2(button_width,45),17)
  b.custom_minimum_size=Vector2(button_width,45);b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
  b.pressed.connect(func():jump_requested.emit(scene,solved_mode and finished.has(scene)))
 var y=dim.y-62
 var bw=(dim.x-60)/4.0
 P.button(panel,"序章标题",Vector2(18,y),Vector2(bw,45),18).pressed.connect(func():preview_requested.emit("prologue"))
 P.button(panel,"第一章标题",Vector2(26+bw,y),Vector2(bw,45),18).pressed.connect(func():preview_requested.emit("chapter_1"))
 var replay=P.button(panel,"重玩当前",Vector2(34+2*bw,y),Vector2(bw,45),18);replay.disabled=not entrances.has(current_scene)
 replay.pressed.connect(func():jump_requested.emit(current_scene,false))
 P.button(panel,"退出 GM",Vector2(42+3*bw,y),Vector2(bw,45),18).pressed.connect(func():exit_requested.emit())
 _refresh()
func _refresh():
 selector.text="已解 · 自由体验" if solved_mode else "未解 · 重玩谜题"
