extends SceneTree
const State=preload("res://core/story_state.gd")
const Registry=preload("res://core/puzzle_registry.gd")
var failures:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String):
 print("PASS " if ok else "FAIL ",label)
 if not ok:failures+=1
func run():
 var s=State.new();s.setup("res://content/mvp.json")
 check(s.has_method("complete_puzzle") and s.has_method("update_puzzle"),"validated puzzle completion/progress APIs")
 if not s.has_method("complete_puzzle"):quit(failures);return
 var legacy=s.snapshot();legacy.erase("puzzle_progress")
 check(s.restore(legacy) and s.puzzle_progress.is_empty(),"legacy snapshot no puzzle progress defaults empty")
 check(not s.complete_puzzle("testimony",{}).ok,"cannot complete a puzzle from another scene")
 var registry=load("res://core/puzzle_registry.gd")
 var gm=load("res://core/gm_fixture.gd").new();var entrances=gm.build(s.data)
 check(gm.failure.is_empty() and entrances.size()==42 and gm.solved.size()==42,"all 42 entrance and solved snapshots by real API")
 if not gm.failure.is_empty():print(gm.failure);quit(failures);return
 var count:=0
 for scene in entrances:
  for action in s.data.scenes[scene].get("hotspots",[]):
   if not action.has("puzzle_id"):continue
   count+=1
   s.restore(entrances[scene].duplicate(true))
   var id:String=action.puzzle_id;var model=registry.model(id)
   check(model!=null,"model available "+id)
   if model==null:continue
   var requirements:Array=action.get("requires",[])
   # Prove prerequisites are actually checked at both launch and commit.
   if not requirements.is_empty():
    var saved=s.snapshot();s.flags.erase(requirements[0])
    check(not s.act(action.id).ok and not s.complete_puzzle(id,model.solution(id)).ok,"missing evidence rejects "+id)
    s.restore(saved)
   # Recreate the legitimate observed prerequisites from solved run, but remove
   # the solved flags/token and puzzle data. Check launch itself cannot award flags.
   s.restore((entrances[scene] if action.has("item") else gm.solved[scene]).duplicate(true));s.scene=scene
   if id=="trail_deduction":s.act("path_shadow");s.act("path_warm")
   if action.has("item"):s.select(action.item)
   for flag in action.get("flags",[]):s.flags.erase(flag)
   s.flags.erase("puzzle_complete:"+id);s.puzzle_progress.erase(id)
   var before=s.flags.duplicate()
   var result=s.act(action.id)
   check(result.ok and result.kind=="puzzle" and result.puzzle_id==id and s.flags==before,"launch does not solve "+id)
   var partial:Dictionary=model.initial(id)
   check(not model.check(id,partial),"fresh state is not solution "+id)
   check(s.update_puzzle(id,partial),"partial state accepted "+id)
   var roundtrip=s.snapshot()
   check(s.restore(roundtrip) and s.puzzle_progress.get(id)==partial,"partial save roundtrip "+id)
   if action.has("item"):s.select(action.item)
   check(not s.complete_puzzle(id,partial).ok and not s.flags.has("puzzle_complete:"+id),"incorrect solution rejected "+id)
   check(s.complete_puzzle(id,model.solution(id)).ok and s.flags.has("puzzle_complete:"+id),"correct solution validated "+id)
   for flag in action.get("flags",[]):check(s.flags.has(flag),"awards real flag "+str(flag))
 check(count==9,"nine principal puzzles across the released scenes")
 for id in ["testimony","sight","rainflow","shadow"]:check(not Registry.known(id),"reserve mechanism not active "+id)
 s.reset();check(s.puzzle_progress.is_empty(),"new game resets puzzle state")
 quit(failures)
