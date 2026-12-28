extends Node2D

var layer_id := 0
var clock := 0.0
var species := 0
var rng := RandomNumberGenerator.new()
var base := 710.0

func point(x,y):
    return Vector2(x,y)

func between(a,b):
    return rng.randf_range(a,b)

func ridge(level, amplitude, col, seed_value):
    var points := PackedVector2Array([point(-10,910)])
    for x in range(-10,1460,5):
        var t = x * 0.008 + seed_value
        var y = level + amplitude * (sin(t*.71)+.47*sin(2.3*t)+.22*sin(4.4*t)+.12*sin(11*t))
        points.append(point(x,y+between(-2,2)))
    points.append(point(1450,910))
    draw_colored_polygon(points,col)

func tree(x,y,h,col):
    var foot=point(x,y)
    var elbow=foot+point(h*.042,-h*.33)
    var fork=elbow+point(-h*.084,-h*.25)
    draw_line(foot,elbow,col,h*.058,true)
    draw_line(elbow,fork,col,h*.045,true)
    for i in 21:
        var u=between(-1,1)
        var end=foot+point(h*u*.85,-h*(.96-.28*abs(u)+between(-.07,.07)))
        var mid=fork.lerp(end,.58)+point(0,between(.02,.12)*h)
        draw_line(fork,mid,col,h*.014,true)
        draw_line(mid,end,col,h*.011,true)
        for j in 28:
            var p=end+point(between(-.24,.24)*h,between(-.055,.055)*h)
            draw_circle(p,between(.009,.049)*h,col)

func backdrop():
    rng.seed=712+species*137
    var top=[Color("6c919b"),Color("426e74"),Color("786482")][species]
    var horizon=[Color("ffca83"),Color("f9d49a"),Color("ffad76")][species]
    var sun=point(1225,215)
    for i in 320:
        draw_rect(Rect2(0,i*2,1440,2),top.lerp(horizon,smoothstep(.0,.81,i/320.0)))
    for k in range(90,0,-1):
        draw_circle(sun,75+k*3,Color(1,.76,.42,.005))
    draw_circle(sun,78,Color("fff0bf"))
    for i in 37:
        var x=between(0,1440)
        var y=between(130,410)
        draw_line(point(x,y),point(x+between(22,280),y-2),Color(1,.92,.74,between(.025,.12)),between(1,6))
    ridge(398,42,top.lerp(horizon,.69),3)
    ridge(470,50,top.lerp(horizon,.5),7)
    ridge(505,29,top.lerp(Color("373e42"),.31),10)
    var dark=[Color("343c34"),Color("173b34"),Color("39303e")][species]
    for i in 33:
        tree(between(-10,1450),564,between(24,84),dark.lerp(horizon,.29))
    draw_rect(Rect2(0,553,1440,347),dark)
    for i in 175:
        draw_circle(point(between(-20,1460),555),between(4,30),dark)
    if species==1:
        for i in 16:
            var x=between(-60,109) if i%2 else between(1320,1490)
            var bottom=point(x,589)
            var tip=point(x+between(-100,100),between(68,370))
            draw_line(bottom,tip,dark,between(3,13))
            for j in 18:
                var pos=tip.lerp(bottom,between(.0,.63))
                var direction=1 if j%2 else -1
                var tip_leaf=pos+point(direction*between(26,111),between(-62,36))
                var middle=pos.lerp(tip_leaf,.44)
                draw_colored_polygon(PackedVector2Array([pos,middle+point(0,-9),tip_leaf,middle+point(0,3)]),dark)
    else:
        tree(97,586,294,dark)
        tree(1350,565,170,dark)
    var ground=[Color("cb9858"),Color("9b985e"),Color("c17c56")][species]
    for i in 180:
        var t=i/180.0
        draw_rect(Rect2(0,568+i*2,1440,2),ground.lerp(dark,smoothstep(.28,.86,t)).lerp(horizon,.2*(1-t)))
    for i in 44:
        draw_set_transform(point(720,base+2),0,point(1,.084))
        draw_circle(Vector2.ZERO,390-i*5,Color(.095,.065,.045,.016))
    draw_set_transform(Vector2.ZERO)

func _draw():
    rng.seed=712+species*137
    if layer_id == 0:
        backdrop()
        return
    var ground=[Color("cb9858"),Color("9b985e"),Color("c17c56")][species]
    var dark=[Color("343c34"),Color("173b34"),Color("39303e")][species]
    if layer_id == 1:
        track()
    elif layer_id == 4:
        flock()
    else:
        grass(dark,ground)

func track():
    for i in 950:
        var y=between(570,889)
        var x=between(0,1580)
        draw_line(point(x,y),point(x+between(3,45),y),Color(.18,.14,.085,between(.035,.18)),between(.4,2.2))
func grass(dark,ground):
    for i in range(0 if layer_id==2 else 380,380 if layer_id==2 else 680):
        var y=between(566,631) if i<380 else between(789,945)
        var x=between(0,1580)
        var color=dark.lerp(ground,between(.1,.79) if i<380 else between(.0,.34))
        var h=between(5,38) if i<380 else between(15,107)
        for j in 5:
            var lean=between(-.5,.56)+.11*sin(x*.01+clock*1.7)
            var tip=point(x+lean*h,y-h*between(.5,1.05))
            draw_colored_polygon(PackedVector2Array([point(x-2,y),point(x+2,y),tip]),color)
func flock():
    for i in 8:
        var pos=point(fposmod(748+i*51+clock*11,1640)-120,204+sin(i*2.7)*42-i*3)
        var flap=sin(clock*3+i)*4
        for side in [-1,1]:
            draw_polyline(PackedVector2Array([pos,pos+point(5*side,-3),pos+point(11*side,flap-2)]),Color(.11,.16,.17,.76),1.6,true)
