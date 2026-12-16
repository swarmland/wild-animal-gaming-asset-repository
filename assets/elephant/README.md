# African savanna elephant

*Loxodonta africana* · metre scale · [species reference](https://animals.sandiegozoo.org/animals/elephant)

The Walk cycle covers 1.8 m in 1.6 s at 1.1250 m/s along +X. EarFan runs for 3.2 s. Both clips are in place. Timing is an animation choice.

## Preview

Run from the project root with Godot 4.7.2. Choose 0, 1 or 2 for FAUNA_LOD.

```sh
FAUNA_LOD=0 godot --path . --script res://assets/elephant/preview.gd
```

[Compare the previous lighting on the left and revised daylight on the right](daylight.mp4). The field camera follows the same animation on both sides. The new lighting uses a warm sun and a cooler directional light that casts a soft shadow under the torso. The field scene also projects diffuse shade between the shoulder and hip joints onto the ground. This approximation assumes a flat surface.

To reproduce the turntable, append `-- --field-light --sole-shade --perspective --dust` to the command above. The camera uses a horizontal field of view of about 22° and a distance of 2.55 frame widths. Omit `--perspective` for the original orthographic framing. The preview keeps its plain background and does not include the ground projection. The default studio lights are unchanged. The optional setup uses two shadow maps and has not been benchmarked on mobile hardware.

[Compare Walk and EarFan at LOD0, LOD1 and LOD2](lens-levels.mp4) from left to right at 30 fps. The field scene uses perspective and narrows the field of view during the portrait. The background remains a panorama. Foot shadows use a local approximation to the ground projection at each contact.

Run `godot --headless --path . --script res://assets/elephant/check_sole_shade.gd -- --perspective` to check the preview at all three levels. The peak sampled error was below 0.224 px at the sole rims at the project viewport size. The field renderer separately checked 168 planted contacts against its projected shadow mask with zero misses. The median correlation of foreground ground detail across 31 frame pairs was 0.960 in the full showcase.

[Watch the Godot turntable](turntable.mp4). The preview switches clips every four seconds and orbits the model. Use the embedded image setting in preview.gd for runtime loading. The default extraction path crashed in a standalone test.

The field camera now moves in during EarFan so you can inspect the ear roots, trunk and tusks in motion.

The preview now imports motion at the source rate of 120 Hz. The --check-stance test tracks rigid sole vertices initially within 5 mm of the floor through 273 points per stance on each foot. After adding travel, maximum longitudinal slide was below 0.152 mm across all LODs. A 30 Hz LOD0 control failed the same 0.25 mm test with 1.826 mm of slide. The test assumes a flat surface. The slow-motion clip shows one full stride at quarter speed.

[Watch the fixed-ground stride in slow motion](stride.mp4).

In the field recording, watch the shade directly underneath each foot as it lifts. Wildlife Naturalist samples each lower leg at two heights. The shade spreads and fades as the leg rises. This effect belongs to the game renderer and is separate from the standalone preview and GLBs. In Godot Web, the directional shadow overlapped all 168 sampled planted foot positions across both loops and all three detail levels.

[Watch the moving-ground field recording](field.mp4). Five additional tail joints carry the swing into a strand tuft. The ear roots now flex, and the trunk tip and toenails have modeled relief. The torso shifts during the stride and breathes at rest. The leg chains compensate for the torso offset to preserve the foot trajectories.

## Checks and limits

The GLBs now carry a subtle shading tint in COLOR_0. It combines short-range visibility from six poses per clip with shading near the soles. The tint stays fixed as the mesh bends, so transient shadows still need a light source. The Godot preview enables vertex color modulation on import. In the field recording, contact shadows use the lowest skinned sole samples. Across the three LODs, the shadow mask covered all 168 sampled planted positions within two mask pixels per axis.

The upper trunk now samples both sides of the hide separately. Its normal map follows the creases. The texture seam runs under the trunk. Across the three LODs, all 50 seam pairs have identical positions, normals, joint indices, skin weights and vertex colors. The bind-pose triangle positions match 9473846. Some stretching remains on the inside of the bend.

[Compare the earlier and current frontal views](trunk.jpg) from left to right.

The trunk tip has two recessed nostrils and opposed gripping edges. Ear margins taper and fold with distance from the attachment. Each clip was sampled at 121 poses per LOD in Godot. A Blender triangle overlap check found no tusk intersections with the trunk across those 726 poses.

The upper and lower eyelids use a Blink morph target in EarFan at all three detail levels. In Godot the sampled weight peaked above 0.99 at each level, returned to zero at both endpoints and stayed at zero during locomotion. Inspect the lid edges around 8 seconds in the field recording. Timing is an animation choice.

LOD0 / LOD1 / LOD2 contain 39,496 / 18,830 / 7,764 triangles. Every edge had two incident faces after welding coincident positions. UVs stayed inside the unit square and all UV triangles had nonzero area. The head, ears, nails and tail remain separate surfaces. Each GLB embeds base color, metallic-roughness and normal maps.

Godot 4.7.2 loaded each GLB with GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED. Both clips moved and matched local bone poses at the seam across 121 samples per clip per LOD. For each foot, 101 samples over the 68% stance interval measured at most 0.152 mm longitudinal drift after adding travel and 0.036 mm height change across the three LODs. Measurements use joint transforms on flat ground.

Check the ear fold and trunk attachment in frontal close-ups. The five-minute uneven-terrain test, complete gait coverage and separate GPU and skinning measurements remain open.

### Blink visibility

[Watch the eye close-up](eye.mp4) through one full EarFan cycle at LOD0. Each eye has a curved surface with a brown iris and a light-dependent reflection. The eyelids move over it during EarFan. The forehead and cheek share a continuous texture. All 18 rendered views across both eyes, three angles and three LODs showed the central iris before and after the blink and hid it at peak closure. Inspect the cheek texture and the bend above the tusks in close-up.

Use a rendering display for this test. It counts pixels in a mask of the central iris 150 ms before the peak, at 2.16 seconds and 260 ms afterward. It does not assess the full eyelid perimeter.

```sh
for level in 0 1 2; do
  FAUNA_LOD=$level godot --path . --resolution 1440x900 --script res://assets/elephant/preview.gd -- --check-blink || exit 1
done
```

The four legs now join the torso at the hips and shoulders. Blender found no intersections between nonadjacent triangles on that connected surface across 360 Godot poses (60 per behavior at each LOD). Separate parts such as the ears, nails and head are outside this check. The tusks now follow a smooth curve and use a separate ivory texture strip. Some skin folds still stretch along the back of the thigh.

The forehead and trunk now form one connected surface. Split texture vertices at the join have identical skin weights. Blender found no intersections between nonadjacent triangles on the joined head and trunk in 121 Godot poses per clip per LOD (726 poses). This check excludes the eyes, ears and body. The silent videos use the Godot 4.7.2 Web export rendered in headless Chrome.

### Fine creases in field light

[Compare 79b2808 on the left with the new shading on the right](creases.mp4). [Compare all three detail levels](creases-levels.mp4). The camera follows the head through 48 frames of Walk and 96 frames of EarFan at 30 fps. Watch the lighter skin between the eyes as the head turns.

Use `--field-light` in the Godot preview. The existing ear contact pass samples a shared 256 × 256 procedural height texture at two scales. A pair of samples along the projected sun direction shades the sides of shallow creases. The pattern follows the skin UVs and fades near the split between forehead and shaft and as the camera pulls back. The effect is cosmetic and only available in the Godot field lighting setup. The underlying GLBs are unchanged. The larger folds still look soft at high magnification.

Run `godot --headless --path . --script res://assets/elephant/check_ear_contact.gd` from the repository root. The test checks that the three materials share the same texture and that the vertices inside the two UV masks stay within the head and upper trunk bounds. It counted 1,194, 527 and 204 vertices respectively. This checks placement at vertices. Inspect the films for the appearance between them.

### Forehead and upper trunk

[Compare 6232220 on the left with the revised skin on the right](crown.mp4). [Watch LOD0 through LOD2 from left to right](crown-levels.mp4). Each film starts with 48 Walk frames and continues through 96 EarFan frames at 30 fps.

The old texture repeated the last row of the forehead too far down the trunk, leaving vertical streaks between the eyes. The center of the new chart blends into the trunk over about eight rows instead of 38. Both charts also have small interior UV offsets to break up symmetrical creases. The maps retain some repeated markings and look soft at close range. The mesh positions, normals, joint weights, texture coordinates along the split edges and animation tracks are unchanged.

Run `python3 assets/elephant/check_crown.py` from the repository root with NumPy, FFmpeg and commit 6232220 available. The test checks the GLB changes against the previous files. It counts 387, 177 and 61 shifted UVs, with no flipped triangles. Each level changes 5,159 base-color texels. Between columns 338 and 427, the mean absolute RGB change between neighboring rows in the first part of the blend increased from 0.57 to 3.46 on a 0–255 scale. This measures how much variation returns to the streaked area. It does not measure physical accuracy.

### Standing contact

Godot now retains constant animation tracks when loading the GLBs. Switching to rest from 16 stride phases with direct or blended playback returned all four foot joints to their rest positions within 1 mm at all three LODs. The field film adds directional light, a projected skinned shadow and lift-sensitive contact shading.

Walk feet roll during swing. The sampled planted soles cleared the floor by 0.842–0.886 mm. The Godot preview lifts each leg chain during blends as needed. Across all three LODs, sampled sole vertices stayed at least 0.09 mm above the floor when switching behaviors in either direction. Other players must supply their own floor correction.

Run this check from the project root in Godot 4.7.2. The test compares foot joint origins to the skeleton rest pose at nine points in the standing clip. It exits with a failure if any displacement reaches 1 mm. It also checks rigid sole vertices against the floor after each of 25 steps of 15 ms, starting from 16 phases in each direction. This covers a 360 ms blend on a level surface. It excludes partially weighted vertices and uneven terrain.

```sh
for level in 0 1 2; do
  FAUNA_LOD=$level godot --headless --path . --script res://assets/elephant/preview.gd -- --check-stance || exit 1
done
```

## Sources

Original meshes, skeleton, weights, animations and procedural surface maps by myxoh with Codex. The embedded color sheet and the layered habitat backdrop in the field recording were generated with OpenAI image generation for this project. The linked species page is an anatomy reference. All submitted assets are offered under the repository MIT license.

Both ears now taper toward rounded rims. At revision f37bbd0, nonadjacent triangles crossed within each ear in every sampled pose. After reshaping the edges, Blender found no such crossings in 1,440 checks across two ears, 120 Godot poses per clip, two clips and three LODs. Each separate ear mesh still intersected the skull at every sample, as intended at the attachment.

The lower ear margins now curl outward to clear the shoulder. At c481c29 one ear crossed the torso in 9 of 120 EarFan samples at LOD0. The revised meshes passed 3,456 checks at 120 Hz across Walk and EarFan, both ears and all three LODs. No sampled ear crossed the torso or itself. Both retained contact with the skull. The test excludes blends between clips.

### Trunk tip motion

[Compare the earlier Walk on the left with the delayed curl on the right](walk-curl.mp4) or [compare LOD0, LOD1 and LOD2 from left to right](walk-curl-levels.mp4). Each angle shows one 48-frame stride at 30 fps. Watch the tip just as the shaft reaches the front of its swing.

The last five joints bend in sequence, about 40 ms apart. The two higher joints counter the motion of the three below, letting the shaft advance while the tip hangs back. This is an artistic estimate. Compared with 5959057 at matching phases, the angle of the lowest quarter of the shaft in profile changed by up to 12.25 degrees, while the center of the lowest ring moved by at most 28 mm. Run `python3 assets/elephant/walk_curl.py` with NumPy and 5959057 in the local Git history to replay the five Walk rotation edits and subsequent socket, tail and tip revisions.

[Compare c9f005c on the left with the first 39-joint tip on the right](flex.mp4). Watch both loops at LOD0, LOD1 and LOD2 from the [side](flex-levels.mp4) and [front](flex-front.mp4).

The 39-joint rig adds trunk12 and trunk13 below trunk11. Blended skin weights let the lower trunk bend while both nostrils stay together on the terminal joint. The mesh triangle counts are unchanged. During Walk the angle between the last two sampled shaft segments in profile varies by 6.74° across the cycle, up from 0.05°. The tip sweeps about 310 mm laterally relative to the upper shaft. During EarFan the terminal joint reaches peak local flexion 0.275 s after the base, anticipating the swing of trunk11. These timings are artistic estimates.

The free shaft cleared the connected legs, torso and tusks in 1,728 loop samples and 3,072 transition samples. Minimum sampled height above the floor was about 137 mm. During Walk the tip can overlap a foot in side view. The nearest sampled lower-trunk vertex to a front foot triangle was 75.4 mm away at LOD0, 78.0 mm at LOD1 and 81.4 mm at LOD2. This separate test includes nail shells and all shape keys. Vertex distances do not establish continuous clearance between frames.

Run the ear clearance commands below first. Then run these from the repository root with the same pose directory and commits 545ec76, afb0ae9, 6d0f0a7 c9f005c and 5959057 available. The switches test samples 32 frames at 24 fps from 16 starting phases in each direction per detail level. It checks the free shaft against the torso, legs and tusks during the blend. The nail shell check covers Walk.

```sh
python3 assets/elephant/check_curl.py
godot --headless --path . --script assets/elephant/sample_ears.gd -- "$poses" --switches
blender --background --factory-startup --python-exit-code 1 --python assets/elephant/check_ears.py -- "$poses" --switches
godot --headless --path . --script assets/elephant/sample_chest.gd -- "$poses"
blender --background --factory-startup --python-exit-code 1 --python assets/elephant/check_tip_clearance.py -- "$poses"
```

### Lower trunk

[Compare the previous folds on the left with the new hide on the right](shaft.jpg). [Watch both versions in motion](folds.mp4). The first 4.8 seconds track the middle of the trunk. The second half follows the tip through the same Walk and EarFan loops. Each view pairs the previous draft on the left with the revision on the right.

Shorter crosswise creases and branching grooves interrupt the repeated rings. The three embedded images changed in this revision. Geometry, joint weights and animation data remain identical to 40db568. The two edges of the texture wrap share the same surface normals and skin weights.

Run `python3 assets/elephant/check_folds.py` with NumPy and FFmpeg. It compares 73, 41 and 17 pairs of seam vertices respectively and checks matching eight-texel strips in all three maps. On the unwrapped shaft, it subtracts each column’s mean brightness and divides the standard deviation of row averages by the standard deviation of the whole patch. Strong bands that run all the way around the shaft increase this ratio. It fell from 0.420 to 0.344 while overall contrast rose from 16.11 to 16.69 on the 8-bit scale. This is a texture diagnostic. It cannot establish whether the folds match real skin.

The earlier shaft revision added a continuous cylindrical hide texture and six repositioned joints. Peak extension between adjacent shaft ring centers during EarFan fell from 8.07% to 1.37% at LOD0, 7.51% to 0.92% at LOD1 and 7.15% to 0.71% at LOD2 compared with b9f110c. Across 1,728 Godot samples at 120 Hz, the joined head and trunk had no self-intersections between nonadjacent triangles and the free shaft cleared both tusks. The loop test excludes transitions. The switches test covers them separately.

The checker below measures changes against each segment’s rest length. It tests tusk contact on triangles that extend below 1.72 m in the rest mesh so the sockets can overlap the skull.

### Recheck ear clearance

Run from the repository root with Godot 4.7.2 and Blender 5.2. The first command creates a temporary directory for the poses. The Blender script checks the GLB hash before applying the exported transforms. It assumes this export's mesh layout and separate ear components.

```sh
poses=$(mktemp -d)
godot --headless --path . --script assets/elephant/sample_ears.gd -- "$poses"
blender --background --factory-startup --python-exit-code 1 --python assets/elephant/check_ears.py -- "$poses"
blender --background --factory-startup --python-exit-code 1 --python assets/elephant/check_tail.py -- "$poses"
```

[Watch a complete ear fan](fan.mp4) or [compare the old rims on the left with the new ones on the right](rims.jpg).

Each elephant ear now has a separate joint for the outer edge. Its motion trails the root as the ear opens and folds. In 121 samples per clip at each LOD, both edges rotated more than 18° from their starting orientations in EarFan and more than 5° in Walk. The Godot --check-stance test checks the weights, motion and loop endpoints. See the frontal view near 9 seconds in the field recording.

## Ten-instance playback

The native Metal measurements below predate the connected trunk and vertex shading. Web captures cannot verify native Metal performance.

Godot 4.7.2 Mobile on Metal, Apple M5 Pro, 1920 × 1080. Ten independently animated instances shared the mesh and textures. Each lighting pass used 30 warm-up frames and 60 measured frames with VSync disabled. The final draw count was 10 in each pass. Animation time covers CPU calls to advance all ten players. The GPU counter returned zero and is unavailable. These are frame intervals under ambient and directional light. HDRI and isolated skinning measurements remain open.

| LOD | Lighting | Median frame ms | P95 frame ms | Median animation ms |
| --- | --- | ---: | ---: | ---: |
| 0 | Soft | 8.308 | 13.417 | 0.113 |
| 0 | Harsh | 8.32 | 8.712 | 0.107 |
| 1 | Soft | 8.328 | 8.635 | 0.11 |
| 1 | Harsh | 8.298 | 8.685 | 0.11 |
| 2 | Soft | 8.326 | 8.739 | 0.108 |
| 2 | Harsh | 8.38 | 9.295 | 0.112 |

### Ground contact in the recordings

The elephant’s planted feet cast a tighter shadow than its raised trunk and torso. In the field and stride videos, the renderer varies shadow softness with height. Across both loops at all three detail levels, the sharp portion of the shadow covered all 168 sampled planted foot positions within two mask pixels per axis. That lighting pass affected the demo renderer and footage only.

### Lower leg detail and contact lighting

[Compare the earlier light on the left with the new light on the right](footlight.mp4)
or [see LOD0 through LOD2 from left to right](footlight-levels.mp4).
The first 72 frames follow a front foot in Walk. The camera then circles
a rear foot during EarFan. Both halves keep the same projected sole shadows.

With `--field-light`, the contact material uses two projections of the skin
height field to break up the stretched lines around the ankle. The grain and
dust tint use mesh rest coordinates so they follow the foot. Nail plates
receive less grain. Shading at the bottom of the foot fades as it lifts above
the preview floor at world Y = 0. This approximates ground contact on flat
terrain. Set `foot_gain` to zero on the contact pass to disable it. The GLB
alone retains the baked textures.

Run `godot --headless --path . --script res://assets/elephant/check_ear_contact.gd`.
The test reads back the rest positions, checks the first joint slot of each
vertex inside the leg mask and verifies the nail region lies on the feet.

| Detail | Each front leg | Each rear leg | Nail vertices across all feet |
| --- | ---: | ---: | ---: |
| LOD0 | 1370 | 1129 | 2156 |
| LOD1 | 705 | 582 | 1120 |
| LOD2 | 309 | 257 | 560 |

With NumPy and FFmpeg installed, run
`python3 assets/elephant/check_footlight.py` on the paired recording.
In four planted frames the shaded heel was 25 grayscale levels darker
than in the earlier pass. At frame 60, during lift, the difference was 15.
The test samples a strip on the heel at two heights in this camera setup.
It checks the visible change in shading, not physical light intensity.

### Projected sole shadows

Run the preview with `--field-light --sole-shade` after the Godot argument separator `--`. This optional contact pass fits an ellipse to each sole's lowest ring and projects it onto flat ground at Y = 0 in either camera mode. As a foot rolls, the shader fades the raised side while keeping the planted edge dark. The field renderer also casts a separate directional shadow. The GLBs are unchanged.

[Compare the old shadow on the left with the new one on the right](sole-shade.mp4) during Walk and EarFan. [Compare LOD 0, 1 and 2 from left to right](sole-shade-levels.mp4).

Run `godot --headless --path . --script res://assets/elephant/check_sole_shade.gd` from the repository root. At 120 Hz across both loops, the test compared 156,672 ring samples against the projected foot bones as the camera orbited. Peak error before rasterization was under 0.001 pixel in position and 0.0001 mm in height. These measurements check the projection math. They do not measure the visual accuracy of the shadow softness.

## Foot loading and nails

[Compare the original on the left with the revision on the right](feet.jpg). [Watch a full stride at quarter speed](stride.mp4).

Walk now shifts the ankle bulge from the outside to the inside of each foot. EarFan holds an even load. Eight morph targets leave vertices at or below 145 mm unchanged in bind space. All 14 nail plates intersect the rigid pads at each detail level. Godot checked 201 Walk and 33 EarFan loading samples per foot per LOD. The timing and amount of bulge are artistic estimates.

The direction of load transfer follows [Foot pressure distributions during walking in African elephants](https://pmc.ncbi.nlm.nih.gov/articles/PMC5098964/). The study measured pressure. The skin displacement is an animation choice. The stance test above checks the outer and inner animation weights during loading, release, swing and standing. Each lower leg uses a cylindrical skin patch with a cut at the heel. Check the heel seam and the faceted edges of the nails at close range, especially on LOD2.

### Outer lid and cheek

[Compare the original lighting on the left with the new blend on the right](lidjoin.mp4)
or [watch the three detail levels in order](lidjoin-levels.mp4).
The first 48 frames follow one eye through Walk and the next 96 follow
the other eye through EarFan. The lid edge is still visible at some angles.

The lid and cheek have separate texture coordinates. With `--field-light`
the contact shader projects a small portion of the cheek texture across
both surfaces. The projection follows the head, narrows near the moving
margin and excludes the cornea and lashes. Set `rim_gain` to zero on the
contact material to disable the blend. This leaves the GLBs unchanged.

From this folder run `python3 check_lidjoin.py` with NumPy and FFmpeg.
For the paired LOD0 clip the test measures the largest two-pixel vertical
brightness change in each of 160 columns above and below the eye.
The table averages the median of those columns over each clip. The last
column shows the largest frame-average absolute difference inside the
central 64 × 64 square. All values are on a 0–255 grayscale scale.

| Clip | Upper band before → after | Lower band before → after | Peak center change |
| --- | ---: | ---: | ---: |
| Walk | 11.73 → 6.08 | 7.68 → 5.16 | 0.41 |
| EarFan | 19.83 → 7.43 | 15.58 → 6.10 | 0.93 |

The same measurements on matching LOD1 and LOD2 pairs decreased in both
bands in both clips. These fixed bands include natural folds, so the
numbers measure local contrast and cannot establish that a seam is gone.
The separate geometry check below tests the lids against the corneas.

### Eyelid shading

[Watch the previous eye on the left and the revision on the right](lid-shading.mp4). The lid now picks up the shading direction of the surrounding skin near the brow and cheek. This reduces the bright rim as the camera moves. The corners still look angular in close-up.

Compared with 545ec76, only vertex colors, normals and Blink normal deltas on the front lid panels changed. The positions and animation tracks are identical. The Blender check below samples 101 closure weights per level and tests both front lid panels against the front of each cornea. It found no intersections in the 303 poses.

### Eyelid travel and hair

[Compare the earlier open eye on the left with the new fit on the right](corners.jpg). In ed4d804, the margins disappeared into the cheek before they met. The opening now narrows sooner, the fold follows the eye surface farther and the corners have a softer highlight. At 37 mm either side of center, the vertical separation of the open margins fell from 9.29–11.20 mm to less than 0.11 mm across both eyes and all three LODs. These are measurements on the model. The check interpolates the free edges in each eye’s local plane and does not measure the entire perimeter.

[Compare the earlier blink on the left with this revision on the right](blink.jpg). [Watch the three levels of detail side by side](lids.mp4).

At full closure the lower lid rises 22.54 mm at the center and the upper lid descends 14.70 mm in model space. All 18 Godot views at 1440 × 900 showed the central iris before and after the blink and zero exposed mask pixels at peak closure. All 208 LOD0 and 76 LOD1 eyelid hairs intersected lid skin at 21 sampled closure weights. LOD2 retains the blink without individual hairs.

The [Elephant Medicine ophthalmology overview](https://www.elephantmedicine.info/ophthalmology) describes greater movement of the lower lid and hair growing from the eyelid skin. The displacement values and hair lengths are animation choices. The upper fold still looks angular in extreme close-up.

Run `blender --background --factory-startup --python-exit-code 1 --python check_lids.py` from this directory. The check uses the UV layout and triangle order of these exports. It tests geometric contact with the lids and does not check hair-to-hair intersections.

### Trunk tip motion

The two rounded edges of the trunk tip draw together during EarFan and flex lightly in Walk. At LOD0 their spacing changes from 154 mm to 100 mm over the Probe shape. Both nasal passages stayed open in 21 sampled shapes per LOD. Godot and Blender clearance checks included the animated tip in 1,728 poses. Timing and range are artistic estimates.

[Compare the previous and current tip](probe.jpg) from left to right. [Watch both loops](probe.mp4) or [compare the three levels of detail](probe-levels.mp4). The camera follows the final trunk joint. The 4.8-second clip shows Walk for 1.6 seconds, then EarFan for 3.2 seconds.

The shaft centers stay fixed under the Probe deformation. The tip curls without closing completely. [Watch the septum during gripping](septum.mp4). This earlier comparison shows the geometry change that rounded the ridge between the two passages. The dark streak in that recording came from the old texture layout.

[Compare the previous texture on the left with the revised one on the right](pad.mp4). The six center vertices now span 140 texels on a dedicated disk instead of 4.29 on the shaft projection. Each nostril has its own set of nested ellipses. These carry the skin grain over the edge and into the opening. Texture coordinates and three embedded images changed from b8474d6. All geometry and motion streams match that revision byte for byte. The coarse silhouette still shows corners in extreme close-ups.

Run `python3 assets/elephant/check_pad.py` from the repository root with NumPy and FFmpeg. The checker measures chart area, triangle orientation and the gap to surrounding UVs. It compares both sides of the join at 40, 28 and 20 rim vertices respectively. Bilinear samples of the base level differed by at most 0.91 of 255 in the color map and matched in both the roughness and normal maps. This test does not measure lower mip levels or lighting differences across the join.

[Watch Walk and EarFan with the previous rim on the left and the longer gripping lobes on the right](lobes.mp4). [Compare LOD0, LOD1 and LOD2 from left to right](lobe-levels.mp4). The camera follows the final joint from one side through a view into the nostrils to the other side.

The longer lobe extends by up to 26 mm and the shorter by up to 15 mm. The change tapers into the shaft and leaves the central saddle in place. Both the rest and Probe normals follow the revised surface. Run `python3 assets/elephant/shape_lobes.py` from the repository root to verify the edit against 68d5553. The proportions are artistic estimates pending comparison with wildlife footage. The coarse rim remains angular in close-up. The edge landmarks below are the lowest vertices on each side and vary with tessellation.

The tip checker compares the normals of adjacent triangles along the five shared center edges at 21 grip weights. It reports the largest angle across any of those edges. A smaller angle means a less abrupt turn. The angles describe this mesh and are not measured from a live elephant.

| Detail | Previous peak | Revised peak | Rest → full grip |
| --- | ---: | ---: | ---: |
| LOD0 | 102.3° | 17.4° | 163.6 → 106.8 mm |
| LOD1 | 102.4° | 24.1° | 152.9 → 99.9 mm |
| LOD2 | 102.5° | 31.2° | 178.8 → 117.7 mm |

Run `blender --background --factory-startup --python-exit-code 1 --python assets/elephant/check_tip.py` from the repository root. At each shape weight, the checker tests nonadjacent triangle intersections, winding and spacing between the two lowest edge landmarks. It casts 12 parallel rays around a 6 mm radius circle at each nostril to check clearance inside the recess. The ear clearance test above also records the Probe weight from Godot for every joint sample. Regenerate the pose files before running it.

### Tail motion

[Compare a1def85 on the left with the delayed bend on the right](swing.mp4) or [watch all three levels from highest to lowest detail](swing-levels.mp4). Watch the brush trail the shaft during Walk and swing back after the lift in EarFan. At LOD0, fore-and-aft travel of the mean strand tip relative to the upper ring increased from 11.2 to 15.7 cm during Walk and from 24.6 to 29.4 cm during EarFan. These are animation measurements. Comparison with wildlife footage remains outstanding.

To reproduce the additional checks from the repository root, run the regular ear sampling first and use the same pose directory. The second pass records all blend weights. In 1,728 samples the free tail triangles below 1.89 m in bind space, including the tuft, did not intersect the rear body or legs. The intentionally embedded root and transitions between clips are outside this test.

```sh
python3 assets/elephant/tail_swing.py
godot --headless --path . --script assets/elephant/sample_ears.gd -- "$poses" --tail
blender --background --factory-startup --python-exit-code 1 --python assets/elephant/check_tail.py -- --tail "$poses"
```

#### Earlier tail studies

[Compare the earlier tail on the left with the revision on the right](tail.jpg), [watch the tail through Walk and EarFan](tail.mp4) or [compare LOD0 through LOD2 from left to right](tail-levels.mp4).

A fifth joint below the tail root lets the brush follow a brief flick during EarFan. Individual strands start at different heights and vary in curvature. At LOD0 the mean strand tip moved laterally through 20.7 cm in Walk and 25.3 cm in EarFan relative to the upper ring, previously 17.2 cm and 18.0 cm.

The tail check above uses the same 120 Hz poses as the ear check. At all 1,728 samples across the three meshes, the nearest surface test placed each strand’s root center inside the shaft. Peak extension between neighboring ring centers fell from 1.85% to 1.31% across the set. This checks attachment and deformation. It does not test collisions between individual hairs.

### Cheek contour

[Compare c031e7a on the left with the current model on the right](cheeks.mp4) or [watch all three detail levels from left to right](cheeks-levels.mp4). The camera follows the right and left sides of the head in Walk and EarFan. The lower cheek extends up to 80 mm farther down and 44 mm farther out over each socket. The socket normals turn towards the cheek near the join. The surfaces still overlap, and the contact line can look angular in profile, particularly at LOD2.

Run `python3 check_cheeks.py` with NumPy and commit c031e7a in the local Git history. The check compares all three meshes, verifies that the original UV seams remain welded and tests that no changed face reversed. The revised triangle areas range from 92% to 130% of the originals after rounding. Only positions and normals changed. The same ear clearance tests below covered 1,728 loop poses and the free trunk check covered 3,072 transition poses.

### Moving shade on the tusks

[Compare the earlier field light on the left with the new contact shading on the right](ivory.mp4) or [compare LOD0 through LOD2](ivory-levels.mp4). The camera moves around both sockets during 48 frames of Walk and 96 frames of EarFan at 30 fps.

With `--field-light`, the existing ear contact pass also shades the skin around each tusk socket. Three tapered sections follow the trunk. The inner side of the ivory darkens as the trunk approaches and brightens as it swings away. This estimates how much ambient light the trunk blocks. The GLBs, lighting outside Godot and animation tracks are unchanged. The socket still has a visible raised edge at close range.

Run `godot --headless --path . --script res://assets/elephant/check_ear_contact.gd` from the repository root. At rest the check brackets each of three shaft heights with vertices on opposite sides. It interpolates the skinned vertices to estimate a midpoint at each height through 192 Walk and 384 EarFan poses per level. Peak distances from the shading centers were 2.00, 1.32 and 4.34 mm or less at LOD0, LOD1 and LOD2 respectively. This checks three tracked points. It does not verify the shape of the upper bend or the accuracy of the simulated light.

### Tusk sockets and wear

[Compare the old sockets on the left with the revised ones on the right](tusks.jpg). [Watch Walk and EarFan](tusks.mp4) or [compare all three levels of detail](tusks-levels.mp4).

The skin rolls inward at the base of each tusk. Both roots extend into the head to conceal the closing faces. The two curves and worn tips differ slightly. These are modeling choices. The tusks are still separate rigid surfaces that overlap the cheek.

The ear and trunk checker above also checks the sockets in 192 Walk and 384 EarFan poses per level. The smallest signed distances from root ring vertices to the nearest head surface were 185.7, 184.0 and 179.4 mm inward. The test uses the nearest triangle normal to identify the inside. Both tusks intersected the head and stayed clear of the free trunk in every sample.

The ivory now has a continuous cylindrical texture with a cut on the inner face. For midsection triangles entirely between 2.15 and 2.68 m on the rest X axis, the 95th percentile ratio of greatest to least texture scale changed from 4.15 to 1.70, 4.89 to 1.71 and 4.46 to 1.89 compared with 55e39f6. The triangle sets differ because the profile changed. The checker measures the current export.

### Ground motion in the field demo

[Watch the orbit test](orbit.mp4) or [see the wider field shot](field.mp4). The orbit cuts directly to the second behavior at three seconds.

The field demo keeps overlapping patches of soil fixed in ground coordinates. The earlier camera blended between two perpendicular textures, causing stones to fade or shift during a turn. In the orbit movie the minimum foreground detail correlations for travel and rest changed from 0.527 and 0.597 in 28f9000 to 0.842 and 0.839 here. The new medians are 0.909 and 0.896. The recordings also differ in lighting and model revisions.

Run `python3 assets/elephant/check_orbit.py` from the repository root with NumPy and FFmpeg. It compares 43 frame pairs per behavior, five frames apart at 30 fps, using the known camera path and travel speed. It tracks luminance detail in a foreground strip after projecting the same ground points into the later frame. Higher correlation means closer agreement. The test requires every sampled pair to exceed 0.75. It does not measure joint motion.

### Distant landscape during camera turns

[Watch the corrected orbit](orbit.mp4). The distant landscape used to slide in the opposite direction from the far ground. The field camera now samples the backdrop at a horizontal offset of −1.8 times yaw in turns. Each texture period spans 0.9 UV units, so the landscape repeats twice in a full turn. The backdrop is flat. Nearby branches and distant hills still move together. This change affects the field recordings and Wildlife Naturalist. The standalone turntable has a plain background and the GLBs are unchanged.

Run `python3 assets/elephant/check_horizon.py` from the repository root with NumPy and FFmpeg. It tracks horizontal image detail in two strips outside the animal, comparing frames two apart and excluding slow turns below 0.024 radians per pair. In the earlier full showcase orbit, 0 of 50 pairs moved in the expected direction. In this asset’s encoded orbit all 50 did. The larger of the two 95th-percentile position errors was 0.54 pixels. This measures backdrop motion separately from the soil test.

A separate side-view check on the 24 fps Wildlife Naturalist showcase gave a median change from 0.914 to 0.922 over 31 pairs four frames apart. That check uses a narrower detail filter. Fine textures can still soften at shallow angles. The ground is flat, the distant habitat is a backdrop and the GLBs are unchanged.

### Trunk sweep and delayed curl

[Watch the front and side views together](reach.mp4) or [compare the old and new poses](reach.jpg). Each pair of columns shows 7707ae5 followed by the revised motion. The fixed cameras show in-place clips with a cut after 48 frames of Walk, followed by 96 frames of EarFan. Use [the field scene](field.mp4) for moving ground.

[Compare the frontal sweep](sweep-levels.mp4) and [side view](reach-levels.mp4) at LOD0, LOD1 and LOD2 from left to right. These earlier clips show the original 12 trunk joints bending in sequence. The tip also moves laterally during Walk. The timing and range are artistic choices.

| Measure | Earlier motion | Revised motion |
| --- | ---: | ---: |
| Walk tip travel across the body relative to the upper shaft | 1.7 cm | 32.1 cm |
| Earlier EarFan delay between peak local flexion at trunk0 and trunk11 | 0.00 s | 0.60 s |
| Peak shaft extension at LOD0 | 1.37% | 1.20% |
| Peak shaft extension at LOD1 | 0.92% | 0.83% |
| Peak shaft extension at LOD2 | 0.71% | 0.65% |

Run sample_ears.gd and check_ears.py as above. Travel measures the range of the difference in lateral position between the lowest and highest shaft ring centers. Extension uses the distance between neighboring centers compared with the bind pose. All 1,728 sampled poses passed the existing shaft, ear, head and tusk clearance checks with Probe active.

## Eye reflections in Godot

[Compare the original sky band on the left with the softer reflection on the right](curved-sky.mp4). [Watch all three mesh levels from left to right](curved-sky-levels.mp4). The field shader now varies sky brightness with viewing angle, softens the upper lid shadow over the iris and keeps the small sun reflection separate. The shadow is an estimate in iris coordinates and cannot track the moving lid exactly. The GLBs are unchanged.

Set `curved_sky` to false to reproduce the previous reflection. With both settings we captured one Walk cycle and one EarFan cycle. At LOD0 the median peak luminance drop across five rows near the pupil center fell from 16.2 to 3.8 during Walk and from 15.3 to 7.6 during EarFan. The EarFan highlight peaked at 225 out of 255 in both views. Run `python3 check_curved_sky.py` here with NumPy and FFmpeg to check the paired recording.

Separate lossless captures used the six eye angles and two EarFan times below at each detail level. The 18 open views changed by more than 8 out of 255 in at least one channel at 9,543 to 14,351 pixels each. The 18 closed views had zero pixels over that threshold. To check a capture folder, pass it to the script. Supply 0000.png through 0023.png in two groups of twelve, first disabled and then enabled, alternating open and closed views in each group.

### Earlier iris and socket lighting

[Compare the previous lighting on the left with the revision on the right](amber.mp4)
or [see LOD0 through LOD2 from left to right](amber-levels.mp4).
The camera tracks one eye through 48 frames of Walk and the other
through 96 frames of EarFan. The crease pattern fades across the outer
lid and cheek. The edge of the modeled lid remains visible at some angles.

The field preview now chains the eye material before the ear and skin passes.
With `--field-light`, it uses a two-color horizon. Wildlife Naturalist uses
its plains image instead. Both use the direction of the field light for
the small sun reflection and add warm light across the lower brown iris.
The reflected sky is an approximation. These effects require Godot and
do not change the GLBs.

With `curved_sky` disabled, isolate the earlier reflection by setting `amber_gain` to zero or one on the cornea
material while keeping `socket_gain` fixed on the contact material.
The moving comparison switches both together. The separate open and
closed test switches only `amber_gain`. It uses three camera angles
per eye at 0.53 and 2.16 seconds into EarFan and counts pixels whose
largest absolute channel difference exceeds 8 out of 255. In 1440 × 900
lossless Godot captures, the 18 open views each had 6,028 to 8,521 changed
pixels. All 18 closed views had zero above that threshold. This tests the
endpoints of the blink and does not establish clearance at every angle.

### Earlier sky reflection

[Compare the earlier sky reflection on the left with the revised one on the right](sky.mp4). Both views follow the same eye through a blink for 72 frames at 30 fps. The camera moves around the head. The brighter patch of sky stays fixed in world space and the reflected horizon fades into the pupil. The habitat image controls how much sky shows through. This approximates distant light and cannot reflect moving objects.

The optional shader defaults to `sky_strength = 1.0`. Set it to zero to reproduce the earlier reflection. The GLB is unchanged. For the visibility check, compare matching 1440 × 900 Godot frames with the two settings at three angles per eye and three detail levels. Count pixels where any RGB channel differs by more than 8 on a 0–255 scale. The test checks fully open and closed poses. It does not measure every intermediate lid position.

[Compare three views from the previous lid geometry](reflections.jpg) with the original material on the left and a second pass on the right. [Watch the blink](lids.mp4) at LOD0, LOD1 and LOD2 from left to right. The field footage uses Wildlife Naturalist’s plains image as a rough reflection of the surroundings. The shader follows the eye surface as the head and camera move. It cannot reflect nearby moving objects.

The GLBs and the default preview work independently of this effect. To try it in a Godot scene, pass a mipmapped landscape texture with sky in its upper half and a material instance unique to this animal. This uses the material’s next pass and adds a transparent draw of the mesh. Disable it for distant shots if fill rate is a concern.

```gdscript
func add_eye_reflection(material: BaseMaterial3D, landscape: Texture2D):
    var sheen := ShaderMaterial.new()
    sheen.shader = preload("res://assets/elephant/cornea.gdshader")
    sheen.set_shader_parameter("habitat", landscape)
    sheen.set_shader_parameter("atlas_size", Vector2(1536, 1024))
    sheen.set_shader_parameter("iris", Vector2(122, 74))
    sheen.set_shader_parameter("radius", 46.0)
    sheen.set_shader_parameter("forest", false)
    sheen.next_pass = material.next_pass
    material.next_pass = sheen
```

## Heel seams and wear

[Compare the previous maps on the left with the new maps on the right](heels.jpg). [Watch the four feet in motion](heel-levels.mp4) with LOD0, LOD1 and LOD2 from left to right. The camera follows each foot through one Walk cycle. The nails still have faceted edges in close-up.

The lower legs now use continuous grain around the heel, with more dust near the sole and finer wear on the nails. Across 397 sampled rows, peak filtered differences at the heel dropped from 24 to 0 for color, 9 to 0.5 for roughness and 25.83 to 0.5 for normals on a 0–255 scale. The map-only revision 7135671 preserved accessor data from 32e569d. The later nail revision changes the geometry.

Run `python3 check_heel.py` in this folder with NumPy and FFmpeg. For texture-only comparisons, optionally pass a directory containing three GLBs with identical geometry and animation to compare their accessor data and map values. The test interpolates adjacent texels at both edges of the heel cut on the base maps. It measures differences in the encoded RGB channels before lighting and mipmapping.


## Nail shape and attachment

[Compare the previous nails on the left with the new ones on the right](nails.mp4). [Watch LOD0, LOD1 and LOD2 from left to right](nail-levels.mp4). The first two shots follow a front and rear foot during Walk. The final shot circles the front nails during EarFan. At this magnification, the lowest detail level still has visible facets.

All 14 nails now follow the curve of the foot with a rounded crown, flatter lower edge and shaded rim. At each LOD the nail shells intersect their own rigid pads, clear neighboring nails and have no detected self-intersections between nonadjacent faces. Walk sole slide stayed below 0.152 mm in the Godot stance check.

The contours use 22, 16 and 10 samples per ring at LOD0, LOD1 and LOD2. Compared with 7135671 this adds 2,912, 1,120 and 280 triangles respectively. Earlier performance figures predate the geometry change.

Run `blender --background --factory-startup --python-exit-code 1 --python check_nails.py` in this directory. The check identifies each closed shell by the exported triangle order and UV patch. It verifies the foot joint shared by each plate and its contact surface, checks a central ray for visible relief and tests the loading shapes at 17 blends. The ray does not measure the full perimeter.

### Tail and rump texture check

[Before and after](tail-skin.mp4) shows the old mapping on the left and the revised mapping on the right. [All three detail levels](tail-levels.mp4) run from highest to lowest detail, left to right. Each clip covers Walk followed by EarFan. Separate texture regions keep the dark gap in the profile image off the rump and give the shaft a continuous wrap.

Run `python3 check_tail_skin.py` in this directory with NumPy and FFmpeg. It pairs coincident vertices across both cuts and samples the embedded maps with bilinear filtering. At the shaft cut all sampled values match. At the rump boundary the largest differences in encoded color, roughness and normal channels are 14.34, 19.71 and 41.12 or less on a 0–255 scale. These bounds catch regressions at vertices. They do not guarantee identical shading along entire edges or at lower mip levels.

### Ear and cheek contact shadows

[Compare contact shadows off on the left and on at the right](ear-contact.mp4). [Watch all three levels from left to right](ear-contact-levels.mp4). The first 48 frames show Walk from the near side. The next 96 show EarFan from the opposite side. Backlighting stays enabled in both halves.

The second pass in `--field-light` estimates how much light the head and ears block near the attachment. A sphere follows the head and two short capsules follow the inside of the ears. Their ends blend the head and ear transforms, keeping the same points in bind space when switching detail. The effect is a soft approximation. It does not trace the actual folds or change the standalone GLBs. After animating the rig, call `ear_light.gd`’s `follow(layer, rig)` once per frame.

Run `godot --headless --path . --script res://assets/elephant/check_ear_contact.gd` from the repository root. For each capsule endpoint the test picks the nearest ear vertex at rest. It compares each vertex’s skinned position against moving that same vertex with the ear bone alone or with the blend. Maximum error across the four vertices, in millimetres, follows.

| Detail | Walk rigid → blended | EarFan rigid → blended |
| --- | ---: | ---: |
| LOD0 | 11.53 → 5.31 | 38.32 → 17.80 |
| LOD1 | 14.48 → 4.42 | 48.13 → 14.67 |
| LOD2 | 13.54 → 1.49 | 44.98 → 4.91 |

The test samples 192 Walk poses and 384 EarFan poses per level. The capsule endpoints can be up to 96.3 mm from the sampled vertices, including the initial offset on the coarser mesh. These measurements check motion and placement. They do not measure illumination accuracy.

### Ear folds and texture detail

[Compare ear backlighting off and on](backlight.mp4) or [watch all three mesh levels](backlight-levels.mp4). Walk shows the backlit rim. EarFan shows the other side in direct light, where the effect almost disappears.

The first of two extra material passes in the Godot preview with `--field-light` estimates thickness from 37 cross sections of the LOD0 ear and uses the animated normals and skin color to tint the thinner parts when lit from behind. The GLBs work independently. If you move the sun in another scene, update the shader’s `to_sun` direction and `strength` with the light.

Run `python3 check_ear_uv.py` with NumPy to compare the lookup against paired vertices on both ears at rest. Across the three levels, median absolute error stays below 1 mm, but individual errors reach 26.5 mm. These numbers measure agreement with the modeled shell. The tissue color and attenuation are artistic estimates.


[Compare 7efdc96 on the left with the revised ears on the right](ear-skin.mp4). [Watch all three levels from left to right](ear-levels.mp4). The camera moves behind the near ear during Walk, then shows the opposite ear during EarFan. The upper and outer folds have different contours on each side. Fine branching and skin mottling are procedural. The back edge can still appear angular at the lowest detail level.

Run `python3 check_ear_uv.py` here with NumPy. For each ear triangle whose center is below 2.06 m in the bind pose, the script measures the lowest color texture density across all directions on that triangle. The median increased from 58.0–58.5 to 89.4–93.2 texels per meter across the six ears. This measures texture coverage before filtering. The test also checks that other surfaces stay outside the two reserved regions.

The ear clearance test above passed at 192 Walk and 384 EarFan poses per level. Each ear remained attached to the head and clear of the torso. No nonadjacent faces of the same ear intersected in those samples. The animation tracks match 7efdc96.

## Lighting in the recordings

[Compare the previous field lighting on the left and the new lighting on the right](lighting.mp4). Both views use the same geometry and animation. The [studio turntable](turntable.mp4) uses the revised preview script. Both setups use Reinhardt tone mapping and a weak diffuse light from below. The studio has neutral lights and the field uses a warmer sun. These are renderer settings. The GLBs are unchanged.

For the field comparison, Godot 4.7.2 Web rendered six moving and six resting views per detail level. A matching magenta background pass isolated the animal, excluding a narrow border. Across 14,897,291 sampled pixels in 36 lossless frames, the number with at least one RGB channel at 255 fell from 481,883 to zero. Pixels with luma below 8 on a 0–255 scale changed from 1,604 to 1,378. These counts apply to the sampled field views before video compression. They do not measure the studio turntable or every frame in the film.

## Starting and stopping

[Compare the former blend on the left with the revised steps on the right](steps.mp4). The field camera shows a stop at 1.2 seconds and a restart at 3.73 seconds. The upper body still blends over 0.36 seconds. The legs change gait over 1.248 seconds. Each swing has a separate window, with the foot anchored relative to the moving ground between swings. The script solves the two leg segments in the sagittal plane. It assumes these rigs’ equal segment lengths and a flat floor.

The [turntable](turntable.mp4) uses the same leg solver in place. In a traveling scene, advance the player first and apply the distance returned by `advance_step(delta)` along the forward axis while the step is active. These changes are in the Godot scripts. The GLB clips have not changed.

Run `godot --headless --path . --script res://assets/elephant/check_steps.gd` from the repository root. At each of three detail levels, it tests 16 phases in each direction at 24 and 60 fps. It sums absolute forward travel per ankle in ground coordinates over consecutive samples where the lowest rigid sole point is within 3 mm of the floor. The test compares both methods over the same time interval, including the first sample at or after the end of the step.

| Direction | Previous worst | Revised worst |
| --- | ---: | ---: |
| Stop | 595.47 mm | 3.1 mm |
| Start | 432.31 mm | 2.98 mm |

The metric excludes airborne intervals, toe deformation and lateral slip. It covers uninterrupted switches between loops. It does not test reversals during a step or uneven ground.

## Interrupting a step

[Compare rapid switches](reversals.mp4) in Wildlife Naturalist. The previous controller runs on the left and the revised one on the right. Both stop at 1.20 s and restart at 1.40 s. A second stop at 2.73 s sets up a start at 4.57 s that gets interrupted at 4.77 s.

The controller samples each destination pose when loading the animal. A new request inherits the current speed and foot positions. The solver schedules each swing from the ankle’s position relative to the leg root. These changes apply to the Godot controller on flat ground. The underlying GLBs are unchanged.

Run `godot --headless --path . --script res://assets/elephant/check_reversal.gd`. The test reverses both transitions at four fractions of the step from eight starting phases, at 24 and 60 fps across all three detail levels. Across 384 reversals, the largest difference in average ground speed between the two frames straddling the switch was 2.97% of gait speed, down from about 91%. At the call itself, the ankle’s forward coordinate stayed fixed. This checks the intermediate rig state before the next rendered frame.

The worst cumulative ankle travel during contact after a reversal was 3.38 mm using the 3 mm threshold above. At least one sole remained within 3 mm of the floor on every sampled frame after the reversal.

## Leg movement during rapid restarts

[Watch the former controller on the left and the revised one on the right](joints.mp4). Both recordings run at half speed and show a stop request halfway through the gait, reversed about a tenth of the way through the stop. A foot close to its destination can land first, giving the longer swing time to finish. The knee bends further during the swing.

The same 384 cases in `check_reversal.gd` measure the maximum single-frame change in height of a hip or shoulder and the maximum 3D distance travelled by a knee in the stationary model frame. Each column reports its own worst sample across all legs.

| FPS | Leg root before → after (mm) | Knee before → after (mm) |
| ---: | ---: | ---: |
| 24 | 150.2 → 56.2 | 174.6 → 114.9 |
| 60 | 61.5 → 22.5 | 71.3 → 46.6 |

At least one foot stayed within 3 mm of the ground throughout every sampled restart. These checks measure continuity on level ground. Wildlife footage is still needed to judge natural timing.

### Foreleg wrinkles

[Compare e508d56 on the left with the revised mapping on the right](chest.mp4). [Watch LOD0, LOD1 and LOD2 side by side](chest-levels.mp4). The camera travels from one shoulder to the other and back during Walk, then repeats during EarFan at 1.6 seconds. These are Godot Web captures at 30 fps.

The front of each leg has its own texture patch. The old side projection pulled wrinkles into long horizontal streaks. The new coordinates follow the curved surface from the ankle to the shoulder. Fine creases still soften near the outer edges, and some skin behind the legs remains stretched.

The table gives the 95th percentile ratio of the larger to smaller texture scale across the same triangles in each revision. One means equal scale along both axes. The sample includes 192 Walk poses and 384 EarFan poses per level.

| Detail | Triangles | Walk before | Walk after | EarFan before | EarFan after |
| --- | ---: | ---: | ---: | ---: | ---: |
| LOD0 | 786 | 19.017 | 1.641 | 19.651 | 1.346 |
| LOD1 | 360 | 22.270 | 1.607 | 23.263 | 1.386 |
| LOD2 | 120 | 20.759 | 1.632 | 20.782 | 1.489 |

Run from the repository root with Godot 4.7.2, Python, NumPy, FFmpeg and Git history that includes e508d56.

```sh
poses=$(mktemp -d)
godot --headless --path . --script assets/elephant/sample_chest.gd -- "$poses"
python3 assets/elephant/check_chest.py -- "$poses"
```

The checker verifies that positions, normals, joint weights and morph deltas at each triangle corner match the earlier revision. It reconstructs the animated mesh with the imported weights and joint transforms. At 238 boundary vertices the closest matching base color differed by less than one step averaged over RGB on a 0–255 scale. Seven additional points per edge gave mean differences of 2.93, 1.95 and 1.26 by level and a peak of 21.97. The color comparison uses bilinear samples at the base resolution and excludes lighting and lower mip levels.

### Hind leg wrinkles

[Watch the same movement before and after](hind.mp4) or [compare all three levels](hind-levels.mp4). The left panel in the first clip uses 93cdd29. Both clips begin with Walk and switch to EarFan at 1.6 seconds. The camera arcs behind the animal to show where the flank curves into the back of each leg.

Each rear leg now has a separate patch for base color, roughness and normal detail. The patches occupy unused space in the existing textures. The hide keeps more of its original folds near the rump. There is still some softening at the transition, and the rump has more regular folds than the thighs. At LOD2 the rump folds look angular in close-up.

The same 120 Hz test measures the 95th percentile texture scale ratio for the affected triangles in 93cdd29 and the revised mesh.

| Detail | Triangles | Walk before | Walk after | EarFan before | EarFan after |
| --- | ---: | ---: | ---: | ---: | ---: |
| LOD0 | 604 | 61.804 | 2.041 | 60.104 | 1.147 |
| LOD1 | 280 | 38.375 | 1.792 | 38.152 | 1.222 |
| LOD2 | 96 | 36.873 | 1.641 | 36.544 | 1.303 |

Use the same fresh pose directory as the foreleg test, with Git history including 93cdd29.

```sh
python3 assets/elephant/check_chest.py --hind -- "$poses"
```

Across all three levels the closest matching color differed by less than one step averaged over RGB at each of 212 border vertices. The 1,484 samples between vertices gave mean differences of 2.41, 1.89 and 1.26 by level, with a peak of 25.26 on a 0–255 scale.

### Flank and outer leg folds

[Compare 8c3fe12 on the left with the revised mapping on the right](flanks.mp4). [Watch all three levels from left to right](flanks-levels.mp4). The camera follows the shoulder through Walk and the opposite hip through EarFan. The lower belly stays close to its earlier mapping to keep dark marks from spreading beneath the hip. Some lines still kink and stretch at the inside of the upper leg, particularly at LOD2.

The changes affect 518, 211 and 47 interior texture coordinates. All shared seam vertices stay fixed. Images, normals, joint weights and animation data are unchanged. The table gives the 95th percentile ratio of greatest to least texture scale in the flank region, measured in base color texels per metre. This region is separate from the dedicated leg patches above.

| Level | Triangles | Walk before → after | EarFan before → after |
| --- | ---: | ---: | ---: |
| LOD0 | 1,333 | 16.71 → 6.62 | 15.97 → 5.92 |
| LOD1 | 609 | 20.16 → 8.46 | 20.11 → 8.09 |
| LOD2 | 206 | 24.92 → 13.90 | 24.41 → 11.74 |

Run `python3 assets/elephant/check_flank.py "$poses"` with NumPy, commit 8c3fe12 and fresh sample_chest.gd output. The test checks UV winding and the fixed boundary, verifies all other bytes against the baseline and measures 192 Walk and 384 EarFan poses per level. The earlier chest and cheek checks verify the UV edit before comparing their historical versions. The trunk check uses 6d0f0a7 to isolate the Walk edit and checks the current animation buffers against it.

### Rump folds and flank transition

[Compare LOD2 before and after](rump.mp4). [Inspect the three current levels from highest to lowest](rump-levels.mp4). The Godot camera travels behind the elephant through Walk and EarFan at 30 fps. EarFan starts at 1.6 seconds. The prior hind leg clips above show the surface before this pass.

The new color, roughness and normal maps vary the orientation of the folds behind the tail and carry the flank pattern over the seam. At the lowest level, some folds close to the thigh still follow the angles of the mesh. The lower edge appears softer than the surrounding hide.

We sampled the seam at 32 evenly spaced positions per edge, including its first vertex. Each entry gives the mean absolute difference across the three encoded channels on a 0–255 scale. The first number is from 3a50a3d. The second is from this revision.

| Detail | Samples | Base color | Roughness map | Normal map |
| --- | ---: | ---: | ---: | ---: |
| LOD0 | 1,152 | 3.00 → 1.00 | 2.64 → 0.11 | 9.44 → 0.61 |
| LOD1 | 768 | 3.91 → 0.98 | 2.73 → 0.11 | 9.44 → 0.63 |
| LOD2 | 512 | 5.93 → 1.14 | 2.87 → 0.11 | 9.67 → 0.67 |

The comparison uses bilinear samples at the original texture resolution. It excludes lighting and lower mip levels. The ratio of mean absolute vertical to horizontal brightness changes in the central patch moved from 1.35 to about 0.99 at all levels. That measures how strongly the pattern favors one direction. It cannot establish anatomical accuracy.

From the repository root with 3a50a3d in Git history, NumPy and FFmpeg, run the following checks.

```sh
python3 assets/elephant/check_rump.py
python3 assets/elephant/check_tail_skin.py
```

The first check limits changes to the two texture rectangles and verifies that all non-image buffers match the previous version. The earlier leg tests exclude these rectangles from their image comparisons. The separate tail motion test above found no detached roots across 1,728 sampled poses.

### Tusk surface in field light

[Compare the previous shader on the left and the revised tusks on the right](wear.mp4) or [watch LOD0 through LOD2 from left to right](wear-levels.mp4). Each film follows one Walk and one EarFan loop at 30 fps. In the Godot preview use `--field-light`. The GLBs are unchanged.

The contact pass now blends in warm reflected light on the underside of each tusk. The shading still follows the moving trunk. Fine lengthwise markings repeat an integer number of times around the circumference to meet across the inner texture cut. The pattern fades toward each worn tip. The socket uses a rougher texture. Its raised lip still shows a hard outline in profile.

Run `python3 assets/elephant/check_wear.py` with NumPy and FFmpeg installed. In each half of the paired video the check samples four narrow strips inside the tusk. It averages the largest five-pixel drop in grayscale brightness in each strip. The drop fell from 47.88 to 20.46 in Walk frame 23 and from 46.71 to 20.00 in video frame 108 during EarFan. These samples measure the abrupt shadow boundary in two close-ups. The lighting remains an approximation.

### Tusk socket profile

[Compare 46356ed on the left with the new profile on the right](sockets.mp4), or [compare LOD0 through LOD2 from left to right](socket-levels.mp4). The back of each socket now sits closer to the cheek. Its rim remains visible at close range, especially on the coarse mesh. Both clips use the same field lighting.

The fit changes positions and normals on 322, 120 and 41 vertices respectively. The textures, UVs, triangle counts, animation keys and skin weights stay unchanged. Run `python3 assets/elephant/seat_tusks.py` with 46356ed available to reconstruct each GLB and check triangle orientation, welded texture seams, unit normals and displacement on the ivory chart beyond column 350. That displacement stays below 2.5 mm.

The ear checks above found socket overlap with the head in 1,728 loop samples. The free trunk cleared the tusks in those samples and 3,072 transition samples. The minimum root depth remained 179.4 mm. These are sampled checks on the model.

### Dry soil at foot contact

[Compare Walk with dust off above and on below](dust.mp4), or [watch all three detail levels from left to right](dust-levels.mp4). The optional `--dust` flag adds a Godot effect outside the GLBs. It assumes dry, flat terrain. At touchdown, the effect samples the edges of the loaded sole in multiple directions, then sends grit and a thin haze outward. The launch points travel with the ground through the transition to EarFan.

Run `FAUNA_LOD=0 godot --headless --path . --script res://assets/elephant/check_dust.gd -- --dust --perspective --field-light --sole-shade` and repeat with 1 and 2. Across all three levels at 24, 30, 60 and 120 fps, the opening two strides gave two landings per foot. The particle count peaked at 76 of 160 and fell to zero during EarFan.

### Moving shade beneath the ear

[Compare the previous lighting on the left with the revision on the right](shoulder-light.mp4), or [watch all three detail levels from left to right](shoulder-light-levels.mp4). With `--field-light`, directional shadows lose some contrast across the elephant. The shoulder also receives a softer patch of shade between the inner ear and the moving outer blade. The outer sample follows the pinna joint with 90% weight and the ear base with 10%. This approximates occlusion by the ear and leaves the GLBs untouched.

Run `godot --headless --path . --script res://assets/elephant/check_ear_contact.gd`. Across 1,728 poses of Walk and EarFan, the largest distance between the outer sample and its tracked vertex was 44.5 mm or less. Switching to the tiger or wild dog restored the previous light settings.

In the opening Walk view, a patch beneath the ear was 59–61% darker than a nearby lit patch across the three levels. With the change it was 31–34% darker. This comparison uses mean grayscale values in two fixed regions of the rendered frame. It measures local contrast in this view only.

### Foreleg hide below the ear

[Compare the previous material on the left with the new one on the right](foreleg-hide.mp4). [Watch LOD0 through LOD2 from left to right](foreleg-hide-levels.mp4). Walk follows one foreleg for 48 frames, then EarFan follows the opposite side for 96 frames at 30 fps.

With `--field-light`, the preview adds a lit layer across the two texture regions on the upper foreleg. It samples the existing hide and cellular textures using the mesh's rest positions, with a different offset on each leg. The layer draws before the moving ear shadow. Set `strength` on the foreleg material to zero to see the earlier shading. This adds a rendering pass. The standalone GLBs are unchanged, and regular folds remain visible higher on the shoulder.

Run `godot --headless --path . --script assets/elephant/check_ear_contact.gd` from the project root. The check verifies that the layer shares rest coordinates and grain with the other skin effects. It found 7, 5 and 3 pairs of coincident points per side across the texture cut at successive detail levels. Only vertices bound primarily to the forelegs or torso fell inside the mask.

Run `python3 assets/elephant/check_foreleg_hide.py` with NumPy and FFmpeg. In the paired high-detail video it measures local contrast in two 104 × 260 pixel windows near the center of each crop. Contrast is the root mean square of horizontal and vertical brightness differences four pixels apart. The score is the absolute difference between window contrasts divided by their sum, averaged over frames.

| Clip | Contrast difference before → after | Mean contrast before → after |
| --- | ---: | ---: |
| Walk | 0.332 → 0.108 | 11.82 → 13.59 |
| EarFan | 0.406 → 0.104 | 12.06 → 14.64 |

The two windows became more alike while retaining fine detail. The windows follow the camera and only approximate the position of the cut.

### Outer hip folds

[Watch the old material on the left and the revision on the right](hip-hide.mp4). [Compare LOD0, LOD1 and LOD2](hip-hide-levels.mp4). Walk follows one hip for 48 frames, then EarFan follows the other for 96 frames. The field lighting pass in foreleg_hide.gdshader projects a continuous patch of the elephant texture over the outer hip in bind coordinates. Set hip_gain to zero for the old material. The GLBs alone retain their original texture borders.

Run `python3 check_hip_hide.py` with NumPy and FFmpeg to measure the LOD0 recording. Within each tracked crop the script finds the column with the largest mean horizontal grayscale step and averages that value across each clip. Walk fell from 8.39 to 4.14, EarFan from 8.45 to 3.70. Separate captures at LOD1 and LOD2 showed the same direction. The metric can also pick up natural folds. The normalized contrast difference between strips on either side increased from 0.019 to 0.184 during EarFan at LOD0. Wrinkles look stronger on the lit side.

### Trunk skin between the tusks

[Compare the old texture join on the left and the new treatment on the right](shaft-skin.mp4). [Watch LOD0 through LOD2 from left to right](shaft-skin-levels.mp4). The camera follows trunk5 through Walk for 48 frames and EarFan for 96 frames. The field lighting pass in foreleg_hide.gdshader wraps a patch of the existing skin around the front and sides at the 1.65 m ring in the bind pose. Set trunk_gain to zero to restore the original shading. The GLBs retain their original maps.

Run `python3 check_shaft_skin.py` here with NumPy and FFmpeg. The test uses 17 frontal Walk frames and 35 frontal EarFan frames to avoid the tusks. It compares row brightness ten pixels apart, averaging the strongest step per frame. On LOD0 the central join fell from 51.4 to 21.2 gray levels during Walk and 49.6 to 21.7 during EarFan. Across the entire 420 pixel crop the strongest step fell from 55.0 to 34.5 and 52.7 to 38.0 respectively. Horizontal texture contrast changed by less than 4% across all three levels. The folds are fixed to the skinned surface and stretch with the rig.

### Light on the ivory

[Watch the earlier material above and the new one below](luster.mp4). [Compare LOD0, LOD1 and LOD2 from top to bottom](luster-levels.mp4). The camera passes both sides of the head during 48 frames of Walk and 96 frames of EarFan. The `--field-light` pass adds fine lengthwise grain, a cool sky reflection and a warm highlight that narrows toward the tip. Three tapered segments follow the trunk and soften the reflection where the trunk blocks the sun. The segments approximate the trunk silhouette. Set luster_gain to zero to restore the earlier appearance.

Run `python3 assets/elephant/check_luster.py` with NumPy and FFmpeg. It checks the three embedded UV layouts and the LOD0 film. The selected chart contains 1,720, 756 and 284 socket and tusk vertices respectively. Peak grayscale values in the revised LOD0 recording were 230 during Walk and 230 during EarFan. Separate recordings at the two coarser levels peaked at 233 or below. These are measurements of the encoded crops. The GLB materials remain unchanged.

### Contact shadows behind the feet

[Compare the original preview above with the corrected preview below](ground-order.mp4). The preview now draws the ground and the contact shadows before the animal. This keeps a distant foot's shadow off nearer legs and preserves the color of the toes. The field scene already used this order. The model files are unchanged.

Append `--check-floor` to the turntable options including `--sole-shade` with a rendering display. Repeat with FAUNA_LOD set to 0, 1 and 2. At 16 poses per level, the test covers the shadows first with the background color and then with green. Pixels unchanged by both background colors identify opaque surfaces. It samples every fourth row and column and flags changes greater than 0.012 in the green channel. Across 48 Godot Web views, zero of 1,068,828 opaque samples exceeded the threshold, and all views showed shading on the ground. This check excludes partially transparent edges.

### Skin at shallow viewing angles

[Compare the original on the left with the filtered skin on the right](skin-filter.mp4) during Walk and EarFan. Watch the dotted line just below the top of the forehead. [Compare the revised LOD0, LOD1 and LOD2 from left to right](skin-filter-levels.mp4). The coarse mesh still has angular ear tips at close range.

The runtime GLB loader in the Godot Web preview supplied a base image without smaller mip levels. With `--field-light`, the preview builds missing mipmaps for color, normal and roughness textures, normalizes the smaller normal maps and requests anisotropic filtering. The color and normal images gained ten levels each. The extra images consume memory and take time to build when switching meshes. GPU and loading costs have not been benchmarked. The GLBs and default studio lighting are unchanged.

Run `python3 assets/elephant/check_filter.py` with NumPy and FFmpeg. The test reads the paired LOD0 clip. For each frame it measures the 99.9th percentile of the absolute horizontal second difference in luminance in the upper center. Averaged over Walk the value fell from 53.0 to 40.3 and over EarFan from 51.4 to 40.5. Mean contrast over eight pixels on the forward-facing forehead changed by less than 0.3% in both loops at all three levels. This tests local image detail in matched views, including any compression effects.

### Upper ear attachment

[Compare the original ear on the left with the revised fold on the right](ear-rim.mp4). The first 48 frames show Walk. The following 96 show EarFan from the opposite side. [Watch the three revised meshes from LOD0 to LOD2](ear-rim-levels.mp4). The small hook where the upper fold met the sky now turns inward toward the skull. Corners on the outside edge remain visible at close range on LOD2.

Both faces of each section move by the same amount to preserve the thickness used for light transmission. The maximum displacement at the rolled end is 115.4 mm or less. The vertex normals rotate with the new surface. The UVs, skin weights, joint animation and triangle counts are unchanged.

Run `python3 assets/elephant/ear_rim.py` from the repository root with NumPy and commit bcbd5d7 available to reproduce all three meshes. Run `python3 assets/elephant/check_ear_uv.py` for the thickness lookup. The existing sample_ears.gd and check_ears.py commands above now check both ears during transitions too. Across 1,728 loop poses and 3,072 transition poses, each ear met the skull without crossing the torso or intersecting itself. A contact anywhere on the ear satisfies the attachment test. It does not certify a seamless join along the entire edge.

### Nail bed shading

[Compare the original shading on the left with the new shading on the right](nail-bed.mp4) during Walk and EarFan. A narrow shadow follows the upper rim of each nail as the foot rolls. The field lighting shader computes it in bind space, leaving the worn bottom edge exposed. The GLBs are unchanged.

[Compare LOD0, LOD1 and LOD2 from left to right](nail-bed-levels.mp4). LOD2 still shows angular edges at this magnification. Run `python3 check_nail_bed.py` with NumPy to check how closely the shader arches fit the 14 nail plates at each level.

### Cheek texture across the trunk join

[Compare the original skin on the left with the revised skin on the right](cheek-grain.mp4). The camera tracks one cheek during 48 Walk frames and the other during 96 EarFan frames. [Inspect LOD0, LOD1 and LOD2 from left to right](cheek-grain-levels.mp4).

With `--field-light`, the lit hide pass projects fine wrinkles across the cheek and upper trunk from their resting positions. It blends in the original local color and fades before reaching the eye and the lower shaft. A faint color transition remains visible at close range. The GLBs are unchanged.

Run `python3 check_cheek_grain.py` in this directory with NumPy and FFmpeg. In the central crop it compares mean horizontal and vertical differences five pixels apart. Dividing the smaller by the larger gives a measure of directional balance. The LOD0 median rose from 0.65 to 0.96 in Walk and from 0.69 to 0.97 in EarFan. The crop also darkened by 5 to 7 gray levels. The figures describe the loss of vertical streaking in this view. They do not establish anatomical accuracy.

### Back and rump texture

[Compare the original on the left with the revised skin on the right](back-hide.mp4) during Walk from behind and EarFan from above. [Compare LOD0, LOD1 and LOD2 from left to right](back-hide-levels.mp4). The Godot preview with `--field-light` blends two patches of hide along the spine. The GLBs are unchanged.

Run `python3 check_back_hide.py back-hide.mp4` with NumPy and FFmpeg to inspect sampling bounds and compare directional streaking. Walk scores fell from 0.75–0.78 to 0.18 across the three levels. The overhead LOD2 score was nearly unchanged (0.364 to 0.368). These checks measure texture direction only.

### Hind leg creases

[Compare the original on the left with the revised leg on the right](hind-hide.mp4) or [watch LOD0, LOD1 and LOD2 from left to right](hind-hide-levels.mp4). In the Godot preview with `--field-light`, front and side projections blend around each hind leg in the bind pose. The short wrinkles move with the skin. The longer folds remain visible near the ankle and hip. This leaves the underlying GLBs unchanged.

Run `python3 check_hind_hide.py` with NumPy and FFmpeg in this directory. It checks the sampled region on all meshes, then compares the center patch of each view in the LOD0 film. Mean directional anisotropy fell from 0.487 to 0.176 in Walk and from 0.458 to 0.124 in EarFan. This measures how strongly local edges align. Some parallel lines remain where the leg meets the abdomen.

### Savanna ground in the field film

[Ground comparison](ground.mp4) shows the previous ground above the new ground. [Detail levels](ground-levels.mp4) shows LOD0, LOD1 and LOD2 from left to right. The studio preview keeps its plain floor.

Run `python3 savanna_soil.py` here with NumPy and FFmpeg to generate a repeatable 2048 px square tile covering 2.56 metres. In the field scene, bind savanna.png with mipmaps to `dirt` in habitat.gdshader and set `savanna_width` to 8.56 metres. The shader uses the field camera and travel uniforms for perspective and motion.

Run `python3 check_ground.py field.mp4` on the 1440 × 900 film at 24 fps. It tracks foreground detail four frames apart in the moving shot at 1.125 m/s. The predicted position should correlate better than either two-pixel horizontal offset. This measures image alignment, separate from the rig's stance test.

### Ear skin in the Godot preview

[Compare the animated ears](ear-grain.mp4). The top row shows the previous shading and the bottom row shows the new relief. Columns show LOD0, LOD1 and LOD2. Frames 0–47 follow the near ear during Walk. Frames 48–143 follow the opposite ear during EarFan.

The shader uses positions from the bind pose to carry small creases and tapering ridges with the skin. The ridges are an artistic approximation. They soften with distance and fade near the attachment. The existing transmission pass still lights the rim. Set `ear_grain` to zero on the lit hide material to disable this layer. The GLBs are unchanged.

Run `python3 check_ear_grain.py` here with NumPy and FFmpeg. It compares a 120 px square inside each ear across the paired film. Contrast is the median over frames of the mean grayscale gradient magnitude using four-pixel differences. The brightness shift is the median absolute change in patch mean on a 0–255 scale.

| Motion | LOD0 contrast | LOD1 contrast | LOD2 contrast | Brightness shift across levels |
| --- | --- | --- | --- | --- |
| Walk | 10.15 to 13.79 | 10.00 to 13.75 | 9.72 to 13.55 | 4.71–4.76 |
| EarFan | 11.21 to 15.21 | 11.25 to 15.19 | 11.33 to 14.87 | 8.38–8.45 |

These values characterize the recorded lighting. The coarsest rim can still look angular in profile.

### Low-detail ear outline

[Compare the previous LOD2, revised LOD2 and LOD0 from left to right](pinna-fit.mp4). The first 48 frames follow Walk and the next 96 follow EarFan. Watch the outermost bend against the shoulder during Walk and the sky during EarFan.

The fit redistributes existing rim vertices and fades each displacement toward the attachment. Both faces move together to preserve thickness. Triangle counts, UVs, weights, animation keys and the two finer meshes are unchanged. Some facets remain visible in close-up.

The table measures the distance from points on the animated LOD0 rim to the nearest LOD2 rim segment, with ten samples per fine segment. Each comparison uses matching Godot poses from eaf8f41 and the revision. Peak turn measures the largest change of direction between consecutive LOD2 rim segments. The ear labels refer to the two texture charts.

| Chart | Clip | RMS distance in mm | Peak distance in mm | Peak turn |
| --- | --- | --- | --- | --- |
| 1007 | Walk | 16.13 to 14.25 | 56.21 to 44.63 | 58.53° to 43.49° |
| 1007 | EarFan | 16.18 to 14.31 | 56.62 to 45.28 | 58.53° to 43.49° |
| 1355 | Walk | 20.38 to 15.60 | 69.91 to 51.91 | 50.27° to 40.99° |
| 1355 | EarFan | 20.48 to 15.73 | 69.91 to 53.67 | 50.27° to 40.99° |

With NumPy and eaf8f41 in Git history, run `python3 assets/elephant/fit_pinna.py` from the repository root to replay the edit. Generate the .earposes files with sample_ears.gd as above and run `python3 assets/elephant/check_pinna_fit.py "$poses"` to compare 192 Walk and 384 EarFan poses. The script uses the same joint transforms for both LOD2 revisions because the rig and animation are identical.
