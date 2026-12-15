extends RefCounted

# Install once on a unique material for the tiger or wild dog atlas.
static func attach(hide: BaseMaterial3D, dog: bool) -> void:
    for step in range(5, 0, -1):
        var fur := ShaderMaterial.new()
        fur.shader = preload("mantle.gdshader")
        fur.set_shader_parameter("face_coat", dog)
        fur.set_shader_parameter("tiger_ruff", not dog)
        fur.render_priority = step
        fur.set_shader_parameter("coat", hide.albedo_texture)
        fur.set_shader_parameter("length_m", .008 if dog else .010)
        fur.set_shader_parameter("layer", step / 5.0)
        fur.next_pass = hide.next_pass
        hide.next_pass = fur
