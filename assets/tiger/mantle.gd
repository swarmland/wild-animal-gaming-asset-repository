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

# Runtime GLB imports can request mip filtering without supplying the
# smaller images. At grazing angles the missing levels alias into stripes.
static func filtered(texture: Texture2D, normals := false) -> Texture2D:
    if texture == null:
        return null
    var image := texture.get_image()
    if image == null or image.is_empty() or image.has_mipmaps():
        return texture
    if image.is_compressed() and image.decompress()!=OK:
        return texture
    if image.generate_mipmaps(normals)!=OK:
        return texture
    return ImageTexture.create_from_image(image)

static func filter_skin(material: BaseMaterial3D):
    material.albedo_texture = filtered(material.albedo_texture)
    material.normal_texture = filtered(material.normal_texture,true)
    var packed := material.roughness_texture
    if packed:
        var levels := filtered(packed)
        if material.metallic_texture == packed:
            material.metallic_texture = levels
        material.roughness_texture = levels
    material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
