extends SceneTree
const Rules=preload("res://core/puzzles_1516.gd")
const View=preload("res://ui/puzzles_1516.gd")
func _initialize()->void:
	call_deferred("run")
func run()->void:
	assert(not Rules.check("shadow",Rules.initial("shadow")))
	assert(Rules.check("shadow",Rules.solution("shadow")))
	var count:=0
	for x in range(-3,4):
		for y in range(-3,4):
			for a in range(1,6):
				if Rules.check("shadow",{"x":x,"y":y,"aperture":a}):count+=1
	assert(count==1)
	assert(not Rules.check("rainmemory",Rules.initial("rainmemory")))
	var p:=Rules.initial("rainmemory")
	for s in ["delivery","wait","darken","stop"]:p=Rules.mutate("rainmemory",p,s)
	assert(not Rules.check("rainmemory",p))
	p=Rules.mutate("rainmemory",p,"undo")
	assert(p.events.size()==3)
	p=Rules.solution("rainmemory")
	assert(Rules.check("rainmemory",p))
	p.events[3].hour=8
	assert(not Rules.check("rainmemory",p))
	for id in ["shadow","rainmemory"]:
		var v:=View.new();root.add_child(v)
		v.setup(id,Vector2(1000,560),Rules.initial(id),{})
		await process_frame
		v.queue_free()
	print("V110 15–16: unique live projection, causal ordering/clock/undo and UI draw passed")
	quit()
