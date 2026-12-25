extends SceneTree
const Main=preload("res://ui/main.gd")
const State=preload("res://core/story_state.gd")
const Store=preload("res://core/save_store.gd")
var failures:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String):
 print("PASS " if ok else "FAIL ",label)
 if not ok:failures+=1
func find_button(node:Node,title:String)->Button:
 if node is Button and node.text==title:return node
 for child in node.get_children():
  var found=find_button(child,title)
  if found:return found
 return null
func run():
 var original=State.new();original.setup("res://content/mvp.json")
 original.selected="letter";original.act("lamp");original.act("map_iris")
 check(Store.save(original),"isolated QA save created")
 var saved=FileAccess.get_file_as_bytes(Store.SAVE_PATH)
 var game=Main.new();game.size=Vector2(1000,560);root.add_child(game);await process_frame
 var normal=game.state;var baseline=normal.snapshot()
 game._title_settings()
 check(find_button(game.modal,"退出游戏")!=null,"PC Exit in title settings")
 game._close_modal();await process_frame
 var version=find_button(game.title_screen,"V1.1.1")
 check(version!=null,"hidden trigger uses version button")
 if version:
  for i in range(6):version.pressed.emit()
  check(not game.gm_active,"six clicks do not enter GM")
  version.pressed.emit()
  check(game.gm_active and game.state!=normal and game.gm_entrances.size()==game.state.data.scenes.size(),"seven clicks activate independent test state and every scene")
  var next_page=find_button(game.modal,"下一页")
  check(next_page!=null and not next_page.disabled,"touch-friendly picker pages available")
  next_page.pressed.emit();next_page.pressed.emit();await process_frame
  check(find_button(game.modal,"一 · 16  重演那场雨夜")!=null,"last released scene reachable by page buttons")
  game.audio.music_on=false
  game._gm_jump("studio",true);await process_frame
  check(game.state.flags.has("painting_ready"),"direct solved scene jump")
  game._click("canvas",Vector2(820,300));await process_frame
  check(game.state.scene=="painting","GM free navigation bypasses local gates")
  game._gm_jump("studio",false);await process_frame
  check(not game.state.flags.has("painting_ready") and game.state.has_item("card"),"unsolved replay retains actual prerequisites")
  game.state.inspect_item("card","back");game._persist()
  check(FileAccess.get_file_as_bytes(Store.SAVE_PATH)==saved and normal.snapshot()==baseline,"GM writes neither normal disk save nor original state")
  game._show_title();await process_frame
  check(not game.gm_active and game.state==normal and game.state.snapshot()==baseline and game.has_save,"exit restores exact original state and Continue")
  check(FileAccess.get_file_as_bytes(Store.SAVE_PATH)==saved,"normal file remains byte-identical")
 game.free();await process_frame;quit(failures)
