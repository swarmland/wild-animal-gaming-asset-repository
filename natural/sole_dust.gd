extends MultiMeshInstance3D

# One short burst on touchdown. Positions are relative to the scrolling soil.
const LIMIT := 160
var armed := {}
var particles := []
var rng := RandomNumberGenerator.new()
var landings := 0

func _init():
    rng.seed = 924817
    cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    layers = 1
    var quad := QuadMesh.new()
    quad.size = Vector2.ONE
    var mat := ShaderMaterial.new()
    mat.shader = preload("sole_dust.gdshader")
    mat.render_priority = 8
    quad.material = mat
    multimesh = MultiMesh.new()
    multimesh.transform_format = MultiMesh.TRANSFORM_3D
    multimesh.use_custom_data = true
    multimesh.mesh = quad
    multimesh.instance_count = LIMIT
    multimesh.visible_instance_count = 0
    custom_aabb = AABB(Vector3(-3.,-.2,-1.),Vector3(5.,1.,2.))

func burst(points: PackedVector3Array, low: float, speed: float):
    landings += 1
    # Spread the launch points around the loaded portion of the sole.
    var phase := rng.randf_range(0.,TAU)
    for i in 36:
        if particles.size()>=LIMIT: return
        var grit := i>=20
        var angle := phase+float(i)*2.399963+ rng.randf_range(-.10,.10)
        var radial := Vector3(cos(angle),0.,sin(angle))
        var edge := -INF
        var p := Vector3.ZERO
        for point in points:
            if point.y>low+.016: continue
            var support := point.dot(radial)
            if support>edge:
                edge=support
                p=point
        p+=radial*rng.randf_range(.003,.018)
        p.y=.001
        var v := radial*rng.randf_range(.39,1.03)
        v.y = rng.randf_range(.52,1.15) if grit else rng.randf_range(.24,.64)
        var lifetime := 2.*v.y/9.81 if grit else rng.randf_range(.56,.97)
        var size := rng.randf_range(.005,.010) if grit else rng.randf_range(.22,.47)
        var density := (.85 if grit else .26)*clampf(speed/1.125,.1,1.)
        particles.append([p,v,lifetime,size,density,grit,0.,rng.randf()])

func advance(contact, delta: float, meters: float):
    if delta<=0.: return
    for i in range(particles.size()-1,-1,-1):
        particles[i][0] -= Vector3.RIGHT*meters
        particles[i][6] += delta
        if particles[i][6]>=particles[i][2]: particles.remove_at(i)
    for bone in contact.soles:
        var low: float = contact.minimum(bone)
        if low>.018: armed[bone]=true
        if low>.003 or not armed.get(bone,false): continue
        armed[bone]=false
        if meters/delta<.17: continue
        var points: PackedVector3Array = contact.joint(bone)*contact.soles[bone]
        burst(points,low,meters/delta)
    multimesh.visible_instance_count=particles.size()
    for i in particles.size():
        var part: Array = particles[i]
        var t: float = part[6]
        var age: float = t/part[2]
        var grit: bool = part[5]
        var pos: Vector3 = part[0]
        if grit:
            pos+=part[1]*t
            pos.y-=4.905*t*t
        else:
            pos+=part[1]*((1.-exp(-4.2*t))/4.2)
            pos.y-=.063*t*t
        var span: float = part[3]*(1. if grit else .26+1.23*sqrt(age))
        var alpha: float = part[4]*(1.-smoothstep(.52 if grit else .08,1.,age))
        multimesh.set_instance_transform(i,Transform3D(Basis.IDENTITY,pos))
        multimesh.set_instance_custom_data(i,Color(span,alpha,part[7],1. if grit else 0.))
