extends SceneTree
var fails:=0
func check(n:String,ok:bool):
 print("PASS " if ok else "FAIL ",n)
 if not ok:fails+=1
func _initialize():call_deferred("run")
func run():
 var s=load("res://core/story_state.gd").new();s.setup("res://content/mvp.json")
 s.inventory=["letter","moon_seal"]
 check("wax seal and letter combine immediately",s.combine_pair("letter","moon_seal").ok and s.flags.has("seal_matched"))
 s.reset();s.inventory=["brass_ring","mirror_plate"]
 check("reflector fits immediately without reading notes",s.combine_pair("brass_ring","mirror_plate").ok and s.has_item("optical_reflector"))
 s.reset();s.inventory=["mill_rope_item","mill_hook"]
 check("rope and hook combine immediately",s.combine_pair("mill_hook","mill_rope_item").ok and s.has_item("mill_pull"))
 s.reset();s.scene="c1_bridge";s.inventory=["wood_wedge"];s.act("bridge_board");s.select("wood_wedge")
 check("wood wedge fits without inspection",s.act("bridge_board").ok and s.flags.has("c1_bridge_fixed") and not s.has_item("wood_wedge"))
 s.reset();s.inventory=["card","glass"]
 check("hidden pigment still needs actual back-side evidence",not s.combine_pair("card","glass").ok)
 s.inspect_item("card","back");check("pigment works after turning card",s.combine_pair("card","glass").ok)
 s.reset();s.scene="c1_fork";s.flags=["c1_entry_tracks"]
 check("no false branch actions",not s.current().hotspots.any(func(h):return h.id in ["fork_left","fork_right","fork_left_route","fork_right_route"]))
 check("single road still requires actual footprint observation",not s.act("fork_center").ok)
 s.act("fork_tracks");check("matching actual tracks allows the route",s.act("fork_center").ok and s.scene=="c1_mill")
 s.scene="c1_fork";var old=s.snapshot();old.journal=[{"id":"action:fork_left","title":"旧路","text":"左路弯向疏林。"}]
 check("previously completed route stays traversable",s.restore(old) and s.act("fork_center").ok)
 check("obsolete branch note is removed",not s.journal.any(func(j):return j.id=="action:fork_left"))
 print("V103 interaction failures ",fails);quit(1 if fails else 0)
