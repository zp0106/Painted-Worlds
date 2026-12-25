extends Control
const P=preload("res://ui/palette.gd")
var t:float=0
var scene:=""
var flags:Array=[]
var colors:Array=[]
var guide_points:Array=[]
func configure(s:String,f:Array,seq:Array,guide:Array=[]):
	scene=s;flags=f;colors=seq;guide_points=guide;queue_redraw()
func _process(dt):
	t+=dt;queue_redraw()
func _draw():
	if scene in ["station","inn","street"]:
		var points={"station":Vector2(185,282),"inn":Vector2(257,250),"street":Vector2(187,173)}
		var pos:Vector2=points[scene]
		for i in range(4):
			draw_circle(pos,23.0+i*12,Color(1.0,.73,.27,(.026+.009*sin(t*2.7+i))*(4-i)))
		draw_circle(pos+Vector2(sin(t*3)*2,0),7+sin(t*4)*1.2,Color(1,.87,.55,.22))
	if scene=="painting":
		for i in 22:
			var x=40+i*44
			var y=445+sin(i*1.7)*20
			var sway=sin(t*1.6+i*.5)*4
			draw_line(Vector2(x,y+17),Vector2(x+sway,y),Color(0.86,.69,.32,.44),1.8,true)
		draw_circle(Vector2(616,336),16,Color(1,.79,.36,.035+.025*sin(t*2)))
	if scene=="street" and flags.has("signs"):
		draw_circle(Vector2(187,173),48,Color(.27,.64,.83,.12))
	if scene=="studio":
		var positions={"blue":Vector2(180,447),"gold":Vector2(330,447),"green":Vector2(474,447)}
		for id in positions:
			if colors.has(id) or flags.has("painting_ready"):
				draw_arc(positions[id],37,0,TAU,48,Color(.98,.8,.43,.85),3,true)

	# Slow dust motes and drifting brush marks; never imitate interactive hotspots.
	if scene in ["inn","studio"]:
		var center=Vector2(270,250) if scene=="inn" else Vector2(615,187)
		for i in 11:
			var x=center.x+float(i*43%173)+sin(t*.24+i)*12.0
			var y=center.y+float(i*31%94)+sin(t*.31+i*2)*9.0
			draw_circle(Vector2(x,y),1.2+float(i%3)*.5,Color(.86,.74,.50,.06+.045*sin(t*.5+i)))
	if scene=="painting":
		for i in 9:
			var x=100+i*93
			var y=105+sin(i*1.9)*42
			draw_arc(Vector2(x,y),6.0+float(i%3)*2,0.2,2.3,9,Color(.91,.79,.42,.04+.03*sin(t*.6+i)),1.8,true)

	# Identical subtle light rhythm across interactable alternatives; not a solution hint.
	for i in guide_points.size():
		var g:Array=guide_points[i]
		var pulse=pow(maxf(0.0,sin(t*.8+i*.8)),7)
		if pulse<.08:continue
		var pos=Vector2(g[0],g[1])
		draw_circle(pos,float(g[2])*1.25,Color(.95,.82,.56,.027*pulse))
		draw_arc(pos,float(g[2]),-1.0,0.1,9,Color(.98,.85,.57,.15*pulse),1.4,true)
