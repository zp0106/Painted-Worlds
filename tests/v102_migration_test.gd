extends SceneTree
var fails:=0
func check(n:String,ok:bool):
 print("PASS " if ok else "FAIL ",n)
 if not ok:fails+=1
func _initialize():call_deferred("run")
func run():
 var s=load("res://core/story_state.gd").new();s.setup("res://content/mvp.json")
 s.scene="c1_kitchen";s.inventory=["letter","glass","old_photo"]
 s.flags=["complete","prologue_complete","c1_wind_free","c1_bridge_fixed","c1_photo_matched","c1_part1_complete","c1_fork_proven","c1_entry_tracks","c1_fork_left","c1_fork_right","c1_fork_tracks"]
 var old=s.snapshot()
 old.journal=[{"id":"action:fork_left","title":"石墙","text":"矮石墙堵住泥路。"}]
 check("legacy migration preserves later progress",s.restore(old) and s.scene=="c1_kitchen" and s.flags.has("c1_part1_complete") and s.inventory==old.inventory)
 check("old notes no longer describe removed wall",not s.journal[0].text.contains("石墙"))
 s.scene="c1_mill";check("legacy route remains accessible",s.act("to_bridge").ok and s.scene=="c1_bridge");s.act("back_mill")
 check("legacy can enter previously fixed interior",s.act("mill_enter").ok and s.scene=="c1_mill_inside")
 check("legacy explicitly gets optional replay",s.current().hotspots.any(func(h):return h.id=="inside_replay"))
 if not s.act("inside_replay").ok:quit(1);return
 check("replay stays local and offers rope/hook",s.flags.has("c1_replay_active") and s.flags.has("c1_wind_free") and s.flags.has("c1_part1_complete") and s.current().art=="c1_mill_inside.jpg")
 check("fixed hotspot hidden during replay",not s.current().hotspots.any(func(h):return h.id=="inside_brake_fixed"))
 check("legacy can take hook and rope",s.act("inside_rope").ok and s.act("inside_hook").ok and s.has_item("mill_rope_item") and s.has_item("mill_hook"))
 check("partial replay save restores",s.restore(s.snapshot()) and s.flags.has("c1_replay_active") and s.current().art=="c1_mill_inside_both_taken.jpg" and s.has_item("mill_hook"))
 s.act("inside_note");s.act("inside_brake");s.inspect_item("mill_hook","front");s.inspect_item("mill_rope_item","front")
 check("replay actual combination",s.combine_pair("mill_hook","mill_rope_item").ok and s.has_item("mill_pull"))
 s.select("mill_pull");check("successful replay retains progression",s.act("inside_brake").ok and not s.flags.has("c1_replay_active") and s.flags.has("c1_wind_free") and s.flags.has("c1_part1_complete") and s.inventory==old.inventory)
 check("completed replay presents fitted artwork",s.current().art=="c1_mill_inside_fixed.jpg" and not s.current().hotspots.any(func(h):return h.id=="inside_replay"))
 check("completed save reload stable",s.restore(s.snapshot()) and not s.flags.has("c1_legacy_mill"))
 s.reset();s.scene="c1_mill_inside";check("fresh saves have normal puzzle not replay",not s.current().hotspots.any(func(h):return h.id=="inside_replay") and s.current().hotspots.any(func(h):return h.id=="inside_rope"))
 check("narrative has no embedded chapter title",not s.transition_text("crossing","c1_entry").contains("第一章"))
 print("V102 migration failures ",fails);quit(1 if fails else 0)
