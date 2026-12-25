extends SceneTree
const Main=preload("res://ui/main.gd")
const State=preload("res://core/story_state.gd")
const Save=preload("res://core/save_store.gd")
const Registry=preload("res://core/puzzle_registry.gd")
const GM=preload("res://core/gm_fixture.gd")
var fails:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String):
 print("PASS " if ok else "FAIL ",label)
 if not ok:fails+=1
func wait_idle(game):
 var limit=Time.get_ticks_msec()+12000
 while game.busy and Time.get_ticks_msec()<limit:await process_frame
 check(not game.busy,"scene transition finished")
func run():
 # Use isolated XDG_DATA_HOME, not a player's actual saved game.
 var old=State.new();old.setup("res://content/mvp.json")
 old.scene="c1_kitchen";old.inventory=["letter","glass","old_photo"]
 old.flags=["prologue_complete","c1_wind_free","c1_bridge_fixed","c1_photo_matched","c1_part1_complete"]
 check(Save.save(old),"legacy kitchen fixture seeded")
 var game=Main.new();game.size=Vector2(1000,560);root.add_child(game);await process_frame
 game.audio.music_on=false;game._resume_game();await wait_idle(game)
 check(game.state.scene=="c1_kitchen" and not is_instance_valid(game.modal),"legacy resume no obsolete checkpoint")
 game._click("stage_done",Vector2(850,510));await wait_idle(game)
 check(game.state.scene=="c1_living" and game.state.flags.has("c1_part1_complete"),"legacy kitchen continues new scenes")
 var gm=GM.new();var fixtures=gm.build(game.state.data)
 check(gm.failure.is_empty() and fixtures.size()==42,"fixture route completes")
 if not gm.failure.is_empty():game.free();quit(fails);return
 for scene in gm.solved:
  for action in game.state.data.scenes[scene].get("hotspots",[]):
   if not action.has("puzzle_id"):continue
   var id:String=action.puzzle_id
   game.state.restore((fixtures[scene] if action.has("item") else gm.solved[scene]).duplicate(true));game.state.scene=scene
   if id=="trail_deduction":game.state.act("path_shadow");game.state.act("path_warm")
   if action.has("item"):game.state.select(action.item)
   for flag in action.get("flags",[]):game.state.flags.erase(flag)
   game.state.flags.erase("puzzle_complete:"+id);game.state.puzzle_progress.erase(id)
   game._render();game._click(action.id,Vector2(500,280));await process_frame
   check(game.active_puzzle_id==id and is_instance_valid(game.modal),"live view opened "+id)
   if not is_instance_valid(game.modal):continue
   var view=game.modal.get_child(game.modal.get_child_count()-1)
   var model=Registry.model(id);var initial=model.initial(id)
   view.changed.emit(id,initial);await process_frame
   var restored=State.new();restored.setup("res://content/mvp.json")
   check(Save.load_into(restored) and restored.puzzle_progress.get(id)==initial,"actual disk partial save "+id)
   view.closed.emit();await process_frame
   check(not is_instance_valid(game.modal),"close returns to scene "+id)
   game._click(action.id,Vector2(500,280));await process_frame
   check(game.active_puzzle_id==id and game.state.puzzle_state(id)==initial,"reopen restores partial "+id)
   if not is_instance_valid(game.modal):continue
   view=game.modal.get_child(game.modal.get_child_count()-1)
   view.completed.emit(id,initial);await process_frame
   check(not game.state.flags.has("puzzle_complete:"+id),"UI cannot bypass invalid completion "+id)
   game._click(action.id,Vector2(500,280));await process_frame
   if not is_instance_valid(game.modal):check(false,"failed to reopen "+id);continue
   view=game.modal.get_child(game.modal.get_child_count()-1)
   view.completed.emit(id,model.solution(id));await process_frame
   check(not is_instance_valid(game.modal) and game.state.flags.has("puzzle_complete:"+id),"UI valid completion and close "+id)
 game.state.restore(gm.solved.c1_clock.duplicate(true));game.state.flags.erase("c1_part2_complete");game._render()
 game._click("stage2_done",Vector2(850,510));await wait_idle(game)
 check(game.state.flags.has("c1_part2_complete") and game.state.scene=="c1_rainhall" and not is_instance_valid(game.modal),"new story continues from clock")
 game.state.restore(gm.solved.c1_realinn.duplicate(true));game.state.flags.erase("c1_chapter_done");game._render()
 game._click("chapter1_done",Vector2(850,510));await wait_idle(game)
 check(game.state.flags.has("c1_chapter_done") and is_instance_valid(game.modal),"chapter completion appears only at scene 24")
 game.free();await process_frame;quit(fails)
