extends Control
## A restrained warm sparkle: pickup legibility, not a solution box.
var t:float=0.0
func _process(dt):t+=dt;queue_redraw()
func _draw():
 var alpha=.35+.12*sin(t*2.1)
 for i in 4:draw_circle(Vector2.ZERO,8+i*5,Color(1.0,.81,.42,.018*(4-i)))
 draw_line(Vector2(-8,0),Vector2(8,0),Color(1.0,.90,.62,alpha),1.4,true)
 draw_line(Vector2(0,-8),Vector2(0,8),Color(1.0,.90,.62,alpha),1.4,true)
 draw_circle(Vector2(14,-11),2.0,Color(1.0,.92,.72,alpha))
