extends RefCounted
## One shared coordinate policy for all scenes and all corner controls.
static func fit(viewport:Vector2,base:Vector2)->Dictionary:
	var scale_factor=minf(viewport.x/base.x,viewport.y/base.y)
	return {"scale":scale_factor,"origin":(viewport-base*scale_factor)/2}
static func hotspot_rects(hotspots:Array,origin:Vector2,scale_factor:float)->Array:
	var result:Array=[]
	for object in hotspots:
		var r:Array=object.rect
		result.append(Rect2(origin+Vector2(r[0],r[1])*scale_factor,Vector2(r[2],r[3])*scale_factor))
	return result
static func corner(viewport:Vector2,safe:Dictionary,dim:Vector2,obstacles:Array,upper_right:bool)->Rect2:
	var left=maxf(12.0,float(safe.get("l",0))+8)
	var right=viewport.x-maxf(12.0,float(safe.get("r",0))+8)-dim.x
	var top=maxf(12.0,float(safe.get("t",0))+8)
	var bottom=viewport.y-maxf(12.0,float(safe.get("b",0))+8)-dim.y
	var steps_x=maxi(1,int(ceil((right-left)/12.0)))
	var steps_y=maxi(1,int(ceil((bottom-top)/12.0)))
	# Stay at the requested corner, slide along the edge before moving inward.
	for iy in range(steps_y+1):
		var y=lerpf(top,bottom,float(iy)/steps_y) if upper_right else lerpf(bottom,top,float(iy)/steps_y)
		for ix in range(steps_x+1):
			var x=lerpf(right,left,float(ix)/steps_x) if upper_right else lerpf(left,right,float(ix)/steps_x)
			var r=Rect2(Vector2(x,y),dim)
			var free=true
			for h in obstacles:
				if r.intersects(h.grow(2)):free=false;break
			if free:return r
	return Rect2(Vector2(left, bottom),dim)
