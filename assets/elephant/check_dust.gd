extends "res://assets/elephant/preview.gd"

func show_pose(seconds: float, delta := 0.0):
    super.show_pose(seconds,delta)
    if checking: return
    checking=true
    if not dust:
        push_error("Pass --dust after --")
        quit(1)
        return
    for fps in [24,30,60,120]:
        player.stop()
        contact.tracks.clear()
        dust.armed.clear()
        dust.particles.clear()
        dust.landings=0
        var strikes := {}
        var peak := 0
        var drift := 0.
        for i in range(0,8*fps):
            var prev := {}
            for part in dust.particles:
                prev[part[7]]=part[0]
            super.show_pose(float(i)/fps,1./fps if i else 0.)
            if i==int(3.45*fps) and (dust.landings!=8 or strikes.size()!=4 or strikes.values().min()!=2):
                push_error("Expected four contacts per full stride at %d fps, got %d" % [fps,dust.landings])
                quit(1)
                return
            peak=maxi(peak,dust.particles.size())
            if i>=7*fps and not dust.particles.is_empty():
                push_error("Dust left in EarFan")
                quit(1)
                return
            for j in dust.particles.size():
                var part: Array=dust.particles[j]
                # The native dummy renderer returns identity transforms for MultiMesh.
                # Check the stored launch points here and the actual instances in WebGL.
                var at: Vector3=part[0]
                if part[6]==0. and (j==0 or dust.particles[j-1][6]>0. or dust.particles[j-1][5] and not part[5]) and i<int(3.45*fps):
                    var nearest := INF
                    var match_bone := -1
                    for bone in contact.soles:
                        var points: PackedVector3Array=contact.joint(bone)*contact.soles[bone]
                        for point in points:
                            if point.y>.020: continue
                            if at.distance_to(point)<nearest:
                                nearest=at.distance_to(point)
                                match_bone=bone
                    if nearest>.029:
                        push_error("Detached dust burst")
                        quit(1)
                        return
                    strikes[match_bone]=strikes.get(match_bone,0)+1
                if not at.is_finite() or absf(at.y-.001)>.00001:
                    push_error("Invalid particle position")
                    quit(1)
                    return
                if i<4*fps and prev.has(part[7]):
                    var before: Vector3=prev[part[7]]
                    drift=maxf(drift,absf(before.x-part[0].x-1.125/fps))
        print(fps," fps, peak particles ",peak,", drift mm ",drift*1000)
        if drift>.000002 or peak==0 or peak>=dust.LIMIT:
            quit(1)
            return
    quit()
