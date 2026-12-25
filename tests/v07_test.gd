extends SceneTree
var fails:=0
func check(n:String,ok:bool):
	print("PASS " if ok else "FAIL ",n)
	if not ok:fails+=1
func _initialize():
	var s=load("res://core/story_state.gd").new();s.setup("res://content/mvp.json")
	check("generic combination API",s.has_method("combine_pair"))
	if not s.has_method("combine_pair"):quit(1);return
	s.select("letter");s.act("lamp");s.act("map_iris");s.act("mara");s.act("cabinet");s.act("ledger");s.complete_puzzle("deposit_deduction",load("res://core/puzzle_registry.gd").model("deposit_deduction").solution("deposit_deduction"));s.act("take_key");s.act("take_glass");s.act("take_card")
	var old_inventory=s.inventory.duplicate()
	var wrong=s.combine_pair("letter","key")
	check("wrong pair neutral",not wrong.ok and wrong.text=="没有发生变化。" and s.inventory==old_inventory and not s.flags.has("pigment_seen"))
	check("same item rejected",not s.combine_pair("card","card").ok)
	check("uncombined card does not leak answer",not s.flags.has("pigment_seen"))
	s.inspect_item("card","back")
	check("correct unordered pair reveals",s.combine_pair("glass","card").ok and s.flags.has("pigment_seen") and s.has_item("card"))
	var count=s.journal.size()
	check("no duplicate result",not s.combine_pair("card","glass").ok and s.journal.size()==count)
	# Exercise future recipe capability using an isolated in-memory fixture, not game content.
	s.data.items["fixture_a"]={"name":"A"};s.data.items["fixture_b"]={"name":"B"};s.data.items["fixture_c"]={"name":"C"}
	s.inventory.append_array(["fixture_a","fixture_b"])
	s.data.combinations.append({"id":"fixture","items":["fixture_a","fixture_b"],"consume":["fixture_a","fixture_b"],"gain":["fixture_c"],"text":"组合完成。","once":true})
	check("generic new item recipe",s.combine_pair("fixture_b","fixture_a").ok and s.has_item("fixture_c") and not s.has_item("fixture_a") and not s.has_item("fixture_b"))
	check("consumed pieces not reusable",not s.combine_pair("fixture_a","fixture_b").ok and s.inventory.count("fixture_c")==1)
	var edges:=0
	for scene_id in s.data.scenes:
		var scene=s.data.scenes[scene_id]
		check("scene identity "+scene_id,not str(scene.get("location","")).is_empty() and not str(scene.get("purpose","")).is_empty())
		for a in scene.hotspots:
			if a.has("goto"):
				edges+=1
				check("transition "+scene_id+">"+str(a.goto),not s.transition_text(scene_id,a.goto).is_empty())
	check("12 scenes include the original six",s.data.scenes.size()>=12 and edges>=22)
	print("V07 failures ",fails);quit(1 if fails else 0)
