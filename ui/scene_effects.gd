extends Control
const P=preload("res://ui/palette.gd")
var t:float=0
var scene:=""
var flags:Array=[]
var colors:Array=[]
func configure(s:String,f:Array,seq:Array):
	scene=s;flags=f;colors=seq;queue_redraw()
func _process(dt):
	t+=dt;queue_redraw()
func _draw():
	if scene in ["station","inn","street"]:
		var points={"station":Vector2(194,251),"inn":Vector2(264,281),"street":Vector2(187,173)}
		var pos:Vector2=points[scene]
		for i in range(4):
			draw_circle(pos,23.0+i*12,Color(1.0,.73,.27,(.026+.009*sin(t*2.7+i))*(4-i)))
		draw_circle(pos+Vector2(sin(t*3)*2,0),7+sin(t*4)*1.2,Color(1,.87,.55,.22))
	if scene=="inn":
		var blink=fposmod(t,6.8)
		if blink<.16:
			draw_line(Vector2(515,175),Vector2(525,175),Color("#9e7358"),4,true)
			draw_line(Vector2(547,175),Vector2(557,175),Color("#9e7358"),4,true)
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
