extends SceneTree
const M=preload("res://core/puzzles_0910.gd")
const UI=preload("res://ui/puzzles_0910.gd")
var fails:=0
var signal_count:=0
func expect(ok:bool,msg:String):
	if not ok:push_error(msg);fails+=1
func _initialize():
	call_deferred("run")
func run():
	for id in ["testimony","sight"]:
		expect(not M.check(id,M.initial(id)),id+" starts unsolved")
		expect(M.check(id,M.solution(id)),id+" authentic solution")
	expect(not M.check("testimony",{"assignments":[["tracks","cup"],["coat","threshold"]]}),"crossed claims fail")
	expect(not M.check("testimony",{"assignments":[["coat","coat"],["tracks","threshold"]]}),"duplicate fails")
	expect(not M.check("testimony",{"assignments":[["photo","cup"],["tracks","clock"]]}),"irrelevant facts fail")
	expect(not M.check("sight",{"view_x":-1,"view_y":0,"aim":3,"angle":1}),"malformed geometry fails")
	var p=M.solution("sight")
	p.angle=2;expect(not M.check("sight",p),"wrong angle fails despite view")
	p=M.solution("sight");p.view_x=0;expect(not M.check("sight",p),"wrong position fails")
	p=M.solution("sight");p.aim=1;expect(not M.check("sight",p),"wrong direction fails")
	var count:=0
	for x in 5:
		for y in 2:
			for a in 6:
				for g in 3:
					if M.check("sight",{"view_x":x,"view_y":y,"aim":a,"angle":g}):count+=1
	expect(count>0 and count<8,"physical solution space restricted")
	print("Valid geometries: ",count,"/180")
	for id in ["testimony","sight"]:
		var ui=UI.new();root.add_child(ui)
		var signal_box={"changed":0,"complete":0}
		ui.changed.connect(func(_i,_p):signal_box.changed+=1)
		ui.completed.connect(func(_i,_p):signal_box.complete+=1)
		ui.setup(id,Vector2(1000,560),{},{});await process_frame
		ui._submit();expect(signal_box.complete==0,"invalid GUI submit does not complete")
		if id=="testimony":
			ui._claim(0);ui._attach("coat");ui._attach("cup");ui._claim(1);ui._attach("tracks");ui._attach("threshold")
		else:
			ui._set_view(3,0);ui._aim(3);ui._angle(1)
		expect(signal_box.changed>=3,"changed signal emitted")
		ui._submit();expect(signal_box.complete==1,"valid GUI submit completes")
		ui.queue_free();await process_frame
	print("V1.1 rework 09/10: ", "PASS" if fails==0 else "FAIL")
	quit(fails)
