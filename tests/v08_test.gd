extends SceneTree
var failures:=0
func check(n:String,ok:bool):
	print("PASS " if ok else "FAIL ",n)
	if not ok:failures+=1
func _initialize():
	var s=load("res://core/story_state.gd").new();s.setup("res://content/mvp.json")
	check("12 scenes present",s.data.scenes.size()>=12)
	if s.data.scenes.size()<12:quit(1);return
	var old={"schema":1,"scene":"painting","flags":["complete","painting_ready","studio_open","pigment_seen","deposit","studies_seen"],"inventory":["letter","glass"],"archived":["key","card"],"sequence":[]}
	check("old completed MVP can resume",s.restore(old) and s.act("window").ok and s.scene=="threshold")
	check("threshold does not force optional observations",s.act("return_frame").ok and s.scene=="frame_back")
	check("frame cannot be guessed before wear observation",not s.act("frame_open").ok)
	s.act("wear_marks");s.act("latch_a");s.act("latch_b")
	check("wrong latch orientation rejected",not s.act("frame_open").ok)
	s.act("latch_b");s.act("latch_b");s.act("latch_c");s.act("latch_c")
	check("rotation mechanism saves",s.restore(s.snapshot()) and s.act("frame_open").ok and not s.has_item("moon_seal") and not s.has_item("photo_left") and s.act("take_seal").ok and s.act("take_photo_left").ok)
	check("no duplicate pickup",not s.act("take_seal").ok and s.inventory.count("moon_seal")==1)
	s.act("to_desk");s.act("portrait")
	check("physical wax comparison",s.combine_pair("moon_seal","letter").ok and s.flags.has("seal_matched"))
	check("desk clue",s.act("desk_note").ok and s.act("to_album").ok)
	check("album needs photo",not s.act("album").ok)
	s.select("photo_left");check("actual fragment puzzle opens",s.act("album").get("kind")=="puzzle")
	var photo_model=load("res://core/puzzle_registry.gd").model("photo_fragment")
	check("photo fragments create new item",s.complete_puzzle("photo_fragment",photo_model.solution("photo_fragment")).ok and not s.has_item("old_photo") and s.act("take_old_photo").ok and s.has_item("old_photo") and not s.has_item("photo_left"))
	s.select("old_photo");check("Mara response",s.act("show_mara").ok and s.act("to_florist").ok)
	s.act("herman");s.select("old_photo");check("Herman recognizes evidence",s.act("herman").ok and s.flags.has("herman_photo"))
	s.act("flower_receipt");s.inspect_item("old_photo","back");check("wrong tag rejected",not s.act("flower_star").ok)
	check("correct tag grants repair key",s.act("flower_iris").ok and not s.has_item("repair_key") and s.act("take_repair_key").ok and s.has_item("repair_key"))
	s.act("to_lamp");s.select("repair_key");check("opens maintenance box",s.act("box_lock").ok and not s.has_item("lamp_lens") and s.act("take_lens").ok and s.has_item("lamp_lens") and not s.has_item("repair_key"))
	s.select("lamp_lens");check("lens installed",s.act("lens_mount").ok and not s.has_item("lamp_lens"))
	check("reflector clue required",not s.act("lamp_test").ok)
	s.act("reflector_mark");s.act("reflector");s.act("reflector")
	check("lamp puzzle closes V08",s.act("lamp_test").ok and s.flags.has("prologue_12_complete") and s.current().get("continuation")=="prologue_13")
	check("new flags and inventory preserved",s.restore(s.snapshot()) and s.has_item("old_photo") and s.flags.has("prologue_12_complete"))
	for scene_id in s.data.scenes:
		for a in s.data.scenes[scene_id].hotspots:
			if a.has("goto"):check("transition "+scene_id+">"+str(a.goto),not s.transition_text(scene_id,a.goto).is_empty())
	print("V08 failures ",failures);quit(1 if failures else 0)
