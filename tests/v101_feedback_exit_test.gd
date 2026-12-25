extends SceneTree
const Main=preload("res://ui/main.gd")
const Save=preload("res://core/save_store.gd")
var failures:=0
func check(ok:bool,label:String):
 if not ok:failures+=1;push_error(label)
 else:print("PASS ",label)
func _initialize():
 call_deferred("run")
func find_button(root:Node,title:String)->Button:
 if root is Button and root.text==title:return root
 for n in root.get_children():
  var found=find_button(n,title)
  if found:return found
 return null
func run():
 var game=Main.new();root.add_child(game);await process_frame
 check(find_button(game.title_screen,"退出游戏")!=null,"PC title exit")
 var b=game.hotspots.get_child(0)
 for style in ["normal","hover","pressed","focus"]:
  check(b.get_theme_stylebox(style) is StyleBoxEmpty,"ordinary hotspot transparent "+style)
 check(game.has_method("_exit_game"),"exit command exists")
 check(game.audio.has_method("stop_playback"),"audio stop independent of preferences")
 if game.audio.has_method("stop_playback"):
  var m=game.audio.music_on;var e=game.audio.effects_on
  game.audio.activate("prologue")
  game.audio.stop_playback()
  check(not game.audio.music.playing and not game.audio.outgoing.playing and not game.audio.effects.playing,"all players stopped")
  check(m==game.audio.music_on and e==game.audio.effects_on,"preferences preserved")
 game._menu()
 check(find_button(game.modal,"退出游戏")!=null,"PC settings exit")
 game.free();await process_frame
 quit(failures)
