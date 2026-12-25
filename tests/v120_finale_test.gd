extends SceneTree
const State=preload("res://core/story_state.gd")
const Registry=preload("res://core/puzzle_registry.gd")
const GM=preload("res://core/gm_fixture.gd")
var fails:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String):
 print("PASS " if ok else "FAIL ",label)
 if not ok:fails+=1
func run():
 var s=State.new();s.setup("res://content/mvp.json")
 var gm=GM.new();var e=gm.build(s.data)
 check(s.data.scenes.size()==42 and gm.failure.is_empty() and e.size()==42 and gm.solved.size()==42,"complete 42-scene actual GM route "+gm.failure)
 check(Registry.known("truth") and Registry.known("exitlight"),"two implemented finale puzzles")
 if not e.has("c1_rainhall"):quit(fails);return
 # V1.2 completed clock save with no V1.3 tools still continues.
 var old=gm.solved.c1_clock.duplicate(true);old.scene="c1_clock";old.erase("rules_version")
 old.inventory=["letter","glass","old_photo"];old.archived=[];old.flags.erase("c1_driver_taken")
 if not old.flags.has("c1_part2_complete"):old.flags.append("c1_part2_complete")
 check(s.restore(old) and s.has_item("flat_driver") and s.has_item("blotter") and s.act("stage2_done").ok and s.scene=="c1_rainhall","V1.2 completed clock save keeps progress and obtains only previously passed tools")
 s.act("rain_footprint");s.act("rain_envelope");check(s.has_item("wet_notice") and s.act("to_hiddenroom").ok,"take wet letter and enter real curtained room")
 check(not s.act("truth").ok,"cannot skip wet-letter evidence")
 s.act("hidden_curtain");check(s.act("hidden_matches").ok and s.has_item("matchbox"),"obtain actual matches")
 s.select("matchbox");check(s.act("hidden_lamp").ok and s.flags.has("c1_lamp_lit"),"lamp ignites")
 check(s.combine_pair("wet_notice","blotter").ok,"actual wet letter can be blotted")
 s.select("dry_notice");check(s.act("hidden_paper").ok and s.flags.has("c1_words_found"),"letter read with light rather than colored glass")
 check(s.scene=="c1_hiddenroom","curtain and evidence share one room")
 var m=Registry.model("truth")
 check(s.act("truth").get("kind")=="puzzle" and not s.flags.has("c1_truth_proven"),"launch doesn't grant conclusion")
 check(not s.complete_puzzle("truth",m.initial("truth")).ok,"wrong evidence rejected")
 var wrong=m.solution("truth");wrong.assignments[0]=["seal","photo"];check(not s.complete_puzzle("truth",wrong).ok,"plausible but insufficient evidence rejected")
 check(s.complete_puzzle("truth",m.solution("truth")).ok and s.current().art=="c1_hiddenroom_solved.jpg" and not s.has_item("hospital_notice") and s.act("take_hospital_notice").ok and s.has_item("hospital_notice"),"proof reveals notice for pickup")
 check(s.act("to_farewell").ok and s.scene=="c1_farewell","return to same living room")
 check(not s.act("to_returnpath").ok,"must speak to widow before leaving")
 s.act("farewell_mara");check(s.act("to_returnpath").ok,"widow requests reality visit")
 check(s.act("to_exitframe").ok,"one coherent path back without repetitive checkpoints")
 check(not s.act("to_realstudio").ok and not s.act("exitlight").ok,"portal cannot skip installed rail and projection")
 s.select("flat_driver");check(s.act("exit_glass").ok and s.has_item("flat_driver"),"driver releases embedded glass rail")
 var n=Registry.model("exitlight");check(not s.complete_puzzle("exitlight",n.initial("exitlight")).ok,"wrong projection does not open frame")
 var won:=0
 for i in 5:
  for j in 5:
   if n.check("exitlight",{"slide":i,"angle":j}):won+=1
 check(won==1,"actual unique projection alignment")
 check(s.complete_puzzle("exitlight",n.solution("exitlight")).ok,"projection aligns and opens passage")
 check(s.act("to_realstudio").ok and s.flags.has("c1_exited") and s.scene=="c1_realstudio","return to reality once")
 check(not s.act("to_realinn").ok,"need compare actual photo evidence")
 s.select("old_photo");check(s.act("real_compare").ok and s.has_item("old_photo"),"photo compared without consumption")
 check(s.act("to_realinn").ok,"walk original street to inn")
 check(not s.act("chapter1_done").ok,"can't end until Mara conversation")
 s.select("old_photo");check(s.act("real_mara").ok and s.flags.has("c1_mara_recognized"),"photo handed to visible Mara, confirms voluntary forgetting")
 check(s.act("chapter1_done").ok and s.flags.has("c1_chapter_done") and s.flags.has("ch2_hospital_lead"),"first chapter complete with exact chapter2 facts")
 check(s.has_item("letter") and s.has_item("old_photo") and s.has_item("hospital_notice") and s.scene=="c1_realinn","core evidence preserved; no new chapter2 content")
 var saved=s.snapshot();check(s.restore(saved) and s.flags.has("ch2_hospital_lead"),"finished chapter save stable")
 check(s.act("back_realstudio").ok and s.scene=="c1_realstudio" and s.flags.has("c1_chapter_done"),"finished reality exploration remains open")
 quit(fails)
