extends Control
const P=preload("res://ui/palette.gd")
var t:float=0
var scene:=""
var flags:Array=[]
var colors:Array=[]
var guide_points:Array=[]
var mill_blades:Texture2D=preload("res://assets/items/c1_mill_blades.svg")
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
		draw_circle(Vector2(187,173),48,Color(.98,.77,.36,.09))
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

	# The new landscape uses restrained motion; focus objects stay where the art places them.
	if scene in ["c1_entry","c1_fork","c1_mill","c1_bridge","c1_path","c1_house"]:
		for i in 22:
			var x=34+i*44
			var y=510+sin(i*1.7)*23
			var sway=sin(t*1.35+i*.53)*4.0
			draw_line(Vector2(x,y+17),Vector2(x+5+sway,y),Color(.89,.74,.39,.31),1.25,true)
	if scene=="c1_mill" and flags.has("c1_wind_free") and not flags.has("c1_replay_active"):
		draw_set_transform(Vector2(566,178),t*.21+deg_to_rad(27),Vector2.ONE)
		draw_texture_rect(mill_blades,Rect2(-140,-140,280,280),false)
		draw_set_transform(Vector2.ZERO)
	if scene=="c1_path":
		# The trunk, fence-post and rail shadows are anchored in the painted ground.
		# Moonlight keeps a fixed direction. Only foliage tips move a few pixels with wind.
		var sway=sin(t*.9)*2.6
		var tips=PackedVector2Array([Vector2(303,327),Vector2(324,331),Vector2(347,340),Vector2(361+sway*.6,336),Vector2(376+sway*.8,350),Vector2(392+sway,351+sway*.24),Vector2(420+sway,367+sway*.36),Vector2(432+sway,379+sway*.45),Vector2(414+sway*.9,382),Vector2(406+sway*.7,372),Vector2(386+sway*.5,372),Vector2(373,361),Vector2(353,359),Vector2(349,351),Vector2(331,347)])
		draw_colored_polygon(tips,Color(.12,.21,.24,.072+.019*sin(t*.9)))
		# Warm light stays anchored in the actual distant cottage window.
		for i in 3:draw_circle(Vector2(788,226),13.0+i*10,Color(1.,.76,.35,.020+.010*sin(t*.9)))
	if scene=="c1_house":
		for i in 4:draw_circle(Vector2(738,295),23+i*12,Color(1.,.78,.39,.018+.008*sin(t*1.2+i)))
	if scene=="c1_kitchen" and flags.has("c1_photo_matched"):
		for i in 3:
			var x=551+i*4+sin(t*.8+i)*2.0
			var y=250.0-fposmod(t*5.0+i*6.0,26.)
			draw_arc(Vector2(x,y),6.0,-2.0,1.0,8,Color(.95,.88,.72,.12),1.4,true)

	if scene in ["c1_hiddenroom","c1_truth"] and flags.has("c1_lamp_lit"):
		# The truth view is literally a 1.25x crop of the same illuminated desk.
		if scene=="c1_truth":draw_set_transform(Vector2(-200,-140),0,Vector2.ONE*1.25)
		for i in range(9):
			draw_circle(Vector2(397,290),12+i*11,Color(.99,.73,.33,(.025+.005*sin(t*2.1))*(9-i)/4.0))
		var tip=Vector2(397+sin(t*3.4)*1.5,291.0)
		draw_colored_polygon(PackedVector2Array([Vector2(391,308),Vector2(391,301),tip,Vector2(404,301),Vector2(403,308),Vector2(397,311)]),Color(.99,.77,.34,.82))
		draw_colored_polygon(PackedVector2Array([Vector2(395,308),Vector2(397,299),Vector2(400,307),Vector2(397,310)]),Color(1.,.96,.72,.94))
		draw_colored_polygon(PackedVector2Array([Vector2(397,314),Vector2(483,340),Vector2(658,375),Vector2(506,382)]),Color(.99,.80,.40,.08))
		draw_set_transform(Vector2.ZERO)
	# Identical subtle light rhythm across interactable alternatives; not a solution hint.
	for i in guide_points.size():
		var g:Array=guide_points[i]
		var pulse=pow(maxf(0.0,sin(t*.8+i*.8)),7)
		if pulse<.08:continue
		var pos=Vector2(g[0],g[1])
		draw_circle(pos,float(g[2])*1.25,Color(.95,.82,.56,.027*pulse))
		draw_arc(pos,float(g[2]),-1.0,0.1,9,Color(.98,.85,.57,.15*pulse),1.4,true)
