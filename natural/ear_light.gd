extends RefCounted

# Rows from the LOD0 ear rings. Each contains atlas Y, inner and outer
# distances from the atlas origin in texels, and maximum separation in metres.
const SECTIONS = [
    Vector4(476.100006,21.239960,25.251984,0.009492),
    Vector4(474.339996,19.054779,29.583069,0.024890),
    Vector4(471.480011,15.951874,35.933167,0.047124),
    Vector4(466.200012,12.979980,43.424011,0.071647),
    Vector4(457.619995,10.423370,52.055511,0.098038),
    Vector4(446.619995,7.997772,61.827667,0.110869),
    Vector4(434.519989,5.900024,71.862030,0.109866),
    Vector4(421.377045,4.186798,82.001221,0.108536),
    Vector4(407.134064,2.801422,92.402710,0.107685),
    Vector4(392.940002,1.769989,102.660004,0.107511),
    Vector4(379.462952,1.153748,113.153229,0.107511),
    Vector4(366.034821,0.891541,123.502258,0.107511),
    Vector4(351.799988,0.825989,132.160034,0.107511),
    Vector4(336.204437,0.904633,138.641235,0.107511),
    Vector4(319.802216,1.180023,143.431183,0.107511),
    Vector4(303.399994,1.651978,146.437958,0.107511),
    Vector4(287.054810,2.342560,147.534943,0.107511),
    Vector4(270.709625,3.229706,146.848846,0.107511),
    Vector4(255.000000,4.247955,144.667969,0.107571),
    Vector4(239.893326,5.397400,140.634155,0.107788),
    Vector4(225.422226,6.677948,135.105652,0.108143),
    Vector4(212.320007,8.023956,129.446045,0.108588),
    Vector4(200.855560,9.396332,124.057343,0.109072),
    Vector4(190.759995,10.834167,118.537537,0.109570),
    Vector4(181.960007,12.390015,113.044006,0.110059),
    Vector4(174.569626,14.007019,107.773315,0.110509),
    Vector4(168.474808,15.742035,102.528900,0.110906),
    Vector4(163.259995,17.817993,96.877991,0.111264),
    Vector4(158.860001,20.300354,90.436066,0.111579),
    Vector4(155.339996,23.123657,83.587738,0.111840),
    Vector4(152.479996,26.313995,77.053986,0.112058),
    Vector4(150.296295,30.085602,70.834991,0.096889),
    Vector4(148.772598,34.224335,64.930573,0.073056),
    Vector4(147.639999,38.114044,60.061981,0.052219),
    Vector4(146.890366,41.820099,56.530701,0.035000),
    Vector4(146.531845,45.277039,54.035248,0.020837),
    Vector4(146.320007,47.671967,52.391968,0.011230),
]

# A small repeating height field for the fine cracks between larger folds.
# Share it between detail levels and regenerate only on a fresh launch.
static var hide_cells: ImageTexture

static func cells() -> ImageTexture:
    if hide_cells == null:
        var noise := FastNoiseLite.new()
        noise.seed = 291
        noise.noise_type = FastNoiseLite.TYPE_CELLULAR
        noise.cellular_return_type = FastNoiseLite.RETURN_DISTANCE2_SUB
        noise.cellular_distance_function = FastNoiseLite.DISTANCE_EUCLIDEAN
        noise.frequency = .068
        noise.fractal_type = FastNoiseLite.FRACTAL_NONE
        noise.domain_warp_enabled = true
        noise.domain_warp_frequency = .055
        noise.domain_warp_amplitude = 5.
        var img := noise.get_seamless_image(256,256,false,false,.15)
        img.generate_mipmaps()
        hide_cells = ImageTexture.create_from_image(img)
    return hide_cells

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

