extends SceneTree
var failures:=0
func check(n:String, ok:bool):
	print("PASS " if ok else "FAIL ",n)
	if not ok: failures+=1
func _initialize():
	var s=load("res://core/story_state.gd").new()
	s.setup("res://content/mvp.json")
	s.select("letter");s.act("lamp");s.act("map_iris");s.act("mara");s.act("cabinet");s.act("ledger");s.complete_puzzle("deposit_deduction",load("res://core/puzzle_registry.gd").model("deposit_deduction").solution("deposit_deduction"))
	s.act("take_key");s.act("take_glass");s.act("take_card")
	check("letter remains evidence",s.has_item("letter"))
	s.act("street");s.select("glass");s.act("lamp_post")
	check("glass reusable",s.has_item("glass"))
	s.select("key");s.act("door17")
	check("key retired when opened",not s.has_item("key"))
	check("card kept for next puzzle",s.has_item("card"))
	check("used key archived in save",s.snapshot().get("archived",[]).has("key"))
	s.act("back_street")
	check("return door needs no retired key",s.act("door17").ok and s.scene=="studio")
	var old={"schema":1,"scene":"studio","flags":["letter_seen","deposit","signs"],"inventory":["letter","key","glass","card"],"sequence":[]}
	check("legacy save migration",s.restore(old) and not s.has_item("key") and s.has_item("card"))
	s.reset()
	check("reset clear archive",s.snapshot().get("archived",[]).is_empty())
	print("V03 failures: ",failures)
	quit(1 if failures else 0)
