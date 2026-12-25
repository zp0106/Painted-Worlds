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
		var angle=int(state.mechanisms.get(v.group,{}).get(v.slot,0))*PI/2-PI/2
		var indicator=Node2D.new();indicator.position=center;indicator.rotation=angle;add_child(indicator)
		var arrow=Polygon2D.new();arrow.color=Color("#dec08c");arrow.polygon=PackedVector2Array([Vector2(-7,-7),Vector2(radius*.54,-7),Vector2(radius*.54,-14),Vector2(radius*.96,0),Vector2(radius*.54,14),Vector2(radius*.54,7),Vector2(-7,7)]);indicator.add_child(arrow)
		var hub=Polygon2D.new();hub.color=Color("#6a5140");hub.polygon=PackedVector2Array([Vector2(-8,-8),Vector2(8,-8),Vector2(8,8),Vector2(-8,8)]);indicator.add_child(hub)

func _draw():
	for g in glows:
		for i in 8:
			draw_circle(Vector2(g[0],g[1]),float(g[2])*(1.0-i*.105),Color(1.0,.80,.36,.023+i*.006))
