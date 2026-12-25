extends SceneTree
func _initialize():call_deferred("run")
func run():
 var game=load("res://main.tscn").instantiate();root.add_child(game);await process_frame
 game.state.scene="c1_kitchen";game._render()
 var text="照片中的桌角裂纹、四格窗和两套餐具与这里吻合。一只空杯上仿佛出现淡淡的热气。\n照片仍保留。"
 game._say(text,false);await process_frame
 var l=game.notice_label;var p=game.notice_panel
 var lines=l.get_line_count();var needed=lines*l.get_line_height()+l.position.y+9
 var ok=lines>=3 and p.size.y>=needed
 print("PASS " if ok else "FAIL ","wrapped feedback stays inside panel; lines=",lines," needed=",needed," actual=",p.size.y)
 game.queue_free();game=null;await process_frame;quit(0 if ok else 1)
