extends SceneTree
var fails:=0
func check(n:String,ok:bool):
	print("PASS " if ok else "FAIL ",n)
	if not ok:fails+=1
func _initialize():
	var s=load("res://core/story_state.gd").new();s.setup("res://content/mvp.json")
	check("notebook starts empty",s.get("journal") is Array and s.journal.is_empty())
	check("missing clue distinguished",s.act("map_iris").get("kind")=="missing_clue")
	check("no tool distinguished",s.act("lamp").get("kind")=="missing_item")
	s.select("letter");s.act("lamp");s.act("map_iris");s.act("mara");s.act("cabinet");s.act("ledger");s.act("box_left")
	check("observations recorded",s.journal.size()>=3)
	check("notebook has no undiscovered pigment answer",not str(s.journal).contains("蓝、金、绿"))
	s.act("street");s.select("glass");s.act("lamp_post");s.select("key");s.act("door17")
	check("key no longer current",not s.has_item("key"))
	check("card stays current until palette solved",s.has_item("card") and not s.archived.has("card"))
	check("precondition remains",s.act("blue").get("kind")=="missing_clue")
	s.act("studies")
	check("card evidence still required",s.act("blue").get("kind")=="missing_clue")
	s.select("letter")
	check("wrong combination classified",s.combine_items("card","letter","back").get("kind")=="wrong_item")
	s.select("glass")
	check("wrong face classified",s.combine_items("card","glass","front").get("kind")=="missing_clue")
	check("correct selected tool and face",s.combine_items("card","glass","back").ok and s.has_item("card"))
	check("actual pigment clue logged",str(s.journal).contains("蓝、金、绿"))
	check("wrong order distinguished",s.act("green").get("kind")=="wrong_order")
	s.act("blue");s.act("gold");s.act("green")
	check("completed card removed from current",not s.has_item("card") and s.archived.has("card"))
	check("old note saves",s.restore(s.snapshot()) and str(s.journal).contains("蓝、金、绿"))
	var old={"schema":1,"scene":"studio","inventory":["letter","glass"],"archived":["key","card"],"flags":["studio_open","deposit","studies_seen"],"sequence":[]}
	check("old unfinished card restored to current",s.restore(old) and s.has_item("card") and not s.archived.has("card"))
	check("old note not leaking solution",not str(s.journal).contains("蓝、金、绿"))
	s.reset();check("restart resets notebook",s.journal.is_empty())
	print("V06 failures ",fails);quit(1 if fails else 0)
