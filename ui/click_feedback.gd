extends Control
## A short diffuse point of warm light, never a visual outline of the hotspot.
var pulse_at:=Vector2.ZERO
var pulse_time:=1.0
func _ready():
 mouse_filter=Control.MOUSE_FILTER_IGNORE
 set_process(false)
func pulse(at:Vector2):
 pulse_at=at;pulse_time=0.0;set_process(true);queue_redraw()
func _process(delta:float):
 pulse_time+=delta
 if pulse_time>=.42:set_process(false)
 queue_redraw()
func _draw():
 if pulse_time>=.42:return
 var progress:=pulse_time/.42
 var radius:=lerpf(12.0,31.0,progress)
 var fade:=pow(1.0-progress,1.6)
 for i in range(12,0,-1):
  var ratio:=float(i)/12.0
  draw_circle(pulse_at,radius*ratio,Color(1.0,.88,.62,.025*fade*(1.0-ratio*.65)),true,-1.0,true)
 draw_circle(pulse_at,3.5,Color(1.0,.94,.78,.35*fade),true,-1.0,true)
