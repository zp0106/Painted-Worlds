extends SceneTree
const M=preload("res://core/puzzles_1314.gd")
func _initialize():
	var wins:=0
	for a in 3:
		for b in 2:
			for c in 2:
				var d={"gates":[a,b,c]}
				if M.check("rainflow",d):wins+=1
	assert(wins==1 and M.check("rainflow",M.solution("rainflow")))
	assert(not M.check("rainflow",M.initial("rainflow")))
	assert(M.flow({"gates":[1,1,0]}).well)
	assert(not M.flow({"gates":[0,1,1]}).cloth)
	assert(not M.check("rainflow",{"gates":[1,1,7]}))
	var seen:Dictionary={}
	var queue:Array=[M.initial("workbench")]
	var min_depth:Dictionary={str(queue[0].jaws):0}
	wins=0
	while not queue.is_empty():
		var q:Dictionary=queue.pop_front()
		var key:=str(q.jaws)
		if seen.has(key):continue
		seen[key]=true
		if M.check("workbench",q):wins+=1
		assert(q.jaws[0]+q.jaws[1]+q.jaws[2]==6)
		for i in 3:
			for d in [-1,1]:
				var next:Dictionary=M.move(q,i,d)
				var nkey:=str(next.jaws)
				if not min_depth.has(nkey):min_depth[nkey]=min_depth[key]+1
				if not seen.has(nkey):queue.append(next)
	assert(wins==1 and seen.size()==19)
	assert(M.check("workbench",M.solution("workbench")))
	assert(not M.check("workbench",M.initial("workbench")))
	assert(M.move({"jaws":[4,2,0]},0,1)=={"jaws":[4,2,0]})
	assert(min_depth[str(M.solution("workbench").jaws)]>=3)
	print("rainflow unique=1/12; workbench unique=1/",seen.size(),"; shortest=",min_depth[str(M.solution("workbench").jaws)])
	quit()
