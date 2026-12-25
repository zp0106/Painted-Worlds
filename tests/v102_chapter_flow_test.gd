extends SceneTree
const Main=preload("res://ui/main.gd")
const Card=preload("res://ui/chapter_title.gd")
const Bridge=preload("res://ui/scene_transition.gd")
var errors:=0
func _initialize():call_deferred("run")
func check(value:bool,label:String):
 if value:print("PASS ",label)
 else:errors+=1;push_error(label)
func find_node(game,script):
 for node in game.get_children():
  if node.get_script()==script:return node
 return null
func wait_for_node(game,script,limit:=6.0):
 var until=Time.get_ticks_msec()+int(limit*1000)
 while Time.get_ticks_msec()<until:
  var node=find_node(game,script)
  if is_instance_valid(node):return node
  await process_frame
 return null
func wait_idle(game):
 var until=Time.get_ticks_msec()+10000
 while game.busy and Time.get_ticks_msec()<until:await process_frame
 check(not game.busy,"transition completed")
func run():
 var game=Main.new();root.add_child(game);await process_frame
 game.audio.music_on=false
 game._start_game()
 var card=await wait_for_node(game,Card)
 check(card!=null and card.heading.text=="不记得悲伤的人","fresh start separate prologue card precedes narrative")
 check(find_node(game,Bridge)==null,"narrative not merged into chapter heading")
 var bridge=await wait_for_node(game,Bridge)
 check(bridge!=null,"opening narrative separate")
 if bridge:await create_timer(.5).timeout;bridge._proceed()
 await wait_idle(game)
 check(game.state.flags.has("chapter_title_seen:prologue"),"fresh prologue flag stored")
 game.state.scene="crossing";game.state.flags.append_array(["cross_voice_seen","cross_mark_seen"])
 game._render();game._click("cross",Vector2(855,505))
 bridge=await wait_for_node(game,Bridge)
 check(bridge!=null,"crossing narrative begins")
 if bridge:await create_timer(.5).timeout;bridge._proceed()
 card=await wait_for_node(game,Card)
 check(card!=null and card.heading.text=="麦田尽头的月光","first chapter has separate cinematic card")
 await wait_idle(game)
 check(game.state.scene=="c1_entry" and game.state.flags.has("chapter_title_seen:chapter_1"),"chapter entry persists its title flag")
 game.state.scene="crossing";game._render();game._click("cross",Vector2(855,505))
 bridge=await wait_for_node(game,Bridge)
 if bridge:await create_timer(.5).timeout;bridge._proceed()
 await wait_idle(game)
 check(find_node(game,Card)==null,"backtracking crossing does not replay chapter one")
 game.free();await process_frame
 quit(errors)
