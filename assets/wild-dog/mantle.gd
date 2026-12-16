extends RefCounted

# Install once on a unique material for the tiger or wild dog atlas.
static func attach(hide: BaseMaterial3D, dog: bool, mesh: Mesh = null) -> void:
    # One shared texel per vertex keeps the grain continuous at UV cuts.
    var roots: ImageTexture
    var tail_vertices := 0
    if mesh:
        var arrays := mesh.surface_get_arrays(0)
        var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
        var rows := ceili(vertices.size()/256.)
        var image: Image
        if dog:
            # In these GLBs binds 17 to 21 are the five tail joints.
            var indices: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
            var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
            var texels := PackedColorArray()
            texels.resize(rows*256)
            for i in vertices.size():
                var v := vertices[i]
                var body := 1.
                for k in range(i*4,i*4+4):
                    if indices[k]>=17 and weights[k]>0.:
                        tail_vertices+=1
                        body=0.
                        break
                texels[i]=Color(v.x,v.y,v.z,body)
            image=Image.create_from_data(256,rows,false,Image.FORMAT_RGBAF,texels.to_byte_array())
        else:
            vertices.resize(rows*256)
            image=Image.create_from_data(256,rows,false,Image.FORMAT_RGBF,vertices.to_byte_array())
        roots = ImageTexture.create_from_image(image)
    for step in range(5, 0, -1):
        var fur := ShaderMaterial.new()
        fur.shader = preload("mantle.gdshader")
        fur.set_shader_parameter("face_coat", dog)
        # Only the low mesh has no modeled guard hairs.
        if dog:
            fur.set_shader_parameter("tail_coat",tail_vertices==79)
            fur.set_shader_parameter("cheek_fringe",tail_vertices==79)
            fur.set_shader_parameter("chin_coat",tail_vertices==79)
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
