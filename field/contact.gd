extends Node2D

var feet := []
var radius := 32.0

func _draw():
    for foot in feet:
        draw_set_transform(foot,0,Vector2(1,.15))
        for ring in 12:
            draw_circle(Vector2.ZERO,radius*(1.2-ring*.062),Color(.12,.075,.05,.056))
    draw_set_transform(Vector2.ZERO)
