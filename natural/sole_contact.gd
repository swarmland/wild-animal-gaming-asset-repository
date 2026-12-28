extends RefCounted

# Flat floor at world Y=0. Cache rigid sole vertices in foot-local space.
var rig: Skeleton3D
var soles := {}
var endpoints := {}
var rest_clip: String
var incoming := 0.0

func _init(model: Node3D, species: String):
    configure(species)
    rig = model.find_children("*", "Skeleton3D")[0]
    var source: MeshInstance3D = model.find_children("*", "MeshInstance3D")[0]
    var data := source.mesh.surface_get_arrays(0)
    var skin := source.skin
    var cutoff: float = {"elephant": 0.12, "tiger": 0.062, "wild-dog": 0.047}[species]
    for foot in ["fore-1foot", "fore1foot", "hind-1foot", "hind1foot"]:
        var bone := rig.find_bone(foot)
        var points := PackedVector3Array()
        for bind in skin.get_bind_count():
            if skin.get_bind_name(bind) != foot and skin.get_bind_bone(bind) != bone:
                continue
            var inverse_bind := skin.get_bind_pose(bind)
            for i in data[Mesh.ARRAY_VERTEX].size():
                if data[Mesh.ARRAY_BONES][4*i] == bind and data[Mesh.ARRAY_WEIGHTS][4*i] > 0.999:
                    var vertex: Vector3 = data[Mesh.ARRAY_VERTEX][i]
                    if vertex.y < cutoff:
                        points.append(inverse_bind * vertex)
        soles[bone] = points
    # Sample once before playback. Seeking during an interruption would discard
    # the mixed head and torso pose and temporarily overwrite planted feet.
    var player: AnimationPlayer = model.find_children("*","AnimationPlayer")[0]
    for clip in player.get_animation_list():
        player.play(clip,0.)
        player.seek(duration,true)
        rig.force_update_all_bone_transforms()
        endpoints[clip] = {}
        for foot in soles:
            endpoints[clip][foot] = [joint(foot),minimum(foot),bend_at(foot)]
    player.stop()

func minimum(bone: int) -> float:
    var pose := rig.global_transform * rig.get_bone_global_pose(bone)
    var points: PackedVector3Array = soles[bone]
    var low := INF
    for point in pose * points:
        low = minf(low, point.y)
    return low

# Rotation interpolation can drive planted toes below the floor. Raise the
# whole keyed chain after mixing, preserving joint angles and limb lengths.
func resolve():
    for bone in soles:
        var low := minimum(bone)
        if low < 0.0001:
            var upper := rig.get_bone_parent(rig.get_bone_parent(bone))
            var parent := rig.global_transform * rig.get_bone_global_pose(rig.get_bone_parent(upper))
            var lift := parent.basis.inverse() * Vector3.UP * (0.0001 - low)
            rig.set_bone_pose_position(upper, rig.get_bone_pose_position(upper) + lift)

# A flat-ground step between a travelling gait and its stationary behavior.
# Work in the translating ground frame. Only swing feet may change anchors.
var duration := 0.0
var clock := 0.0
var stopping := true
var tracks := {}
var gait_speed := 0.0
var period := 0.0

func configure(species: String):
    var k := ["elephant","tiger","wild-dog"].find(species)
    rest_clip = ["EarFan","LookAround","Listen"][k]
    gait_speed = [1.125, 0.96/1.8, 1.625][k]
    period = [1.6, 1.8, 0.8][k]
    duration = period * (0.55 if period < 1.0 else 0.78)

func joint(bone: int) -> Transform3D:
    return rig.global_transform * rig.get_bone_global_pose(bone)

func bend_at(foot: int) -> float:
    var knee := rig.get_bone_parent(foot)
    var a := joint(rig.get_bone_parent(knee)).origin
    var b := joint(foot).origin
    return (joint(knee).origin-(a+b)*.5).dot(Vector3(a.y-b.y,b.x-a.x,0.).normalized())

