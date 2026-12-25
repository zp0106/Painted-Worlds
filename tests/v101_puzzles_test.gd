extends SceneTree
var fails:=0
func check(n:String,ok:bool):
 print("PASS " if ok else "FAIL ",n)
 if not ok:fails+=1
func _initialize():call_deferred("run")
func run():
 var s=load("res://core/story_state.gd").new();s.setup("res://content/mvp.json")
 check("windmill interior exists",s.data.scenes.has("c1_mill_inside"))
 if not s.data.scenes.has("c1_mill_inside"):quit(1);return
 s.scene="c1_fork";s.inventory=["letter","glass","old_photo"];s.flags=["c1_entry_tracks"]
 s.act("fork_left");s.act("fork_right");s.act("fork_tracks")
 check("false routes are safe and don't proceed",s.act("fork_left_route").ok and s.act("fork_right_route").ok and s.scene=="c1_fork" and not s.flags.has("c1_fork_proven"))
 check("observations support correct physical path",s.act("fork_center").ok and s.scene=="c1_mill")
 s.act("mill_wings");s.act("mill_rope");s.act("mill_brake")
 check("exterior cannot unlock bridge with a single click",not s.flags.has("c1_wind_free") and not s.act("to_bridge").ok)
 check("mill door enters real interior",s.act("mill_enter").ok and s.scene=="c1_mill_inside")
 check("no brake bypass",not s.act("inside_brake").ok or not s.flags.has("c1_wind_free"))
 check("acquire local rope and hook",s.act("inside_rope").ok and s.act("inside_hook").ok and s.has_item("mill_rope_item") and s.has_item("mill_hook"))
 check("wrong combination is harmless",not s.combine_pair("letter","mill_hook").ok)
 check("uninspected items don't combine",not s.combine_pair("mill_hook","mill_rope_item").ok)
 s.inspect_item("mill_hook","front");s.inspect_item("mill_rope_item","front");s.act("inside_note");s.act("inside_brake")
 check("combination order independent",s.combine_pair("mill_hook","mill_rope_item").ok and s.has_item("mill_pull") and not s.has_item("mill_hook") and not s.has_item("mill_rope_item"))
 s.select("mill_pull");s.act("inside_brake")
 check("brake operated with assembled tool; no cross-chapter inventory",s.flags.has("c1_wind_free") and not s.has_item("mill_pull"))
 check("exit returns to windmill",s.act("inside_exit").ok and s.scene=="c1_mill")
 check("bridge unlocked after repair",s.act("to_bridge").ok and s.scene=="c1_bridge")
 check("save roundtrip preserves repaired flag",s.restore(s.snapshot()) and s.flags.has("c1_wind_free"))
 s.scene="c1_mill";s.flags=["c1_wind_free"];s.inventory=["letter","glass","old_photo"];s.archived=[]
 check("old V1.0 solved save can continue without new puzzle",s.restore(s.snapshot()) and s.act("to_bridge").ok)
 s.scene="c1_kitchen";s.flags=[];s.inventory=["old_photo"];s.archived=[]
 s.act("kitchen_table");s.inspect_item("old_photo","front");s.select("old_photo");s.act("kitchen_table")
 check("photo alone cannot solve without independent evidence",not s.flags.has("c1_photo_matched"))
 if not s.selected.is_empty():s.select(s.selected)
 s.act("kitchen_cups");s.act("kitchen_chair");s.select("old_photo")
 check("cups chairs table and photo support match",s.act("kitchen_table").ok and s.flags.has("c1_photo_matched") and s.has_item("old_photo"))
 check("original chapter checkpoint still completes",s.act("stage_done").ok and s.flags.has("c1_part1_complete"))
 print("V101 puzzle failures ",fails);quit(1 if fails else 0)
