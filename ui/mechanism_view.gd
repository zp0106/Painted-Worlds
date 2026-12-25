extends Control
## Reusable visual state layer for rotating controls and unlocked objects.
const P=preload("res://ui/palette.gd")
var glows:Array=[]
func configure(scene_data:Dictionary,state):
	for c in get_children():remove_child(c);c.queue_free()
	glows.clear()
	for overlay in scene_data.get("state_overlays",[]):
		if not state.flags.has(overlay.get("flag","")):continue
		if overlay.has("rect"):
			var r:Array=overlay.rect;var pos=Vector2(r[0],r[1]);var dim=Vector2(r[2],r[3])
			if overlay.has("icon"):
				P.texture(self,load("res://assets/items/"+overlay.icon+".svg"),pos,dim)
			else:P.panel(self,pos,dim,Color(overlay.get("fill","#222d30")),Color(overlay.get("border","#927d5b")),3)
		if overlay.has("glow"):glows.append(overlay.glow)
	queue_redraw()
	for v in scene_data.get("mechanism_visuals",[]):
		var center=Vector2(v.center[0],v.center[1]);var radius=float(v.radius)
		if v.get("style","")=="clock":
			_clock_hands(center,radius,int(state.mechanisms.get(v.group,{}).get(v.slot,0)),int(v.get("states",12)))
			continue
		var angle=int(state.mechanisms.get(v.group,{}).get(v.slot,0))*PI/2-PI/2
		var indicator=Node2D.new();indicator.position=center;indicator.rotation=angle;add_child(indicator)
		var arrow=Polygon2D.new();arrow.color=Color("#dec08c");arrow.polygon=PackedVector2Array([Vector2(-7,-7),Vector2(radius*.54,-7),Vector2(radius*.54,-14),Vector2(radius*.96,0),Vector2(radius*.54,14),Vector2(radius*.54,7),Vector2(-7,7)]);indicator.add_child(arrow)
		var hub=Polygon2D.new();hub.color=Color("#6a5140");hub.polygon=PackedVector2Array([Vector2(-8,-8),Vector2(8,-8),Vector2(8,8),Vector2(-8,8)]);indicator.add_child(hub)

func _draw():
	for g in glows:
		for i in 8:
			draw_circle(Vector2(g[0],g[1]),float(g[2])*(1.0-i*.105),Color(1.0,.80,.36,.023+i*.006))

## A real analogue dial integrated with the painted old clock; 0 is XII,
## 9 is IX. Minute hand stays at XII so no second independent puzzle exists.
func _clock_hands(center:Vector2,radius:float,hour:int,states:int):
	_clock_hand("ClockMinute",center,-PI/2,radius*.84,radius*.055,radius)
	_clock_hand("ClockHour",center,float(posmod(hour,maxi(states,1)))*TAU/float(maxi(states,1))-PI/2,radius*.59,radius*.085,radius)
	var hub=Polygon2D.new();hub.position=center;hub.color=Color("#342721")
	var points=PackedVector2Array()
	for i in 24:points.append(Vector2.from_angle(TAU*float(i)/24.0)*radius*.075)
	hub.polygon=points;add_child(hub)
	var pin=Polygon2D.new();pin.position=center;pin.color=Color("#987449")
	var pin_points=PackedVector2Array()
	for i in 16:pin_points.append(Vector2.from_angle(TAU*float(i)/16.0)*radius*.027)
	pin.polygon=pin_points;add_child(pin)
func _clock_hand(node_name:String,center:Vector2,angle:float,length:float,width:float,radius:float):
	var pivot=Node2D.new();pivot.name=node_name;pivot.position=center;pivot.rotation=angle;add_child(pivot)
	# Tapered, dark oxidized-metal pointer with a quiet bronze edge.
	var shape=PackedVector2Array([Vector2(-radius*.16,-width*.55),Vector2(length*.68,-width*.65),Vector2(length,0),Vector2(length*.68,width*.65),Vector2(-radius*.16,width*.55)])
	var hand=Polygon2D.new();hand.polygon=shape;hand.color=Color("#302720");pivot.add_child(hand)
	var edging=Line2D.new();edging.points=shape;edging.closed=true;edging.width=maxf(1.,radius*.024);edging.default_color=Color("#927044");edging.antialiased=true;pivot.add_child(edging)