func begin(player: AnimationPlayer, clip: String, rest: bool):
    var reversal := not tracks.is_empty()
    incoming = (1. if rest else 0.) if tracks.is_empty() else velocity(clock/duration)
    stopping = rest
    clock = 0.0
    tracks.clear()
    rig.force_update_all_bone_transforms()
    for foot in soles:
        tracks[foot] = [joint(foot), minimum(foot), bend_at(foot)]
    var order := []
    for foot in soles:
        var pose: Array = endpoints[clip][foot]
        var a: Transform3D = tracks[foot][0]
        var b: Transform3D = pose[0]
        var airborne: bool = (tracks[foot][1] if rest else pose[1]) > 0.003
        var stride := travel(1.)
        var distance := stride + b.origin.x - a.origin.x
        var priority := (stride*4.0 if airborne else 0.0) + distance
        tracks[foot] = [a, b, distance, airborne, tracks[foot][2], pose[2]]
        if reversal:
            var hip := rig.get_bone_parent(rig.get_bone_parent(foot))
            priority = 2.*joint(hip).origin.x-a.origin.x-b.origin.x
            if period>=1. and minimum(foot)>.003:
                priority += gait_speed*period
            if period>=1. and pose[1]>.003:
                priority -= gait_speed*period*.5
        order.append([priority,foot])
    order.sort_custom(func(a,b): return a[0] > b[0])
    if reversal and period<1. and rest:
        for i in range(3,-1,-1):
            if minimum(order[i][1])<.003:
                order.append(order.pop_at(i))
                break
    if reversal and not rest and period>=1.:
        # Leave a long swing free to use the full travel window.
        var first := 0
        for i in range(1,3):
            if endpoints[clip][order[i][1]][1]<.003 and absf(tracks[order[i][1]][2])<absf(tracks[order[first][1]][2]):
                first = i
        order.push_front(order.pop_at(first))
    if reversal and not rest and period<1.:
        # Stagger two paws to shorten the aerial phase of a restarted trot.
        var best := INF
        var early := -1
        var late := -1
        for a in soles:
            for b in soles:
                if b==a or minimum(b)>.003: continue
                var cost := absf(tracks[a][2])+absf(tracks[b][2])
                cost += 1.5*(joint(rig.get_bone_parent(rig.get_bone_parent(b))).origin.x-joint(b).origin.x)
                if cost<best:
                    best = cost
                    early = a
                    late = b
        if early>=0:
            var ranked := order.filter(func(item):return item[1]!=early and item[1]!=late)
            ranked.push_front([0.,early])
            ranked.append([0.,late])
            order = ranked
    # Diagonal pairs share a swing window during the trot. Walk and stalk
    # advance one leg at a time, with an overlap between neighboring swings.
    for rank in order.size():
        var tr: Array = tracks[order[rank][1]]
        var dog := period < 1.0
        var start := 0.205*rank
        var width := 0.385
        if dog:
            if rest:
                var landing := clampf(.17+.43*(tracks[order[0][1]][2] as float)/(gait_speed*duration),.19,.55)
                start = 0. if rank < 2 else landing-.045
                width = landing if rank < 2 else 1.-start
                if tr[3] and rank>=2:
                    start = 0.
                    width = 1.
            else:
                start = 0. if rank<2 else .36
                width = .40 if rank<2 else .64
        elif tr[3]:
            width += start
            start = 0.
        if not rest:
            start = 1.0-start-width
        if reversal:
            # Recenter the swing between the current and future foot anchors.
            # A trailing foot already near its reach limit must lift first.
            var upper := rig.get_bone_parent(rig.get_bone_parent(order[rank][1]))
            var x := joint(upper).origin.x
            var from := (tr[0] as Transform3D).origin.x-x
            var to := (tr[1] as Transform3D).origin.x-x
            var stride := gait_speed*period
            var mid := clampf(0.5+(from+to)*.68/stride,.2,.8)
            width = clampf(.36+.42*absf(tr[2])/stride,.38,.83)
            start = clampf(mid-.5*width,0.,1.-width)
            if not dog or rest:
                if rank==0:
                    start = 0.
                    width = .49
                elif rank==3:
                    start = .49
                    width = 1.-start
            elif rank==0:
                start = 0.
                width = .75 if from>.12 else .65
            elif rank==3:
                start = maxf(start,.20 if from<-.16 else .32)
                width = 1.-start
            if start<.19:
                width += start
                start = 0.
            if start+width>.81 or (dog and not rest and rank in [1,2] and tr[2]>.65*stride):
                width = 1.-start
            tr.append(true)
            tr.append(start)
            tr.append(width)
            continue
        tr.append(false)
        tr.append(start)
        tr.append(width)
    player.play(clip,0.36)
    # Leave the displayed pose untouched until the next animation tick.

