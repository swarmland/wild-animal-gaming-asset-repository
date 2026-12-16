extends Node2D

# Orthographic view, world Y=0. Project each underside ring using its own foot bone.
var frames := {}
var patches := {}

func bind(source: MeshInstance3D, rig: Skeleton3D) -> bool:
    clear_pads()
    var data := source.mesh.surface_get_arrays(0)
    var skin := source.skin
    for foot in ["fore-1foot","fore1foot","hind-1foot","hind1foot"]:
        var bone := rig.find_bone(foot)
        var fore: bool = foot.begins_with("fore")
        var rings := [[],[],[],[],[]]
        for bind_id in skin.get_bind_count():
            if skin.get_bind_name(bind_id)!=foot and skin.get_bind_bone(bind_id)!=bone:
                continue
            for i in data[Mesh.ARRAY_VERTEX].size():
                if data[Mesh.ARRAY_BONES][4*i]!=bind_id or data[Mesh.ARRAY_WEIGHTS][4*i]<.999:
                    continue
                var point: Vector3 = data[Mesh.ARRAY_VERTEX][i]
                if point.y>.005:continue
                # Five separate underside islands in the tiger atlas.
                var uv: Vector2 = data[Mesh.ARRAY_TEX_UV][i]*2048.
                var k := roundi((uv.x-43.)/82.)+1
                if absf(uv.distance_to(Vector2(84 if fore else 248,278))-70.)<.15:
                    k=0
                elif k<1 or k>4 or absf(uv.distance_to(Vector2(43+82*(k-1),403 if fore else 486))-35.)>.15:
                    continue
                if not rings[k].has(point):rings[k].append(point)
        for k in 5:
            if rings[k].size()<5:
                clear_pads()
                return false
            add_pad(rig,bone,k,rings[k])
    return frames.size()==20

func clear_pads():
    for patch in patches.values():
        patch.hide()
        patch.queue_free()
    frames.clear()
    patches.clear()

func add_pad(rig: Skeleton3D,bone: int,k: int,ring: Array):
    var id := Vector2i(bone,k)
    var rest := rig.get_bone_global_rest(bone)
    var center := Vector3.ZERO
    for point in ring:center+=point
    center/=ring.size()
    var variance := Vector3.ZERO
    for point in ring:
        variance+=(point-center)*(point-center)
    var radii := Vector3(sqrt(variance.x*2./ring.size()),0.,sqrt(variance.z*2./ring.size()))
    var axes := Basis(Vector3.RIGHT*radii.x,Vector3.UP,Vector3.BACK*radii.z)
    frames[id]=rest.affine_inverse()*Transform3D(axes,center)
    var patch := Polygon2D.new()
    # The fan's alpha interpolates radial distance from the center. The
    # contour at 1 / 3.2 follows the actual rim, even on pentagonal toes.
    var vertices := PackedVector2Array()
    for point in ring:
        vertices.append(Vector2((point.x-center.x)/radii.x,(point.z-center.z)/radii.z))
    var ordered := Array(vertices)
    ordered.sort_custom(func(a,b):return a.angle()<b.angle())
    var colors := PackedColorArray()
    var faces := []
    for i in ring.size():
        vertices[i]=ordered[i]*3.2
        colors.append(Color.WHITE)
        faces.append(PackedInt32Array([ring.size(),i,(i+1)%ring.size()]))
    vertices.append(Vector2.ZERO)
    colors.append(Color(1.,1.,1.,0.))
    patch.polygon=vertices
    patch.internal_vertex_count=1
    patch.vertex_colors=colors
    patch.polygons=faces
    var shade := ShaderMaterial.new()
    shade.shader=preload("tiger_pad.gdshader")
    patch.material=shade
    patches[id]=patch
    add_child(patch)


func project(rig: Skeleton3D,camera: Camera3D):
    var origin := camera.unproject_position(Vector3.ZERO)
    var x := camera.unproject_position(Vector3.RIGHT)-origin
    var z := camera.unproject_position(Vector3.BACK)-origin
    for id in frames:
        var frame: Transform3D = rig.global_transform*rig.get_bone_global_pose(id.x)*frames[id]
        var p := frame.origin
        var a := frame.basis.x
        var b := frame.basis.z
        var patch: Polygon2D = patches[id]
        var plane := Transform2D(x*a.x+z*a.z,x*b.x+z*b.z,origin+x*p.x+z*p.z)
        patch.visible=absf(plane.determinant())>.0001
        if patch.visible:
            patch.transform=plane
            patch.material.set_shader_parameter("heights",Vector3(p.y,a.y,b.y))
