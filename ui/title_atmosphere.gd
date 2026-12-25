extends Control
var clock:float=0.0
func _ready():
 mouse_filter=Control.MOUSE_FILTER_IGNORE
func _process(delta):
 clock+=delta
 queue_redraw()
func _draw():
 var scale_factor=maxf(size.x/1000.0,size.y/560.0)
 var offset=(size-Vector2(1000,560)*scale_factor)/2
 var lamp=offset+Vector2(374,220)*scale_factor
 for i in range(4):
  draw_circle(lamp,float(19+i*13)*scale_factor,Color(1,.79,.42,.018+sin(clock*1.5+i)*.007))
 for i in range(6):
  var x=fmod(float(i*177)+clock*(5.0+i*.6),1000.0)
  var y=408.0+float(i*21)+sin(clock*.7+i)*11.0
  var pos=offset+Vector2(x,y)*scale_factor
  draw_line(pos,pos+Vector2(7,-3)*scale_factor,Color(.65,.48,.27,.39),2*scale_factor,true)
