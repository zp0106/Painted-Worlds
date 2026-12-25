extends SceneTree
const View=preload("res://ui/mechanism_view.gd")
const State=preload("res://core/story_state.gd")
var fails:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String):
 print("PASS " if ok else "FAIL ",label)
 if not ok:fails+=1
func run():
 var view=View.new();root.add_child(view)
 var state=State.new()
 var data={"mechanism_visuals":[{"group":"c1_clock_time","slot":"hour","center":[700,180],"radius":42,"states":12,"style":"clock"}]}
 view.configure(data,state);await process_frame
 check(view.get_node_or_null("ClockMinute")!=null and view.get_node_or_null("ClockHour")!=null,"two physical clock hands")
 if view.get_node_or_null("ClockHour"):
  check(is_equal_approx(view.get_node("ClockHour").rotation,-PI/2),"zero starts at 12")
  state.mechanisms={"c1_clock_time":{"hour":9}}
  view.configure(data,state);await process_frame
  check(is_equal_approx(view.get_node("ClockHour").rotation,PI),"9 points left to 9 o'clock")
  check(is_equal_approx(view.get_node("ClockMinute").rotation,-PI/2),"minute remains at 12")
  check(view.get_node("ClockHour").position==Vector2(700,180),"hands anchored to painted dial")
 view.free();quit(fails)
