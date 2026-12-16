extends "res://assets/tiger/preview.gd"

# Exercise the actual field-light preview and the two behavior changes.
func _process(_delta):
    if not camera or not player:
        return false
    if not canopy:
        push_error("Run with --field-light")
        quit(1)
        return false
    var last := 0.
    var peak := 0.
    var stopped := 0.
    for frame in range(1,601):
        var seconds := frame/60.
        show_pose(seconds,1./60.)
        var joints: PackedVector3Array = canopy.get_shader_parameter("joints")
        if joints.size()!=12:
            quit(1)
            return false
        for i in 4:
            var foot: String = ["fore1foot","fore-1foot","hind1foot","hind-1foot"][i]
            var bone: int = contact.rig.find_bone(foot)
            for j in 3:
                var point: Vector3 = contact.rig.global_transform * contact.rig.get_bone_global_pose(bone).origin
                if not point.is_finite() or point.distance_to(joints[3*i+j])>.00001:
                    push_error("Limb lighting detached at frame %d" % frame)
                    quit(1)
                    return false
                bone=contact.rig.get_bone_parent(bone)
        var along := float(canopy.get_shader_parameter("trail_offset"))*3.76
        var delta := along-last
        var expected := .96/1.8/60.
        if seconds<4. or seconds>8.+contact.duration:
            peak=maxf(peak,absf(delta-expected))
        if seconds>4.+contact.duration and seconds<8.:
            stopped=maxf(stopped,absf(delta))
        if not is_finite(along) or delta<-.00001 or delta>expected+.00001:
            push_error("Unexpected light travel at frame %d" % frame)
            quit(1)
            return false
        last=along
    print("Canopy travel check, peak stride error mm ",peak*1000.," peak rest step mm ",stopped*1000.)
    quit(0 if peak<.00001 and stopped<.00001 else 1)
    return false
