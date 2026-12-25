extends SceneTree
var fail:=0
func check(n:String,ok:bool):
 print("PASS " if ok else "FAIL ",n)
 if not ok:fail+=1
func _initialize():
 var s=load("res://core/story_state.gd").new();s.setup("res://content/mvp.json")
 check("18 scenes",s.data.scenes.keys().filter(func(id):return not str(id).begins_with("c1_")).size()==18)
 check("13 items",s.data.items.keys().filter(func(id):return s.data.items[id].get("chapter","prologue")=="prologue").size()==13)
 s.scene="lane";s.inventory=["glass"]
 check("observe relief",s.act("relief").ok and s.flags.has("relief_seen"))
 s.select("glass");check("same target reveals",s.act("relief").ok and s.flags.has("relief_revealed"))
 s.scene="florist";s.inventory=["old_photo"]
 s.select("old_photo");s.act("herman");s.act("flower_receipt")
 check("no blind flower success",not s.act("flower_iris").ok)
 s.inspect_item("old_photo","back")
 check("wrong bouquet rejected",not s.act("flower_star").ok)
 check("evidence solves flower puzzle",s.act("flower_iris").ok and s.act("take_repair_key").ok and s.has_item("repair_key"))
 check("no explicit arrow clue",not s.data.scenes.lamp_repair.hotspots[2].text.contains("朝下"))
 check("old state still loads",s.restore(s.snapshot()))
 quit(1 if fail else 0)
