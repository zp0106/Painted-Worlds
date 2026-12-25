extends SceneTree
const State=preload("res://core/story_state.gd")
const Reg=preload("res://core/puzzle_registry.gd")
func _initialize():
 var errors=0
 var s=State.new();s.setup("res://content/mvp.json");s.scene="album";s.inventory=["letter","photo_left"]
 if not Reg.known("photo_fragment"):print("FAIL actual torn fragment alignment missing");quit(1);return
 var m=Reg.model("photo_fragment")
 s.select("photo_left")
 var r=s.act("album")
 if not r.ok or r.get("kind")!="puzzle":print("FAIL album launches actual puzzle");errors+=1
 var solutions=0
 for i in 3:
  for j in 4:
   if m.check("photo_fragment",{"piece":i,"turn":j}):solutions+=1
 if solutions!=1:print("FAIL fragment has no unique fit");errors+=1
 if s.complete_puzzle("photo_fragment",m.initial("photo_fragment")).ok:print("FAIL wrong fragment granted");errors+=1
 if not s.complete_puzzle("photo_fragment",m.solution("photo_fragment")).ok or s.has_item("old_photo") or not s.act("take_old_photo").ok or not s.has_item("old_photo") or s.has_item("photo_left"):print("FAIL correct fragment not awarded");errors+=1
 if s.combine_pair("photo_left","photo_right").ok:print("FAIL finished photo can be assembled twice");errors+=1
 print("PASS actual torn edge and orientation" if errors==0 else "FAIL photo puzzle")
 quit(errors)
