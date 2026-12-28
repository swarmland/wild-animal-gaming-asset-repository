extends Node2D

# Flat ground, world Y=0. Fit the ring of lowest vertices in bind space.
var frames := {}
var patches := {}

func bind(contact) -> bool:
    for patch in patches.values():
        patch.hide()
        patch.queue_free()
    frames.clear()
    patches.clear()
    for bone in contact.soles:
        var rest: Transform3D = contact.rig.get_bone_global_rest(bone)
        var ring := PackedVector3Array()
        var center := Vector3.ZERO
        for local in contact.soles[bone]:
            var point: Vector3 = rest*local
            if point.y<.005 and not ring.has(point):
                center+=point
                ring.append(point)
        if ring.size()<12:
            return false
        center/=ring.size()
        var variance := Vector3.ZERO
        for point in ring:
            variance+=(point-center)*(point-center)
        var radii := Vector3(sqrt(variance.x*2./ring.size()),0.,sqrt(variance.z*2./ring.size()))
        var axes := Basis(Vector3.RIGHT*radii.x,Vector3.UP,Vector3.BACK*radii.z)
        frames[bone]=rest.affine_inverse()*Transform3D(axes,center)
        var patch := Polygon2D.new()
        patch.polygon=PackedVector2Array([Vector2(-3.2,-3.2),Vector2(3.2,-3.2),Vector2(3.2,3.2),Vector2(-3.2,3.2)])
        var shade := ShaderMaterial.new()
        shade.shader=preload("sole_shade.gdshader")
        patch.material=shade
        patches[bone]=patch
        add_child(patch)
    return frames.size()==4

func project(rig: Skeleton3D,camera: Camera3D):
    for bone in frames:
        var frame: Transform3D = rig.global_transform*rig.get_bone_global_pose(bone)*frames[bone]
        var p := frame.origin
        var a := frame.basis.x
        var b := frame.basis.z
        var patch: Polygon2D = patches[bone]
        var ground := ground_basis(camera,p)
        var plane := ground*Transform2D(Vector2(a.x,a.z),Vector2(b.x,b.z),Vector2.ZERO)
        patch.visible=absf(plane.determinant())>.0001
        if patch.visible:
            patch.transform=plane
            patch.material.set_shader_parameter("heights",Vector3(p.y,a.y,b.y))

# Local screen derivatives of the floor projection, centered on this pad.
func ground_basis(camera: Camera3D, point: Vector3) -> Transform2D:
    var at := Vector3(point.x,0.,point.z)
    var x := camera.unproject_position(at+Vector3.RIGHT*.025)-camera.unproject_position(at-Vector3.RIGHT*.025)
    var z := camera.unproject_position(at+Vector3.BACK*.025)-camera.unproject_position(at-Vector3.BACK*.025)
    return Transform2D(x*20.,z*20.,camera.unproject_position(at))
