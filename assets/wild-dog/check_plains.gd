extends "res://assets/wild-dog/preview.gd"

# Inspect the actual pass chain after setup, including optional coat layers.
func show_pose(seconds: float, delta := 0.0):
    super.show_pose(seconds, delta)
    var mesh: MeshInstance3D = contact.rig.find_children("*", "MeshInstance3D")[0]
    var layer: Material = mesh.mesh.surface_get_material(0).next_pass
    var args := OS.get_cmdline_user_args()
    var fur := 0
    while layer and layer.shader == preload("res://assets/wild-dog/mantle.gdshader"):
        fur += 1
        if fur > 5:
            quit(1)
            return
        layer = layer.next_pass
    var ok := fur == (5 if "--coat" in args else 0)
    if "--field-light" in args:
        ok = ok and layer != null and layer.shader == preload("res://assets/wild-dog/cornea.gdshader")
        ok = ok and layer.next_pass == depth_layer and depth_layer != null and depth_layer.get_shader_parameter("joints").size() == 12 and layer.get_shader_parameter("habitat") is GradientTexture2D
        if ok:
            var actual: Vector3 = layer.get_shader_parameter("plains_sun")
            var expected := Basis.from_euler(Vector3(-26,137,0) * PI / 180.).z
            ok = actual.is_equal_approx(expected)
            var transmitted: Vector3 = depth_layer.get_shader_parameter("to_sun")
            ok = ok and transmitted.is_equal_approx(expected)
            ok = ok and is_equal_approx(depth_layer.get_shader_parameter("ear_energy"), .85)
            ok = ok and depth_layer.get_shader_parameter("pigment") == mesh.mesh.surface_get_material(0).albedo_texture
    else:
        ok = ok and layer == null
    print("coat layers ",fur," field light ","--field-light" in args," pass chain OK ",ok)
    checking = true
    quit(0 if ok else 1)
