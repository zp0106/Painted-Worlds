extends SceneTree
var fail:=0
func check(n:String,ok:bool):
	print("PASS " if ok else "FAIL ",n)
	if not ok:fail+=1
func _initialize():
	var path="res://ui/layout_policy.gd"
	check("layout module exists",ResourceLoader.exists(path))
	if not ResourceLoader.exists(path):quit(1);return
	var L=load(path)
	var s=load("res://core/story_state.gd").new();s.setup("res://content/mvp.json")
	var count:=0
	for scene in s.data.scenes:
		for viewport in [Vector2(1000,560),Vector2(1212,560),Vector2(1538,560),Vector2(1000,800),Vector2(1000,1800),Vector2(1920,560)]:
			for inset in [0.0,45.0,90.0]:
				var safe={"l":inset,"r":inset,"t":10.0,"b":15.0}
				var geometry=L.fit(viewport,Vector2(1000,560))
				var scene_rect=Rect2(geometry.origin,Vector2(1000,560)*geometry.scale)
				var bounds=Rect2(Vector2.ZERO,viewport)
				if not bounds.encloses(scene_rect):fail+=1
				var hit=L.hotspot_rects(s.data.scenes[scene].hotspots,geometry.origin,geometry.scale)
				var bag=L.corner(viewport,safe,Vector2(60,56),hit,false)
				var config=L.corner(viewport,safe,Vector2(62,48),hit+[bag],true)
				if not bounds.encloses(bag) or not bounds.encloses(config):fail+=1
				for h in hit:
					if h.intersects(bag) or h.intersects(config):print("FAIL overlap ",scene,viewport,inset,h,bag,config);fail+=1
				if bag.intersects(config):fail+=1
				count+=1
	check("all "+str(count)+" layout combinations preserve full art and avoid hotspots",fail==0)
	var p=L.fit(Vector2(1538,560),Vector2(1000,560))
	check("ultrawide does not zoom height",is_equal_approx(p.scale,1.0) and is_equal_approx(p.origin.y,0.0))
	print("V05 failures: ",fail);quit(1 if fail else 0)
