extends SceneTree
const V=preload("res://ui/puzzles_1314.gd")
const M=preload("res://core/puzzles_1314.gd")
var changes:=0
var completions:=0
var last_id:=""
func _initialize():call_deferred("start")
func start():
	var view:=V.new()
	root.add_child(view)
	view.changed.connect(func(pid:String,p:Dictionary):changes+=1;last_id=pid;assert(not p.is_empty()))
	view.completed.connect(func(pid:String,p:Dictionary):completions+=1;assert(M.check(pid,p)))
	view.setup("rainflow",Vector2(1000,560),{},{});await process_frame
	view._submit();assert(completions==0)
	view._turn(0);view._turn(1);view._turn(2);assert(changes==3 and last_id=="rainflow")
	view._submit();assert(completions==1)
	view.queue_free();await process_frame
	var work:=V.new();root.add_child(work)
	work.changed.connect(func(pid:String,p:Dictionary):changes+=1;last_id=pid;assert(not p.is_empty()))
	work.completed.connect(func(pid:String,p:Dictionary):completions+=1;assert(M.check(pid,p)))
	work.setup("workbench",Vector2(844,390),{},{});await process_frame
	work._submit();assert(completions==1)
	# [4,2,0] -> [3,3,0] -> [2,3,1] -> [1,3,2]
	work._slide(0,-1);work._slide(2,1);work._slide(2,1)
	assert(changes==6 and last_id=="workbench")
	work._submit();assert(completions==2)
	print("UI: 6 mutation signals, 2 unique successful completion signals, wrong submit rejected, 844x390 scaled board")
	quit()
