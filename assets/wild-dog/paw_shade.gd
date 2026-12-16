extends Node2D

# Flat ground and a level roll angle. Track the five rigid contact patches
# on each paw using the center texels on the wild dog's pad atlas.
var anchors := {}
var stamps := []
var radial := GradientTexture2D.new()

func _init():
    radial.width = 128
    radial.height = 128
    radial.fill = GradientTexture2D.FILL_RADIAL
    radial.fill_from = Vector2(.5,.5)
    radial.fill_to = Vector2(1.,.5)
    var ramp := Gradient.new()
    ramp.offsets = PackedFloat32Array([0.,.23,.44,.7,1.])
    ramp.colors = PackedColorArray([Color.WHITE,Color(1,1,1,.91),Color(1,1,1,.58),Color(1,1,1,.19),Color(1,1,1,0)])
    radial.gradient = ramp

func bind(source: MeshInstance3D, rig: Skeleton3D):
    anchors.clear()
    var data := source.mesh.surface_get_arrays(0)
    var skin := source.skin
    for foot in ["fore-1foot","fore1foot","hind-1foot","hind1foot"]:
        var bone := rig.find_bone(foot)
        var fore: bool = foot.begins_with("fore")
        var points := PackedVector3Array()
        points.resize(5)
        var rings := [[],[],[],[],[]]
        var found := 0
        for bind_id in skin.get_bind_count():
            if skin.get_bind_name(bind_id)!=foot and skin.get_bind_bone(bind_id)!=bone:
                continue
            for i in data[Mesh.ARRAY_VERTEX].size():
                if data[Mesh.ARRAY_BONES][4*i]!=bind_id or data[Mesh.ARRAY_WEIGHTS][4*i]<.999:
                    continue
                var uv: Vector2 = data[Mesh.ARRAY_TEX_UV][i]*2048.
                var k := roundi((uv.x-63.)/110.)+1
                if uv.distance_to(Vector2(118 if fore else 339,621))<.15:
                    k=0
                elif k<1 or k>4:
                    continue
                var point: Vector3 = skin.get_bind_pose(bind_id)*data[Mesh.ARRAY_VERTEX][i]
                if k!=0:
                    var radius := uv.distance_to(Vector2(63+110*(k-1),787 if fore else 900))
                    if absf(radius-46.)<.15 and not rings[k].has(point):
                        rings[k].append(point)
                    if radius>.15:continue
                points[k]=point
                found |= 1 << k
        # LOD2 uses five rim vertices per toe with no central vertex.
        for k in range(1,5):
            if not (found & (1 << k)) and rings[k].size()==5:
                for point in rings[k]:
                    points[k]+=point*.2
                found |= 1 << k
        if found!=31:
            anchors.clear()
            return false
        anchors[bone]=points
    return true

func project(rig: Skeleton3D, camera: Camera3D):
    stamps.clear()
    for bone in anchors:
        var pose := rig.global_transform*rig.get_bone_global_pose(bone)
        var points: PackedVector3Array = pose*anchors[bone]
        var heading := (points[2]+points[3])*.5-points[0]
        var forward := Vector2(heading.x,heading.z).normalized()
        for k in 6:
            var p := points[k] if k<5 else points[0].lerp((points[2]+points[3])*.5,.32)
            var lift := maxf(0.,p.y)
            var halo := k==5
            var extra := lift*.86
            var size := Vector2(.061,.057) if k==0 else Vector2(.047,.030)
            if halo: size=Vector2(.138,.115)
            size+=Vector2.ONE*extra
            var density := (.55 if k==0 else .59)*exp(-lift/.013)
            if halo: density=.48*exp(-lift/.049)
            if density<.003:continue
            var plane := ground_basis(camera,p)
            var center := plane.origin
            var along := plane.basis_xform(forward)
            var across := plane.basis_xform(Vector2(-forward.y,forward.x))
            var basis := Transform2D(along*size.x,across*size.y,center)
            stamps.append([basis,density])
    queue_redraw()

func _draw():
    for stamp in stamps:
        draw_set_transform_matrix(stamp[0])
        draw_texture_rect(radial,Rect2(-1,-1,2,2),false,Color(.048,.032,.022,stamp[1]))
    draw_set_transform_matrix(Transform2D.IDENTITY)

# Local screen derivatives of the floor projection, centered on this pad.
func ground_basis(camera: Camera3D, point: Vector3) -> Transform2D:
    var at := Vector3(point.x,0.,point.z)
    var x := camera.unproject_position(at+Vector3.RIGHT*.025)-camera.unproject_position(at-Vector3.RIGHT*.025)
    var z := camera.unproject_position(at+Vector3.BACK*.025)-camera.unproject_position(at-Vector3.BACK*.025)
    return Transform2D(x*20.,z*20.,camera.unproject_position(at))
