extends RefCounted
## Independently testable, save-compatible rules for Moonbeam and Night Memory.
const EVENTS := ["wait", "delivery", "darken", "stop"]
const TARGET_SHADOW := {"x":2,"y":-1,"aperture":3}
static func initial(id:String)->Dictionary:
	if id=="shadow":
		return {"x":-2,"y":2,"aperture":1}
	if id=="rainmemory":
		return {"hour":7,"events":[]}
	return {}
static func solution(id:String)->Dictionary:
	if id=="shadow":return TARGET_SHADOW.duplicate(true)
	if id=="rainmemory":
		return {"hour":9,"events":[{"kind":"wait"},{"kind":"delivery"},{"kind":"darken"},{"kind":"stop","hour":9}]}
	return {}
static func projection(p:Dictionary)->PackedVector2Array:
	# Image plane at the far wall. Horizontal and vertical shutter translation
	# change the projected centre; the curtain opening changes beam width.
	var c:=Vector2(388.0+14.0*float(p.get("x",0)),205.0+13.0*float(p.get("y",0)))
	var half_width:=34.0+12.0*float(p.get("aperture",1))
	return PackedVector2Array([c+Vector2(-half_width*.78,-53),c+Vector2(half_width*.78,-53),c+Vector2(half_width,53),c+Vector2(-half_width,53)])
static func check(id:String,p:Dictionary)->bool:
	if id=="shadow":
		# Match actual projected corners within a tolerance smaller than one control step.
		var a:=projection(p);var b:=projection(TARGET_SHADOW)
		for i in 4:
			if a[i].distance_to(b[i])>2.5:return false
		return true
	if id=="rainmemory":
		var seq:Variant=p.get("events",[])
		if not seq is Array or seq.size()!=EVENTS.size():return false
		for i in EVENTS.size():
			if not seq[i] is Dictionary or seq[i].get("kind","")!=EVENTS[i]:return false
		return int(seq[3].get("hour",-1))==9
	return false
static func mutate(id:String,p:Dictionary,key:String,delta:int=0)->Dictionary:
	var next:=p.duplicate(true)
	if id=="shadow":
		if key=="x" or key=="y":next[key]=clampi(int(next.get(key,0))+delta,-3,3)
		elif key=="aperture":next[key]=clampi(int(next.get(key,1))+delta,1,5)
	elif id=="rainmemory":
		var ev:Array=next.get("events",[])
		if key=="hour":next.hour=posmod(int(next.get("hour",7))+delta,12)
		elif key=="undo":
			if not ev.is_empty():ev.pop_back()
		elif EVENTS.has(key) and ev.size()<6:
			var entry:Dictionary={"kind":key}
			if key=="stop":entry.hour=int(next.get("hour",7))
			ev.append(entry)
		next.events=ev
	return next
