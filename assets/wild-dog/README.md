# African wild dog

*Lycaon pictus* · metre scale · [species reference](https://animals.sandiegozoo.org/animals/painted-dog-african-hunting-dog)

The Trot cycle covers 1.3 m in 0.8 s at 1.6250 m/s along +X. Listen runs for 3.2 s. Both clips are in place. Timing is an animation choice.

## Eyelid corners

[Watch a matching blink from e3beb89 on the left and the revised mesh on the right](margins.mp4). [Compare open and closed poses](margins.jpg) with LOD0 through LOD2 from top to bottom and the previous mesh first in each pair. The camera moves from a three-quarter view toward the side and back through a frontal angle. The revised rim sits up to 1.55 mm farther back at the corner. The folds beyond it recede up to 2.8 mm into the cheek on the two finer meshes. The corners still look angular in close-up.

The muzzle test below also checks that the later edits are confined to lid positions, attached hairs and lid shading. It compares the projected area of 704, 448 and 320 front lid triangles to e3beb89 at 101 blink weights. Minimum ratios were 0.440, 0.629 and 0.671. Background Blender found no lid panel intersections with the front of the cornea in 1,515 sampled blink and gaze combinations. All 524 modeled hairs met the lids at each of 21 closure weights. Sampling cannot rule out contact between poses.

## Preview

Run from the project root with Godot 4.7.2. Choose 0, 1 or 2 for FAUNA_LOD.

```sh
FAUNA_LOD=0 godot --path . --script res://assets/wild-dog/preview.gd
```

[Compare the previous lighting on the left and revised daylight on the right](daylight.mp4). The field camera follows the same animation on both sides. The new lighting uses a warm sun and a cooler directional light that casts a soft shadow under the torso. The field scene also projects diffuse shade between the shoulder and hip joints onto the ground. This approximation assumes a flat surface.

To reproduce the turntable, append `-- --field-light --coat --paw-shade --perspective --dust` to the command above. The camera uses a horizontal field of view of about 22° and a distance of 2.55 frame widths. Omit `--perspective` for the original orthographic framing. The preview keeps its plain background and does not include the ground projection. The default studio lights are unchanged. The optional setup uses two shadow maps and has not been benchmarked on mobile hardware.

[Compare Trot and Listen at LOD0, LOD1 and LOD2](lens-levels.mp4) from left to right at 30 fps. The field scene uses perspective and narrows the field of view during the portrait. The background remains a panorama. Foot shadows use a local approximation to the ground projection at each contact.

Run `godot --headless --path . --script res://assets/wild-dog/check_paw_shade.gd -- --perspective` to check the preview at all three levels. The peak sampled error was below 0.001 px at active pad centers at the project viewport size. The field renderer separately checked 144 planted contacts against its projected shadow mask with zero misses. The median correlation of foreground ground detail across 31 frame pairs was 0.934 in the full showcase.

[Watch the Godot turntable](turntable.mp4). The preview switches clips every four seconds and orbits the model. Use the embedded image setting in preview.gd for runtime loading. The default extraction path crashed in a standalone test.

The narrower jaw and rounded nose use a continuous facial texture. Eye and nose roughness vary separately from the coat. The field video closes in during Listen.

The nasal texture now lines up with the modeled nostril recesses. The normal and roughness maps add fine relief to the nose and soften reflections inside each opening. Six headless Godot views per detail level cover the front, profile and oblique angles during Listen. The texture pass in 98efa75 changed only the three embedded images. The later profile adjustment changes LOD2 geometry and shading. The nostrils are shallow recesses, and the mouth stays closed.

[Compare the previous profile on the left with the revised one on the right](profile.mp4) or [inspect three angles from an earlier revision alongside the current model](profile.jpg). I shortened the nasal bridge by 16 mm at all three levels, keeping the nose tip and nostril folds together. This is an artistic estimate. The front view changes very little. The profile still has a smooth transition from forehead to nose.

Run `python3 assets/wild-dog/check_muzzle.py` at the repository root with NumPy and commits 29618a6 and e3beb89 available. The test checks the muzzle displacement from 29618a6 to e3beb89, including the rigid shift of each whisker. Across 6,001 affected triangles outside the whiskers the minimum projected area ratio was 0.6827. Animation, UV and morph buffers were unchanged. The sniff and whisker checks now measure the nasal region within 87 mm of the nose tip so the same test follows the new position.

Eight additional cross sections round the LOD2 chin, upper lip and nose. For 36 LOD0 centerline vertices from chin to bridge, the largest distance to the corresponding LOD2 profile polyline fell from 4.72 mm to 0.75 mm in the bind pose. This measures agreement between meshes. The face still shows facets at close range. Blender found no intersections between nonadjacent triangles on the revised head.

[Compare the earlier and revised LOD2 profiles](jaw.jpg) from left to right. [Watch Listen at all three detail levels](detail.mp4), ordered LOD0, LOD1 and LOD2 from left to right.

[Inspect six views of the muzzle](muzzle.jpg). The nasal wings now extend into a tapered crease. The leather texture and highlights use the measured width of each cross section of the snout. The openings are sculpted depressions with no internal airway.

The Blender check in `check_sniff.py` traces each wing from the front at 1 mm intervals in height, 34 mm off center at rest and 37 mm at full flare. Relief is the largest setback from the line between the two ends of that vertical profile. The previous profile flattened at some weights at every detail level. Across both sides and 21 weights, minimum relief was 3.55 mm at LOD0, 0.80 mm at LOD1 and 1.55 mm at LOD2. The largest left-right difference was 0.64 mm. These values describe the exported mesh, not measurements of a live animal.

The preview now imports motion at the source rate of 120 Hz. The --check-stance test tracks rigid sole vertices initially within 5 mm of the floor through 177 points per stance on each foot. After adding travel, maximum longitudinal slide was below 0.171 mm across all LODs. A 30 Hz LOD0 control failed the same 0.25 mm test with 1.995 mm of slide. The test assumes a flat surface. The slow-motion clip shows one full stride at quarter speed.

[Watch the fixed-ground stride in slow motion](stride.mp4).

In the field recording, watch the shade directly underneath each paw as it lifts. Wildlife Naturalist samples each lower leg at two heights. The shade spreads and fades as the leg rises. This effect belongs to the game renderer and is separate from the standalone preview and GLBs. In Godot Web, the directional shadow overlapped all 144 sampled planted paw positions across both loops and all three detail levels.

[Watch the moving-ground field recording](field.mp4). Four additional tail joints delay the white tip through each swing. Each paw has four modeled toes, and the shoulders sit closer to the ribcage. The torso shifts during the stride and breathes at rest. The leg chains compensate for the torso offset to preserve the foot trajectories.

[Watch the 3.2 second close-up loop](attention.mp4). Listen now turns quickly, tilts the head, pauses and returns. Peak local head rotation was 19.09 degrees. Peak whisker tip displacement from rest was 2.34 mm in Listen and 5.85 mm in Trot. The --check-stance test samples head rotation and morph weights 241 times per clip per LOD and checks the loop endpoints. At LOD0 and LOD1 a damped response to muzzle motion bends whiskers and fur tips. Across both clips the roots stay fixed and individual segments change length by less than 0.53% at exported keys. LOD2 keeps the head motion and blink without hair animation.

## Checks and limits

The GLBs now carry a subtle shading tint in COLOR_0. It combines short-range visibility from six poses per clip with shading near the soles. The tint stays fixed as the mesh bends, so transient shadows still need a light source. The Godot preview enables vertex color modulation on import. In the field recording, contact shadows track five pad centers per foot. Across the three LODs, the shadow mask covered all 144 sampled planted positions within two mask pixels per axis.

A continuous torso texture carries the coat around the chest. The underside of the jaw uses a separate projection, and shoulder markings follow the adjacent flank. LOD0 and LOD1 add 550 and 150 tapered throat tufts respectively. LOD2 relies on the coat texture. Check the shoulder join during travel and the chin from below.

The upper and lower eyelids use a Blink morph target in Listen at all three detail levels. In Godot the sampled weight peaked above 0.99 at each level, returned to zero at both endpoints and stayed at zero during locomotion. Inspect the lid edges around 8.45 seconds in the field recording. Timing is an animation choice.

LOD0 / LOD1 / LOD2 contain 49,912 / 19,934 / 4,998 triangles. Every edge had two incident faces after welding coincident positions. UVs stayed inside the unit square and all UV triangles had nonzero area. The head, tail, toes and claws remain separate surfaces. Each GLB embeds base color, metallic-roughness and normal maps.

Godot 4.7.2 loaded each GLB with GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED. Both clips moved and matched local bone poses at the seam across 121 samples per clip per LOD. For each foot, 101 samples over the 44% stance interval measured at most 0.171 mm longitudinal drift after adding travel and 0.042 mm height change across the three LODs. Measurements use joint transforms on flat ground.

Check the cheek texture transition and the ear edges in close-up. The five-minute uneven-terrain test, complete gait coverage and separate GPU and skinning measurements remain open.

### Blink visibility

Curved eye surfaces carry radial irises and pupils with low roughness. The lids move over the curved surfaces during Listen. The Godot --check-blink render test sampled each eye at three angles and all three LODs. All 18 views showed the central iris before and after the blink and hid it at peak closure. The curved eyes use part of the previous cheek tuft budget. Check the lid margins and reflections in close-up.

Run with a rendering display. The test colors the central iris region magenta, renders the animated mesh at three times and counts visible mask pixels across the full 1440 × 900 viewport. It does not evaluate the appearance of the fur or the full eyelid perimeter.

```sh
for level in 0 1 2; do
  FAUNA_LOD=$level godot --path . --resolution 1440x900 --script res://assets/wild-dog/preview.gd -- --check-blink || exit 1
done
```

The legs now share the torso surface at the shoulders and hips. A Blender triangle intersection test using 60 Godot poses per clip per LOD found no intersections between nonadjacent triangles in this surface across 360 poses. It excludes separate parts such as the head, tail and toes. Before adding the claws, moving the forelegs forward and hind legs back by 18 mm each left at least 20 mm longitudinal clearance between same-side low paw vertices in 60 Trot samples per LOD. A sharp coat boundary remains on the rear thigh.

A fuller nose and rounded lower jaw replace the pointed profile. Each side carries 9 tapered whiskers at LOD0 and 4 at LOD1. Blender found no self-intersections between nonadjacent triangles on the main head surface at any LOD. Every modeled whisker intersects the muzzle at rest. LOD2 omits the modeled whiskers. Four head angles per LOD and the blink masks were checked in the Godot 4.7.2 Web export using headless Chrome. Fine strands can shimmer in motion.

### Standing contact

Godot now retains constant animation tracks when loading the GLBs. Switching to rest from 16 stride phases with direct or blended playback returned all four foot joints to their rest positions within 1 mm at all three LODs. The field film adds directional light, a projected skinned shadow and lift-sensitive contact shading.

Trot paws flex during swing. The sampled planted soles cleared the floor by 0.808–0.872 mm. The Godot preview lifts each leg chain during blends as needed. Across all three LODs, sampled sole vertices stayed at least 0.09 mm above the floor when switching behaviors in either direction. Other players must supply their own floor correction.

Run this check from the project root in Godot 4.7.2. The test compares foot joint origins to the skeleton rest pose at nine points in the standing clip. It exits with a failure if any displacement reaches 1 mm. It also checks rigid sole vertices against the floor after each of 25 steps of 15 ms, starting from 16 phases in each direction. This covers a 360 ms blend on a level surface. It excludes partially weighted vertices and uneven terrain.

```sh
for level in 0 1 2; do
  FAUNA_LOD=$level godot --headless --path . --script res://assets/wild-dog/preview.gd -- --check-stance || exit 1
done
```

## Sources

Original meshes, skeleton, weights, animations and procedural surface maps by myxoh with Codex. The embedded color sheet and the layered habitat backdrop in the field recording were generated with OpenAI image generation for this project. The linked species page is an anatomy reference. All submitted assets are offered under the repository MIT license.

The revised muzzle has a tapered jaw, a mouth crease and recessed nostrils. Each ear now uses one continuous texture around its rim. The rear head seam previously stretched 110 LOD0 triangles across the atlas. In Godot the widest head triangle now spans 0.70% of the texture width at LOD0, 1.13% at LOD1 and 2.26% at LOD2. Run --check-stance to test for spans reaching 4%.

## Ten-instance playback

These native Metal measurements are from revision fa921f3, before the muzzle and whisker changes. The current headless Web capture does not measure Metal performance.

Godot 4.7.2 Mobile on Metal, Apple M5 Pro, 1920 × 1080. Ten independently animated instances shared the mesh and textures. Each lighting pass used 30 warm-up frames and 60 measured frames with VSync disabled. The final draw count was 10 in each pass. Animation time covers CPU calls to advance all ten players. The GPU counter returned zero and is unavailable. These are frame intervals under ambient and directional light. HDRI and isolated skinning measurements remain open.

| LOD | Lighting | Median frame ms | P95 frame ms | Median animation ms |
| --- | --- | ---: | ---: | ---: |
| 0 | Soft | 8.332 | 9.835 | 0.071 |
| 0 | Harsh | 8.338 | 9.239 | 0.068 |
| 1 | Soft | 8.329 | 8.775 | 0.07 |
| 1 | Harsh | 8.342 | 8.69 | 0.07 |
| 2 | Soft | 8.333 | 8.654 | 0.07 |
| 2 | Harsh | 8.292 | 8.697 | 0.068 |

## Outer thigh markings

[Compare f8080fa on the left with the revised mapping on the right](thigh.mp4). [Watch all three mesh levels together](thigh-levels.mp4). The camera follows the near hip through Trot and the opposite hip through Listen. These recordings predate the optional fur below the tail. Narrow bands across the back of the thigh now stretch less during the stride.

Only interior UVs changed. The check compares the same triangles across 400 Godot poses per behavior on each mesh. The table gives the 95th percentile ratio of greatest to least directional texture scale across all affected triangle samples. A ratio of one indicates equal scale in both directions.

| Level | Moved UVs | Triangles | Trot before → after | Listen before → after |
| --- | ---: | ---: | ---: | ---: |
| LOD0 | 434 | 1,002 | 11.43 → 4.08 | 12.28 → 3.85 |
| LOD1 | 176 | 440 | 9.59 → 4.43 | 10.19 → 4.13 |
| LOD2 | 56 | 164 | 9.78 → 5.97 | 10.35 → 5.46 |

Run from the repository root with NumPy and f8080fa available. The shared check in check_hock.py verifies UV orientation, fixed seam vertices, unchanged tail coordinates and byte identity outside the UV changes before replaying earlier comparisons.

```sh
poses=$(mktemp -d)
godot --headless --path . --script assets/wild-dog/sample_throat.gd -- "$poses" --paws
python3 assets/wild-dog/check_thigh.py "$poses"
```

### Earlier rest pose comparison

[Compare the old mapping on the left with the new mapping on the right](coat.jpg). The first two rows show Trot and the last shows Listen. The source coat, geometry, weights and animation are unchanged from a105d49.

Run `python3 check_coat.py` from this directory with NumPy installed. The script measures the ratio of the largest and smallest texture scales on each rest-pose triangle in a fixed region of the outer thighs. A ratio of 1 indicates equal scale in every direction. At f8080fa the 95th percentiles were 2.82, 2.89 and 3.31. The current values are 2.35, 2.81 and 3.22 across 254, 119 and 46 triangles respectively. This test does not measure skin deformation during animation.

## Ear motion and texture

[Compare the previous ears on the left with the revised ears on the right](ears.jpg). [Watch all three detail levels](detail.mp4). The fur blends across the rolled rims, with the texture cut on the back of each ear.

Listen now turns one ear before the other, holds through the head tilt and adds a one-sided flick. At all three LODs the ears crossed 2° of local rotation 80 ms apart. Between 2.12 and 2.44 seconds one moved 17.82° and the other moved less than 0.1°. These are authored timings. The ear roots stayed attached and the ears neither crossed each other nor folded through themselves in 1,440 clip poses and 2,160 transition poses sampled in Godot. The upper rims cleared the neck. The roots overlap the head and neck by design.

Run the stance test above to check ear rotation, onset and loop closure. The separate Blender check used 120 samples per second, including 45 poses per switch from eight starting phases in both directions. Neck clearance covers triangles entirely above 0.93 m in the rest pose.

### Ground contact in the recordings

[Compare the original oval on the left with individual pad shadows on the right](contacts.mp4). [Watch all three levels of detail](contacts-levels.mp4). Trot follows a front paw for 0.8 seconds, then the camera turns around the planted paws during Listen for 3.2 seconds.

The optional `--paw-shade` preview draws a soft patch under each paw and a tighter shadow under each of its five pads. The shadows rotate in the ground plane, widen and fade with lift. LOD2 toe centers come from the average of the five rim vertices. This approximation assumes flat ground at Y=0 and the supplied UV layout. It does not model bumps, grass or nearby objects.

Run `godot --headless --path . --script res://assets/wild-dog/check_paw_shade.gd` from the repository root. The test orbits the camera for 96 poses per behavior per level. All 9,108 pad samples below 15 mm had a shadow center within 0.001 pixels of the projected ground point. This checks placement before rasterization. The separate directional shadow in the field film uses the skinned silhouette.

The wild dog’s raised paws cast softer shadows as they leave the ground. In the field and stride videos, the renderer varies shadow softness with height. Across both loops at all three detail levels, the sharp portion of the shadow covered all 144 sampled planted foot positions within two mask pixels per axis. This update changes the demo renderer and footage only. The GLBs are unchanged.

### Tail silhouette in motion

Compare [LOD0](groom0.mp4) and [LOD1](groom1.mp4) with commit `9d78465` on
the left and the new geometry on the right. [Compare the three levels](groom-levels.mp4).
Each clip follows the tail through 72 frames of Trot and 96 frames of Listen.
The camera moves behind the white tip to show the outline against the grass.

The longer tufts now lie closer to the tail. The edit moves 1,272 tips at
LOD0 and 482 at LOD1. Roots, joint weights, UVs, animation tracks and the
LOD2 mesh stay unchanged. The revised shape is in the GLBs. The extra fine
underfur in the recordings uses Godot's `--coat` option. Individual tufts
still have straight sides in extreme close-up.

Run `python3 -B assets/wild-dog/check_groom.py` with NumPy and the baseline
commit available. The test replays the edit, checks triangle orientation
and measures the component of each root-to-tip vector along its stored
normal for roots past X = −0.99 m. These figures include the buried root.

| Level | Outer tufts | Previous 95th percentile | New 95th percentile | New maximum |
| --- | ---: | ---: | ---: | ---: |
| LOD0 | 396 | 27.36 mm | 14.13 mm | 15.19 mm |
| LOD1 | 161 | 26.26 mm | 13.74 mm | 15.53 mm |

The separate Blender attachment check under Tail movement and coat found
that all 2,140 tuft centerlines intersected the moving shaft in 60 samples
of each behavior. This checks attachment at sampled poses only.

### Fur through the hocks, wrists and tail

[Compare the earlier coat on the left with the new coat on the right](leg-coat.mp4)
or [see the three levels from LOD0 to LOD2](leg-coat-levels.mp4).
The camera follows the hocks for 96 frames of Trot, then moves around the
tail for 96 frames of Listen. Look at the back of the white tip as it points
toward the camera. This earlier recording predates the shorter outer tufts above.

With `--coat`, the downward comb overlaps the short ankle fur before the
latter fades. The denser layer determines opacity in the overlap. At all
levels, the same five passes add fine fur at the base of the tail and
across the rounded tip. Set `join_coat` to false on each fur material to see
the earlier version. These effects require Godot and leave the GLBs unchanged.

Run `python3 -B assets/wild-dog/check_leg_coat.py` from the repository root
with NumPy installed. The test evaluates the vertex masks in the 210 to
345 mm band above the floor in the rest mesh, across all four legs.
The count includes UV duplicates. A full weight allows the fur layers to
reach their intended length. It does not mean that every pixel is opaque.

| Detail | Leg vertices | Below half weight before | Below half weight after | Tail base above half weight | Tail tip above half weight |
| --- | ---: | ---: | ---: | ---: | ---: |
| LOD0 | 708 | 452 | 0 | 616 | 1625 |
| LOD1 | 346 | 214 | 0 | 262 | 655 |
| LOD2 | 126 | 70 | 0 | 10 | 29 |

### Coarse toe silhouettes

[Compare the previous LOD2 on the left with the fitted toes on the right](toe-fit.mp4).
The same Godot camera tracks a forepaw in Trot and moves around the standing
feet in Listen. Look at the front edge of the lifted toes above the claws.
The difference is subtle and the bottom edge is still angular at this magnification.

The two middle rings of each digit now follow the detailed mesh more closely.
The fit adjusts 160 positions and transports the smooth normals through a local
affine approximation. The sole positions, claws and triangle count are unchanged.
The attachment test now reconstructs each connected shell across UV seams
because adjacent digits can share a run of indices in the triangle list.

Run `python3 -B assets/wild-dog/check_toe_fit.py` with NumPy and commit
`cf081fc` available. For each toe the test compares the furthest projection
along 4,096 directions with LOD0. Mean absolute error fell from 1.004 to
0.823 mm across all toes. Each digit improved individually. This measures
the convex outline and excludes fur, creases between toes and perspective.
See the toes and claws section below for the separate Blender contact checks.

### Short coat on the lower legs

[Compare the original on the left with the new coat on the right](ankle.mp4)
or [compare LOD0, LOD1 and LOD2 from left to right](ankle-levels.mp4).
The camera follows a forepaw for 96 frames of Trot and circles the feet for
96 frames of Listen. Both shots use detailed contact shadows.

With `--coat`, the five existing layers comb down the shin and forward over the toes.
The hair pattern follows the mesh. A warm tint and shade fade as the foot rises
above the preview floor at world Y = 0. This approximates reflected light on
flat ground. Adjust that height for other terrain. Set `ankle_coat` to false on
each coat material to disable the effect. Claw vertices and the bottom 6 mm
of the resting foot receive no added coat. The GLB alone omits this effect.

Run from the repository root with NumPy installed.

```sh
poses=$(mktemp -d)
godot --headless --path . --script assets/wild-dog/sample_throat.gd -- "$poses" --paws
python3 -B assets/wild-dog/check_paw_coat.py "$poses"
```

Across 400 samples per behavior, the lower bounds on coated vertex clearance
were 6.64, 6.56 and 12.05 mm respectively. These include an allowance for
outward and tangential fur displacement. The check covers sampled poses,
without testing continuous motion between them.

### Chin on the coarse mesh

[Compare LOD2 without and with the chin coat](chin.mp4) and [watch all three levels](chin-levels.mp4). Trot occupies the first 24 frames. Listen runs for 96 frames as the camera moves from one profile to the other and back. The clips run at 30 fps.

With `--coat`, LOD2 uses the existing five layers for short hair under the mouth. The fringe tapers into the cheeks and stops below the lip. The GLBs are unchanged. The lower jaw still has a sharper corner than LOD0, and individual hairs are less distinct. The other two levels retain their modeled chin tufts.

Run `python3 assets/wild-dog/check_chin.py` with NumPy and FFmpeg. The [coverage recording](chin-outline.mp4) stacks the detailed model above the coarse model without and with the chin layer. Each band contains rows 360–739 from a 1,440 × 900 head-tracked render spanning 206 mm. The test estimates foreground coverage from excess green. It mirrors the left-facing views and sums coverage vertically in columns 400–1099.

Across 24 Listen views, the mean absolute difference in covered height from LOD0 fell from 0.43 to 0.30 mm. In the two profile views it fell from 0.44 to 0.22 mm. This measures the rendered silhouette within the crop, including any neck visible behind the chin. The layer selection check below also covers the chin.

### Cheek fringe on the coarse mesh

[Compare LOD2 with the fringe off and on](fringe.mp4) or [watch LOD0 through LOD2 together](fringe-levels.mp4). The first 24 frames show Trot and the following 96 show Listen. Use `--coat` in the draft preview. The five Godot coat passes extend farther around the lower cheeks of LOD2 and keep most of the added opacity at grazing angles. This avoids adding triangles to the 4,998-triangle GLB. The other meshes retain their modeled tufts. The lower jaw still looks angular in profile.

Run `godot --headless --path . --script res://assets/wild-dog/check_flank_coat.gd` from the repository root to check layer selection. Run `python3 assets/wild-dog/check_outline.py` with NumPy and FFmpeg for the measured comparison. [The measurement film](outline.mp4) stacks LOD0, the previous LOD2 and the revised LOD2 from top to bottom. Each band contains rows 292–571 from a 1,440 × 900 orthographic render spanning 445 mm. The camera tracks the head and sweeps about 48° to either side over 24 evenly spaced Listen poses.

The test uses excess green to estimate background coverage and sums the remaining coverage on each half of each row. Mean absolute width differences from LOD0 fell from 5.71 to 2.00 mm in the two frontal views and from 2.54 to 1.64 mm across all 24 views. This measures projected coverage, including the neck where visible. It cannot show whether each individual hair matches.

### Cheek and chin

[Compare the earlier model on the left with the new coat on the right](fringe.jpg). [Watch Listen at three levels of detail](detail.mp4).

The rear cheek now shares the neck’s coat pattern. The chin and cheek carry 1,264 tapered tufts at LOD0 and 324 at LOD1. LOD2 omits this fringe but retains the separate cheek tufts described below. In Blender, all 1,588 tuft centerlines crossed the head surface at rest. All bases use the head joint and have zero displacement in each morph target. The two surfaces still overlap, and a crease remains visible from below. The test covers the attachment of each tuft to the head. It does not check for contact between adjacent hairs.

### Eye movement

In Listen, both irises shift up to 2.5 mm along the head’s lateral axis as the head starts each turn. The eyelid opening now tapers to about 42–43% of its center height at three quarters of the corneal radius. Both gaze directions reached full weight in Listen and stayed at zero during Trot at all three LODs. The timing is hand-authored.

[Compare the earlier gaze revisions](eyes.jpg) with the earlier version on the left. [Watch the gaze and blink](gaze.mp4) at LOD0, LOD1 and LOD2 from left to right. The camera follows the head so the motion of the iris remains visible.

The two gaze shapes deform the curved front of each eye and keep the rim fixed. In 21 bind-pose samples per direction no affected triangle reversed orientation. The stance test checks that the imported shapes never pull in opposite directions at once. The blink mask measures central iris visibility only. The lid creases and fur still look stylized at this magnification.
### Eyelid corners

[Compare the original margins on the left with the revised fit on the right](margin.jpg). Each row shows one mesh level, starting with LOD0. The margin now meets at a consistent position as mesh detail changes. The roughness map softens the highlight where the lid merges into the cheek. The crease still looks angular at very close range.

The wild dog’s open margins measured 2.26, 1.59 and 4.28 mm apart at LOD0, LOD1 and LOD2 in e644272. They now measure 0.084 mm at all three levels. Measurements use the vertical gap at 95% of the modeled eye radius on both sides of center. At full Blink, no eye triangle center was visible in the 18 sampled Blender views.

The additional check in check_lid_fur.py casts rays from each eye triangle center toward three directions per eye at zero and full blink weight with neutral gaze. It includes the outer edge beyond the central iris mask. It can miss narrow gaps between samples.

### Eyelid fur

The lids carry 376 short hairs at LOD0 and 148 at LOD1. In Blender all 524 strands intersected the lid mesh at each of 21 blink weights. LOD2 omits the strands. The lower lid blends further into the cheek. The edge of the closed upper lid remains visible in close-up.

[Inspect the lids before and after](lids.jpg). The earlier mesh appears on the left. Watch [the eye movement at all three levels](gaze.mp4) to inspect the moving crease and hair tips.

Run `blender --background --factory-startup --python-exit-code 1 --python check_lid_fur.py` in this directory. The test checks contact with the lid surface across the Blink shape, welded edge counts and UV areas. It cannot tell whether a hair is visible above the surrounding coat.

### Tail fur at the lowest detail level

[Compare LOD2 before and after](brush.mp4) with 0d8152f on the left. [Compare the three earlier levels](brush-levels.mp4) from LOD0 to LOD2 or [watch the LOD2 turntable](brush-orbit.mp4). The paired field shots follow 24 frames of Trot and 96 frames of Listen at 30 fps.

Run `FAUNA_LOD=2 godot --path . --script res://assets/wild-dog/preview.gd -- --coat --field-light --paw-shade` from the project root. The five existing coat layers taper along the skinned tail. Two projections of the vertex positions at rest carry the grain across the white tip. This leaves the GLBs, triangle counts and higher-detail tufts unchanged. Fine parallel lines can remain on the silhouette at high magnification.

Run `godot --headless --path . --script res://assets/wild-dog/check_flank_coat.gd` to verify that the full-length tail effect is enabled on all five layers at LOD2 only. The shader selects the low mesh by its 79 tail-weighted vertices including UV duplicates. The last five rings contain 35 distinct vertices. Recheck the selection if changing the mesh topology.

In the new 1440 × 900 field captures, none of the 360 frames contained a pixel with all three channels at or above 250. The matched LOD2 baseline also had zero. The earlier highlight results below use older lighting and recordings.

### Tail movement and coat

[Compare the former and revised tail](tail.jpg) with the earlier model on the left. [Watch Trot and Listen](tail.mp4) at LOD0 or [compare all three levels](tail-levels.mp4) from highest to lowest detail.

The tail has 1,550 tapered tufts at LOD0 and 590 at LOD1. LOD2 uses the wider tip without individual tufts. In 60 Godot poses per clip and level, peak extension between neighboring tail sections fell from 3.38% in f583a74 to 1.17%. Every tuft centerline intersected the skinned tail in every sampled pose. The fur follows the tail joints and has no independent wind simulation.

Each tuft inherits the skin weights of its attachment triangle. Its shading uses nearby exposed coat samples because the buried roots receive little light. Check the outer white fringe in backlight, where some strands look stiff.

From the project root, run these commands with an empty temporary folder. Godot exports the joint transforms and Blender checks the tuft centerlines and the distances between neighboring ring centers. The 1.5% tolerance is a regression check for these meshes.

```sh
poses=$(mktemp -d)
godot --headless --path . --script assets/wild-dog/sample_tail.gd -- "$poses"
blender --background --factory-startup --python-exit-code 1 --python assets/wild-dog/check_tail.py -- "$poses"
```

### Throat fur and chest markings

[Compare the old and new fur](throat.jpg) with the earlier model on the left. [Watch the chest in motion](throat.mp4) or [compare all three detail levels](throat-levels.mp4) from highest to lowest. Trot runs for 0.8 seconds and Listen for 3.2 seconds.

The short throat tufts take their position, color and skin weights from the finished torso triangles. Their illumination comes from the exposed coat. The pale breast marking continues onto the forelegs. Its shape is an artistic choice. LOD2 uses the texture alone, and the transition under the dark chin is still visible in close-up.

All 550 throat tufts at LOD0 and 150 at LOD1 intersected the animated torso or upper forelegs in 60 samples of each behavior. The current mean absolute RGB differences at shared chest vertices are 5.11, 5.26 and 6.33 at LOD0, LOD1 and LOD2 respectively on a 0–255 scale. That throat update preserved triangle counts.

In 923219a, 182–194 tuft centerlines missed per pose at LOD0 and 52–58 at LOD1. A miss can mean a buried or detached tuft. The checker casts rays from tuft roots to tips against the animated body. It compares nearest base color texels at 22, 14 and 7 shared chest positions with different UVs, before lighting. These measurements cover the sampled points and poses.

Run from the repository root with FFmpeg on the search path. The sample file includes the GLB hash, skin transforms and blend shape weights.

```sh
poses=$(mktemp -d)
godot --headless --path . --script assets/wild-dog/sample_throat.gd -- "$poses"
blender --background --factory-startup --python-exit-code 1 --python assets/wild-dog/check_throat.py -- "$poses"
```

### Scent sampling

[Watch Trot and Listen up close](sniff.mp4) or [compare all three detail levels](sniff-levels.mp4). [The stills](sniff.jpg) show the previous material on the left and the reshaped rim and revised shading on the right.

The Sniff shape lifts the upper rim and widens both nostrils. Listen has two quick intakes and a softer third pulse. Trot uses a smaller, even motion. The timing is an animation choice. The stance test counts the upward crossings of weights 0.50 in Listen and 0.24 in Trot and checks that both clips close.

Run `blender --background --factory-startup --python-exit-code 1 --python assets/wild-dog/check_sniff.py` from the repository root. At 21 weights between rest and full flare the affected faces retained at least 81% of their projected rest area. No nonadjacent muzzle triangles intersected. All 18 LOD0 and 8 LOD1 whisker root centers remained inside the muzzle. LOD2 omits the whiskers. Maximum displacement at full weight was 4.51, 4.50 and 3.95 mm respectively. This test isolates the nasal shape in head space.

### Toes and claws

[Compare unloaded paws on the left with the new load response on the right](paw-load.mp4). [Watch all three detail levels in order](paw-load-levels.mp4). The camera tracks the front and rear paws through one half-speed Trot cycle each, then circles a front paw during Listen.

The GLBs include two additional blend shapes, LoadDiagonal1 and LoadDiagonal2. Each follows one diagonal pair. Trot builds pressure through stance and releases it before lift. Listen holds both at 44% of peak. This timing and the amount of compression are artistic estimates. At full weight the forepaws widen by 4.5–6.1 mm and compress by 3.9 mm. Hind paws widen by 4.0–4.1 mm and compress by 3.2 mm. The deformation fades to zero below 6 mm and above 68 mm. Resting geometry, UVs and triangle counts are unchanged.

Run `python3 assets/wild-dog/paw_load.py` from the project root with NumPy and revision 0547ad6 to verify the GLBs. The Blender test below checks 21 load settings for attachment, triangle orientation and self-intersections within each toe and claw. It also uses the actual animated blend weights for ground clearance. The lowest detail level still shows corners at the toe tips.

### Earlier paw geometry

[Compare the previous paws on the left with the new ones on the right](paws.jpg), [watch Trot and Listen](paws.mp4) or [view LOD0 through LOD2 from left to right](paws-levels.mp4).

Each paw has four knuckles and four curved claws. The toe fur darkens toward the pads. Each toe and claw uses one foot bone and follows the local compression described above. A claw intersects its own digit but clears the main paw surface. This version adds 32 triangles at LOD0 and LOD1 and removes 32 at LOD2.

Godot sampled 400 poses per behavior per level. The lowest claw vertices stayed 3.31, 3.55 and 3.58 mm above the flat floor. The minimum longitudinal gap between low vertices after deformation on the front and rear paws on the same side was 10.04, 10.43 and 11.89 mm. The gap is smaller than before the claws were added. The measurement includes all fully foot-weighted vertices below 60 mm in the bind pose. It excludes transitions and uneven terrain.

The separate stance test still measured less than 0.171 mm of longitudinal slide. Run these commands from the repository root for the attachment and clearance checks. The optional flag writes a separate file for each level with the GLB hash, morph weights and bone transforms.

```sh
poses=$(mktemp -d)
godot --headless --path . --script assets/wild-dog/sample_throat.gd -- "$poses" --paws
blender --background --factory-startup --python-exit-code 1 --python assets/wild-dog/check_paws.py -- "$poses"
```

### Ground motion in the field demo

[Watch the orbit test](orbit.mp4) or [see the wider field shot](field.mp4). The orbit cuts directly to the second behavior at three seconds.

The field demo keeps overlapping patches of soil fixed in ground coordinates. The earlier camera blended between two perpendicular textures, causing stones to fade or shift during a turn. In the orbit movie the minimum foreground detail correlations for travel and rest changed from 0.546 and 0.539 in 95b8678 to 0.840 and 0.806 here. The new medians are 0.908 and 0.872. The recordings also differ in lighting and model revisions.

Run `python3 assets/wild-dog/check_orbit.py` from the repository root with NumPy and FFmpeg. It compares 43 frame pairs per behavior, five frames apart at 30 fps, using the known camera path and travel speed. It tracks luminance detail in a foreground strip after projecting the same ground points into the later frame. Higher correlation means closer agreement. The test requires every sampled pair to exceed 0.75. It does not measure joint motion.

### Distant landscape during camera turns

[Watch the corrected orbit](orbit.mp4). The distant landscape used to slide in the opposite direction from the far ground. The field camera now samples the backdrop at a horizontal offset of −1.8 times yaw in turns. Each texture period spans 0.9 UV units, so the landscape repeats twice in a full turn. The backdrop is flat. Nearby branches and distant hills still move together. This change affects the field recordings and Wildlife Naturalist. The standalone turntable has a plain background and the GLBs are unchanged.

Run `python3 assets/wild-dog/check_horizon.py` from the repository root with NumPy and FFmpeg. It tracks horizontal image detail in two strips outside the animal, comparing frames two apart and excluding slow turns below 0.024 radians per pair. In the earlier full showcase orbit, 3 of 50 pairs moved in the expected direction. In this asset’s encoded orbit all 50 did. The larger of the two 95th-percentile position errors was 1.16 pixels. This measures backdrop motion separately from the soil test.

A separate side-view check on the 24 fps Wildlife Naturalist showcase gave a median change from 0.905 to 0.915 over 31 pairs four frames apart. That check uses a narrower detail filter. Fine textures can still soften at shallow angles. The ground is flat, the distant habitat is a backdrop and the GLBs are unchanged.

### Short ear coat in Godot

[Compare the undercoat off and on](earcoat.mp4) or [watch LOD0, LOD1 and LOD2 from left to right](earcoat-levels.mp4). Both movies stretch the 0.8 second Trot cycle to 1.8 seconds for inspection, then show Listen at normal speed. The turntable uses `--coat --field-light`. Clip timing in the asset is unchanged.

The five existing coat layers now cover the ear rims. The fur follows the ear’s local tangent frame and shortens near the tip. The mask depends on the original texture coordinates of the 32, 22 and 14 column rings. Set `ear_coat` to false on the coat materials if repacking or quantizing the UVs. The separate guard hairs and end caps are excluded. Faint layers can still show along the silhouette at extreme magnification.

Run `python3 check_ear_coat.py` with NumPy to verify the mask on the six ear surfaces and check that the caps close both ends. Run `python3 check_ear_motion.py` with FFmpeg and NumPy to compare the paired footage at half resolution. The largest change between consecutive frames in the mean brightness difference was 0.23 gray levels for Trot and 0.22 for Listen on a 0–255 scale. This average can miss local shimmer.

### Ear fringe

[Compare the old silhouette on the left with the revised rim on the right](earfur.jpg), [watch the ear turn](earfur.mp4) or [compare LOD0, LOD1 and LOD2 from left to right](earfur-levels.mp4). The first 24 frames cover Trot. The next 96 cover Listen.

The ear rims carry 320 short tapered tufts at LOD0 and 100 at LOD1. The lowest detail level retains the original texture only. Fewer individual cheek hairs keep the triangle counts unchanged. The chin and cheek fringe described above is still present. Some hairs look stiff against the sky.

Each base inherits the skin weights of its ear triangle. Blender tested the centerline of every tuft for an outward crossing of the ear surface in 60 Godot samples per behavior. All 50,400 tests found a crossing. The median length from the first crossing to the tip was 6.32 mm at LOD0 and 6.15 mm at LOD1. The test does not check whether another surface hides a tip.

Reuse the pose directory from the throat test, regenerated with the current meshes. Run from the repository root.

```sh
blender --background --factory-startup --python-exit-code 1 --python assets/wild-dog/check_ear_fur.py -- "$poses"
```

### White tail in direct light

[Compare the two white patches](highlights.jpg) and [inspect the tail behind the ears](backlight.jpg). The earlier render from cfb17fb is on the left. The new one is on the right.

The revision changes only RGB vertex colors on the tail. The pale upper hairs receive a stronger tint than the underside. Individual tufts vary slightly in brightness. This is a fixed coat adjustment, so it cannot compensate for every scene’s lighting.

At LOD0, the average number of nearly white pixels per frame in [the tail shot](tail.mp4) dropped from 4,094 to 10 in Trot and from 3,348 to 18 in Listen. In a 304 × 156 crop behind the ears at frame 67 of [the ear shot](earfur.mp4), the count fell from 16,930 to 1. A few stiff hairs remain visible against the sky.

Run `python3 check_highlights.py tail.mp4 earfur.mp4` in this directory with NumPy and FFmpeg installed. A pixel counts when all three decoded channels are at least 250. Counts cover the entire tail shot or the crop starting at (904, 256) in the ear shot. These are image measurements and include the background. The side-by-side LOD videos have been rescaled and are for visual inspection only.

At LOD1 the tail shot averaged 24 and 39 nearly white pixels in Trot and Listen respectively. At LOD2 the averages were 20 and 143. The lowest-detail tail can still show a sharp highlight on its faceted upper edge. Use [the three-level video](tail-levels.mp4) to compare the difference.

## Optional eye reflections in Godot

[Compare the iris before and after](iris.mp4) or [watch LOD0, LOD1 and LOD2 from left to right](iris-levels.mp4). Trot tracks one eye for 24 frames and Listen tracks the other for 96 frames at 30 fps. Both halves of the comparison have the earlier sun and horizon reflection enabled.

With `--field-light`, fine radial markings follow the iris texture as the gaze changes. The pigment darkens at the outer edge and varies along each radius. A small patch of brighter sky stays fixed in world space and reflects off the turning eye. Both effects fade at small screen sizes. Set `plains_iris` to zero on the cornea material to see the earlier version. This shares the same draw pass and leaves the GLBs unchanged.

Run `python3 check_iris.py` in this folder with NumPy and FFmpeg installed. It samples amber pixels in the earlier view, measures horizontal contrast at the same locations in both views and checks the difference during eyelid closure. The comparison uses compressed video. The separate Godot blink test measures iris visibility directly.

At LOD0 the median three-pixel contrast across the amber texture softened from 9.53 to 7.35 gray levels during Trot and from 9.25 to 7.45 during Listen. Across all three paired captures the mean absolute difference on closed frames 101 and 102 stayed below 0.93 gray levels. The outer edge of the upper eyelid looks jagged in that capture. The comparison below shows the next revision.

### Outer eyelid and cheek

[Compare the earlier fold on the left with the revised one on the right](lid-join.mp4) or [watch all three levels of detail from left to right](lid-levels.mp4). The comparison follows one eye through Trot and the other through Listen, including a blink. The iris shader stays on in both views.

With `--coat`, short hairs cross the seam between the outer fold and cheek. A shared projection samples the cheek texture on both surfaces. The effect fades before the wet rim. Set `lid_coat` to false on the five coat materials for the previous view. The underlying GLBs, eyelid motion and collision geometry are unchanged. A fine line remains along part of the upper fold at oblique angles.

Run `python3 check_lid_join.py` in this folder with NumPy and FFmpeg. The script counts the selected vertices and checks the exclusion of four nearby neck vertices at LOD1. It then measures the strongest 3% of vertical brightness differences in the original brow area at the same locations in the revised frame. At LOD0 those differences averaged 29.27 and 11.62 gray levels in Trot, then 21.65 and 9.74 in Listen. This test includes hairs and measures how much of the original edge remains. It cannot detect every new edge. The central 32-pixel-radius eye patch changed by less than 1.12 gray levels on average in every tested frame across all three levels.

### Earlier sun and horizon

[Compare the previous field reflection on the left with the sun and horizon on the right](plains.mp4). [Watch all three detail levels](plains-levels.mp4). The camera tracks one eye during Trot for 24 frames and the other during Listen for 96 frames at 30 fps.

The standalone preview now connects the reflection shader when you use `--field-light`. Its gradient stands in for the sky and grassland. Wildlife Naturalist uses the plains image. Both take the light direction from the field sun at setup and soften the small highlight as the projected eye shrinks. The warm horizon band is an approximation. Setting `plains_strength` to zero restores the previous field reflection. The GLBs are unchanged.

From the repository root, run `FAUNA_LOD=0 godot --headless --path . --script res://assets/wild-dog/check_plains.gd -- --field-light --coat`. Repeat with either flag or both omitted at LOD0, 1 and 2. This checks that the five coat layers preserve the eye shader when both are enabled, and that the shader has the configured light direction.

Run `python3 assets/wild-dog/check_plains.py` with NumPy and FFmpeg. In the comparison movie a median of 333 pixels per frame during Trot and 356.5 during Listen brightened by more than 12 gray levels. No pixels exceeded that threshold on frames 101 and 102 (zero-based). The script optionally accepts the 240-frame full-size comparisons as arguments. In a 544 × 288 crop the largest absolute differences during closure were 11, 11 and 12 gray levels for LOD0 through LOD2. Compression affects the pixel values.

### Earlier sky reflection

[Compare the earlier sky reflection on the left with the revised one on the right](sky.mp4). Both views follow the same eye through a blink for 72 frames at 30 fps. The camera moves around the head. The brighter patch of sky stays fixed in world space and the reflected horizon fades into the pupil. The habitat image controls how much sky shows through. This approximates distant light and cannot reflect moving objects.

The optional shader defaults to `sky_strength = 1.0`. Set it to zero to reproduce the earlier reflection. The GLB is unchanged. For the visibility check, compare matching 1440 × 900 Godot frames with the two settings at three angles per eye and three detail levels. Count pixels where any RGB channel differs by more than 8 on a 0–255 scale. The test checks fully open and closed poses. It does not measure every intermediate lid position.

[Compare three views from the previous lid geometry](reflections.jpg) with the original material on the left and a second pass on the right. [Watch the blink](gaze.mp4) at LOD0, LOD1 and LOD2 from left to right. The field footage uses Wildlife Naturalist’s plains image as a rough reflection of the surroundings. The shader follows the eye surface as the head and camera move. It cannot reflect nearby moving objects.

The GLBs and the default preview work independently of this effect. To try it in a Godot scene, pass a mipmapped landscape texture with sky in its upper half and a material instance unique to this animal. This uses the material’s next pass and adds a transparent draw of the mesh. Disable it for distant shots if fill rate is a concern.

```gdscript
func add_eye_reflection(material: BaseMaterial3D, landscape: Texture2D, sun: DirectionalLight3D):
    var sheen := ShaderMaterial.new()
    sheen.shader = preload("res://assets/wild-dog/cornea.gdshader")
    sheen.set_shader_parameter("habitat", landscape)
    sheen.set_shader_parameter("atlas_size", Vector2(2048, 2048))
    sheen.set_shader_parameter("iris", Vector2(110, 73))
    sheen.set_shader_parameter("radius", 53.0)
    sheen.set_shader_parameter("forest", false)
    sheen.set_shader_parameter("plains_sun", sun.global_basis.z)
    material.next_pass = sheen
```

## Fur below the tail

[Compare adb986c on the left with the revised Godot coat on the right](rump.mp4). [Watch LOD0, LOD1 and LOD2 from left to right](rump-levels.mp4). The first 24 frames follow Trot and the next 96 follow Listen at 30 fps. Use `--coat` to enable the effect in the preview.

The five hair layers sweep down and outward over the patch below the tail. The strand pattern and the edge of the pale marking use mesh positions at rest, so both continue across UV cuts. The alpha channel of the shared position texture excludes vertices weighted to any of the five tail joints. This lookup assumes the bind order in the supplied GLBs. The underlying GLBs are unchanged. The separate LOD2 tail layer softens the silhouette with the coat enabled.

Run `godot --headless --path . --script res://assets/wild-dog/check_flank_coat.gd` from the repository root. The test matches the exclusion mask against joint names and weights at all 56,190 vertices. It found 251, 139 and 72 body vertices in the new region and excluded 6,588, 2,557 and 79 tail vertices respectively. This checks mask assignment, leaving the appearance of individual hairs to visual review.

## Optional short coat in Godot

[Compare the original coat on the left with the new flank hairs on the right](flank-coat.mp4). [Compare all three levels from left to right](flank-coat-levels.mp4). The camera follows the near side for 24 frames of Trot and the far side for 96 frames of Listen at 30 fps. The hairs run back along the ribs and turn down the upper legs. The later rump pass extends the hair toward the center of the back legs.

The `--coat` option uses one shared texture of vertex positions at rest. This keeps the hair pattern aligned across UV cuts. The five existing layers reduce strand contrast at a distance. The standalone GLBs are unchanged. To isolate the change, set `flank_coat` to false on each layer.

Run `godot --headless --path . --script res://assets/wild-dog/check_flank_coat.gd` at the repository root. The test compares every stored position with the mesh. The flank bounds cover 1,862, 838 and 291 vertices. Of these, 84, 47 and 34 share a position with another vertex at a different UV.

Run `python3 assets/wild-dog/check_flank_video.py` with NumPy and FFmpeg. In a central crop of the paired LOD0 recording, mean brightness differences between neighboring pixels rose from 3.35 to 7.71 in Trot and 3.44 to 7.37 in Listen on a 0–255 scale. The largest frame-to-frame step in the mean effect across each half was 0.22. These checks measure contrast and broad brightness changes. Individual hairs can still shimmer.

### Short muzzle coat

[Compare the bridge with the new hair disabled on the left and enabled on the right](snout.mp4). [Watch LOD0 through LOD2 together](snout-levels.mp4). The first 24 frames track the head during Trot. Listen follows for 96 frames from the front and both sides. Playback is 30 fps.

Short hairs now follow the bridge from behind the nose to the lighter forehead and spread toward the cheeks. Sampling positions on the unposed mesh keeps their spacing independent of the stretched texture near the nose. The effect uses the existing five Godot coat passes. Use `--coat` in the draft preview and set `muzzle_coat` to false on those materials for the earlier look. The GLBs are unchanged. The lowest level still shows an angular cheek and less definition around the nostrils.

Run `python3 assets/wild-dog/check_snout.py` from the repository root with NumPy and FFmpeg. The mask covers 351, 134 and 41 vertices. At its front edge, seven, five and three of them respectively have a small blend shape offset. The largest offset is below 0.008 mm. The test also compares the two halves of the encoded recording. The largest step in their mean brightness difference was 0.13 gray levels or less during Trot and 0.21 or less in Listen on a 0–255 scale. This checks broad shifts and can miss individual flickering hairs.

### Cheeks and brow

[Compare the earlier coat on the left with the new facial hair on the right](face-coat.mp4). [Watch the three detail levels](face-levels.mp4) from left to right. Both clips show 0.8 seconds of Trot and 3.2 seconds of Listen. The camera follows the head. The right side adds short hairs on the cheeks and brow. The mask fades around the eye sockets, nose and central bridge. Hair direction follows the head as it turns.

Run the preview from the repository root with the optional coat enabled.

```sh
FAUNA_LOD=0 godot --path . --script res://assets/wild-dog/preview.gd -- --coat
```

The facial effect shares the five existing transparent passes. At full coverage the outer layer extends 4.16 mm along the surface normal, with a separate sweep along the skin. The GLBs and the plain preview stay unchanged. The playable Wildlife Naturalist build enables the coat by default. Press G to toggle it.

Run `python3 assets/wild-dog/check_face_coat.py` with NumPy and FFmpeg to compare synchronized halves of the LOD0 recording. After reducing each half to 520 × 430, the peak frame-to-frame change in the mean luma contribution was 0.12/255 in Trot and 0.25/255 in Listen. Averaging can hide shimmer in individual strands. The edge behind the ear remains visible under magnification.

### Earlier back and shoulder comparison

[Compare the plain material on the left and guard hairs on the right](guard-hairs.mp4). [Inspect the effect across LOD0, LOD1 and LOD2](coat-levels.mp4). Each shot lasts 96 frames at 30 fps. The first shot slows Trot to make the shoulder motion easier to see. The second plays Listen at its original speed.

The optional Godot guard hair effect uses five transparent passes over the skinned back and shoulders. Each Trot and Listen comparison covers one cycle per behavior. In the LOD0 comparison the largest frame-to-frame change in the effect’s mean luma contribution was below 0.3/255 in a fixed crop. Local shimmer and native GPU cost remain unmeasured. The crop spans 960 × 480 pixels starting at (240, 96) in the 1440 × 900 frames. The comparison averages grayscale differences after reducing the crop to half size. This can hide changes in individual strands.

The shader follows the existing skin weights and blend shapes. It uses the dorsal part of the supplied texture atlas and sweeps the layers toward the tail. The five extra draws use the whole surface, with a mask restricting the visible effect. The earlier performance numbers do not include this option. The GLBs work independently of it.

For a custom scene, insert this line once after setting the vertex color flags on the animal’s own material. If using the reflection pass, attach that first. For a shared material, apply this once per material, outside the instance loop.

```gdscript
    preload("res://assets/wild-dog/mantle.gd").attach(material, true)
```

## Breathing

[Watch nose and ribs together](breath.mp4) or [compare LOD0, LOD1 and LOD2 from left to right](breath-levels.mp4). The first 0.8 seconds show Trot. Listen plays twice, first from above and then from the side. The first two quick sniffs share a breath. A smaller expansion accompanies the third sniff. These are artistic timing and amplitude choices pending comparison to wildlife footage.

The Inhale shape broadens the lower ribs and lowers the belly slightly. Its surface normals follow the deformation. Across 60 Godot poses per clip per LOD, the largest range of sideways displacements from Inhale alone was 5.8–6.2 mm during Trot and 16–17 mm during Listen. All affected triangles retained at least 95% of their area projected onto the corresponding triangle plane without Inhale. This local test does not exclude collisions between distant triangles.

Run from the repository root with Godot 4.7.2 and Python with NumPy installed.

```sh
poses=$(mktemp -d)
godot --headless --path . --script assets/wild-dog/sample_throat.gd -- "$poses"
python3 assets/wild-dog/check_breath.py -- "$poses"
```

## Shoulder coat

[Compare eeac9d3 on the left with the revised coat on the right](shoulder.mp4) or [watch LOD0, LOD1 and LOD2 together](shoulder-levels.mp4). The first 0.8 seconds show Trot. The camera then moves across the chest during Listen. A dark streak behind the shoulder has been softened, and the fur pattern follows the elbow through flexion. The bent elbow still has a pointed contour.

The revision moved 448, 176 and 50 texture coordinates respectively. Every triangle kept its UV winding. All position, normal, joint, weight, index, morph and animation accessor data stayed byte-identical. The texture stretch ratio compares maximum and minimum texel density on each triangle. A ratio of 1 indicates equal density in both directions.

| Level | Triangles on both shoulders | Trot 95th percentile, old → new | Listen 95th percentile, old → new |
|---|---:|---:|---:|
| LOD0 | 1,024 | 23.50 → 4.34 | 23.82 → 3.14 |
| LOD1 | 438 | 22.03 → 4.79 | 22.30 → 3.89 |
| LOD2 | 153 | 13.96 → 6.05 | 13.88 → 5.93 |

Each percentile pools the selected triangles over 60 Godot poses per clip. The selection uses the upper foreleg texture region and the bind position bounds in check_shoulder.py. Some triangles still stretch more, with a peak ratio of 21.85 during Trot at LOD1. To reproduce the current measurements, generate poses as in Breathing above, then run `python3 assets/wild-dog/check_shoulder.py -- "$poses"`.

The posterior shoulder seam check in check_throat.py compares the base color texels at paired UVs sharing a 3D position. Mean absolute differences on a 0–255 scale dropped from 9.50 to 5.78 at 24 LOD0 points, 5.69 to 3.38 at 15 LOD1 points and 5.92 to 4.62 at 8 LOD2 points. The check samples the stored texture before lighting or filtering.

## Front view of the chest

[Compare the previous coat above with the revision below](chest.mp4). The columns show LOD0, LOD1 and LOD2 from left to right. The comparison plays the front portion of Listen at one third speed. See [both behaviors at normal speed](throat-levels.mp4).

In c3e5887 the forelegs sampled a dark spot on the same texture patch. Repeating it across tightly bent triangles left dark wedges between the legs. The shared patch now has pale directional fur, with separate markings higher on the neck. The first correction in deb1695 changed only the color, roughness and normal maps.

The updated check_throat.py also samples 33 positions along each shared edge using bilinear filtering. Across 20, 12 and 5 edges respectively, mean absolute RGB differences changed from 3.49 to 4.11, 4.25 to 5.24 and 6.37 to 5.63. The fine fur increases the average difference slightly at the two higher levels. These checks quantify color continuity across the seam. The video shows the change inside each patch.

## Lower chest profile

[Watch the previous LOD2 on the left and the revised mesh on the right](brisket.mp4). The first four seconds show Trot and Listen at normal speed. The second shot slows the front view to one third speed. The revised LOD2 adds 16 vertices and 32 triangles along the underside between the forelegs. All levels have a lengthwise fur pattern to soften horizontal streaks under the chest. Some banding remains visible from below.

The check uses 60 Godot poses for each behavior. At four cross sections it samples the surface height every millimeter from 11 mm left of the midline to 11 mm right. The root mean square vertical difference between LOD2 and LOD0 fell from 1.91 mm in deb1695 to 0.94 mm. The fourth section alone changed from 1.29 to 1.32 mm. LOD1 measured 0.77 mm overall. These numbers describe consistency across meshes, not anatomical accuracy.

At the same sections the largest turn between segments immediately beside the midline in front projection fell from 64.01° to 21.01° during Trot and from 45.64° to 14.96° during Listen. Blender found no intersections between nonadjacent triangles in the connected LOD2 body and leg surface across 120 poses. That test excludes separate parts such as the toes, tail and head.

To reproduce the current measurements, run from the repository root with Godot 4.7.2 and Blender 5.2.

```sh
poses=$(mktemp -d)
godot --headless --path . --script assets/wild-dog/sample_throat.gd -- "$poses"
blender --background --factory-startup --python-exit-code 1 --python assets/wild-dog/check_brisket.py -- "$poses"
```

### Whisker motion

[Compare the old sweep on the left with the new one on the right](whiskers.mp4). The shorter whiskers point forward while longer ones sweep back. Each tapers and bends under the existing head motion. [Compare detail levels](sniff-levels.mp4) from LOD0 through LOD2, left to right. LOD2 omits individual strands.

Run `blender --background --factory-startup --python-exit-code 1 --python check_whiskers.py` here. At each of 97 Trot and 392 Listen keys the test traces every centerline through the deformed muzzle in head space. All 12,714 traces crossed the surface once. It checks the root rings for zero displacement and measures the largest change in segment length. It does not check between keys or test strand-to-strand contact.

## Lighting in the recordings

[Compare the previous field lighting on the left and the new lighting on the right](lighting.mp4). Both views use the same geometry and animation. The [studio turntable](turntable.mp4) uses the revised preview script. Both setups use Reinhardt tone mapping and a weak diffuse light from below. The studio has neutral lights and the field uses a warmer sun. These are renderer settings. The GLBs are unchanged.

For the field comparison, Godot 4.7.2 Web rendered six moving and six resting views per detail level. A matching magenta background pass isolated the animal, excluding a narrow border. Across 9,647,984 sampled pixels in 36 lossless frames, the number with at least one RGB channel at 255 fell from 288,584 to zero. Pixels with luma below 8 on a 0–255 scale changed from 31,525 to 27,919. These counts apply to the sampled field views before video compression. They do not measure the studio turntable or every frame in the film.

## Starting and stopping

[Compare the former blend on the left with the revised steps on the right](steps.mp4). The field camera shows a stop at 1.2 seconds and a restart at 3.73 seconds. The upper body still blends over 0.36 seconds. The legs change gait over 0.44 seconds. Each swing has a separate window, with the foot anchored relative to the moving ground between swings. The script solves the two leg segments in the sagittal plane. It assumes these rigs’ equal segment lengths and a flat floor.

The [turntable](turntable.mp4) uses the same leg solver in place. In a traveling scene, advance the player first and apply the distance returned by `advance_step(delta)` along the forward axis while the step is active. These changes are in the Godot scripts. The GLB clips have not changed.

Run `godot --headless --path . --script res://assets/wild-dog/check_steps.gd` from the repository root. At each of three detail levels, it tests 16 phases in each direction at 24 and 60 fps. It sums absolute forward travel per ankle in ground coordinates over consecutive samples where the lowest rigid sole point is within 3 mm of the floor. The test compares both methods over the same time interval, including the first sample at or after the end of the step.

| Direction | Previous worst | Revised worst |
| --- | ---: | ---: |
| Stop | 320.62 mm | 2.5 mm |
| Start | 142.96 mm | 2.05 mm |

The metric excludes airborne intervals, toe deformation and lateral slip. It covers uninterrupted switches between loops. It does not test reversals during a step or uneven ground.

## Interrupting a step

[Compare rapid switches](reversals.mp4) in Wildlife Naturalist. The previous controller runs on the left and the revised one on the right. Both stop at 1.20 s and restart at 1.40 s. A second stop at 2.73 s sets up a start at 4.57 s that gets interrupted at 4.77 s.

The controller samples each destination pose when loading the animal. A new request inherits the current speed and foot positions. The solver schedules each swing from the ankle’s position relative to the leg root. These changes apply to the Godot controller on flat ground. The underlying GLBs are unchanged.

Run `godot --headless --path . --script res://assets/wild-dog/check_reversal.gd`. The test reverses both transitions at four fractions of the step from eight starting phases, at 24 and 60 fps across all three detail levels. Across 384 reversals, the largest difference in average ground speed between the two frames straddling the switch was 8.30% of gait speed, down from about 91%. At the call itself, the ankle’s forward coordinate stayed fixed. This checks the intermediate rig state before the next rendered frame.

The worst cumulative ankle travel during contact after a reversal was 8.69 mm using the 3 mm threshold above. The trot includes unsupported frames. Their timing still needs comparison with real footage.

## Leg movement during rapid restarts

[Watch the former controller on the left and the revised one on the right](joints.mp4). Both recordings run at half speed and show a stop request halfway through the gait, reversed about a tenth of the way through the stop. The controller selects a pair of paws to stagger during restart and gives a trailing paw an earlier lift. The knee bends further during the swing.

The same 384 cases in `check_reversal.gd` measure the maximum single-frame change in height of a hip or shoulder and the maximum 3D distance travelled by a knee in the stationary model frame. Each column reports its own worst sample across all legs.

| FPS | Leg root before → after (mm) | Knee before → after (mm) |
| ---: | ---: | ---: |
| 24 | 83.8 → 71.5 | 120.7 → 116.9 |
| 60 | 35.6 → 31.4 | 50.9 → 53.1 |

The longest run with all paws above the 3 mm threshold dropped from 217 to 125 ms across the two frame rates. Peak knee travel increased by 2.2 mm at 60 fps. Worst contact travel increased from 8.61 to 8.69 mm. These checks measure continuity on level ground. Wildlife footage is still needed to judge natural timing.

### Contact surfaces

[Compare the underside at e4631ab on the left with the revised pads on the right](soles.mp4). [Watch all three detail levels](soles-levels.mp4). The camera looks up with the ground hidden. The first 0.8 seconds follow the front foot through Trot. The next 0.8 seconds follow the hind foot. Listen starts at 1.6 seconds. [Check the ground view](paws-levels.mp4) for one Trot and one Listen cycle.

The previous toe and central pad surfaces overlapped in the ground plane, causing flecks to appear during motion. A narrower central contact patch, separate texture coordinates and a rounded edge now distinguish the four toes from the main pad. LOD2 keeps flat toe undersides. Its tip angles widened from a median of 73.2 to 109.6 degrees across 48 horizontal sections. The coarse outline remains angular at high magnification.

Run `python3 assets/wild-dog/check_soles.py` from a checkout containing e4631ab with NumPy and FFmpeg. For each level the test checks 40 pairs of projected contact patches across the four feet. The number of overlapping pairs in the bind pose fell from 16 to zero. The minimum separating gaps were 1.02, 1.29 and 2.43 mm at LOD0, LOD1 and LOD2. These measurements cover the underside polygons only. Higher on the foot, each toe still intersects the main paw for attachment. The motion and claw checks above use 400 Godot poses per behavior and detail level.

### Cheek tufts at the temple

[Compare 3347ebb on the left with the revised LOD2 on the right](temple.mp4). [Compare the three current detail levels](temple-levels.mp4). The camera follows one side in Trot and the other in Listen, starting at 0.8 seconds. The 30 fps recording shows one full cycle of each. Look just behind the eye during the blink. The two dark triangles were exposed hair roots. A soft vertical transition in the coat and a faceted upper lid are still visible in close-up.

This pass covers the separate set of 418 cheek tufts across the three levels. Each root now sits below the local head surface. The tuft follows the color, shading and normal of the cheek underneath it. The two higher detail levels retain their tip motion. Triangle counts and animation tracks are unchanged. The sole regression check now excludes the cheek vertices tested here.

| Detail | Tufts | Former roots with exposed corners at rest | Former tips inside at rest | Minimum root depth in motion (mm) | Minimum tip clearance in motion (mm) |
| --- | ---: | ---: | ---: | ---: | ---: |
| LOD0 | 310 | 12 | 132 | 1.44 | 2.43 |
| LOD1 | 96 | 54 | 38 | 1.38 | 2.41 |
| LOD2 | 12 | 12 | 2 | 1.57 | 3.65 |

The test casts rays along the lateral head axis through each root corner and tip at 60 poses per loop. Every root corner stayed inside and every tip outside. All 50,160 centerlines crossed outward. This checks contact with the cheek surface at sampled poses. It does not test collisions between hairs.

From a checkout with 3347ebb in Git history, run these commands with Godot 4.7.2, Blender, Python, NumPy and FFmpeg.

```sh
poses=$(mktemp -d)
godot --headless --path . --script assets/wild-dog/sample_throat.gd -- "$poses"
blender --background --factory-startup --python-exit-code 1 --python assets/wild-dog/check_cheek.py -- "$poses"
python3 assets/wild-dog/check_temple_video.py
```

The video test counts pixels below 115 on an 8-bit grayscale scale in the same 172 × 168 temple crop on each side of the comparison. Over frames 68 through 104 inclusive, the median dropped from 614 to zero. This measurement is specific to that crop and lighting.

### Partial blink clearance

[Compare 28f5f86 on the left with the current version on the right](blink.mp4). The clip shows LOD0 at one eighth speed. Look for the extra sliver of reflected light above the upper lid as the eye closes and reopens. [Watch all three levels at normal speed](blink-levels.mp4). The first 24 frames cover Trot and the next 96 cover Listen. [Follow the gaze through Listen](gaze.mp4).

The previous open and closed poses passed the iris visibility test, but the cornea came through the upper lid between them. The upper fold now curves farther forward. Its hairs follow the same attachment triangles as they move. The shading fades into the socket. The eyelid outline is still angular in an extreme close-up, particularly at LOD2.

The collision test checks both eyes together. Each level uses 101 evenly spaced Blink weights from 0 to 1, each tested at neutral gaze and half and full travel in both directions. The count is the number of combinations where any triangle on a front lid panel intersected a forward-facing cornea triangle. It excludes the buried back surfaces. These are sampled shape combinations, not a count of animation frames.

| Detail | Combinations | Previous intersections by state | Current intersections by state |
| --- | ---: | ---: | ---: |
| LOD0 | 505 | 250 | 0 |
| LOD1 | 505 | 270 | 0 |
| LOD2 | 505 | 307 | 0 |

Run from the repository root with Blender 5.2 and Git history including 28f5f86.

```sh
blender --background --factory-startup --python-exit-code 1 --python assets/wild-dog/check_blink_path.py
blender --background --factory-startup --python-exit-code 1 --python assets/wild-dog/check_lid_fur.py
```

The new check also compares the animation tracks and verifies that the changed vertex data stays within the lid and hair regions. The historical cheek and sole comparisons exclude these regions. All 524 lid hairs intersected the moving lid at 21 blink weights, and no eye triangle centers were visible at full closure in the 18 sampled views.

## Coarse shin during recovery

[Watch LOD2 before and after](shin.mp4) or [compare LOD0, LOD1 and LOD2](shin-levels.mp4). In the first film, e4409db is on the left. Watch the raised leg above the hock during the first 96 frames of quarter-speed Trot. Listen follows at normal speed.

The torso used to draw the coarse shin forward during recovery. Two rings on each leg now follow the shin and thigh more closely. Their rest centers move forward by 3 and 11 mm to follow the dense outline. This changes positions and joint weights on 56 vertices. UVs, normals, animation tracks and the other two meshes stay unchanged. The coarse hock still has a sharp corner up close.

| Peak sampled shin gap to LOD0 | e4409db | Revised |
| --- | ---: | ---: |
| Trot | 34.07 mm | 5.01 mm |
| Listen | 13.70 mm | 4.55 mm |

After generating the poses below, run `python3 assets/wild-dog/check_shin.py "$poses"` with e4409db in Git history. The check measures four front and four rear points per shin against the coarse segments in side view over 400 samples per clip. It measures agreement across levels, not anatomical accuracy. No affected triangle reversed relative to the previous mesh. The earlier checks reconstruct the preceding revision first.

## Hind-leg flexion in Trot at e4409db

[Compare ebad3bc on the left and e4409db on the right](flex.mp4). [Watch all three levels](flex-levels.mp4). Trot runs at quarter speed for the first 96 frames. Listen follows at normal speed.

The hock now draws up and back during recovery. A smooth change in joint weights lets the upper leg influence the bend while the foot stays on its original track. This affects 640, 264 and 84 vertices at LOD0 through LOD2. The updated GLBs keep the same geometry, textures, skeleton and animation keys. The bend is an artistic estimate.

| Godot measurement | LOD0 | LOD1 | LOD2 |
| --- | ---: | ---: | ---: |
| Peak shift in swing compared with ebad3bc | 15.24 mm | 15.16 mm | 16.52 mm |
| Peak additional bend between three ring centers | 6.49° | 10.23° | 13.91° |

The ring centers are near heights 80, 205 and 280 mm at rest. Their spacing varies with the mesh. The largest measured change in stance was below 0.008 mm and in Listen below 0.001 mm. These are changes relative to the earlier mesh. The separate ground test measured up to 0.171 mm of planted sole travel. During Trot the maximum sampled LOD2 contour error relative to LOD0 rose from 2.68 to 2.88 mm. The largest segment turn increased from 42.90° to 49.44°, visible as a sharper bend on the coarsest model. Listen stayed within 2.68 mm.

From the repository root, use the pose commands below with ebad3bc also available. Run `python3 assets/wild-dog/check_flex.py "$poses"` to reconstruct the weights, verify the GLBs and compare both legs across 400 samples per clip per level. The revised brisket test checks the connected torso and limbs at all three levels. It found no nonadjacent triangle intersections in 360 sampled poses. This excludes separate parts and transitions.

## Earlier hind leg profile at LOD2

[Compare fd68456 on the left with the revised hocks on the right](hocks.mp4). [Watch LOD0 through LOD2 from left to right](hocks-levels.mp4). Each video follows the same hind leg through Trot and Listen at 30 fps. Two rings on each side now follow the bend more closely. The change affects positions, normals and UVs for 56 vertices. Triangle count, joint weights, animations and texture images are unchanged. The coarsest mesh still shows corners up close.

| Clip | Peak distance to LOD2 before → after | Largest turn at the bend before → after |
| --- | ---: | ---: |
| Trot | 9.47 → 2.68 mm | 61.40° → 42.90° |
| Listen | 4.28 → 2.67 mm | 47.99° → 41.28° |

The distance test projects five LOD0 points on each front and back contour onto the closest segment of the corresponding LOD2 profile in side view. The angle measures the direction change between adjacent LOD2 segments. Values are maxima across both legs and 400 Godot poses per clip. They measure agreement between detail levels and smoothness of the outline. Animal gait timing remains unverified against wildlife footage.

Run from the repository root with NumPy and fd68456 available.

```sh
poses=$(mktemp -d)
godot --headless --path . --script assets/wild-dog/sample_throat.gd -- "$poses" --paws
python3 assets/wild-dog/check_hock.py "$poses"
```

The older muzzle, eyelid, cheek and sole comparisons verify the hock changes before replaying their original checks. The brisket check now recognizes the seven-point chest sections on the 4,998-triangle model. Blender found no intersections between nonadjacent faces of the connected body and legs in 60 poses per clip.

### Shading between the legs

With `--field-light`, the preview reads the twelve leg pivots after the foot solver runs. The shader estimates how much diffuse light the torso and opposite legs block at each surface point. It uses the surface normal and tapered segments in world space, so a camera orbit never swaps which leg receives shade. This approximation assumes the unrotated, centered preview rig. The standalone GLBs are unchanged.

[Compare the original lighting on the left and moving shade on the right](leg-depth.mp4) during one Trot cycle and a full turn during Listen. [See the three detail levels from left to right](leg-depth-levels.mp4). Both films run at 30 fps. The knee and hock shapes still look angular at some angles.

Run `python3 check_leg_depth.py` beside the comparison with NumPy and FFmpeg installed. At half resolution, the median share of the lower comparison region darkening by more than 10 grayscale values was 4.78% during Trot and 5.02% during Listen. This checks the location and direction of the change. It does not measure anatomical accuracy.

### Smoother LOD2 hock

[Compare 44974ae on the left and the revised LOD2 on the right](round-hock.mp4), or [see LOD0, LOD1 and LOD2 from left to right](round-levels.mp4). Trot plays at quarter speed and Listen at normal speed. Two rings on each hind leg share the bend more evenly. Only the positions and joint weights of 56 vertices changed. The mesh retains 4,998 triangles.

| Clip | Largest contour turn | Peak gap to LOD0 around the hock | Peak gap below the bend |
| --- | --- | --- | --- |
| Trot | 49.44° → 39.76° | 2.88 → 2.82 mm | 6.48 → 5.30 mm |
| Listen | 41.28° → 34.54° | 2.67 → 2.49 mm | 3.66 → 3.01 mm |

Run `python3 assets/wild-dog/check_round.py "$poses"` after the Godot sampling command above, with 44974ae in Git history. Each value is the maximum across both legs, the front and back contours and 400 poses per clip. The distance checks use LOD0 rows 4–8 around the bend and rows 1–5 below it. No edited triangle flipped relative to the original. The shin and toe checks replay the earlier edits separately. LOD2 sole travel measured 0.171 mm or less. Some corners remain visible up close, and matching the dense model does not establish anatomical accuracy.

### Dry ground

Add `--dust` to the preview for [a short puff at touchdown](dust.mp4) (off above, on below). [Compare all three detail levels](dust-levels.mp4) from left to right. Each paw must lift before it can trigger again. Specks and haze move with the ground as Trot slows into Listen. The effect assumes flat, dry soil and runs in Godot outside the GLBs.

Run `FAUNA_LOD=0 godot --headless --path . --script res://assets/wild-dog/check_dust.gd -- --dust --perspective --field-light --coat --paw-shade` and repeat with 1 and 2. All three levels recorded four landings per paw over four strides at 24, 30, 60 and 120 fps. The particle pool emptied by the end of the stop test.

### Gaze in Trot and Listen

[Compare the old iris placement above with the revision below](focus.mp4), or [watch LOD0 through LOD2 from top to bottom](focus-levels.mp4). The camera follows the head so the eye movement can be seen separately from the head tilt.

The neutral iris center now sits 0.285 mm outward on each eye, down from 2.375 mm. The horizontal atlas scale changed from 82 to 72 texels per 19 mm. Run `python3 assets/wild-dog/center_iris.py` with NumPy and commit e37cddd available. It reconstructs the expected edit and compares every byte of each GLB. The check includes the subsequent chin grooming pass.

In a 1440 × 900 Godot Web render, a circular mask of radius 22 texels at the iris center projected to a width/height ratio of 0.897 from the front, previously 0.793 at each level. At ±0.42 radians, the smallest ratio across both eyes and all levels rose from 0.467 to 0.533. The far eye still foreshortens. This measures projection of a texture marker on the model. The proportions are artistic estimates. All 18 blink views hid the central iris at closure.

### Nose reflections

[Compare the earlier nose on the left with the added reflections on the right](nose-sheen.mp4), or [watch Trot and Listen at all three detail levels](nose-sheen-levels.mp4). With `--field-light`, the eye reflection shader also samples the nose. An irregular pattern in texture space moves with the Sniff shape. Reflections follow the viewing direction and the lighting, with less fine detail at a distance. This is a Godot material effect. The GLBs retain their baked nose texture.

Set `nose_sheen` to zero on the reflection material to isolate the change. Two 18 × 20 pixel samples inside the nostrils in the frontal Listen view differed by at most one grayscale level between passes at 720 × 450 across all three mesh levels. This test covers the central recesses in one view. The openings remain modeled depressions and the apparent moisture is an artistic estimate.

### Short chin fringe

[Compare the previous chin on the left with the shorter fringe on the right](jaw-trim.mp4). [Watch all three levels from left to right](jaw-trim-levels.mp4). The camera follows the head through Trot and Listen.

At LOD0 and LOD1 the 348 and 88 chin tufts have narrower bases and shorter tips. Median lengths including the embedded roots fell from 6.25 to 4.51 mm and from 6.39 to 4.63 mm. Their sway scales with their length. In Godot, `--coat` adds short underfur beneath the tufts. Set `jaw_underfur` to false to isolate this layer. LOD2 keeps its previous shader fringe.

Run `python3 assets/wild-dog/groom_chin.py` with NumPy and commit 6be0893 available. It verifies the edit and unchanged LOD2 file. Run `blender --background --factory-startup --python-exit-code 1 --python assets/wild-dog/check_chin_roots.py` from the repository root. The shader mask and adjacent triangles stay on the head. Each tuft centerline crossed the head and retained positive signed volume for five sniff weights combined with neutral sway and four extreme sway combinations. The test excludes contact between neighboring hairs.

### Whiskers at portrait distance

[Compare the original whiskers on the left with the filtered version on the right](whisker-filter.mp4) or [watch LOD0 through LOD2 from left to right](whisker-filter-levels.mp4). Watch the thin tips against the grass as the muzzle turns. The GLBs are unchanged. With `--coat`, the innermost coat layer adds a translucent edge to narrow whiskers. Its width depends on camera depth and projection and is capped at 1.2 mm. Set `whisker_filter` to false on the coat materials to disable it.

The visibility test uses eight evenly spaced poses per loop in Godot Web at 1440 × 900. The camera follows the head, centered on (0.87, 0.718, 0) in bind space, with orthographic widths of 0.68 m for Trot and 0.46 m for Listen. Against a plain background, the test counts dark pixels with no dark neighbor in the eight adjacent positions, excluding dense areas. Fewer isolated pixels suggest fewer broken lines. This measurement includes stray fur and does not establish that all flicker is gone.

| Detail | Trot off → on | Listen off → on |
| --- | ---: | ---: |
| LOD0 | 226 → 143 | 271 → 214 |
| LOD1 | 90 → 54 | 96 → 59 |
| LOD2 | 8 → 8 | 2 → 2 |

LOD2 has no whisker geometry and all sampled grayscale frames were identical between settings. To repeat the measurement on matching PNG captures, run `python3 assets/wild-dog/check_whisker_filter.py "$lod0" "$lod1" "$lod2"`. Each folder holds frames 0000.png through 0031.png. Use Trot then Listen with filtering off for the first sixteen and repeat with filtering on for the rest.

### Light across the cornea

[Compare the previous reflection on the left with the new one on the right](cornea-light.mp4). [Watch all three levels from highest to lowest detail](cornea-light-levels.mp4). The camera follows one eye during Trot and the other during Listen. Watch the reflection as the dog turns toward the light.

With `--field-light`, the shader averages the reflected landscape over a wider area and reduces its contribution when facing the eye directly. The direct sun and the small patch of skylight remain separate. An approximate upper lid shadow darkens the iris behind the reflection. Set `cornea_rolloff` to zero on the cornea material for the earlier rendering. The standalone preview uses a sky gradient. The field footage uses a savanna backdrop. The GLBs are unchanged.

Run `python3 assets/wild-dog/check_cornea_light.py` from the repository root with FFmpeg and NumPy. The script checks the paired LOD0 film. It takes the largest downward brightness drop over eight rows in a 70-pixel-wide strip near the pupil, then reports the median over each clip. A second window tracks the brightest pixel near the eye. Both measurements use grayscale values from 0 to 255.

| Behavior | Median drop before → after | Median peak before → after |
| --- | ---: | ---: |
| Trot | 41.6 → 30.5 | 218.5 → 218 |
| Listen | 36.8 → 29.2 | 217 → 218 |

The broad band softened at all three levels. The median peak changed by at most 2.5 levels. On closed frames 101 and 102, the mean absolute difference stayed below 1.2 levels at each detail setting. These measurements describe the rendered clips. The eye corners still look angular under magnification.

### Guard hairs against the sky

[Compare the original back above and filtered back below](back-coat.mp4). [Watch LOD0, LOD1 and LOD2 from top to bottom](back-coat-levels.mp4). The camera turns along the spine for 24 Trot frames and 96 Listen frames. With `--coat`, the shader estimates how many strands each pixel covers and filters fine hairs and thicker clumps separately. At shallow angles the outer layers fade to avoid a stack of bright outlines. Set `filter_back` to false for the original treatment. The GLBs are unchanged.

Run `python3 check_back_coat.py` with NumPy and FFmpeg to check the LOD0 recording. In the upper strip, it counts pixels more than 24 gray levels brighter or darker than both vertical neighbors. Counts per frame fell from 2,846 to 697 in Trot and 3,222 to 723 in Listen. Lower strip contrast stayed within 0.2% of the original in both clips at all three levels. The count includes real hair detail and video compression noise. Several stiff clumps remain near the rump at LOD2.

### White tail tip at LOD2

[Compare bc6bd0f above with the new mesh below](fitted-tail.mp4). [Compare LOD0 through LOD2 from left to right](fitted-tail-levels.mp4). The field camera follows the last joint for 24 Trot and 96 Listen frames. Two seven-sided rings expand by 2.5% and 4.7%. The second also turns by 0.28 radians to stagger the corners. The cap, weights, texture coordinates and 4,998 triangle count stay fixed. LOD2 still shows a flatter outline from behind and lacks the modeled hairs at the higher levels.

After running sample_tail.gd as above, run `python3 assets/wild-dog/fit_brush.py "$poses"` with bc6bd0f in Git history. The test reconstructs the edit and compares the outer distances of the skinned tail surface along 19 inclinations at 42 azimuths per pose, excluding hair tufts. Across 60 poses per clip, the 95th percentile absolute gap to LOD0 fell from 3.86 to 2.56 mm during Trot and from 3.95 to 2.61 mm during Listen. Peak gaps fell from 9.29 to 7.31 mm and 9.51 to 7.62 mm. All 42 triangles on the three neighboring strips retained their facing relative to the original surface in every sampled pose.

### Head motion during Trot

[Watch the original on the left and the revision on the right](steady-head.mp4). Both profiles play at half speed, followed by Listen at normal speed. The head pitches slightly against the rise of the shoulders, delayed by two animation keys. This timing is an artistic estimate. Direct comparison with wildlife footage is pending.

At each detail level, vertical travel of the two eye landmarks fell from 32.735 to 18.588 mm over 400 Godot samples. The remaining motion keeps the head moving with the stride. The stance test measured 0.17 mm of planted sole slide. The throat attachment test found no detached tufts at LOD0 or LOD1. LOD2 omits those tufts.

To reproduce the comparison, run sample_throat.gd with an existing output directory followed by --paws on revision 1209597 and again on this revision in a separate directory. Pass those two directories in order to steady_head.py. It verifies the GLB edits, checks every sampled Listen transform and checks that Trot changes only the head and its two child ears.

### Light through the ear margins

[Compare field light without transmission on the left and with it on the right](ear-light.mp4). [Watch the three revised levels from LOD0 to LOD2](ear-light-levels.mp4). Trot is slowed to 1.8 seconds for inspection. Listen runs at normal speed.

With `--field-light`, the shader estimates thickness from the position around each ear ring and distance from the root. The moving surface normal controls how much light passes through. Coat color modulates the warm tint, which fades toward the thick attachment. This shares the leg shading pass and works with or without `--coat`. It is an artistic approximation that omits shadows cast by the opposite ear. The GLBs and studio lighting are unchanged.

Run `python3 assets/wild-dog/check_ear_light.py` to compare the two halves of the LOD0 recording. At each level we measured the share of pixels where the red minus blue difference increased by more than 12 out of 255. The peak was 4.6–5.0% during Trot and 2.8–3.3% during Listen. The frame-wide mean changed by less than 0.5 units between adjacent samples within each clip. This measures broad flashes and can miss local flicker. The ear mask uses the same columns tested by check_ear_coat.py. The light direction, energy and texture bindings are checked by check_plains.gd.

### Contact shadows behind the feet

[Compare the original preview above with the corrected preview below](ground-order.mp4). The preview now draws the ground and the contact shadows before the animal. This keeps a distant foot's shadow off nearer legs and preserves the color of the toes. The field scene already used this order. The model files are unchanged.

Append `--check-floor` to the turntable options including `--paw-shade` with a rendering display. Repeat with FAUNA_LOD set to 0, 1 and 2. At 16 poses per level, the test covers the shadows first with the background color and then with green. Pixels unchanged by both background colors identify opaque surfaces. It samples every fourth row and column and flags changes greater than 0.012 in the green channel. Across 48 Godot Web views, zero of 579,715 opaque samples exceeded the threshold, and all views showed shading on the ground. This check excludes partially transparent edges.

### Throat hair length and motion

[Compare LOD0](neckline.mp4) and [LOD1](neckline-lod1.mp4) during Trot and Listen. The original mesh is on the left in both clips. Long vertical hairs used to stand out against the sky and grass under the jaw. The tips now lie closer to the neck, with small variations across neighboring groups. Median root-to-tip length in the bind pose fell from 24.2 to 14.7 mm at LOD0 and from 24.6 to 15.2 mm at LOD1. Five LOD0 hairs retain their original reach because shorter tips disappeared beneath a fold. LOD2 has no separate throat tufts.

Run `python3 assets/wild-dog/groom_throat.py` from the repository root with NumPy and revision a8362fd available. This reproduces the edit from the previous meshes and compares the files byte for byte. The throat test above sampled 60 poses per behavior and found a skin intersection for every shaft in all 84,000 checks. It checks attachment to the torso or upper forelegs. It cannot establish that the tips are visible from every angle. Bones, clip timing, skin weights and triangle counts are unchanged.

### Coat along the spine

[Compare the earlier coat on the left with the new coat on the right](ridge.mp4). [Watch LOD0, LOD1 and LOD2 side by side](ridge-levels.mp4). The camera follows the back during Trot for 24 frames and looks toward the hip during Listen for 96 frames. The narrow dip behind the shoulder still looks smooth in extreme close-up.

With `--coat` the preview builds missing mip levels and requests anisotropic filtering. The color and normal maps each gained 11 smaller levels in the Godot Web capture. The raised fur layers lie closer together at the spine and become more transparent at shallow angles between shoulder and hip. The GLBs remain unchanged. Loading time and added texture memory have not been benchmarked.

Run `python3 assets/wild-dog/check_ridge.py` with FFmpeg and NumPy. In a fixed upper crop, the checker counts pixels brighter or darker than both vertical neighbors by more than 20 luminance steps. At LOD0 the mean count per frame fell from 87 to 27 during Trot and 451 to 91 during Listen. The number of pixels entering or leaving that set between successive frames also fell in both clips at all three levels. Contrast measured 32 pixels apart in the lower coat changed by less than 1%. These comparisons include camera motion, some background and video compression.

### Tail silhouette in side light

[Compare cd36329 on the left with the revised tail on the right](tail-rake.mp4). The camera follows the last joint for 24 frames of Trot, then orbits during 96 frames of Listen. [Inspect the revised LOD0, LOD1 and LOD2 from left to right](tail-rake-levels.mp4).

The upper tufts now lie closer to the shaft. Only the positions of 792 hair tips at LOD0 and 299 at LOD1 changed. Both GLBs retain the original roots, normals, colors, rig and motion. LOD2 has no modeled tufts. Its Godot coat layers sit closer together over the white tip with `--coat` enabled. Some straight strands remain visible along the lower fringe at close range.

Run `python3 brush_rake.py` in this directory with NumPy and cd36329 in Git history to reproduce the meshes in memory and check triangle orientation. The sample_tail.gd and check_tail.py procedure above confirmed that all 1,550 LOD0 and 590 LOD1 tufts intersect the shaft in all 120 sampled poses per level.

Run `python3 check_flag_light.py` with FFmpeg and NumPy on the LOD0 comparison. It counts pixels brighter than 175 gray levels and more than 24 levels above both vertical neighbors in the upper crop. The mean per frame fell from 792 to 431 in Trot and from 583 to 341 in Listen. This measures isolated highlights in the crop, which also includes background and body pixels.

### Crown and nape

[Compare the previous coat on the left with the new coat on the right](nape.mp4). The camera looks down between the ears during Trot, then follows the head around both sides during Listen. [Compare the revised coat at LOD0, LOD1 and LOD2 from left to right](nape-levels.mp4).

The Godot coat shader uses resting positions to fan short hairs from the crown down the neck. The inner layers share a tan base across the triangles that close the top of the head. This hides the radial streaks visible from above. The head and neck still meet along a visible line at close range. The change requires `--coat` and leaves the GLBs unchanged.

Run `python3 check_nape.py` here with NumPy and FFmpeg. The test checks both sides of the texture seams and all 411, 251 and 123 crown vertices at the three levels. No ear joints influence the affected triangles. The film check compares horizontal brightness differences three pixels apart in a fixed central crop across 24 Trot and 96 Listen frames.

### Short muzzle hairs and the upper face outline

[Watch LOD0](guard-grain.mp4) and [inspect the LOD2 outline](guard-grain-low.mp4) during Trot and Listen. The previous coat is on the left. On the right, short hairs fan outward above the nose. On LOD2 the shader also shortens the outer layers over the upper face to prevent a floating patch near the far eye. Enable `--coat` in the Godot preview. The mesh and skeleton are unchanged.

Run `python3 check_guard_grain.py guard-grain.mp4 guard-grain-low.mp4` from this folder with FFmpeg and NumPy. At Trot frame 6, the LOD2 background patch beside the far eye went from 10.78 to 0.31 gray levels of standard deviation. At the start of Listen the mean absolute difference in nose and eye controls stayed below two gray levels on all three meshes. The coarse bridge still has more contrast than LOD0 in this extreme close-up. These are checks of rendered pixels in specific poses.

### Hair direction above the paws

[Compare the earlier fur on the left with the revised coat on the right](wrist-flow.mp4) or [see LOD0 through LOD2 from left to right](wrist-flow-levels.mp4). The camera follows a front paw and a hind paw through Trot, then moves around both legs during Listen. The ground is heavily stretched at this magnification.

With `--coat`, the Godot preview now blends two three-dimensional patterns anchored in the bind pose. Hair follows the leg downward and turns forward over the toes. Both patterns use a fixed scale so a change in height cannot squeeze the strands into bands. This affects the shader only. The GLBs and ground clearance are unchanged.

Run `python3 check_wrist_flow.py` with NumPy and FFmpeg. The ratio of horizontal to vertical contrast in the front sample rose from 1.21 to 1.71 in Trot and from 1.46 to 3.00 in Listen at LOD0. The rear Listen ratio rose from 1.52 to 2.01. The rear Trot ratio was nearly unchanged (1.58 to 1.55). The leg tilts during that swing, so the test reports its ratio without assuming the hairs point vertically. Hind leg sample centers are manually tracked every six frames. This compares image direction only.

### Savanna ground in the field film

[Ground comparison](ground.mp4) shows the previous ground above the new ground. [Detail levels](ground-levels.mp4) shows LOD0, LOD1 and LOD2 from left to right. The studio preview keeps its plain floor.

Run `python3 savanna_soil.py` here with NumPy and FFmpeg to generate a repeatable 2048 px square tile covering 2.56 metres. In the field scene, bind savanna.png with mipmaps to `dirt` in habitat.gdshader and set `savanna_width` to 2.89 metres. The shader uses the field camera and travel uniforms for perspective and motion.

Run `python3 check_ground.py field.mp4` on the 1440 × 900 film at 24 fps. It tracks foreground detail four frames apart in the moving shot at 1.625 m/s. The predicted position should correlate better than either two-pixel horizontal offset. This measures image alignment, separate from the rig's stance test.

### Short fur inside the forelegs

[Compare the coat through Trot and Listen](inner-arm.mp4). Columns show LOD0 through LOD2. The upper row disables `inner_foreleg` and the lower row enables it. The first 48 frames show the stride from opposite sides. The remaining 96 follow the chest and elbows during Listen.

The Godot shader adds short hairs and irregular markings on the inner forelegs. It samples a volume in bind coordinates so the markings follow the elbow as it flexes. A gradual fade at the midline keeps the two sides separate. The underlying GLB textures are unchanged. Some horizontal bands remain visible on the underside of the torso.

Run the shoulder test above on fresh pose files. It compares the ratio of largest to smallest texture scale for the original UVs and the added marking coordinates, on triangles with mean inner foreleg weight above 0.5. Each number is the 95th percentile over 60 sampled poses. It measures the mapping of broad markings only. The final shader blends these with existing pigment and directional strands.

| Level | Triangles | Trot UVs to volume | Listen UVs to volume |
| --- | ---: | ---: | ---: |
| LOD0 | 281 | 4.91 to 3.42 | 3.07 to 1.37 |
| LOD1 | 134 | 5.15 to 3.05 | 3.68 to 1.38 |
| LOD2 | 40 | 4.24 to 2.51 | 3.42 to 1.38 |

### Belly coat through the stride

[Compare the underside during both clips](ventral.mp4). Columns show LOD0, LOD1 and LOD2. The upper row disables `ventral_coat` and the lower row enables it. The first 48 frames show two strides from below. The next 96 sweep between the forelegs and around both sides during Listen. These inspection cameras pass below ground level, so the backdrop and ground shadows can appear behind the feet.

The shader uses the same three-dimensional coordinates across the belly midline and the chest texture seam. Short hairs sweep toward the hips. Broad markings blend into the existing color map and fade near the limbs. The GLBs are unchanged. The folds near the inner hind legs still show some bands.

After generating poses with sample_throat.gd, run `python3 assets/wild-dog/check_shoulder.py -- "$poses" --ventral` from the repository root. For triangles whose average belly mask exceeds 0.5, the test compares the largest and smallest directional texture scales. The table shows the 95th percentile of that ratio over 60 Godot poses per clip. The volume columns measure the added marking coordinates before blending with the base color.

| Level | Triangles | Trot UV | Trot volume | Listen UV | Listen volume |
| --- | ---: | ---: | ---: | ---: | ---: |
| LOD0 | 296 | 5.16 | 2.52 | 4.25 | 1.35 |
| LOD1 | 118 | 5.02 | 2.17 | 4.29 | 1.35 |
| LOD2 | 63 | 5.34 | 2.04 | 4.29 | 1.36 |

### Fur across the rear leg folds

[Watch the underside through both motions](thighcoat.mp4). Columns show LOD0 through LOD2. The upper row shows the previous appearance and the lower row enables `thigh_coat`. The camera looks up from below the floor to expose the fold where the hind legs meet the belly. The first 48 frames show two Trot cycles from different sides. The next 96 follow Listen. The field film shows the normal viewing angle.

The Godot shader extends the belly coat over the inner thighs using positions from the bind pose. Short hairs follow the belly near the midline and turn down the legs at the sides. The markings retain some original color, with a softer pale patch on each thigh. This changes the appearance in the coated preview and leaves the GLB textures unchanged.

Generate fresh poses as for the brisket check. Run `python3 assets/wild-dog/check_shoulder.py -- "$poses" --thigh` with NumPy. For triangles with mean fold weight above 0.5, the test measures the ratio between the largest and smallest directional scales. Each value is the 95th percentile over 60 poses per clip. These results compare the original UVs and the added three-dimensional marking coordinates before blending.

| Level | Triangles | Trot UV | Trot volume | Listen UV | Listen volume |
| --- | ---: | ---: | ---: | ---: | ---: |
| LOD0 | 423 | 4.32 | 2.20 | 3.90 | 1.30 |
| LOD1 | 208 | 4.64 | 2.11 | 4.12 | 1.33 |
| LOD2 | 82 | 5.07 | 2.11 | 4.65 | 1.34 |
