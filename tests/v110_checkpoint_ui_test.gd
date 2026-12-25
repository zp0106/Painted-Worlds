extends SceneTree
const Main=preload("res://ui/main.gd")
const State=preload("res://core/story_state.gd")
const Save=preload("res://core/save_store.gd")
const GM=preload("res://core/gm_fixture.gd")
var fails:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String):
 print("PASS " if ok else "FAIL ",label)
 if not ok:fails+=1
func wait_idle(game):
 var deadline=Time.get_ticks_msec()+15000
 while game.busy and Time.get_ticks_msec()<deadline:await process_frame
 check(not game.busy,"UI transition finished")
func has_label(node:Node,text:String)->bool:
 if node is Label and node.text==text:return true
 for child in node.get_children():
  if has_label(child,text):return true
 return false
func run():
 # Use an isolated XDG_DATA_HOME; this is a synthetic old completed V1.0.3 save.
 var old=State.new();old.setup("res://content/mvp.json")
 old.scene="c1_kitchen";old.inventory=["letter","glass","old_photo"]
 old.flags=["prologue_complete","c1_wind_free","c1_bridge_fixed","c1_photo_matched","c1_part1_complete"]
 check(Save.save(old),"legacy QA save seeded")
 var game=Main.new();game.size=Vector2(1000,560);root.add_child(game);await process_frame
 game.audio.music_on=false
 game._resume_game();await wait_idle(game)
 check(game.state.scene=="c1_kitchen" and not is_instance_valid(game.modal),"old kitchen resumes without obsolete checkpoint")
 game._click("stage_done",Vector2(850,510));await wait_idle(game)
 check(game.state.scene=="c1_living" and game.state.flags.has("c1_part1_complete"),"old kitchen exit enters new scene while preserving progress")
 var fixtures=GM.new();fixtures.build(game.state.data)
 if not fixtures.solved.has("c1_clock"):
  check(false,"no completed clock fixture: "+fixtures.failure);game.free();quit(fails);return
 # Test the actual stage2_done UI using the legitimate completed-clock fixture.
 check(game.state.restore(fixtures.solved.c1_clock.duplicate(true)),"solved final clock fixture restored")
 game.state.flags.erase("c1_part2_complete");game._render()
 game._click("stage2_done",Vector2(850,510));await wait_idle(game)
 check(game.state.flags.has("c1_part2_complete") and is_instance_valid(game.modal),"new final checkpoint appears")
 if is_instance_valid(game.modal):
  check(has_label(game.modal,"停住的钟重新指向那场雨夜。"),"new checkpoint narrative correct")
 var written=State.new();written.setup("res://content/mvp.json")
 check(Save.load_into(written) and written.scene=="c1_clock" and written.flags.has("c1_part2_complete"),"final stage saved at new ending")
 game.free();await process_frame;quit(fails)