static func build(material: BaseMaterial3D, sun: DirectionalLight3D, mesh: Mesh = null) -> ShaderMaterial:
    filter_skin(material)
    var layer := ShaderMaterial.new()
    layer.shader = preload("ear_light.gdshader")
    var image := Image.create(1, 332, false, Image.FORMAT_RGBA8)
    var j := SECTIONS.size()-1
    for row in 332:
        var y := float(row+146)
        while j>1 and SECTIONS[j-1].x<y:
            j-=1
        var a: Vector4 = SECTIONS[j]
        var b: Vector4 = SECTIONS[j-1]
        var section := a.lerp(b, clampf((y-a.x)/(b.x-a.x),0.,1.))
        image.set_pixel(0,row,Color(section.y/160.,section.z/160.,section.w/.12,1.))
    layer.set_shader_parameter("section_map",ImageTexture.create_from_image(image))
    layer.set_shader_parameter("skin",material.albedo_texture)
    layer.set_shader_parameter("to_sun",sun.global_basis.z.normalized())
    layer.set_shader_parameter("strength",sun.light_energy)
    var shade := ShaderMaterial.new()
    shade.shader = preload("ear_contact.gdshader")
    shade.set_shader_parameter("cells", cells())
    shade.set_shader_parameter("hide_map",material.albedo_texture)
    shade.set_shader_parameter("to_sun", sun.global_basis.z.normalized())
    if mesh:
        # Bind coordinates keep the fine skin relief fixed across atlas seams.
        var points: PackedVector3Array = mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
        var rows := ceili(points.size()/256.)
        points.resize(rows*256)
        var rest := Image.create_from_data(256,rows,false,Image.FORMAT_RGBF,points.to_byte_array())
        shade.set_shader_parameter("rest_points",ImageTexture.create_from_image(rest))
        shade.set_shader_parameter("foot_gain",1.)
        var hide := ShaderMaterial.new()
        hide.shader=preload("foreleg_hide.gdshader")
        hide.set_shader_parameter("rest_points",shade.get_shader_parameter("rest_points"))
        hide.set_shader_parameter("cells",cells())
        hide.set_shader_parameter("skin",material.albedo_texture)
        # Draw the lit hide before the moving ear shadow.
        hide.render_priority=-1
        shade.next_pass=hide
    shade.render_priority = 1
    layer.next_pass = shade
    return layer

# Express the proxy centers in the mesh's bind coordinates. The two sides
# have opposite bone suffixes because the source rig is Z-up.
static func skin_pose(rig: Skeleton3D, joint: String) -> Transform3D:
    var i := rig.find_bone(joint)
    return rig.global_transform * rig.get_bone_global_pose(i) * rig.get_bone_global_rest(i).affine_inverse()

static func follow(layer: ShaderMaterial, rig: Skeleton3D):
    var shade := layer.next_pass as ShaderMaterial
    var head := skin_pose(rig,"head")
    shade.set_shader_parameter("head_axes",head.basis.orthonormalized())
    shade.set_shader_parameter("skull",head*Vector3(1.53,2.57,0.))
    # Three overlapping sections approximate the trunk beside the tusks.
    shade.set_shader_parameter("socket_a",head*Vector3(1.81,2.,.304))
    shade.set_shader_parameter("socket_b",head*Vector3(1.81,2.,-.304))
    var bridge := Vector3(2.267,1.91,0.)
    var bend := skin_pose(rig,"trunk4")*bridge
    shade.set_shader_parameter("bend",bend.lerp(head*bridge,.19))
    shade.set_shader_parameter("upper",skin_pose(rig,"trunk5")*Vector3(2.339,1.64,0.))
    shade.set_shader_parameter("middle",skin_pose(rig,"trunk7")*Vector3(2.32,1.28,0.))
    shade.set_shader_parameter("lower",skin_pose(rig,"trunk9")*Vector3(2.296,.92,0.))
    for side in [1,-1]:
        var ear := skin_pose(rig,"ear-1" if side==1 else "ear1")
        var prefix := "near_" if side==1 else "far_"
        # At the lower outer blade the pinna carries about 90% of the weight.
        var pinna := skin_pose(rig,"pinna-1" if side==1 else "pinna1")
        var blade := Vector3(.68,2.335,1.19*side)
        shade.set_shader_parameter(prefix+"blade",(ear*blade).lerp(pinna*blade,.90))
        # The inner ear vertices blend head and ear motion. Keep the same
        # proxy at every detail level to avoid a jump on a mesh switch.
        for upper in [false,true]:
            var center := Vector3(1.31,2.76 if upper else 2.26,.77*side)
            var p := (ear*center).lerp(head*center,.24 if upper else .28)
            shade.set_shader_parameter(prefix+("top" if upper else "ear"),p)
