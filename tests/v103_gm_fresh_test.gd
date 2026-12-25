extends SceneTree
const Main=preload("res://ui/main.gd")
const Store=preload("res://core/save_store.gd")
var failures:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String):
 print("PASS " if ok else "FAIL ",label)
 if not ok:failures+=1
func run():
 # Run in a new isolated Godot XDG data directory, never against a player's storage.
 if FileAccess.file_exists(Store.SAVE_PATH):
  print("SKIP fresh GM test requires isolated empty save path");quit(0);return
 var game=Main.new();game.size=Vector2(1000,560);root.add_child(game);await process_frame
 check(not game.has_save,"fresh Continue disabled")
 game._gm_activate();game._gm_jump("c1_kitchen",true);await process_frame
 check(game.gm_active and game.state.flags.has("c1_part1_complete"),"fresh GM can jump to last released scene")
 game._persist()
 game._gm_preview("chapter_1");await create_timer(1.0).timeout
 check(game.busy and game.get_children().any(func(n):return n.get_script()==preload("res://ui/chapter_title.gd")),"GM can replay independent chapter title")
 await create_timer(3.0).timeout
 check(not game.busy and game.gm_active,"chapter preview returns to GM selector")
 check(not FileAccess.file_exists(Store.SAVE_PATH),"GM does not create a normal save")
 game._show_title();await process_frame
 check(not game.gm_active and not game.has_save and not FileAccess.file_exists(Store.SAVE_PATH),"exit GM keeps first-time normal game untouched")
 game.free();await process_frame;quit(failures)
