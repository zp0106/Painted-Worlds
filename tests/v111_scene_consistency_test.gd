extends SceneTree
const State=preload("res://core/story_state.gd")
const Registry=preload("res://core/puzzle_registry.gd")
var failures=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String):
 print("PASS " if ok else "FAIL ", label)
 if not ok:failures+=1
func hotspot(s,id:String)->Dictionary:
 for h in s.current().hotspots:
  if h.id==id:return h
 return {}
func run():
 var s=State.new();s.setup("res://content/mvp.json")
 var gm=load("res://core/gm_fixture.gd").new();var e=gm.build(s.data)
 check(gm.failure.is_empty() and e.size()==43,"43 scene paths intact")
 if not gm.failure.is_empty():print(gm.failure);quit(1);return
 s.restore(e.c1_window.duplicate(true));check(not s.act("window_latch").ok,"latch hidden until wiping")
 check(not s.flags.has("c1_window_view") and not s.act("to_pantry").ok,"latch cannot skip clearing glass")
 check(s.current().art=="c1_window.jpg","latch leaves fogged artwork")
 check(s.act("window_wipe").ok and s.current().art=="c1_window_clear.jpg" and s.act("to_pantry").ok,"wipe reveals actual view and permits advance")
 check(s.flags.has("c1_window_clear"),"wipe evidence retained")
 var old=e.c1_window.duplicate(true);old.flags.append("c1_window_view");s.restore(old)
 check(not s.act("to_pantry").ok and s.current().art=="c1_window.jpg","legacy latch-only at window can still wipe")
 old.scene="c1_pantry";s.restore(old);s.scene="c1_window"
 check(s.flags.has("c1_window_clear") and s.current().art=="c1_window_clear.jpg" and s.act("to_pantry").ok,"legacy downstream save retains cleared path")
 s.restore(e.c1_porch.duplicate(true));check(not hotspot(s,"porch_mara").is_empty(),"first encounter remains present");s.act("porch_coats");s.act("porch_mara")
 check(s.act("to_kitchen").ok,"porch transition");s.act("back_porch")
 check(s.current().art=="c1_porch_departed.jpg" and hotspot(s,"porch_mara").is_empty(),"woman leaves porch after kitchen entry")
 old=e.c1_living.duplicate(true);old.flags.erase("c1_porch_departed");s.restore(old);s.scene="c1_porch"
 check(s.current().art=="c1_porch_departed.jpg" and hotspot(s,"porch_mara").is_empty(),"legacy progressed save does not resurrect woman")
 s.restore(e.c1_workshop.duplicate(true));check(s.current().art=="c1_workshop.jpg","workshop initial state");s.act("workshop_record");check(s.complete_puzzle("workbench",Registry.model("workbench").solution("workbench")).ok,"workbench solved")
 check(s.current().art=="c1_workshop_released.jpg","released clamp artwork")
 var saved=s.snapshot();s.restore(saved);check(s.current().art=="c1_workshop_released.jpg","solved workshop persists")
 s.restore(e.c1_house.duplicate(true));check(hotspot(s,"house_window").rect[0]<440,"warm window interaction follows left window")
 quit(failures)
