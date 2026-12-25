extends RefCounted
## The yard and workbench are deterministic physical systems, not answer strings.
static func initial(id:String)->Dictionary:
	if id=="rainflow":return {"gates":[0,0,0]}
	if id=="workbench":return {"jaws":[4,2,0]}
	return {}

static func _valid_int_array(v:Variant,length:int,limits:Array)->bool:
	if not v is Array or v.size()!=length:return false
	for i in length:
		if not (v[i] is int or v[i] is float) or float(v[i])!=floor(float(v[i])):return false
		if int(v[i])<0 or int(v[i])>int(limits[i]):return false
	return true

## A double-spout splitter supplies upper and lower channels simultaneously
## only in its middle position. Downstream gates each have a real alternate
## outlet into the shared stone well apron. Closed routes never receive water.
static func flow(p:Dictionary)->Dictionary:
	var g:Variant=p.get("gates",[])
	if not _valid_int_array(g,3,[2,1,1]):return {}
	var upper:bool=int(g[0])!=2
	var lower:bool=int(g[0])!=0
	var barrel:bool=upper and int(g[1])==1
	var cloth:bool=lower and int(g[2])==1
	var well:bool=(upper and not barrel) or (lower and not cloth)
	return {"upper":upper,"lower":lower,"barrel":barrel,"cloth":cloth,"well":well,"upper_well":upper and not barrel,"lower_well":lower and not cloth}

static func gate(p:Dictionary,index:int)->Dictionary:
	if index<0 or index>2 or flow(p).is_empty():return p.duplicate(true)
	var next:Dictionary=p.duplicate(true)
	next.gates[index]=(int(next.gates[index])+1)%(3 if index==0 else 2)
	return next

## Three rack bars are coupled by a closed linkage; moving one by a tooth
## moves the next in the opposite direction. Mechanical end stops do not wrap.
static func move(p:Dictionary,index:int,step:int)->Dictionary:
	var a:Variant=p.get("jaws",[])
	if index<0 or index>2 or absi(step)!=1 or not _valid_int_array(a,3,[4,4,4]):return p.duplicate(true)
	if int(a[0])+int(a[1])+int(a[2])!=6:return p.duplicate(true)
	var neighbor:int=(index+1)%3
	if int(a[index])+step<0 or int(a[index])+step>4 or int(a[neighbor])-step<0 or int(a[neighbor])-step>4:return p.duplicate(true)
	var next:Dictionary=p.duplicate(true)
	next.jaws[index]=int(a[index])+step
	next.jaws[neighbor]=int(a[neighbor])-step
	return next

static func check(id:String,p:Dictionary)->bool:
	if id=="rainflow":
		var f:Dictionary=flow(p)
		return not f.is_empty() and f.barrel and f.cloth and not f.well
	if id=="workbench":
		var a:Variant=p.get("jaws",[])
		return _valid_int_array(a,3,[4,4,4]) and int(a[0])==1 and int(a[1])==3 and int(a[2])==2
	return false

static func solution(id:String)->Dictionary:
	if id=="rainflow":return {"gates":[1,1,1]}
	if id=="workbench":return {"jaws":[1,3,2]}
	return {}
