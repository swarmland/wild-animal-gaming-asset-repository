extends Node2D

var pads=preload("res://paw_shade.gd").new()
var soles=preload("res://sole_shade.gd").new()
var tiger=preload("res://tiger_pad.gd").new()
var detailed=true

func _ready():
    add_child(tiger)
    add_child(pads)
    add_child(soles)

var feet := []
var widths := []
var lift := []
var radius := 32.0

func _draw():
    if feet.is_empty() or pads.visible or tiger.visible or soles.visible:return
    for k in feet.size():
        # The area broadens and loses density as each sole leaves the ground.
        var height=lift[k]
        var width=widths[k]+radius*height*.55
        var opacity=.106*exp(-height*4.8)
        draw_set_transform(feet[k],0,Vector2(1,.145+.085*height))
        for ring in 16:
            draw_circle(Vector2.ZERO,width*(1.39-ring*.066),Color(.045,.031,.024,opacity))
    draw_set_transform(Vector2.ZERO)
