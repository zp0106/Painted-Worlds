extends Control
## The introductory picture is a quiet narrative anchor, not a revealed ending.
signal begin_new
signal resume
signal options
signal exit_requested
signal gm_requested
var version_taps:=0
const SafeView=preload("res://ui/safe_view.gd")
const P=preload("res://ui/palette.gd")
var has_save:=false
var canvas_size:=Vector2(1000,560)
var inset:Dictionary={}
func setup(viewport:Vector2,can_continue:bool,safe:Dictionary):
 canvas_size=viewport;size=viewport;has_save=can_continue;inset=safe;mouse_filter=Control.MOUSE_FILTER_STOP;_rebuild()
func _rebuild():
 for c in get_children():remove_child(c);c.queue_free()
 var panoramic=canvas_size.x/canvas_size.y>1.79
 var bg=P.texture(self,load("res://art/title-wide.jpg" if panoramic else "res://art/title.jpg"),Vector2.ZERO,canvas_size);bg.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_COVERED
 var atmosphere=preload("res://ui/title_atmosphere.gd").new();atmosphere.size=canvas_size;atmosphere.art_width=1720.0 if panoramic else 1000.0;add_child(atmosphere)
 var shade=ColorRect.new();shade.color=Color(0.028,.06,.10,.14);shade.size=canvas_size;shade.mouse_filter=Control.MOUSE_FILTER_IGNORE;add_child(shade)
 var w=340.0;var h=328.0 if not SafeView.desktop() else 382.0
 var at=Vector2(clampf(canvas_size.x*.67,16.0,canvas_size.x-w-maxf(20.0,float(inset.get("r",0))+14.0)),clampf((canvas_size.y-328.0)/2,12.0,canvas_size.y-h-12.0))
 if canvas_size.x<800:at.x=(canvas_size.x-w)/2
 var panel=P.panel(self,at,Vector2(w,h),Color("#101b29df"),Color("#ad9065"),10)
 var l=P.label(panel,"绘境解谜",Vector2(18,20),Vector2(304,56),40,P.GOLD);l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
 l=P.label(panel,"循着画中的痕迹",Vector2(18,83),Vector2(304,38),21);l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
 P.button(panel,"开始游戏",Vector2(45,140),Vector2(250,46),24).pressed.connect(func():begin_new.emit())
 var b=P.button(panel,"继续游戏",Vector2(45,196),Vector2(250,46),24);b.disabled=not has_save;b.pressed.connect(func():resume.emit())
 P.button(panel,"设置",Vector2(45,252),Vector2(250,43),22).pressed.connect(func():options.emit())
 if SafeView.desktop():P.button(panel,"退出游戏",Vector2(45,306),Vector2(250,43),22).pressed.connect(func():exit_requested.emit())
 var version=P.button(self,"V"+str(ProjectSettings.get_setting("application/config/version")),Vector2(maxf(14,float(inset.get("l",0))+10),canvas_size.y-38-maxf(0,float(inset.get("b",0)))),Vector2(106,30),18)
 version.alignment=HORIZONTAL_ALIGNMENT_LEFT;version.focus_mode=Control.FOCUS_NONE;version.modulate.a=.74
 var empty=StyleBoxEmpty.new()
 for key in ["normal","hover","pressed","focus","hover_pressed"]:version.add_theme_stylebox_override(key,empty)
 version.add_theme_color_override("font_color",P.PALE);version.add_theme_color_override("font_hover_color",P.PALE);version.add_theme_color_override("font_pressed_color",P.PALE)
 version.pressed.connect(_version_pressed)
func _version_pressed():
 version_taps+=1
 if version_taps>=7:version_taps=0;gm_requested.emit()
