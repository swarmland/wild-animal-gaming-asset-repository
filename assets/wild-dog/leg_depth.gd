extends RefCounted

static func build() -> ShaderMaterial:
    var layer := ShaderMaterial.new()
    layer.shader = preload("leg_depth.gdshader")
    layer.render_priority = 6
    return layer

static func follow(layer: ShaderMaterial, rig: Skeleton3D):
    var points := PackedVector3Array()
    for name in ["fore1","fore-1","hind1","hind-1"]:
        var bone := rig.find_bone(name+"foot")
        for i in 3:
            points.append(rig.global_transform * rig.get_bone_global_pose(bone).origin)
            bone = rig.get_bone_parent(bone)
    layer.set_shader_parameter("joints", points)
