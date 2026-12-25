extends Control
## A paged picker works identically with touch and mouse; no hidden scroll gesture.
signal jump_requested(scene:String,solved:bool)
signal preview_requested(chapter:String)
signal exit_requested
signal close_requested
const P=preload("res://ui/palette.gd")
const PAGE_SIZE=12
var solved_mode:=true
var scenes:Dictionary={}
var entrances:Dictionary={}
var finished:Dictionary={}
var current_scene:=""
var list:GridContainer
var selector:Button
var page_label:Label
var previous:Button
var following:Button
var entries:Array=[]
var page:=0
var button_width:=260.0
func setup(viewport:Vector2,data:Dictionary,available:Dictionary,solved:Dictionary,current:String,free:bool):
 size=viewport;mouse_filter=Control.MOUSE_FILTER_IGNORE
 scenes=data.get("scenes",{});entrances=available;finished=solved;current_scene=current;solved_mode=free
 entries=entrances.keys();page=maxi(0,entries.find(current_scene))/PAGE_SIZE
 var dim=Vector2(minf(870.0,viewport.x-28),minf(500.0,viewport.y-28))
 var panel=P.panel(self,(viewport-dim)/2,dim,Color("#1b2934"),P.GOLD,9)
 var title=P.label(panel,"GM · 独立测试",Vector2(20,8),Vector2(dim.x-40,44),28,P.GOLD)
 title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
 var caption=P.label(panel,"不影响正式存档 · 自由选择分镜",Vector2(20,50),Vector2(dim.x-40,31),18)
 caption.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
 selector=P.button(panel,"",Vector2(18,90),Vector2(250,38),18)
 selector.pressed.connect(func():solved_mode=not solved_mode;_refresh())
 previous=P.button(panel,"上一页",Vector2(290,90),Vector2(96,38),18)
 previous.pressed.connect(func():page-=1;_refresh_page())
 page_label=P.label(panel,"",Vector2(392,90),Vector2(90,38),19,P.PALE)
 page_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
 following=P.button(panel,"下一页",Vector2(487,90),Vector2(96,38),18)
 following.pressed.connect(func():page+=1;_refresh_page())
 P.button(panel,"关闭",Vector2(dim.x-118,90),Vector2(100,38),18).pressed.connect(func():close_requested.emit())
 list=GridContainer.new();list.position=Vector2(18,146);list.size=Vector2(dim.x-36,274);list.columns=3
 list.add_theme_constant_override("h_separation",8);list.add_theme_constant_override("v_separation",8);panel.add_child(list)
 button_width=(dim.x-64)/3
 var y=dim.y-62
 var bw=(dim.x-60)/4.0
 P.button(panel,"序章标题",Vector2(18,y),Vector2(bw,45),18).pressed.connect(func():preview_requested.emit("prologue"))
 P.button(panel,"第一章标题",Vector2(26+bw,y),Vector2(bw,45),18).pressed.connect(func():preview_requested.emit("chapter_1"))
 var replay=P.button(panel,"重玩当前",Vector2(34+2*bw,y),Vector2(bw,45),18);replay.disabled=not entrances.has(current_scene)
 replay.pressed.connect(func():jump_requested.emit(current_scene,false))
 P.button(panel,"退出 GM",Vector2(42+3*bw,y),Vector2(bw,45),18).pressed.connect(func():exit_requested.emit())
 _refresh();_refresh_page()
func _refresh_page():
 var pages=maxi(1,ceili(float(entries.size())/PAGE_SIZE))
 page=clampi(page,0,pages-1)
 page_label.text=str(page+1)+" / "+str(pages)
 previous.disabled=page==0;following.disabled=page==pages-1
 for c in list.get_children():list.remove_child(c);c.queue_free()
 for i in range(page*PAGE_SIZE,mini(entries.size(),(page+1)*PAGE_SIZE)):
  var scene:String=entries[i]
  var label:String=str(scenes[scene].get("title",scene))
  var prefix="序 · " if str(scenes[scene].get("chapter","prologue"))=="prologue" else "一 · "
  var b=P.button(list,prefix+label,Vector2.ZERO,Vector2(button_width,51),17)
  b.custom_minimum_size=Vector2(button_width,51);b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
  b.pressed.connect(func():jump_requested.emit(scene,solved_mode and finished.has(scene)))
func _refresh():
 selector.text="已解 · 自由体验" if solved_mode else "未解 · 重玩谜题"
