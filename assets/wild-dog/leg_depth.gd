extends RefCounted

static func build(sun: DirectionalLight3D, coat: Texture2D) -> ShaderMaterial:
    var layer := ShaderMaterial.new()
    layer.shader = preload("leg_depth.gdshader")
    layer.render_priority = 6
    layer.set_shader_parameter("to_sun", sun.global_basis.z)
    layer.set_shader_parameter("ear_energy", sun.light_energy)
    layer.set_shader_parameter("pigment", coat)
    return layer

static func follow(layer: ShaderMaterial, rig: Skeleton3D):
    var points := PackedVector3Array()
    for name in ["fore1","fore-1","hind1","hind-1"]:
        var bone := rig.find_bone(name+"foot")
        for i in 3:
            points.append(rig.global_transform * rig.get_bone_global_pose(bone).origin)
            bone = rig.get_bone_parent(bone)
    layer.set_shader_parameter("joints", points)
