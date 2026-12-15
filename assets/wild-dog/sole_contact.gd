extends RefCounted

# Flat floor at world Y=0. Cache rigid sole vertices in foot-local space.
var rig: Skeleton3D
var soles := {}

func _init(model: Node3D, species: String):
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
