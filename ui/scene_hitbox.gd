extends Button
## Pointer input and keyboard accessibility share the same invisible target.
var click_at:=Vector2.ZERO
var keyboard_focus:=false
func _ready():
 var empty=StyleBoxEmpty.new()
 for key in ["normal","hover","pressed","focus","disabled","hover_pressed"]:
  add_theme_stylebox_override(key,empty)
 click_at=size/2
 focus_entered.connect(func():keyboard_focus=Input.is_key_pressed(KEY_TAB) or Input.is_key_pressed(KEY_LEFT) or Input.is_key_pressed(KEY_RIGHT) or Input.is_key_pressed(KEY_UP) or Input.is_key_pressed(KEY_DOWN);queue_redraw())
 focus_exited.connect(func():keyboard_focus=false;queue_redraw())
func _gui_input(event:InputEvent):
 if event is InputEventMouseButton and event.pressed:
  click_at=event.position;keyboard_focus=false;queue_redraw()
 elif event is InputEventScreenTouch and event.pressed:
  click_at=event.position;keyboard_focus=false;queue_redraw()
 elif event is InputEventKey:
  click_at=size/2;keyboard_focus=has_focus();queue_redraw()
func _draw():
 if keyboard_focus and has_focus():
  draw_circle(size/2,5.0,Color(1.0,.88,.63,.78),true,-1.0,true)
  draw_circle(size/2,9.0,Color(1.0,.88,.63,.13),true,-1.0,true)
