extends SceneTree
const State=preload("res://core/story_state.gd")
var fails:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String):
 print("PASS " if ok else "FAIL ",label)
 if not ok:fails+=1
func run():
 var gm=load("res://core/gm_fixture.gd")
 check(gm!=null,"GM fixture generator exists")
 if gm==null:quit(fails);return
 var state=State.new();state.setup("res://content/mvp.json")
 var original=state.snapshot();var generator=gm.new()
 var fixtures=generator.build(state.data)
 if not generator.failure.is_empty():print("GM replay failure: ",generator.failure)
 check(fixtures.size()==35 and fixtures.size()==state.data.scenes.size(),"all 35 released scene fixtures")
 check(generator.solved.size()==35 and generator.solved.size()==state.data.scenes.size(),"all 35 released solved fixtures")
 check(state.snapshot()==original,"generator does not alter source normal state")
 for scene in generator.solved:
  var completed=State.new();completed.setup("res://content/mvp.json")
  check(completed.restore(generator.solved[scene]) and completed.scene==scene,"valid solved fixture for "+scene)
 check(generator.solved.studio.flags.has("painting_ready"),"studio free preview fully solved")
 check(generator.solved.c1_mill_inside.flags.has("c1_wind_free"),"mill free preview fully solved")
 check(generator.solved.c1_kitchen.flags.has("c1_part1_complete"),"kitchen free preview fully solved")
 check(generator.solved.get("c1_clock",{}).get("flags",[]).has("c1_part2_complete"),"final clock free preview fully solved")
 check(not fixtures.get("c1_clock",{}).get("flags",[]).has("c1_part2_complete"),"final clock replay remains unsolved")
 check(int(generator.solved.get("c1_clock",{}).get("mechanisms",{}).get("c1_clock_time",{}).get("hour",-1))==9,"solved clock preserves 9 o'clock")
 for scene in fixtures:
  var test_state=State.new();test_state.setup("res://content/mvp.json")
  check(test_state.restore(fixtures[scene]) and test_state.scene==scene,"valid fixture for "+scene)
 check(fixtures.station.flags.is_empty(),"station initial puzzle untouched")
 check(fixtures.studio.inventory.has("card") and not fixtures.studio.flags.has("painting_ready"),"studio has card; local puzzle unsolved")
 check(fixtures.c1_mill_inside.scene=="c1_mill_inside" and not fixtures.c1_mill_inside.flags.has("c1_wind_free") and not fixtures.c1_mill_inside.inventory.has("mill_hook"),"mill interior puzzle unsolved")
 check(fixtures.c1_kitchen.inventory.has("old_photo") and not fixtures.c1_kitchen.flags.has("c1_photo_matched"),"kitchen ready for local puzzle not completed")
 quit(fails)
