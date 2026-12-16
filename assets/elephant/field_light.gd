extends Node3D

# Attach once to a scene with an animal on visual layer 1.
var sun := DirectionalLight3D.new()
var sky := DirectionalLight3D.new()

func _init():
    sun.shadow_enabled = true
    sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
    sun.shadow_bias = .035
    sun.shadow_normal_bias = .65
    sun.shadow_blur = 1.9

    var bounce := DirectionalLight3D.new()
    bounce.rotation_degrees = Vector3(65,38,0)
    bounce.light_energy = .073
    bounce.light_color = Color("ffd2af")
    bounce.light_specular = 0.

    # A second, diffuse shadow darkens the inner legs beneath the torso.
    sky.rotation_degrees = Vector3(-46,29,0)
    sky.light_energy = .44
    sky.light_color = Color("edf5ff")
    sky.light_specular = .12
    sky.shadow_enabled = true
    sky.shadow_opacity = .74
    sky.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
    sky.shadow_bias = .045
    sky.shadow_normal_bias = .7
    sky.shadow_blur = 3.

    var fill := DirectionalLight3D.new()
    fill.rotation_degrees = Vector3(-24,-62,0)
    fill.light_energy = .24
    fill.light_color = Color("e6efff")
    for light in [sun,bounce,sky,fill]:
        light.light_cull_mask = 1
        add_child(light)

func configure(species: String, width: float):
    sun.rotation_degrees = Vector3(-48 if species=="tiger" else -26,137,0)
    sun.light_color = Color("fff0bd" if species=="tiger" else "ffd198")
    sun.light_energy = {"tiger":.76,"wild-dog":.85,"elephant":1.04}[species]
    # Reduce the hard shadow component under the elephant's broad ears.
    # Set both values on every switch, including returns to the carnivores.
    sun.shadow_opacity = .62 if species=="elephant" else 1.
    sky.shadow_opacity = .58 if species=="elephant" else .74
    for light in [sun,sky]:
        light.directional_shadow_max_distance = width*1.9
