extends RefCounted
## Original rule models: argument/corroboration and physical line-of-sight.
const EVIDENCE = {
	"coat":["两件雨衣","大雨衣干透，肩头积着厚尘；小披肩却还带着湿意。"],
	"cup":["另一只杯子","餐具摆好，杯垫却没有被热水润过的新痕。"],
	"tracks":["田埂的泥痕","两组成人脚印并排沿麦田泥径延续。"],
	"threshold":["屋前的门槛","门廊前的旧脚印与田埂两组鞋底的形状一致。"],
	"photo":["旧照片","桌角的裂纹和厨房餐桌上的裂纹相同。"],
	"clock":["壁炉旁的挂钟","钟摆悬在木盒里，黄铜边缘早已变暗。"]
}
const CLAIMS = [
	["昨日","“他昨晚才回来过。饭热着，那只杯子自然也用过。”"],
	["来路","“不用去窗外看……他不走田埂，人总是在屋后边。”"]
]
const VIEW_X=[120.0,210.0,300.0,390.0,480.0]
const VIEW_Y=[260.0,298.0]
const AIM_X=[90.0,170.0,250.0,330.0,410.0,490.0]
const HINGE=Vector2(465,182)
const SASH_LENGTH=85.0
const TARGET=Rect2(310,0,80,50)
const WALL_Y=182.0
const GAP_LEFT=Vector2(120,230)
const GAP_RIGHT=Vector2(340,465)
const BLOCKERS=[Rect2(255,60,72,66),Rect2(394,77,56,67)]
static func initial(id:String)->Dictionary:
	if id=="testimony":return {"assignments":[[],[]],"claim":0}
	if id=="sight":return {"view_x":2,"view_y":0,"aim":2,"angle":0}
	return {}
static func solution(id:String)->Dictionary:
	if id=="testimony":return {"assignments":[["coat","cup"],["tracks","threshold"]],"claim":0}
	if id=="sight":return {"view_x":3,"view_y":0,"aim":3,"angle":1}
	return {}
static func _index(p:Dictionary,key:String,n:int)->int:
	var raw:Variant=p.get(key,-1)
	if typeof(raw) not in [TYPE_INT,TYPE_FLOAT]:return -1
	if raw!=int(raw):return -1
	var value:=int(raw)
	return value if value>=0 and value<n else -1
static func _argument(p:Dictionary)->bool:
	var a:Variant=p.get("assignments",[])
	if not a is Array or a.size()!=2:return false
	var expect=[["coat","cup"],["tracks","threshold"]]
	var used:Array=[]
	for i in 2:
		if not a[i] is Array or a[i].size()!=2:return false
		for e in a[i]:
			if not e is String or used.has(e) or not expect[i].has(e):return false
			used.append(e)
	return true
static func view_point(p:Dictionary)->Vector2:
	var x:=_index(p,"view_x",VIEW_X.size())
	var y:=_index(p,"view_y",VIEW_Y.size())
	if x<0 or y<0:return Vector2(-1,-1)
	return Vector2(VIEW_X[x],VIEW_Y[y])
static func aim_point(p:Dictionary)->Vector2:
	var a:=_index(p,"aim",AIM_X.size())
	if a<0:return Vector2(-1,-1)
	return Vector2(AIM_X[a],0)
static func sash_tip(p:Dictionary)->Vector2:
	var a:=_index(p,"angle",3)
	if a<0:return HINGE
	return HINGE+Vector2(-SASH_LENGTH,0).rotated(-float(a)*PI/4.0)
static func _hit_rect(a:Vector2,b:Vector2,r:Rect2)->Variant:
	var best:Variant=null
	var corners=[r.position,Vector2(r.end.x,r.position.y),r.end,Vector2(r.position.x,r.end.y)]
	if r.has_point(a):return a
	for i in 4:
		var q:Variant=Geometry2D.segment_intersects_segment(a,b,corners[i],corners[(i+1)%4])
		if q is Vector2 and (best==null or a.distance_squared_to(q)<a.distance_squared_to(best)):
			best=q
	return best
static func trace(p:Dictionary)->Dictionary:
	var a:=view_point(p);var b:=aim_point(p)
	if a.x<0 or b.x<0 or _index(p,"angle",3)<0:return {"valid":false}
	var cross_x:=a.x+(b.x-a.x)*(a.y-WALL_Y)/(a.y-b.y)
	var right:=cross_x>=GAP_RIGHT.x and cross_x<=GAP_RIGHT.y
	var left:=cross_x>=GAP_LEFT.x and cross_x<=GAP_LEFT.y
	var stop:=b
	var why:="开阔"
	var distance:=a.distance_to(b)
	# The house wall blocks every segment outside the two glazed openings.
	if not right and not left:
		stop=Vector2(cross_x,WALL_Y);distance=a.distance_to(stop);why="墙面"
	# Left glazing is shut; looking through is possible, but not the worn sash.
	# A right sash physically occupies a segment in the room and intersects the ray.
	var hit:Variant=Geometry2D.segment_intersects_segment(a,b,HINGE,sash_tip(p))
	if hit is Vector2 and a.distance_to(hit)<distance:
		stop=hit;distance=a.distance_to(hit);why="窗扇"
	for rect in BLOCKERS:
		hit=_hit_rect(a,b,rect)
		if hit is Vector2 and a.distance_to(hit)<distance:
			stop=hit;distance=a.distance_to(hit);why="户外遮挡"
	# Arrival corridor at the top edge; test actual geometry, not a preset UI choice.
	var reached:=why=="开阔" and b.x>=TARGET.position.x and b.x<=TARGET.end.x
	return {"valid":true,"start":a,"end":b,"stop":stop,"reason":why,"right":right,"reached":reached,"worn":_index(p,"angle",3)==1}
static func check(id:String,p:Dictionary)->bool:
	if id=="testimony":return _argument(p)
	if id=="sight":
		var t:=trace(p)
		return t.get("valid",false) and t.get("right",false) and t.get("reached",false) and t.get("worn",false)
	return false
