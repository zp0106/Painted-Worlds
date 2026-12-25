extends SceneTree
const State=preload("res://core/story_state.gd")
var failures=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String):
 print("PASS " if ok else "FAIL ", label)
 if not ok:failures+=1
func find(s,id:String)->Dictionary:
 for h in s.current().hotspots:
  if h.id==id:return h
 return {}
func run():
 var s=State.new();s.setup("res://content/mvp.json")
 var gm=load("res://core/gm_fixture.gd").new();var e=gm.build(s.data)
 check(gm.failure.is_empty() and e.size()==43,"all existing scene transitions")
 if not gm.failure.is_empty():print(gm.failure);quit(1);return
 s.restore(e.c1_living.duplicate(true))
 check(not s.act("living_window_link").ok and s.scene=="c1_living","physical window cannot bypass conversation")
 s.act("living_mara");check(s.act("living_window_link").ok and s.scene=="c1_window","same window is an actual navigation target")
 check(not s.act("window_pantry_door").ok and s.scene=="c1_window","physical pantry door preserves observation gate")
 s.act("window_wipe");check(s.flags.has("c1_window_clear") and s.act("window_pantry_door").ok and s.scene=="c1_pantry","after wiping the visible door connects to pantry")
 check(s.act("pantry_return_door").ok and s.scene=="c1_window" and s.current().art=="c1_window_clear.jpg","physical return doorway retains wiped glass")
 check(s.act("window_pantry_door").ok and s.scene=="c1_pantry","door supports return without repeating puzzle")
 s.restore(e.c1_bedroom.duplicate(true));check(find(s,"bedroom_window").rect[0]==570,"window hotspot follows model projection")
 s.select("window_latch");check(s.act("bedroom_window").ok and s.current().art=="c1_bedroom_fixed.jpg","bedroom lighting and open window variant")
 s.restore(e.c1_living.duplicate(true));s.flags.append("c1_window_clear");check(s.current().art=="c1_living_clear.jpg","return living room displays same cleared state")
 quit(failures)