func velocity(t: float) -> float:
    return incoming*(1.-t) if stopping else t+incoming*(1.-t)*(1.-t)

func travel(t: float) -> float:
    # Integrate the same speed curve used to size the stride.
    var area := incoming*(t-0.5*t*t) if stopping else 0.5*t*t+incoming*t*(1.-t+t*t/3.)
    return gait_speed*duration*area

func advance_step(delta: float) -> float:
    var old := travel(clock/duration)
    clock += delta
    var t := minf(clock/duration,1.)
    var walked := travel(t)
    var distance := walked - old
    if clock >= duration:
        tracks.clear()
        return distance + (0. if stopping else gait_speed*(clock-duration))
    rig.force_update_all_bone_transforms()
    for foot in tracks:
        var tr: Array = tracks[foot]
        var a: Transform3D = tr[0]
        var b: Transform3D = tr[1]
        var u := clampf((t-tr[7])/tr[8],0.,1.)
        var progress := u*u*u*(10.0+u*(-15.0+6.0*u))
        var anchor := a.origin.x
        if tr[6]:
            var neutral: Transform3D = endpoints[rest_clip][foot][0]
            if tr[7]>.06:
                a = a.interpolate_with(neutral,smoothstep(0.,minf(.25,tr[7]),t))
            if tr[7]+tr[8]<.94:
                b = neutral.interpolate_with(b,smoothstep(maxf(.75,tr[7]+tr[8]),1.,t))
        var target := a.interpolate_with(b,progress)
        target.origin.x = anchor + tr[2]*progress - walked
        var lift := sin(PI*u)
        lift *= lift*clampf(tr[2]/(0.32*gait_speed*period),0.16,1.)
        solve(foot,target,lift,lerpf(tr[4],tr[5],progress))
    resolve()
    return distance

func solve(foot: int, target: Transform3D, lift: float, flex: float):
    var knee := rig.get_bone_parent(foot)
    var hip := rig.get_bone_parent(knee)
    var upper := joint(hip)
    var lower := joint(knee)
    var ankle := joint(foot)
    var length := upper.origin.distance_to(lower.origin)
    var dx := target.origin.x - upper.origin.x
    var sign_x := 1. if rig.get_bone_name(foot).begins_with("fore") else -1.
    var curl := .38 if tracks[foot][6] else .24
    var bend := flex*(1.-lift)+sign_x*length*curl*lift
    target.origin.y += length * .18 * lift
    # The two links have equal length. Construct a triangle around the
    # hip-to-ankle chord and rotate the bones without scaling them.
    var span := 2.*sqrt(maxf(0.,length*length-bend*bend))
    # Keep a nonzero vertical reach even if a user reverses mid-step.
    var limit := span * .84
    dx = clampf(dx, -limit, limit)
    var dy := sqrt(span*span-dx*dx)
    var root := Vector3(target.origin.x-dx,target.origin.y+dy,target.origin.z)
    var mid := .5*(root+target.origin)+Vector3(dy,dx,0.)*(bend/span)
    var thigh := Basis(Quaternion((lower.origin-upper.origin).normalized(),(mid-root).normalized()))*upper.basis
    var shin := Basis(Quaternion((ankle.origin-lower.origin).normalized(),(target.origin-mid).normalized()))*lower.basis
    var parent := joint(rig.get_bone_parent(hip))
    rig.set_bone_pose_position(hip,parent.affine_inverse()*root)
    rig.set_bone_pose_rotation(hip,(parent.basis.inverse()*thigh).get_rotation_quaternion())
    rig.set_bone_pose_rotation(knee,(thigh.inverse()*shin).get_rotation_quaternion())
    rig.set_bone_pose_rotation(foot,(shin.inverse()*target.basis).get_rotation_quaternion())
