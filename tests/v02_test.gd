extends SceneTree
var fails:=0
func check(n:String, ok:bool):
	print("PASS " if ok else "FAIL ",n)
	if not ok: fails+=1
func _initialize():
	var s=load("res://core/story_state.gd").new()
	s.setup("res://content/mvp.json")
	s.select("letter");s.act("lamp");s.act("map_iris")
	var first=s.act("mara").text
	var second=s.act("mara").text
	check("Mara has contextual dialogue", first!=second)
	check("return to station",s.act("back_station").ok and s.scene=="station")
	s.act("map_iris");s.act("cabinet");s.act("ledger");s.complete_puzzle("deposit_deduction",load("res://core/puzzle_registry.gd").model("deposit_deduction").solution("deposit_deduction"));s.act("take_key");s.act("take_glass");s.act("take_card")
	check("return from cabinet",s.act("back_inn").ok)
	s.select("card")
	check("card prompts contextual clue",s.act("mara").text.contains("日期"))
	s.act("cabinet");s.act("street")
	check("return from street",s.act("back_cabinet").ok and s.scene=="cabinet")
	s.act("street");s.select("glass");s.act("lamp_post");s.select("key");s.act("door17")
	check("return from studio",s.act("back_street").ok)
	s.act("door17")
	check("unlocked door reusable",s.scene=="studio")
	s.inspect_item("card","back");s.combine_pair("card","glass");s.act("studies");s.act("blue");s.act("gold");s.act("green");s.act("canvas");s.act("window")
	check("sample checkpoint not story end",s.flags.has("complete") and s.scene=="threshold")
	check("old save supported",s.restore({"schema":1,"scene":"painting","flags":["complete"],"inventory":["letter","key"],"sequence":[]}))
	print("V02 FAILURES ",fails)
	quit(1 if fails else 0)
