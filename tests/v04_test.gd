extends SceneTree
var failures:=0
func check(n:String,ok:bool):
	print("PASS " if ok else "FAIL ",n)
	if not ok: failures+=1
func _initialize():
	var s=load("res://core/story_state.gd").new()
	s.setup("res://content/mvp.json")
	check("not owned cannot inspect",not s.inspect_item("card","back").ok)
	s.select("letter");s.act("lamp");s.act("map_iris");s.act("mara");s.act("cabinet");s.act("ledger");s.complete_puzzle("deposit_deduction",load("res://core/puzzle_registry.gd").model("deposit_deduction").solution("deposit_deduction"));s.act("take_key");s.act("take_glass");s.act("take_card")
	check("wrong paired item cannot combine",not s.combine_pair("card","letter").ok)
	check("wrong tool rejected",not s.combine_pair("card","key").ok)
	check("card back inspect",s.inspect_item("card","back").ok)
	check("glass reveals card clues",s.combine_pair("card","glass").ok and s.flags.has("pigment_seen"))
	check("glass and card not consumed",s.has_item("glass") and s.has_item("card"))
	s.act("street");s.select("glass");s.act("lamp_post");s.select("key");s.act("door17")
	check("card still active",s.has_item("card"))
	s.flags.erase("pigment_seen");s.flags.erase("combined:pigment_card")
	s.act("studies")
	check("studio requires card evidence",not s.act("blue").ok)
	check("current card inspection and glass still usable",s.combine_pair("card","glass").ok)
	s.act("blue");s.act("gold");s.act("green")
	check("new clue unlocks portrait",s.flags.has("painting_ready") and s.act("canvas").ok)
	check("snapshot persists clue",s.restore(s.snapshot()) and s.flags.has("pigment_seen"))
	var legacy={"schema":1,"scene":"studio","flags":["studio_open","studies_seen"],"inventory":["letter","glass"],"archived":["key","card"],"sequence":["blue"]}
	check("old partial puzzle migrates",s.restore(legacy) and s.flags.has("pigment_seen") and s.sequence==["blue"])
	check("old partial puzzle finishes",s.act("gold").ok and s.act("green").ok)
	print("V04 FAILURES ",failures);quit(1 if failures else 0)
