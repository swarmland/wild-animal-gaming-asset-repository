extends RefCounted

# Install once on a unique material for the tiger or wild dog atlas.
static func attach(hide: BaseMaterial3D, dog: bool, mesh: Mesh = null) -> void:
    # One shared texel per vertex keeps the grain continuous at UV cuts.
    var roots: ImageTexture
    if not dog and mesh:
        var vertices: PackedVector3Array = mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
        var rows := ceili(vertices.size()/256.)
        vertices.resize(rows*256)
        var image := Image.create_from_data(256,rows,false,Image.FORMAT_RGBF,vertices.to_byte_array())
        roots = ImageTexture.create_from_image(image)
    for step in range(5, 0, -1):
        var fur := ShaderMaterial.new()
        fur.shader = preload("mantle.gdshader")
        fur.set_shader_parameter("face_coat", dog)
        fur.set_shader_parameter("tiger_ruff", not dog)
        if roots:
            fur.set_shader_parameter("rest_points",roots)
            fur.set_shader_parameter("flank_coat",true)
        fur.render_priority = step
        fur.set_shader_parameter("coat", hide.albedo_texture)
        fur.set_shader_parameter("length_m", .008 if dog else .010)
        fur.set_shader_parameter("layer", step / 5.0)
        fur.next_pass = hide.next_pass
        hide.next_pass = fur
