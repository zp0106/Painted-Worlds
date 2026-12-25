extends Control
## Reusable per-character face performance; anchors are in the authored scene's coordinates.
var profiles:Dictionary={}
var speaker:=""
var remaining:=0.0
var clock:=0.0
func configure(data:Dictionary):
	profiles=data
	if not profiles.has(speaker):stop()
func speak(id:String,seconds:float):
	if profiles.has(id):
		speaker=id;remaining=seconds;clock=0.0
func stop():
	speaker="";remaining=0.0;queue_redraw()
func _process(dt):
	clock+=dt
	if remaining>0:remaining=maxf(0.0,remaining-dt)
	if remaining<=0:speaker=""
	if not profiles.is_empty():queue_redraw()
func _draw():
	for id in profiles:
		var p:Dictionary=profiles[id]
		var face_scale:float=float(p.get("face_scale",1.0))
		var blink=fposmod(clock+2.4,float(p.get("blink",6.8)))
		if blink<.16:
			for eye in p.get("eyes",[]):
				var xy=Vector2(eye[0],eye[1])
				draw_line(xy-Vector2(6,0)*face_scale,xy+Vector2(6,0)*face_scale,Color(p.get("skin","#ba916d")),6*face_scale,true)
				draw_line(xy-Vector2(4,0)*face_scale,xy+Vector2(4,0)*face_scale,Color(p.get("lip","#784c46")),1.7*face_scale,true)
		if id!=speaker:continue
		var mouth=p.get("mouth",[])
		if mouth.size()!=2:continue
		var point=Vector2(mouth[0],mouth[1])
		var beat=fposmod(clock*float(p.get("speech_speed",5.2)),1.0)
		var openness=sin(beat*PI)*(.58+.42*absf(sin(clock*3.0)))
		var half_width=float(p.get("mouth_width",25))*.5
		var half_height=(1.6+openness*3.5)*face_scale
		var shape=PackedVector2Array()
		for i in 24:
			var angle=TAU*float(i)/24.0
			shape.append(point+Vector2(cos(angle)*half_width,sin(angle)*half_height))
		draw_colored_polygon(shape,Color(p.get("lip","#784c46")))
		if openness>.48:
			draw_line(point+Vector2(-half_width*.5,-half_height*.45),point+Vector2(half_width*.5,-half_height*.45),Color("#b99c82"),1.4*face_scale,true)
			draw_line(point+Vector2(-half_width*.40,half_height*.68),point+Vector2(half_width*.40,half_height*.68),Color("#ba7f69"),1.2*face_scale,true)
