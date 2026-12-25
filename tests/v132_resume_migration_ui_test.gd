extends SceneTree
const Main=preload("res://ui/main.gd")
const State=preload("res://core/story_state.gd")
const Save=preload("res://core/save_store.gd")
func _initialize():call_deferred("run")
func run():
 var seed=State.new();seed.setup("res://content/mvp.json");seed.scene="c1_truth";seed.inventory=["letter","old_photo","dry_notice","flat_driver"];seed.flags=["c1_curtain_open","c1_words_found","c1_lamp_lit","c1_rain_letter","c1_timetable_proven","c1_photo_matched","chapter_title_seen:chapter_1"]
 if not Save.save(seed):print("FAIL seed");quit(1);return
 var game=Main.new();game.size=Vector2(1000,560);root.add_child(game);await process_frame;game.audio.music_on=false
 game._resume_game();await process_frame
 var data=JSON.parse_string(FileAccess.get_file_as_string(Save.SAVE_PATH))
 if game.state.scene!="c1_hiddenroom" or data.get("scene")!="c1_hiddenroom":
  print("FAIL canonical resumed scene not persisted");game.free();quit(1);return
 print("PASS old duplicate-map save immediately persisted canonically on resume")
 game.free();quit(0)
