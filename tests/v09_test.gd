extends SceneTree
var fail:=0
func check(n:String,ok:bool):
 print("PASS " if ok else "FAIL ",n)
 if not ok:fail+=1
func _initialize():
 var s=load("res://core/story_state.gd").new();s.setup("res://content/mvp.json")
 check("18 interactive scenes",s.data.scenes.keys().filter(func(id):return not str(id).begins_with("c1_")).size()==18)
 check("menu art present",ResourceLoader.exists("res://art/title.jpg"))
 check("desk not a portrait",s.data.scenes.desk.hotspots[0].label!="无名自画像")
 var old={"schema":1,"scene":"lamp_repair","inventory":["letter","glass","old_photo"],"archived":["key","card","moon_seal","photo_left","photo_right","repair_key","lamp_lens"],"flags":["complete","painting_ready","studio_open","pigment_seen","prologue_12_complete","lens_fitted","reflector_mark","repair_box_open"],"sequence":[],"mechanisms":{"lamp_reflector":{"angle":2}}}
 check("old complete save usable",s.restore(old))
 check("old checkpoint leads onward",s.act("to_lane").ok and s.scene=="lane")
 if s.scene!="lane":quit(1);return
 check("moon gate needs clue",not s.act("relief_moon").ok)
 s.act("relief");s.select("glass");check("glass reveals relief",s.act("relief").ok)
 check("wrong relief does not grant ring",not s.act("relief_star").ok and not s.has_item("brass_ring"))
 check("matching relief grants ring",s.act("relief_moon").ok and s.has_item("brass_ring"));s.act("relief_moon")
 check("no duplicate ring",s.inventory.count("brass_ring")==1)
 check("lane leads tools",s.act("to_tools").ok and s.scene=="tools")
 check("toolbox requires observation",not s.act("tool_drawer").ok)
 s.act("tool_record");check("mirror plate acquired",s.act("tool_drawer").ok and s.has_item("mirror_plate"))
 check("reflection combined",s.combine_pair("brass_ring","mirror_plate").ok and s.has_item("optical_reflector") and not s.has_item("brass_ring"))
 check("tool room exit",s.act("to_optics").ok and s.scene=="optics")
 s.act("optics_diagram");s.select("optical_reflector");check("reflector mounted",s.act("optics_mount").ok and s.has_item("optical_reflector"))
 check("cannot align wrong direction",not s.act("optics_test").ok)
 s.act("optics_rotate");check("correct reflection",s.act("optics_test").ok and s.flags.has("optics_aligned"))
 check("studies accessible",s.act("to_studies").ok and s.scene=="studies")
 s.act("study_left");s.act("study_right");check("wrong drawing rejected",not s.act("study_match_left").ok)
 check("compared studies",s.act("study_match_right").ok and s.flags.has("study_match"))
 check("painting frame accessible",s.scene=="portal")
 s.select("optical_reflector");check("correct dark window lights",s.act("dark_window").ok and not s.has_item("optical_reflector"))
 check("natural threshold",s.act("to_crossing").ok and s.scene=="crossing")
 check("must listen before stepping through",not s.act("cross").ok)
 s.act("cross_voice");s.act("cross_mark");check("prologue complete",s.act("cross").ok and s.flags.has("prologue_complete"))
 check("complete save preserves progress",s.restore(s.snapshot()) and s.scene=="c1_entry" and s.flags.has("prologue_complete") and s.has_item("old_photo"))
 for scene_id in s.data.scenes:
  for a in s.data.scenes[scene_id].hotspots:
   if a.has("goto"):check("transition "+scene_id+">"+str(a.goto),not s.transition_text(scene_id,a.goto).is_empty())
 print("V09 failures ",fail);quit(1 if fail else 0)
