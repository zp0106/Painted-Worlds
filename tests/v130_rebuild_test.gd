extends SceneTree
const State=preload("res://core/story_state.gd")
const GM=preload("res://core/gm_fixture.gd")
const Reg=preload("res://core/puzzle_registry.gd")
var fails=0
func _initialize():call_deferred("run")
func check(v:bool,why:String):
 print("PASS " if v else "FAIL ",why)
 if not v:fails+=1
func run():
 var s=State.new();s.setup("res://content/mvp.json")
 var g=GM.new();var e=g.build(s.data)
 check(Reg.known("deposit_deduction"),"prologue new register evidence deduction")
 check(Reg.known("trail_deduction"),"field new track evidence deduction")
 check(s.data.items.has("blotter") and s.data.items.has("window_latch") and s.data.items.has("wet_notice") and s.data.items.has("flat_driver") and s.data.items.has("matchbox"),"new mid/late story tools")
 var blue_uses=0
 for scene_id in s.data.scenes:
  for a in s.data.scenes[scene_id].hotspots:
   if a.get("item","")=="glass" or a.get("item_variant",{}).get("item","")=="glass":blue_uses+=1
 check(blue_uses==0,"ordinary blue filter no longer repeatedly opens physical scenes")
 check(e.size()==43 and g.failure.is_empty(),"all 43 authentic GM entries after rebuild "+g.failure)
 if e.has("c1_returnpath"):
  s.restore(e.c1_returnpath)
  s.flags.erase("c1_return_tracks");s.flags.erase("c1_return_landmark")
  check(s.act("to_exitframe").ok and s.scene=="c1_exitframe","return route immediately available")
 if e.has("c1_window"):
  s.restore(e.c1_window);check(s.has_item("blotter")==false,"wet letter preparation item obtained after window")
 if e.has("c1_bedroom"):
  s.restore(e.c1_bedroom);check(s.has_item("window_latch"),"workshop releases actual usable window latch")
  check(not s.act("bedroom_window").ok,"window requires a physical latch")
  s.select("window_latch");check(s.act("bedroom_window").ok and s.flags.has("c1_window_fixed"),"fit real latch")
 if e.has("c1_hiddenroom"):
  s.restore(e.c1_hiddenroom);s.act("hidden_curtain")
  check(s.has_item("wet_notice") and s.has_item("blotter"),"actual wet letter and blotter carried to hidden room")
  check(not s.act("to_truth").ok,"no letter shortcut")
  check(s.combine_pair("wet_notice","blotter").ok and s.has_item("dry_notice"),"combine paper with physical blotter")
  check(s.act("hidden_matches").ok and s.has_item("matchbox"),"obtain a new matchbox late in chapter")
  s.select("matchbox");check(s.act("hidden_lamp").ok and s.flags.has("c1_lamp_lit"),"use matches on actual lamp")
  s.select("dry_notice");check(s.act("hidden_paper").ok and s.flags.has("c1_words_found"),"read restored letter at lamp without glass")
 if e.has("c1_exitframe"):
  s.restore(e.c1_exitframe);check(s.has_item("flat_driver"),"workshop tool reused at final exit")
  s.select("flat_driver");check(s.act("exit_glass").ok and s.flags.has("c1_exit_mark_seen"),"driver frees fixed frame rail")
 check(g.solved.has("c1_realinn") and g.solved.get("c1_realinn",{}).get("flags",[]).has("c1_chapter_done"),"whole story finishes")
 quit(fails)
