extends Control
## Ambient detail is anchored to the painted 3/4 side view, never a floating lamp.
var clock:float=0.0
## TitleScreen assigns 1720 when it uses the seamless panoramic plate.
var art_width:float=1000.0
func _ready():
 mouse_filter=Control.MOUSE_FILTER_IGNORE
func _process(delta):
 clock+=delta
 queue_redraw()
func _draw():
 var scale_factor=maxf(size.x/art_width,size.y/560.0)
 var offset=(size-Vector2(art_width,560)*scale_factor)/2
 var source_shift=(art_width-1000.0)/2
 var lamp=offset+Vector2(414+source_shift,177)*scale_factor
 for i in range(4):
  draw_circle(lamp,float(13+i*10)*scale_factor,Color(1,.77,.38,.011+sin(clock*1.28+i)*.005))
 # A few small windborne leaves stay between canopy and platform edge.
 for i in range(5):
  var x=fmod(float(i*217)+clock*(4.0+i*.4),art_width)-source_shift
  var base_y=220.0+(370.0-220.0)*(2350.0-x)/2350.0
  var y=base_y-7-i*2+sin(clock*.7+i)*4.5
  var pos=offset+Vector2(x+source_shift,y)*scale_factor
  var dir=Vector2(3.8,-0.8+sin(clock*.8+i)*.8)*scale_factor
  draw_line(pos,pos+dir,Color(.65,.48,.27,.31),maxf(1,scale_factor*1.1),true)
