# Bengal tiger

*Panthera tigris tigris* · metre scale · [species reference](https://animals.sandiegozoo.org/animals/tiger)

The Stalk cycle covers 0.96 m in 1.8 s at 0.5333 m/s along +X. LookAround runs for 3.2 s. Both clips are in place. Timing is an animation choice.

## Cheek fur in motion

[Compare 366d478 on the left with the shorter swept tufts on the right](ruff.mp4). [Watch all three levels together](face-levels.mp4). Both videos follow the head for one Stalk and one LookAround cycle with the optional Godot coat enabled. The 700 modeled tufts at LOD0 and 200 at LOD1 now taper toward the neck. LOD2 has no modeled cheek tufts and is unchanged.

Each tuft has a triangular base perpendicular to the shaft. The four directional blend shapes move its tip across the shaft, keeping the base fixed. The same Stalk test below reconstructs the edit with groom_cheeks.py and checks signed volume in head space using the imported animation weights. Across 1,600 samples per edited level, all tuft volumes stayed within 0.001% of their rest values. This checks inversion and collapse. It does not measure how much of each tuft emerges from the skin. A few short dark hairs remain visible near the ear.

## Stalk posture

[Compare 457f435 on the left with the lower stance on the right](prowl.mp4). [Watch the shoulders from both sides](stalk-levels.mp4) at LOD0 through LOD2 from left to right. The head moves 45 mm lower and 20 mm forward in the body frame during Stalk. These distances are artistic estimates. The head rises into LookAround. The new weights share the pull of the foreleg with the chest, though the elbow still compresses and the cheek fur has a visible edge.

Run `python3 assets/tiger/check_stalk.py -- "$poses"` after generating the .paws samples with sample_throat.gd and --paws. The test requires commit 457f435 and checks the entire GLB against the intended changes. It samples 400 poses per loop and 25 frames from each of 32 transitions per level. Among 3,791, 1,468 and 412 triangles around the neck and upper forelegs respectively, no sampled face reversed relative to its bind orientation. Minimum retained triangle area was 19.5%, 22.8% and 40.3% respectively. This test does not cover the full mesh.

## Canopy light in motion

[Compare the tiger without and with canopy light](dapple.mp4) or [watch the three levels together](dapple-levels.mp4). At 30 fps the camera follows two strides of Stalk and one LookAround loop. The same pattern of light and shade crosses the tiger and the trail. A point on the coat samples the ground along the sun direction. The shader uses the distance traveled by the gait controller, so the pattern stops moving with the ground during a transition to rest.

The Godot preview uses the same shader with `--field-light`, including on its plain background. The extra material pass approximates light filtering through leaves. It cannot account for individual branches in the background image. The separate GLBs are unchanged.

Run this check from the repository root. It samples ten seconds at 60 Hz, including both changes of behavior. It checks travel in Stalk, zero drift at rest and the speed bounds during blends.

```sh
for lod in 0 1 2; do
  FAUNA_LOD=$lod godot --headless --path . --script res://assets/tiger/check_canopy.gd -- --field-light --coat
done
```

## Preview

Run from the project root with Godot 4.7.2. Choose 0, 1 or 2 for FAUNA_LOD.

```sh
FAUNA_LOD=0 godot --path . --script res://assets/tiger/preview.gd
```

[Compare the previous lighting on the left and revised daylight on the right](daylight.mp4). The field camera follows the same animation on both sides. The new lighting uses a warm sun and a cooler directional light that casts a soft shadow under the torso. The field scene also projects diffuse shade between the shoulder and hip joints onto the ground. This approximation assumes a flat surface.

To reproduce the turntable, append `-- --field-light --coat --paw-shade --perspective` to the command above. The camera uses a horizontal field of view of about 22° and a distance of 2.55 frame widths. Omit `--perspective` for the original orthographic framing. The plain backdrop shows the optional pad shadows without the field scene’s directional ground projection. The default studio lights are unchanged. The optional setup uses two shadow maps and has not been benchmarked on mobile hardware.

[Compare Stalk and LookAround at LOD0, LOD1 and LOD2](lens-levels.mp4) from left to right at 30 fps. The field scene uses perspective and narrows the field of view during the portrait. The background remains a panorama. Foot shadows use a local approximation to the ground projection at each contact.

Run `godot --headless --path . --script res://assets/tiger/check_tiger_pad.gd -- --perspective` to check the preview at all three levels. The peak sampled error was below 0.122 px at the pad rims at the project viewport size. The field renderer separately checked 168 planted contacts against its projected shadow mask with zero misses. The median correlation of foreground ground detail across 31 frame pairs was 0.868 in the full showcase.

[Watch the Godot turntable](turntable.mp4). The preview switches clips every four seconds and orbits the model. Use the embedded image setting in preview.gd for runtime loading. The default extraction path crashed in a standalone test.

A continuous facial texture blends the cheek stripes into the profile. Raised eyelids and muzzle contours now catch light during LookAround. The field video closes in on the head.

In the field recording, watch the shade directly underneath each paw as it lifts. Wildlife Naturalist samples each lower leg at two heights. The shade spreads and fades as the leg rises. This effect belongs to the game renderer and is separate from the standalone preview and GLBs. In Godot Web, the directional shadow overlapped all 168 sampled planted paw positions across both loops and all three detail levels.

[Watch the moving-ground field recording](field.mp4). Five additional tail joints delay the tip through each swing. Broader forelegs support the chest, and each paw now has four modeled toes. The torso shifts during the stride and breathes at rest. The leg chains compensate for the torso offset to preserve the foot trajectories.

[Watch the 3.2 second close-up loop](attention.mp4). LookAround now pauses between two slow turns. Peak local head rotation was 13.97 degrees. Whisker tips moved up to 4.24 mm relative to the muzzle. The --check-stance test samples head rotation and morph weights 241 times per clip per LOD and checks the loop endpoints. At LOD0 and LOD1 a damped response to muzzle motion bends whiskers and fur tips. Applying the Godot weights to the GLB vertices showed fixed whisker roots and less than 0.25% strand length change. LOD2 keeps the head motion and blink without hair animation.

## Checks and limits

The GLBs now carry a subtle shading tint in COLOR_0. It combines short-range visibility from six poses per clip with shading near the soles. The tint stays fixed as the mesh bends, so transient shadows still need a light source. The Godot preview enables vertex color modulation on import. In the field recording, contact shadows use the lowest skinned sole samples. Across the three LODs, the shadow mask covered all 168 sampled planted positions within two mask pixels per axis.

Two morph targets lift and retract the shoulders during Stalk. In 241 samples per clip per LOD, the peaks fell at 35% and 85% of the stride. Both stayed at zero in LookAround. The timing and amplitude are artistic estimates. The --check-stance test verifies both peaks and loop closure. The torso intersection check now includes shoulder deformation. The new targets leave the paws unchanged.

[Compare the earlier shoulders on the left with the revised shoulders on the right](shoulders.jpg). [Watch one full stride at quarter speed](stride.mp4) with the camera fixed relative to the ground.

A continuous torso texture carries the coat around the chest. The underside of the jaw uses a separate projection, and shoulder markings follow the adjacent flank. LOD0 and LOD1 add 550 and 140 tapered throat tufts respectively. LOD2 relies on the coat texture. Check the shoulder join during travel and the chin from below.

The upper and lower eyelids use a Blink morph target in LookAround at all three detail levels. In Godot the sampled weight peaked above 0.99 at each level, returned to zero at both endpoints and stayed at zero during locomotion. Inspect the lid edges around 8.25 seconds in the field recording. Timing is an animation choice.

LOD0 / LOD1 / LOD2 contain 49,852 / 19,618 / 4,996 triangles. Every edge had two incident faces after welding coincident positions. UVs stayed inside the unit square and all UV triangles had nonzero area. The head, tail and individual toes remain separate surfaces. Each GLB embeds base color, metallic-roughness and normal maps.

Godot 4.7.2 loaded each GLB with GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED. Both clips moved and matched local bone poses at the seam across 121 samples per clip per LOD. For each foot, 101 samples over the 72% stance interval measured at most 0.093 mm longitudinal drift after adding travel and 0.042 mm height change across the three LODs. Measurements use joint transforms on flat ground.

Check the cheek ruff, neck texture changes and lower jaw from oblique angles. The five-minute uneven-terrain test, complete gait coverage and separate GPU and skinning measurements remain open.

### Eyelid corners

[Watch the blink at normal speed](lid-taper.mp4) with 2ed7850 on the left and the shorter lid extensions on the right. [Compare open and closed poses at all three levels](lid-taper.jpg). Rows run from LOD0 to LOD2 and the earlier mesh comes first in each pair. The change is subtle from the front. The outer corner still has a straight edge at some angles.

The rim recedes up to 1.35 mm at the corner. The fold beyond it sits up to 2.85 mm farther back. Each hair moves with its attachment triangle. The vertex shift is the same in the open and closed poses. The Stalk check reconstructs these edits with taper_lids.py and compares the complete GLB. At 101 blink weights the smallest projected triangle area relative to 2ed7850 was 41.6%, 61.2% and 67.2% across 704, 448 and 384 front lid triangles respectively.

The collision test below replays the cheek grooming on the older reference so those changes are accounted for when comparing the rest of the mesh. The revised lids passed the same 1,515 sampled combinations. All 524 modeled hairs met the lids at 21 closure weights in check_lid_fur.py.

### Partial blinks

[Watch the blink at one-eighth speed](blink.mp4). On the left, a sliver of gold iris shows through the upper lid as the eye reopens in LookAround. The revised lid on the right moves farther forward over the cornea. The upper crease still looks angular in close-up.

Run `blender --background --factory-startup --python-exit-code 1 --python assets/tiger/check_blink_path.py` from the repository root with commit 193c07e available. The check tests the front surfaces of both eyes together at 101 blink weights and five gaze positions per level. It counts a pose once if either side intersects. The earlier version had 278, 264 and 249 affected poses at LOD0 through LOD2. The new version had zero at each level. This samples the two surfaces in head space and does not measure fur shading or the outer corners.

### Blink visibility

Curved eye surfaces carry radial irises and pupils with low roughness. The lids move over the curved surfaces during LookAround. The Godot --check-blink render test sampled each eye at three angles and all three LODs. All 18 views showed the central iris before and after the blink and hid it at peak closure. The curved eyes use part of the previous cheek tuft budget. Check the lid margins and reflections in close-up.

Run with a rendering display. The test colors the central iris region magenta, renders the animated mesh at three times and counts visible mask pixels across the full 1440 × 900 viewport. It does not evaluate the appearance of the fur or the full eyelid perimeter.

```sh
for level in 0 1 2; do
  FAUNA_LOD=$level godot --path . --resolution 1440x900 --script res://assets/tiger/preview.gd -- --check-blink || exit 1
done
```

The legs now share the torso surface at the shoulders and hips. A Blender triangle intersection test using 60 Godot poses per clip per LOD found no intersections between nonadjacent triangles in this surface across 360 poses. It excludes separate parts such as the head, tail and toes.

The hindquarter texture now follows the flank into the upper leg. Only UV coordinates changed in the GLBs. On 312 affected outward-facing LOD0 triangles in the bind pose, the 99th percentile ratio of maximum to minimum texture scale fell from 55.3 to 10.2. This measures local texture distortion. Some compression remains at the inner thigh during Stalk.

The whisker pads project above the jaw crease. Each side carries 17 curved whiskers and 218 short chin tufts at LOD0, with 8 whiskers and 70 chin tufts at LOD1. Blender found no self-intersections between nonadjacent triangles on the main head surface at any LOD. Every modeled whisker intersects the muzzle at rest. LOD2 omits the modeled whiskers. Four head angles per LOD and the blink masks were checked in the Godot 4.7.2 Web export using headless Chrome. Fine strands can shimmer in motion.

### Standing contact

Godot now retains constant animation tracks when loading the GLBs. Switching to rest from 16 stride phases with direct or blended playback returned all four foot joints to their rest positions within 1 mm at all three LODs. The field film adds directional light, a projected skinned shadow and lift-sensitive contact shading.

The toes now taper into the paw and carry coat color across the knuckles. The preview imports at 120 Hz to retain the Stalk keys. With 289 samples per paw per LOD, --check-stance measured at most 0.093 mm of longitudinal slide on rigid sole points initially within 5 mm of the floor, after adding travel. A 30 Hz control at LOD0 failed the same check at 3.236 mm. The toes remain separate overlapping surfaces and look faceted at close range.

[Compare the earlier and revised paws](paws.jpg) from left to right. The test fails at 0.25 mm of slide, at 2 mm of planted clearance or on floor penetration.

Stalk paws flex during swing. The sampled planted soles cleared the floor by 0.846–0.892 mm. The Godot preview lifts each leg chain during blends as needed. Across all three LODs, sampled sole vertices stayed at least 0.09 mm above the floor when switching behaviors in either direction. Other players must supply their own floor correction.

Run this check from the project root in Godot 4.7.2. The test compares foot joint origins to the skeleton rest pose at nine points in the standing clip. It exits with a failure if any displacement reaches 1 mm. It also checks rigid sole vertices against the floor after each of 25 steps of 15 ms, starting from 16 phases in each direction. This covers a 360 ms blend on a level surface. It excludes partially weighted vertices and uneven terrain.

```sh
for level in 0 1 2; do
  FAUNA_LOD=$level godot --headless --path . --script res://assets/tiger/preview.gd -- --check-stance || exit 1
done
```

## Sources

Original meshes, skeleton, weights, animations and procedural surface maps by myxoh with Codex. The embedded color sheet, the overhead soil texture and the layered habitat backdrop in the field recording were generated with OpenAI image generation for this project. The linked species page is an anatomy reference. All submitted assets are offered under the repository MIT license.

The lower jaw now tapers beneath the whisker pads. Cheek fur continues under the jaw to replace a gray texture band. LOD0 has 350 tapered tufts per cheek and LOD1 has 100, drawn from the existing throat geometry budget. LOD2 uses the reshaped silhouette and texture alone. Inspect the cheek-to-neck join and the moving tips in extreme close-up.

The rear head seam previously stretched 140 LOD0 triangles across the atlas. In Godot the widest head triangle now spans 0.70% of the texture width at LOD0, 1.13% at LOD1 and 2.26% at LOD2. Run --check-stance to test for spans reaching 4%.

## Ten-instance playback

These native Metal measurements are from revision cefbd66, before the muzzle and whisker changes. The current headless Web capture does not measure Metal performance.

Godot 4.7.2 Mobile on Metal, Apple M5 Pro, 1920 × 1080. Ten independently animated instances shared the mesh and textures. Each lighting pass used 30 warm-up frames and 60 measured frames with VSync disabled. The final draw count was 10 in each pass. Animation time covers CPU calls to advance all ten players. The GPU counter returned zero and is unavailable. These are frame intervals under ambient and directional light. HDRI and isolated skinning measurements remain open.

| LOD | Lighting | Median frame ms | P95 frame ms | Median animation ms |
| --- | --- | ---: | ---: | ---: |
| 0 | Soft | 8.323 | 8.618 | 0.085 |
| 0 | Harsh | 8.326 | 8.639 | 0.082 |
| 1 | Soft | 8.339 | 8.704 | 0.084 |
| 1 | Harsh | 8.321 | 8.738 | 0.081 |
| 2 | Soft | 8.333 | 9.18 | 0.08 |
| 2 | Harsh | 8.338 | 8.789 | 0.081 |

## Tail motion

[Watch Stalk followed by LookAround](tail.mp4). The camera follows one complete cycle of each at 30 fps, with a cut at 1.8 seconds. The tail remains a separate surface attached by overlap at the rump.

The tail now has round cross-sections along its slope and the skin weights share each bend between adjacent joints. Compared with cdbb690, peak extension between adjacent ring centers during LookAround fell from 9.58% to 3.00% at LOD0, 7.93% to 3.11% at LOD1 and 3.21% to 1.54% at LOD2. Across 60 Godot poses per clip at each LOD, the tail remained in contact with the torso and had no self-intersections between nonadjacent triangles. The test excludes clip transitions. Extension is measured against each segment’s rest length. The center of the final ring followed the previous path to within 0.001 mm at the sampled times.

## Ear shape and markings

[Compare inner ear fur off and on](lining.mp4) or [watch LOD0, LOD1 and LOD2 from left to right](lining-levels.mp4). The camera follows one ear through 54 frames of Stalk and the other through 96 frames of LookAround at 30 fps. The earlier texture bands are still faintly visible underneath. The outline looks angular at LOD2, especially edge-on.

Run the preview with `--coat` to see the lining. Five existing shader layers sweep short hairs across the ear cup and fade toward the root. The standalone GLBs keep their original texture. To isolate the change set `cat_ear` to false on each coat layer. Run `python3 assets/tiger/check_lining.py` with NumPy to check the UV mask, neighboring triangles and skin weights. The mask reaches 455, 208 and 74 vertices respectively. The test checks the mask against the mesh, while the films show the rendered coverage.

[Compare the earlier ears on the left with the revised ears on the right](ears.jpg). [Watch LookAround at all three detail levels](detail.mp4), from LOD0 on the left to LOD2 on the right.

The ears now have recessed interiors, tapered edges and white spots on the dark backs. [Animal Diversity Web](https://animaldiversity.org/accounts/Panthera_tigris/) describes the markings. Their size and shape are artistic estimates. In 1,800 Godot poses across both clips and 2,160 transition samples, both ears stayed attached to the skull. Blender found no intersections between the ears or between nonadjacent triangles of either ear. I inspected 12 views at each detail level.

The clip checks sample Stalk 216 times and LookAround 384 times at 120 Hz per detail level. The transition test covers 45 samples from eight starting phases per direction and detail level. These checks use skin transforms on the ear and skull meshes. They exclude facial morphs and the separate whiskers.

## Crown and neck

[Compare the previous coat on the left with the revised coat on the right](nape.jpg). The first two rows show Stalk. The last two show LookAround.

The tiger’s crown and neck now share a directional fur pattern. The crown cap previously sampled a narrow band less than 1.2 texture pixels tall at each LOD. Its new planar patch spans about 109 × 57 pixels. All 194 cap triangles across the three LODs map inside that patch. I inspected 12 Godot views per LOD across Stalk and LookAround. The head and neck remain separate surfaces and a crease is visible in steep rear views.

Run `python3 check_crown.py` with NumPy from this directory to check the cap UVs against their planar projection. The script uses the cap height, triangle counts and 2048-pixel texture layout of these exports. It tests texture coordinates only.

### Ground contact in the recordings

The tiger’s shadow now follows the shoulder motion and stays sharp under planted paws. In the field and stride videos, the renderer varies shadow softness with height. Across both loops at all three detail levels, the sharp portion of the shadow covered all 168 sampled planted foot positions within two mask pixels per axis. This update changes the demo renderer and footage only. The GLBs are unchanged.

### Paw shadows in Godot

[Compare the old oval on the left and the new pad shadows on the right](paw-shade.mp4). [Compare LOD 0, 1 and 2 from left to right](paw-shade-levels.mp4). The camera follows a front paw through Stalk for 1.8 seconds and circles a hind paw during LookAround for 3.2 seconds.

The optional `--paw-shade` pass tracks the underside of the large pad and four toe pads on each paw. The script finds their rim vertices using this tiger’s UV layout. Each triangle fan projects onto Y = 0 in either camera mode. The shader uses height across each pad to soften the raised edge during lift. Remapping the underside UVs requires updating the lookup. Slopes are unsupported.

From the project root run `godot --headless --path . --script res://assets/tiger/check_tiger_pad.gd`. At 120 Hz the test compared 393,600 projected rim samples against the animated sole vertices in both clips across all three levels. Peak position error was below 0.003 pixel before rasterization at a camera width of 0.68 m. This checks alignment, leaving shadow density and softness to visual review.

## Flank guard hairs

[Compare the flank layer off on the left and on at the right](flank-coat.mp4). [Watch all three levels together](flank-coat-levels.mp4). Both films show 54 frames of Stalk and 96 frames of LookAround at 30 fps. The fine hairs soften the edges of the stripes. The narrow markings still compress behind the front leg.

Run the preview with `--coat`. The five existing fur layers now share a floating-point texture of the mesh’s rest positions. Each vertex fetches its position by index. The pattern crosses texture cuts and stays attached during deformation. The shader reduces fine detail as the area covered by a pixel grows. The standalone GLBs are unchanged. To disable this part of the effect set `flank_coat` to false on each layer.

Run `godot --headless --path . --script res://assets/tiger/check_flank_coat.gd` from the repository root. The test checks every stored position against the imported mesh and verifies that all five layers share the same lookup. At LOD0, LOD1 and LOD2 respectively, 2,348, 1,109 and 386 vertices fall inside the flank bounds. Of those, 270, 189 and 120 repeat a position with different UVs. This checks the hair coordinates. Base color still depends on the original UVs, and fine hairs may shimmer at grazing angles.

## Shoulder stripes

[Compare f7ec907 on the left with the current shoulder texture mapping on the right](balance.mp4). [Watch all three detail levels](balance-levels.mp4). The camera follows one side through Stalk and the other through LookAround. The dark curve ahead of the shoulder now follows the leg more evenly. Narrow stripes still bunch near the armpit during compression.

Only 180, 80 and 24 interior UV coordinates changed respectively. The adjustment penalizes stretching and compression while keeping each seam and triangle orientation fixed. The images, positions, animation, skin weights and surface normals are unchanged.

| Detail | Shoulder triangles | Stalk P95 before → after | LookAround P95 before → after |
| --- | ---: | ---: | ---: |
| LOD0 | 721 | 4.37 → 2.64 | 3.99 → 2.26 |
| LOD1 | 340 | 3.55 → 2.59 | 3.00 → 2.10 |
| LOD2 | 128 | 4.35 → 2.70 | 3.46 → 2.32 |

These are ratios of greatest to least texture scale, pooled over 60 poses per clip. The measurement includes the inner shoulder patches. Generate .pose files with sample_throat.gd, then run `python3 assets/tiger/check_balance.py "$poses"` from the project root with NumPy and commit f7ec907 available. The test compares the same triangles in each pair and verifies that the rest of the GLB is byte-identical.

The earlier blink, Stalk, inner shoulder and sole tests first verify the current UV edit against f7ec907. For the comparisons predating the cheek and lid changes, the tests replay those two changes from 0a8441f and require an exact match. Pose file hashes still refer to the current GLBs.

### Earlier shoulder mapping

[Compare the previous shoulders on the left with the revised shoulders on the right](stripes.jpg). The top two views show Stalk from opposite sides. The bottom row shows LookAround.

Only the texture coordinates changed in the three GLBs. I measured directional stretch on the outer shoulders in 60 skinned poses per loop per LOD. In Stalk the 95th percentile fell from 17.51 to 5.20 at LOD0, 24.76 to 4.11 at LOD1 and 19.36 to 5.68 at LOD2. In LookAround it fell from 15.52 to 4.53, 20.84 to 3.38 and 18.15 to 5.49. The stripe behind the shoulder still bends sharply at some angles.

The ratio compares the greatest and least texture scale on a triangle. A value of 1 means equal scale in all directions. The animated measurements include the two shoulder morphs and pool the same 721, 340 or 128 triangles across the sampled poses. No triangle changed texture orientation relative to 32cbbe6.

Run `python3 check_shoulder.py` from this directory with NumPy installed to check the same region in the bind pose. That separate check measures the undeformed mesh and uses the triangle counts and layout of these three exports.

### Eye movement

In LookAround, both irises shift up to 2.5 mm along the head’s lateral axis as the head starts each turn. The eyelid opening now tapers to about 42–43% of its center height at three quarters of the corneal radius. Both gaze directions reached full weight in LookAround and stayed at zero during Stalk at all three LODs. The timing is hand-authored.

[Compare the earlier gaze revisions](eyes.jpg) with the earlier version on the left. [Watch the gaze and blink](gaze.mp4) at LOD0, LOD1 and LOD2 from left to right. The camera follows the head so the motion of the iris remains visible.

The two gaze shapes deform the curved front of each eye and keep the rim fixed. In 21 bind-pose samples per direction no affected triangle reversed orientation. The stance test checks that the imported shapes never pull in opposite directions at once. The blink mask measures central iris visibility only. The lid creases and fur still look stylized at this magnification.
### Eyelid corners

[Compare the original margins on the left with the revised fit on the right](margin.jpg). Each row shows one mesh level, starting with LOD0. The margin now meets at a consistent position as mesh detail changes. The roughness map softens the highlight where the lid merges into the cheek. The crease still looks angular at very close range.

The tiger’s open margins measured 3.23, 2.94 and 0.04 mm apart at LOD0, LOD1 and LOD2 in bf0772e. They now measure 0.087 mm at all three levels. Measurements use the vertical gap at 95% of the modeled eye radius on both sides of center. At full Blink, no eye triangle center was visible in the 18 sampled Blender views.

The additional check in check_lid_fur.py casts rays from each eye triangle center toward three directions per eye at zero and full blink weight with neutral gaze. It includes the outer edge beyond the central iris mask. It can miss narrow gaps between samples.

### Eyelid fur

The lids carry 376 short hairs at LOD0 and 148 at LOD1. In Blender all 524 strands intersected the lid mesh at each of 21 blink weights. LOD2 omits the strands. The coarse tiger eyelids now meet before the eye surface disappears into the cheek. The pale wedge is reduced, though the corner still looks angular in close-up.

[Inspect the lids before and after](lids.jpg). [Check the corners at LOD2](corners.jpg). The earlier mesh appears on the left. Watch [the eye movement at all three levels](gaze.mp4) to inspect the moving crease and hair tips.

Run `blender --background --factory-startup --python-exit-code 1 --python check_lid_fur.py` in this directory. The test checks contact with the lid surface across the Blink shape, welded edge counts and UV areas. It cannot tell whether a hair is visible above the surrounding coat.

### Chest fur and shoulder stripes in Godot

[Compare the previous coat on the left with the new coat on the right](chest.mp4)
or [compare LOD0, LOD1 and LOD2 in that order](chest-levels.mp4).
The first 72 frames show Stalk in profile and at an angle. The next 72 frames
sweep across the chest during LookAround. Watch the fork above the elbow
as the leg takes weight and the pale hair between the forelegs as the head turns.

Use `--coat` to enable the five fur layers. The neck hairs sweep down and back.
The pale throat tapers toward the sternum, with the stripe forks offset on
opposite shoulders. Their placement follows the mesh's rest coordinates across
UV cuts. These markings are procedural and are absent from the standalone GLB.
For the earlier appearance set `chest_coat` to false on each fur material.

Run `godot --headless --path . --script res://assets/tiger/check_flank_coat.gd`.
The check reads back each vertex's stored rest position and counts vertices
with a chest weight above 0.5. Neck counts include the modeled tufts on the
two denser meshes, so they measure coverage of vertices, not surface area.

| Level | Neck | Shoulder +Z | Shoulder −Z | Repeated positions with different UVs |
| --- | ---: | ---: | ---: | ---: |
| 0 | 1102 | 136 | 135 | 68 |
| 1 | 306 | 66 | 68 | 47 |
| 2 | 34 | 34 | 34 | 35 |

### Throat and chest

[Compare the old and new coat](throat.jpg) from left to right. [Watch both loops](throat.mp4) or [compare all three detail levels](throat-levels.mp4). The first 1.8 seconds show Stalk and the next 3.2 seconds show LookAround.

The throat tufts now take their skin weights and color from triangles on the finished torso. The undercoat fades into the shoulder fur, keeping whisker markings from the side projection off the chest. A shadow remains where the jaw overlaps the neck. LOD2 uses the texture alone.

All 550 throat tufts at LOD0 and 140 at LOD1 intersect the animated torso in 60 samples of each loop. Mean absolute RGB difference across the lower chest seam fell from 37.64 to 4.61 at LOD0, 40.98 to 4.07 at LOD1 and 23.46 to 4.42 at LOD2 on a 0–255 scale. The triangle counts are unchanged.

The color check compares nearest texels at 24, 15 and 8 shared positions with separate torso and foreleg UVs. It measures the base color map before lighting. The attachment test casts a ray from each tuft base to its tip against the moving torso and forelegs. In 3ea362c, 182–237 centerlines missed per LOD0 pose and 56–71 per LOD1 pose. A miss can indicate a buried tuft or a detached one.

Run from the repository root with FFmpeg on the search path. The pose file includes a GLB hash, the imported blend weights and the skin transforms.

```sh
poses=$(mktemp -d)
godot --headless --path . --script assets/tiger/sample_throat.gd -- "$poses"
blender --background --factory-startup --python-exit-code 1 --python assets/tiger/check_throat.py -- "$poses"
```

## Foreleg markings

[Compare the original profile projection on the left with the new forelegs on the right](forelegs.jpg), [watch both loops](forelegs.mp4) or [compare the three levels from left to right](forelegs-levels.mp4).

Each foreleg has a separate cylindrical texture between wrist and elbow. The original wrap shows pale inner fur and two tapered bars. See the outer foreleg update below for the current pattern. Their placement is an artistic choice. The geometry and triangle counts are unchanged.

The table reports the 95th percentile of directional texture stretch on the same triangles in 8f93784 and this revision. It pools 60 poses per behavior. A ratio of 1 means equal texture scale in every direction.

| Level | Triangles | Stalk before → after | LookAround before → after |
| --- | ---: | ---: | ---: |
| LOD0 | 1,152 | 7.53 → 1.98 | 7.81 → 1.96 |
| LOD1 | 528 | 6.32 → 1.96 | 6.64 → 1.90 |
| LOD2 | 168 | 5.73 → 1.94 | 5.52 → 1.84 |

At the ring and rear cuts, 148, 102 and 64 pairs of coincident vertices had matching skin weights, joints, normals and morph deltas. Bilinear color samples at those pairs differed by 1.24, 1.36 and 1.18 on average across RGB channels on a 0–255 scale. The check samples the base texture before lighting and mipmapping.

Use the pose directory from the throat check above and run `python3 assets/tiger/check_forelegs.py -- "$poses"` with NumPy and FFmpeg installed. The check measures the current GLBs and verifies their hashes against the Godot samples.

## Hock outline at low detail

[Compare ff75f93 on the left with the updated LOD2 on the right](bend.mp4). [Watch LOD0 through LOD2 from left to right](bend-levels.mp4). Look at the inside corner of the rear leg as the paw swings forward. The three existing rings now share more of the bend. Both sides of each texture cut moved together. The model retains 4,996 triangles and its original animation tracks, toe geometry and sole weights.

The test follows the front and back edges of both hocks from the side. It samples 400 poses per clip and 800 direct transitions. The turn is the largest change of direction between consecutive outline segments, measured in the image plane. It does not measure skeletal joint rotation. The gap is the largest distance from an interior sample on one outline to the nearest segment of the other, testing both directions.

| Sequence | Sharpest turn | Peak gap between LOD0 and LOD2 |
| --- | ---: | ---: |
| Stalk | 53.4° → 38.7° | 7.23 → 6.92 mm |
| LookAround | 46.6° → 36.4° | 6.33 → 4.64 mm |
| Direct transitions | 52.9° → 38.7° | 7.09 → 6.75 mm |

The coarse outline still has visible corners. Some coarse vertices now sit farther from the detailed outline. The reverse peak for Stalk rose from 4.61 to 5.51 mm. All 224 affected triangles retained at least 72% of their projected area relative to the corresponding previous pose. The 95th percentile of texture stretch was 1.982 in Stalk and 1.755 in LookAround at LOD2.

After producing the .paws and .pose samples above, run these commands with ff75f93 available.

```sh
python3 assets/tiger/check_hock_shape.py "$poses"
python3 assets/tiger/check_forelegs.py -- "$poses" --hind
```

## Earlier hock motion study

[Compare d8a2a80 on the left with the revised swing on the right](hock-flex.mp4). [Watch the same poses at LOD0, LOD1 and LOD2](hock-flex-levels.mp4). The first 216 frames show one Stalk cycle at quarter speed. The last 96 frames show LookAround at normal speed.

The upper leg now draws the hock up and back during recovery. On LOD2 the first ring below the thigh used to follow the torso too closely. Reducing its torso weight brought the peak bend in side view to 57.3°, compared with 57.0° on the two finer meshes. This angle uses centers of three mesh rings near heights 107, 286 and 360 mm at rest. It is a silhouette measurement. The bend is an artistic estimate. The change keeps the animation keys, paw load shapes, toe weights and triangle counts intact. The planted soles travelled less than 0.093 mm in the ground frame during Stalk.

| Behavior | Peak sampled LOD2 distance from LOD0 before → after |
| --- | ---: |
| Stalk | 19.99 → 7.23 mm |
| LookAround | 6.41 → 6.33 mm |
| Direct blends | 19.24 → 7.09 mm |

The test projects front and rear points on each detailed hock onto the nearest segment of the matching coarse outline in side view. It samples 400 poses per loop and 800 direct blend poses per level. The largest change on the coarse upper ring during stance was about 25 mm. LookAround’s worst 95th-percentile outline distance increased slightly from 6.27 to 6.31 mm. These comparisons exclude the runtime step controller.

Run `python3 assets/tiger/check_hock_flex.py "$poses"` with the .paws files from sample_throat.gd, NumPy and d8a2a80 available. The test reconstructs the weight and UV changes and checks local triangle deformation. The two sides of each cut keep their corresponding weights. A vertical shift of at most six texels inside each wrap keeps the 95th percentile of directional stretch below 2.0 at all levels. Stalk measured 1.982, 1.986 and 1.988. LookAround measured 1.918, 1.892 and 1.739.

## Earlier hind-leg markings

[Compare the previous hind legs on the left with this revision on the right](hocks.jpg), [watch the hocks during both behaviors](hocks.mp4) or [compare LOD0, LOD1 and LOD2 from left to right](hocks-levels.mp4).

Each lower hind leg now has its own cylindrical wrap. The pale inner fur comes from the existing tiger sheet. The dark bars taper and fork at different angles on the two legs. Their shapes are artistic choices. The upper thighs were remapped separately in the next revision.

These measurements compare the same triangles in e37f7fd and the revised meshes. The values are the 95th percentile of directional texture stretch over 60 Godot poses per clip. A value of 1 means equal texture scale in every direction.

| Level | Triangles | Stalk before → after | LookAround before → after |
| --- | ---: | ---: | ---: |
| LOD0 | 1,536 | 18.09 → 1.98 | 18.13 → 1.92 |
| LOD1 | 704 | 16.36 → 1.97 | 16.36 → 1.90 |
| LOD2 | 224 | 11.44 → 1.98 | 11.82 → 1.77 |

Across 154, 106 and 66 coincident vertex pairs, normals, skinning and morph deltas matched. Mean absolute base color differences across the cuts were 1.31, 1.22 and 1.34 in the original hock revision on a 0–255 scale. These bilinear samples exclude lighting and mipmapping.

After generating the pose files with sample_throat.gd as above, run `python3 assets/tiger/check_forelegs.py -- "$poses" --hind` from the repository root. Omit `--hind` to check the forelegs. Both checks verify the current meshes against the hashes recorded by Godot.

### Upper thigh stripes

[Compare the earlier hip on the left with the revised coat on the right](hip-wrap.mp4) or [compare LOD0, LOD1 and LOD2 from left to right](hip-wrap-levels.mp4). The camera follows one hip in Stalk for 54 frames and the other in LookAround for 96 frames at 30 fps.

With `--coat`, the upper thigh and flank sample the same curved strip of the body texture using the resting mesh coordinates. The coarse mesh uses a lower boundary and a separate offset for each hip. The projection fades before the knee. Set `hip_wrap` to false on the five coat materials for the previous mapping. The GLBs, paw motion and shoulder morphs are unchanged. A few stripe ends still turn sharply near the tail base.

Run `python3 check_hip_wrap.py` with NumPy and FFmpeg. The test estimates local stripe orientation in the paired upper hip crops. It compares rows 18 pixels apart at half resolution, weighting the absolute sine of the angle change by horizontal edge strength. Lower values indicate less abrupt turning. It also checks that the horizontal gradient retains at least 85% of its earlier RMS value to guard against blurring. The measurement includes fur and lighting and does not assess the entire animal.

| Level | Stalk before → after | LookAround before → after |
| --- | --- | --- |
| 0 | 0.213 → 0.174 | 0.226 → 0.198 |
| 1 | 0.220 → 0.179 | 0.243 → 0.209 |
| 2 | 0.204 → 0.185 | 0.199 → 0.197 |

The script reads the LOD0 comparison by default. The other rows use the equivalent paired source captures before the three updated views were combined.

### Earlier upper thigh mapping

[Compare bd5dc11 on the left with the new wrap on the right](haunch.jpg), [watch both behaviors](haunch.mp4) or [compare levels 0 to 2 from left to right](haunch-levels.mp4).

Each hip has a separate texture chart between the flank and hock. The chart keeps the boundary rings fixed while redistributing the stripes around the bend. The rear bars are hand-shaped approximations. Some stripes still narrow abruptly near the tail root.

| Level | Hip triangles | Stalk stretch before → after | LookAround stretch before → after |
| --- | ---: | ---: | ---: |
| LOD0 | 900 | 16.87 → 3.14 | 15.38 → 2.76 |
| LOD1 | 440 | 14.11 → 3.26 | 12.91 → 2.89 |
| LOD2 | 164 | 13.97 → 3.40 | 13.66 → 3.34 |

These are 95th percentile ratios of the larger to smaller texture scale across 60 poses per behavior. Each hip now has consistent UV orientation. The largest mean absolute RGB difference at any of the 148, 100 and 60 sampled seam pairs was 0.94 or less on a 0–255 scale, before lighting and mipmapping.

Generate fresh pose files with sample_throat.gd and run `python3 assets/tiger/check_forelegs.py -- "$poses" --hip`. This also checks the shared normals, joint indices, weights and morph deltas.

### Ground motion in the field demo

[Watch the orbit test](orbit.mp4) or [see the wider field shot](field.mp4). The orbit cuts directly to the second behavior at three seconds.

[Compare the earlier forest floor on the left and the top-down texture on the right](trail.mp4). The old demo stretched a narrow strip of the background under the paws. The new field renderer samples a square forest floor texture at equal scale along both ground axes. Overlapping patches of soil, leaves and mottled light follow the ground through the orbit. That comparison predates the canopy light on the tiger.

In the earlier orbit movie at 8a2b71c, the minimum and median foreground detail correlations were 0.901 and 0.915 for Stalk and 0.888 and 0.908 for LookAround. The previous recording at b07ce5c scored 0.909 and 0.933 for Stalk and 0.893 and 0.933 for LookAround. The texture and encoding both changed. The camera test measures motion consistency, while the close-ups show the change in leaf shape and scale.

Run `python3 assets/tiger/check_orbit.py` from the repository root with NumPy and FFmpeg. It compares 43 frame pairs per behavior, five frames apart at 30 fps, using the known camera path and travel speed. It tracks luminance detail in a foreground strip after projecting the same ground points into the later frame. Higher correlation means closer agreement. The test requires every sampled pair to exceed 0.75. It does not measure joint motion.

### Distant landscape during camera turns

[Watch the corrected orbit](orbit.mp4). The distant landscape used to slide in the opposite direction from the far ground. The field camera now samples the backdrop at a horizontal offset of −1.8 times yaw in turns. Each texture period spans 0.9 UV units, so the landscape repeats twice in a full turn. The backdrop is flat. Nearby branches and distant hills still move together. This change affects the field recordings and Wildlife Naturalist. The standalone turntable has a plain background and the GLBs are unchanged.

Run `python3 assets/tiger/check_horizon.py` from the repository root with NumPy and FFmpeg. It tracks horizontal image detail in two strips outside the animal, comparing frames two apart and excluding slow turns below 0.024 radians per pair. In the earlier full showcase orbit, 0 of 50 pairs moved in the expected direction. In the orbit at 8a2b71c all 50 did. The larger of the two 95th-percentile position errors was 0.47 pixels. This measures backdrop motion separately from the soil test.

An earlier check of the 24 fps Wildlife Naturalist side view measured a median correlation of 0.826, down from 0.954, over 31 frame pairs four frames apart. That check uses a narrower detail filter. Fine detail still softens at low angles. The ground is flat and the distant habitat is a backdrop.

### Paw loading

[Compare the previous paws on the left with the new shapes on the right](padload.jpg). [Watch the close-up](padload.mp4) or [compare the three levels of detail](padload-levels.mp4) from left to right. The camera follows a forepaw and then a hind paw for one Stalk cycle each, followed by a forepaw in LookAround.

Four independent shapes widen the pads and lower the knuckles as weight transfers. The underside stays fixed through the lowest 6 mm. The paw behind the toes is shorter so the knuckles remain visible. The timing and amplitude are artistic estimates. The toes remain separate overlapping meshes. Their edges are most apparent with the coat disabled at LOD2.

At full load the paw width measured 20–50 mm above the sole increased by 10.8–12.9 mm across the three levels. Peak downward compression was 7.8 mm. The additional shapes increased the combined GLB size by about 5 MB without adding triangles.

The checker reconstructs 400 poses per behavior and 800 blended poses per level using the imported joint transforms and morph weights. Stalk slide remained below 0.093 mm on the sampled soles. With the preview’s ground correction, minimum clearance during transitions exceeded 0.09 mm. The separate attachment test checks that each toe intersects the main pad at 21 load weights. It excludes intersections between different toes.

Run from the repository root with Godot and Blender available.

```sh
poses=$(mktemp -d)
godot --headless --path . --script assets/tiger/sample_throat.gd -- "$poses" --paws
blender --background --factory-startup --python-exit-code 1 --python assets/tiger/check_paw_load.py -- "$poses"
```

### Toe profiles and short fur

[Compare c6f0f46 on the left with the new profiles and coat on the right](digits.mp4). [See all three detail levels](paw-shade-levels.mp4). The camera follows a front paw during Stalk and a rear paw during LookAround.

Every GLB has a softer curve above the pad, revised shading normals for the relaxed and loaded shapes and darker color between the toes. With `--coat` enabled the preview also sweeps short hair forward over each toe and down the ankle. The hair pattern uses the original mesh positions to stay with the paw through loading. It fades out on the sole. The optional hair uses the existing five coat layers.

Run `python3 assets/tiger/check_digits.py` at the repository root with NumPy and c6f0f46 in the checkout history. It replays `round_digits.py` and the subsequent hock revision and compares the complete file, then tests the affected triangles at 21 load values. LOD0, LOD1 and LOD2 moved 704, 496 and 320 vertices respectively. No affected face reversed against its earlier orientation at the same load. The smallest projected area ratio was 0.8685. The triangle counts, UVs, skin weights, animation tracks and underside positions stayed fixed.

The paw test above checked all four feet at each detail level. Every toe met its pad at all 21 load settings. Peak planted slide was below 0.093 mm. This verifies contact with the pad and allows neighboring toes to overlap.

## Optional eye reflections in Godot

[Compare the earlier shader on the left with the new lighting on the right](iris.mp4). [Watch the current eyes at LOD0, LOD1 and LOD2](iris-levels.mp4). Both films track one eye for the full Stalk cycle, then the opposite eye through LookAround.

The upper pupil reflects a wider strip of sky. Its position follows the reflected world direction, and the backdrop modulates its brightness. The lower iris has a warm return that fades toward the pupil and outer rim. This approximates light inside the eye with a fixed iris mask. It does not simulate refraction or moving branches. Set `iris_light` to zero to reproduce the previous shader. The GLBs have not changed.

Run `python3 check_iris.py` here with NumPy and FFmpeg. In the side-by-side movie, a median of 732 pixels per frame during Stalk and 480 during LookAround brightened by more than 20 gray levels. Frames 125 and 126 (zero-based) had none. At frames 124 and 127 part of the iris was still exposed. The script also accepts full-size 300-frame comparison captures as optional arguments. In a 544 × 288 eye crop, the peak absolute differences during full closure were 12, 13 and 13 gray levels at LOD0 through LOD2. These are encoded video comparisons, subject to compression noise.

### Earlier canopy reflections

[Compare the forest catchlight off and on](clearing.mp4). The camera tracks one eye during Stalk, then the other during LookAround. [Compare LOD0, LOD1 and LOD2 from left to right](clearing-levels.mp4). A pair of closely spaced highlights represents light through a gap above the tree line. Their direction stays fixed in world space as the eye turns. The shader widens the highlights and reduces their peak brightness as the projected eye shrinks. Set `clearing` to zero to disable this addition.

The standalone `--field-light` preview now uses the eye shader with a simple sky and foliage gradient. Wildlife Naturalist uses its forest backdrop. Both keep the highlights in the same pass as the reflected horizon. The ordinary preview and GLBs are unchanged.

Run `python3 check_clearing.py` with NumPy and FFmpeg. In the 816 × 510 comparisons the median number of pixels brightening by more than 48 gray levels is 96 during Stalk and 130 during LookAround. Frames 124–127 (counting from zero) have none. This checks the encoded footage and allows for compression noise. It cannot establish physical accuracy.


[Compare the earlier sky reflection on the left with the revised one on the right](sky.mp4). Both views follow the same eye through a blink for 72 frames at 30 fps. The camera moves around the head. The brighter patch of sky stays fixed in world space and the reflected horizon fades into the pupil. The habitat image controls how much sky shows through. This approximates distant light and cannot reflect moving objects.

The optional shader defaults to `sky_strength = 1.0`. Set it to zero to reproduce the earlier reflection. The GLB is unchanged. For the visibility check, compare matching 1440 × 900 Godot frames with the two settings at three angles per eye and three detail levels. Count pixels where any RGB channel differs by more than 8 on a 0–255 scale. The test checks fully open and closed poses. It does not measure every intermediate lid position.

[Compare three views from the previous lid geometry](reflections.jpg) with the original material on the left and a second pass on the right. [Watch the blink](gaze.mp4) at LOD0, LOD1 and LOD2 from left to right. The field footage uses Wildlife Naturalist’s forest image as a rough reflection of the surroundings. The shader follows the eye surface as the head and camera move. It cannot reflect nearby moving objects.

The GLBs and the default preview work independently of this effect. To try it in a Godot scene, pass a mipmapped landscape texture with sky in its upper half and a material instance unique to this animal. This uses the material’s next pass and adds a transparent draw of the mesh. Disable it for distant shots if fill rate is a concern.

```gdscript
func add_eye_reflection(material: BaseMaterial3D, landscape: Texture2D):
    var sheen := ShaderMaterial.new()
    sheen.shader = preload("res://assets/tiger/cornea.gdshader")
    sheen.set_shader_parameter("habitat", landscape)
    sheen.set_shader_parameter("atlas_size", Vector2(2048, 2048))
    sheen.set_shader_parameter("iris", Vector2(110, 73))
    sheen.set_shader_parameter("radius", 56.0)
    sheen.set_shader_parameter("forest", true)
    material.next_pass = sheen
```

## Optional short coat in Godot

[Compare the nose bridge without and with short hairs](bridge.mp4) or [watch all three detail levels together](bridge-levels.mp4). The camera follows the head through 54 Stalk frames and 96 LookAround frames at 30 fps. The hairs fan out toward the forehead, growing from under a millimeter above the nose to about 2.5 mm at full coverage farther up. The mask narrows around the eyes. Fine strands fade with distance to limit shimmer.

Use `--coat` in the preview. Set `bridge_coat` to false on the five coat materials to isolate this change. The effect shares the existing passes. It leaves the GLBs unchanged and requires the Godot coat shader. The short hairs still look more regular than the modeled whiskers in extreme close-ups.

Run `python3 check_bridge.py` with NumPy and FFmpeg in this folder. The original bridge mask reached 642, 238 and 47 vertices at LOD0 through LOD2. None has a blend shape offset. The test checks the location of those vertices and measures the encoded comparison. The mean absolute brightness difference in the central 200 × 220 pixels was 8.13 gray levels in Stalk and 7.87 in LookAround. The largest frame-to-frame step in the average difference across each view was below 0.18 on a 0–255 scale. This measures broad brightness changes and can miss individual flickering strands.

#### Pale markings around the eyes

[Compare the earlier coat on the left with the revised coat on the right](orbital.mp4)
or [watch LOD0, LOD1 and LOD2 together](orbital-levels.mp4).
The first 54 frames track one eye during Stalk. The remaining 96 track
the opposite eye through LookAround. Watch the edges of the pale strip
under the lower lid and the marks above the brow as the head turns.

With `--coat`, the shader samples color from the roots of short curved hairs.
This softens the boundary between the dark stripe and pale fur. It uses
the existing five layers and leaves the eyelid geometry and the GLBs
unchanged. Set `orbital_coat` to false on the fur materials for the earlier
appearance.

Run `python3 check_orbital.py` in this directory with NumPy and FFmpeg.
The test samples bright pixels in two rectangles above and below the
center of the tracked eye. Local contrast is the mean absolute brightness
difference over two pixels along the horizontal and vertical axes.
The last column measures the largest frame-average absolute change within
35 pixels of the center. All values use a 0–255 grayscale range.

| LOD0 clip | Lower contrast before → after | Upper contrast before → after | Peak center change |
| --- | ---: | ---: | ---: |
| Stalk | 2.12 → 7.37 | 2.31 → 5.50 | 1.56 |
| LookAround | 4.61 → 8.81 | 4.05 → 7.08 | 1.59 |

These measurements include compression noise. The center region is fixed
in the frame and does not cover the whole moving iris. The separate blink
check tests whether the lid hides the iris at closure.

[Compare the brow fur off and on](brow.mp4) or [compare the three levels of detail](brow-levels.mp4). The camera tracks one eye in Stalk and the other through LookAround. Short strands follow the tilt of the socket and sweep away from the nose. The effect shares the existing five coat passes. Set `brow_coat` to false on the coat materials to disable it. The turntable uses `--coat --field-light`. The GLBs and blink curves are unchanged. The outer corner of the upper lid still looks angular in some close views.

Run `python3 check_brow.py` with NumPy and FFmpeg. The test compares the 816 × 510 halves of each encoded frame. Within 35 pixels of the center, mean absolute brightness change stays below 3 gray levels. Beyond 215 pixels it exceeds 4 levels. The largest step in the average difference between frames was 0.34 in Stalk and 0.12 in LookAround. These measurements describe the film and can miss individual flickering hairs.


Pass `--coat` after the preview's `--` separator. In Wildlife Naturalist the coat starts enabled and G toggles it. The same five passes now sweep fur over the cheeks toward the neck, tapering around the eyes and nose. The GLBs are unchanged.

[Compare the previous coat on the left with the cheek fur on the right](face-coat.mp4). This earlier 30 fps shader comparison predates the geometry change and shows 54 frames of Stalk followed by 96 of LookAround. The camera follows the head. Some lower cheek bristles still look dark in profile and stripe edges soften in front view.

Run `python3 check_face_coat.py` with NumPy and FFmpeg to compare the synchronized halves at half resolution. The largest frame-to-frame change in the average brightness difference was 0.11 grayscale units in Stalk and 0.34 in LookAround on a 0–255 scale. The average cannot rule out flicker in individual hairs.

### Earlier back and shoulder comparison

[Compare the plain material on the left and guard hairs on the right](guard-hairs.mp4). [Inspect the effect across LOD0, LOD1 and LOD2](coat-levels.mp4). Each shot lasts 96 frames at 30 fps. The first shot slows Stalk to make the shoulder motion easier to see. The second plays LookAround at its original speed.

The optional Godot guard hair effect uses five transparent passes over the skinned back and shoulders. Each Stalk and LookAround comparison covers one cycle per behavior. In the LOD0 comparison the largest frame-to-frame change in the effect’s mean luma contribution was below 0.3/255 in a fixed crop. Local shimmer and native GPU cost remain unmeasured. The crop spans 960 × 480 pixels starting at (240, 96) in the 1440 × 900 frames. The comparison averages grayscale differences after reducing the crop to half size. This can hide changes in individual strands.

The shader follows the existing skin weights and blend shapes. It uses the dorsal part of the supplied texture atlas and sweeps the layers toward the tail. The five extra draws use the whole surface, with a mask restricting the visible effect. The earlier performance numbers do not include this option. The GLBs work independently of it.

For a custom scene, insert this line once after setting the vertex color flags on the animal’s own material. If using the reflection pass, attach that first. For a shared material, apply this once per material, outside the instance loop.

```gdscript
    preload("res://assets/tiger/mantle.gd").attach(material, false)
```

### Tail base and outer thigh coat

[Compare 9d6ddb3 on the left with this revision on the right](rump.mp4). Watch the stripe ends as the thigh swings through Stalk, then look underneath the tail as it moves during LookAround. [Compare the current levels of detail from left to right](haunch-levels.mp4).

The two thigh textures use the hip surface position to place the lower bars. The upper stripes follow the coat at each flank, with shorter irregular hairs along their edges. The only texture coordinates changed are on the disk under the tail. Previously, each triangle on this disk sampled its own narrow strip of coat. The triangles now share one flat projection with matching color at the rim. Mesh positions, skin weights, morph targets and animation tracks stayed unchanged. Some stripes still bend abruptly on the inner thigh and at the upper LOD2 join. A narrow band of shadow remains below the tail.

The table reports absolute differences averaged over the three RGB channels on a 0–255 scale. The check samples 17 evenly spaced points per border edge, including both endpoints, using bilinear filtering on the embedded color map before lighting.

| Level | Samples | Mean before → after | Peak before → after |
|---|---:|---:|---:|
| LOD0 | 612 | 38.14 → 0.55 | 101.44 → 6.17 |
| LOD1 | 408 | 41.28 → 0.58 | 117.08 → 5.02 |
| LOD2 | 272 | 34.05 → 0.58 | 83.93 → 2.31 |

Run `python3 assets/tiger/check_rump.py` from the repository root with NumPy and FFmpeg. The check also verifies shared UVs within the disk, clearance from other texture regions and agreement with the planar projection. Use the hip test above to verify the animated thigh seams.

## Tail coat

[Compare 916034b on the left with the revised wrap on the right](tail-wrap.mp4) or [watch all three levels from left to right](tail-levels.mp4). The bands follow the length of the curved tail. The underside fades to pale fur near the rump. The distal bands continue all the way around the tip. Positions, skin weights, normals, morph displacements and animation samples match the previous revision when compared by triangle corner.

Run `python3 check_tail_wrap.py` in this folder with NumPy and FFmpeg. The test compares the repeated 17-pixel strips across the cut in the three embedded maps. It also checks the seam vertices and the texture area reserved for the tail. The largest channel difference was zero across all three levels. This measures base textures before lighting and mipmapping.

The updated tail passed the attachment and self-intersection checks at 60 samples each of Stalk and LookAround per detail level. The earlier hip comparison above records the tail pattern before this update.

## Lighting in the recordings

[Compare the previous field lighting on the left and the new lighting on the right](lighting.mp4). Both views use the same geometry and animation. The [studio turntable](turntable.mp4) uses the revised preview script. Both setups use Reinhardt tone mapping and a weak diffuse light from below. The studio has neutral lights and the field uses a warmer sun. These are renderer settings. The GLBs are unchanged.

For the field comparison, Godot 4.7.2 Web rendered six moving and six resting views per detail level. A matching magenta background pass isolated the animal, excluding a narrow border. Across 10,744,691 sampled pixels in 36 lossless frames, the number with at least one RGB channel at 255 fell from 298,650 to zero. Pixels with luma below 8 on a 0–255 scale changed from 5,984 to 6,441. These counts apply to the sampled field views before video compression. They do not measure the studio turntable or every frame in the film.

## Starting and stopping

[Compare the former blend on the left with the revised steps on the right](steps.mp4). The field camera shows a stop at 1.2 seconds and a restart at 3.73 seconds. The upper body still blends over 0.36 seconds. The legs change gait over 1.404 seconds. Each swing has a separate window, with the foot anchored relative to the moving ground between swings. The script solves the two leg segments in the sagittal plane. It assumes these rigs’ equal segment lengths and a flat floor.

The [turntable](turntable.mp4) uses the same leg solver in place. In a traveling scene, advance the player first and apply the distance returned by `advance_step(delta)` along the forward axis while the step is active. These changes are in the Godot scripts. The GLB clips have not changed.

Run `godot --headless --path . --script res://assets/tiger/check_steps.gd` from the repository root. At each of three detail levels, it tests 16 phases in each direction at 24 and 60 fps. It sums absolute forward travel per ankle in ground coordinates over consecutive samples where the lowest rigid sole point is within 3 mm of the floor. The test compares both methods over the same time interval, including the first sample at or after the end of the step.

| Direction | Previous worst | Revised worst |
| --- | ---: | ---: |
| Stop | 346.83 mm | 2.52 mm |
| Start | 260.42 mm | 2.45 mm |

The metric excludes airborne intervals, toe deformation and lateral slip. It covers uninterrupted switches between loops. It does not test reversals during a step or uneven ground.

## Interrupting a step

[Compare rapid switches](reversals.mp4) in Wildlife Naturalist. The previous controller runs on the left and the revised one on the right. Both stop at 1.20 s and restart at 1.40 s. A second stop at 2.73 s sets up a start at 4.57 s that gets interrupted at 4.77 s.

The controller samples each destination pose when loading the animal. A new request inherits the current speed and foot positions. The solver schedules each swing from the ankle’s position relative to the leg root. These changes apply to the Godot controller on flat ground. The underlying GLBs are unchanged.

Run `godot --headless --path . --script res://assets/tiger/check_reversal.gd`. The test reverses both transitions at four fractions of the step from eight starting phases, at 24 and 60 fps across all three detail levels. Across 384 reversals, the largest difference in average ground speed between the two frames straddling the switch was 2.68% of gait speed, down from about 91%. At the call itself, the ankle’s forward coordinate stayed fixed. This checks the intermediate rig state before the next rendered frame.

The worst cumulative ankle travel during contact after a reversal was 3.48 mm using the 3 mm threshold above. At least one sole remained within 3 mm of the floor on every sampled frame after the reversal.

## Leg movement during rapid restarts

[Watch the former controller on the left and the revised one on the right](joints.mp4). Both recordings run at half speed and show a stop request halfway through the gait, reversed about a tenth of the way through the stop. A foot close to its destination can land first, giving the longer swing time to finish. The knee bends further during the swing.

The same 384 cases in `check_reversal.gd` measure the maximum single-frame change in height of a hip or shoulder and the maximum 3D distance travelled by a knee in the stationary model frame. Each column reports its own worst sample across all legs.

| FPS | Leg root before → after (mm) | Knee before → after (mm) |
| ---: | ---: | ---: |
| 24 | 78.1 → 29.0 | 85.0 → 54.6 |
| 60 | 31.3 → 15.1 | 34.4 → 22.1 |

At least one foot stayed within 3 mm of the ground throughout every sampled restart. These checks measure continuity on level ground. Wildlife footage is still needed to judge natural timing.

## Nose profile

[Compare the previous tiger on the left with the new one on the right](nose.mp4) or [see LOD0 through LOD2 side by side](nose-levels.mp4). The camera follows the head through Stalk and circles the muzzle during LookAround. The rims project above recessed nostrils. A fine grain across the pink skin changes the reflected highlights. The recesses end at a closed surface. LOD2 adds five vertices and ten triangles across the nose and still shows facets at close range.

Run `blender --background --factory-startup --python-exit-code 1 --python assets/tiger/check_planum.py` from the repository root. It checks the welded edges, UV area, head intersections and whisker attachment in the bind pose. It also measures the deepest point relative to a straight line across each vertical profile from 943 to 982 mm above ground. Six profiles cover both sides at 26, 30 and 34 mm from the midline.

| Detail | Previous depth at 30 mm, both sides | Revised depth at 30 mm, both sides |
| --- | --- | --- |
| LOD0 | 0.00 / 0.05 mm | 11.34 / 10.74 mm |
| LOD1 | 0.00 / 0.00 mm | 10.44 / 8.32 mm |
| LOD2 | 0.20 / 0.00 mm | 6.34 / 6.71 mm |

Depth here describes the mesh profile. It has not been calibrated against a live tiger.

### Belly fur

[Compare a387510 on the left with the new coat on the right](abdomen.mp4) or [watch LOD0, LOD1 and LOD2 side by side](abdomen-levels.mp4). Each 30 fps recording follows the belly from one flank to the other during Stalk, then repeats the arc during LookAround at 1.8 seconds.

The old side projection stretched dark bands across the underside. The revised color map tapers the stripes into a pale center and adds fur along the body. This recording predates the inner shoulder revision below. The center color and stripe shapes are artistic choices.

Run `python3 assets/tiger/check_abdomen.py` from a checkout with Git history including a387510 and 2546782, NumPy and FFmpeg. The checker compares those two revisions and also verifies the current belly strip below texture row 1088 (smaller row indices). Exactly 94,000 color texels changed at each level in that earlier pass. The test verifies that the changes stay in the abdominal strip and compares 6 × 6 texel neighborhoods at 40, 28 and 10 shared rim vertices respectively. These neighborhoods match the previous base texture. The test also compares every other GLB buffer view byte for byte. It does not test filtering at lower mip levels.

### Inner shoulders

[Compare 2546782 on the left with the new mapping on the right](inner.mp4). [View LOD0, LOD1 and LOD2 from left to right](inner-levels.mp4). Each clip shows Stalk followed by LookAround at 1.8 seconds. The view passes underneath the forelegs to expose the stretched bands that were visible across the chest.

Each inner shoulder has a separate UV patch. Pale fur continues from the chest into the legs. Some compression remains when the elbow swings forward, and the paw outlines still look angular up close.

Both columns use the current poses and compare the old UV layout with the current one. The table shows the 95th percentile ratio of the larger to smaller texture scale, measured over 60 Godot poses per behavior. A value of one indicates equal scale in both directions.

| Detail | Triangles | Stalk before | Stalk after | LookAround before | LookAround after |
| --- | ---: | ---: | ---: | ---: | ---: |
| LOD0 | 450 | 8.390 | 3.204 | 5.260 | 1.384 |
| LOD1 | 220 | 7.438 | 3.148 | 5.257 | 1.633 |
| LOD2 | 82 | 5.326 | 2.437 | 5.068 | 1.440 |

Generate fresh poses with sample_throat.gd as described above. Run `python3 assets/tiger/check_inner.py -- "$poses"` from a checkout that includes 2546782, with NumPy and FFmpeg installed. The checker compares the same triangle corners before and after the split, including normals, skin weights and morph targets. It checks both orientations and measures base color at 94, 64 and 38 border vertices. At corners with multiple neighbors it uses the closest color. The largest difference averaged over RGB in the earlier revision was 5.10 on a 0–255 scale. Lighting and mipmaps can change the visible result.

### Paw undersides

[Compare 3e4d47e on the left with the new pads on the right](soles.mp4). [Compare all three detail levels](soles-levels.mp4). The diagnostic camera looks up through a hidden floor with a light below the paw. It follows the front foot for one Stalk cycle, the hind foot for another, then the front foot through LookAround from 3.6 seconds. [Watch the matching ground view](padload-levels.mp4).

The central pad and four toes have separate patches of pebbled skin. Color, surface normals and roughness share the same outline. LOD0 and LOD1 add a rolled edge and sloped toe pads. LOD2 keeps the original triangle count and spreads each tip across three vertices. Across 64 horizontal toe sections its median tip angle widened from 70.6 to 111.2 degrees. The low-detail toes still look angular when magnified.

Run `python3 assets/tiger/check_soles.py` from a checkout containing 3e4d47e with NumPy and FFmpeg. It verifies triangle counts, orientation, texture bounds and animation samples against that commit. The earlier inner shoulder test now excludes the revised toe region when comparing geometry with 2546782. Use the paw load test above for motion and floor clearance. Across the three levels all four toes met each pad at 21 load settings. Sampled stance slide stayed below 0.093 mm and minimum clearance was 0.0999 mm in the Godot test. These tests measure this rig and its playback settings on level ground.

### Outer foreleg coat

[Compare b6a5ae3 on the left with the current version on the right](cuffs.mp4). [View LOD0, LOD1 and LOD2 side by side](cuffs-levels.mp4). These 30 fps Godot recordings follow one side through Stalk and switch to the opposite side for LookAround at 1.8 seconds.

The dark bars now follow the curve of the outer leg and taper into the orange coat. The left and right patterns differ, with lighter fur near the wrists. These markings are an artistic choice. The exact shapes have not been checked against a photographed individual. The chest border in these clips predates the following revision.

Run the following from the repository root with b6a5ae3 in Git history, NumPy, FFmpeg and Godot 4.7.2.

```sh
poses=$(mktemp -d)
godot --headless --path . --script assets/tiger/sample_throat.gd -- "$poses"
python3 assets/tiger/check_cuffs.py
python3 assets/tiger/check_forelegs.py -- "$poses"
python3 assets/tiger/check_inner.py -- "$poses"
python3 assets/tiger/check_soles.py
```

The outer leg check compares the two foreleg rectangles and excludes the later inner shoulder update. The buffer comparison uses 193c07e and checks that current base color still matches that revision. The inner shoulder and sole checks exclude those two rectangles from their earlier color comparisons. For each bar, the new check counts contiguous columns from the rear toward the front with a three-pixel vertical mean below 108 in the red channel. The two upper bars went from 27 columns each to 68 and 60. The lower bars went from 26 each to 48 and 53. These are texture measurements, independent of lighting.

Across 60 poses per clip per level, the 95th percentile foreleg stretch ratio peaked at 1.942. All 314 cut pairs matched in normals, joint indices, weights and morph deltas. The largest base color difference averaged over RGB was 7.11 or less on a 0–255 scale.

### Inner shoulder color

[Compare LOD2 at f82d21b on the left with the revised coat on the right](join.mp4). [Watch all three levels from the outside](join-levels.mp4) or [follow the camera under the chest](inside-levels.mp4). Each recording shows Stalk for 1.8 seconds followed by LookAround for 3.2 seconds.

The old color map pulled unrelated stripes into the corners where three texture patches meet. Each border now takes its color from the adjacent triangle along the same edge. The pale fur fades toward the orange outer coat. The edge of the chest still looks angular at LOD2 when the leg swings forward.

The table compares absolute differences averaged over RGB on a 0–255 scale. We used 64 evenly spaced interior samples per shared edge with bilinear filtering and no lighting. Each pair shows the previous and current values.

| Detail | Samples | Mean | 95th percentile | Peak |
| --- | ---: | ---: | ---: | ---: |
| LOD0 | 6,016 | 3.18 → 0.98 | 9.63 → 3.01 | 139.29 → 43.37 |
| LOD1 | 4,096 | 3.73 → 1.01 | 16.53 → 3.38 | 127.00 → 24.85 |
| LOD2 | 2,432 | 5.46 → 0.99 | 32.04 → 3.16 | 116.50 → 13.01 |

Run `python3 assets/tiger/check_join.py` from the repository root with NumPy, FFmpeg and Git history including f82d21b and 193c07e. This verifies the non-color buffers at 193c07e against f82d21b, checks the current base color against 193c07e and bounds the altered texels to the shoulder region. The earlier outer leg and sole tests exclude that region. The inner shoulder vertex test still covers all 196 border vertices. Its largest difference averaged over RGB was 5.21 or less. All 690 throat tuft centerlines intersected the torso across 60 poses per loop at their respective levels.

### Whisker pads

[Compare the old and new muzzle](whisker-pads.mp4) or [watch LOD0, LOD1 and LOD2 from left to right](whisker-levels.mp4). Stalk lasts 54 frames and LookAround lasts 96 frames at 30 fps. The camera follows the head from opposite sides in the two clips.

With `--coat`, short hairs curve away from the groove below the nose and across the spotted whisker pads. The shader varies the pigment along the hairs and fades fine detail with distance. The long whiskers and GLBs are unchanged. The pale band above the nose in that comparison is addressed below.

Run `python3 check_whisker_pads.py` in this folder with NumPy and FFmpeg. It compares the two halves of the LOD0 video. In the 12 frontal Stalk frames, mean absolute vertical contrast over two pixels in the lower muzzle increased from 5.85 to 11.90 gray levels. In 19 frontal LookAround frames it rose from 6.00 to 12.17. The same check on the paired source videos at LOD1 and LOD2 also showed increased contrast. Mean absolute change in a central patch of nose leather stayed below 1.08 gray levels in each sampled frontal frame across the three levels. These measurements test local detail and spill into the nose. They cannot establish realism.

### Fur above the nose

[Compare the previous straight cutoff on the left with the curved edge on the right](nasal-rim.mp4) or [watch LOD0, LOD1 and LOD2 together](nasal-levels.mp4). The camera follows the muzzle from one side during Stalk and the other during LookAround. Both clips run at 30 fps. The left view uses the same whisker pads as the right.

With `--coat`, the fur follows the dip between the nostrils. On the coarsest mesh, the two rings across the upper edge of the nose are about 64 texels apart. The shader extends the fur layers across the gap and trims their opacity per pixel. The tips pick up some of the warmer pigment farther up the bridge. Set `nasal_rim` to false on the five coat passes to recover the previous transition. The GLBs are unchanged.

Run `python3 check_nasal_rim.py` with NumPy and FFmpeg in this folder. It verifies that all 150, 54 and 15 vertices in the support area lie on the muzzle and have no blend shape offsets. It then measures the LOD0 video at 10 frontal views in Stalk and 18 in LookAround. The test compares contrast across the pale strip and mean absolute differences on the nose leather and dark nostril pixels.

At LOD0 the mean two-pixel contrast in the strip rose from 0.23 to 11.27 gray levels in Stalk and from 0.27 to 11.15 in LookAround. Across the paired renders at all three levels the peak mean absolute difference for each sampled nose or nostril region stayed below 1.04 gray levels. Some short hairs still look parallel in extreme close-up, especially in profile.

### Coat behind the cheeks

[Compare the previous coat on the left with the revised neck on the right](neck.mp4) or [watch LOD0 through LOD2 from left to right](neck-levels.mp4). Stalk shows one side for 54 frames and LookAround shows the other for 96 frames, at 30 fps. Use `--coat` in the preview. The GLBs are unchanged.

The neck now samples a neighboring patch of the shoulder texture and extends a stripe down behind the jaw. A curved grain follows the neck wrap and tapers into the pale throat. The stripe still bends sharply near the shoulder at some angles.

Run `python3 assets/tiger/check_neck.py` with NumPy and FFmpeg installed. The script compares the LOD0 halves of neck.mp4. It smooths fine hairs and counts distinct dark dips across a 210-pixel strip centered on the change. The average per row fell from 3.325 to 2.274 in Stalk and 2.324 to 1.372 in LookAround. This measures how often the patch breaks into smaller markings. It does not establish whether the markings match a real tiger.

### Iris placement

[Compare the original mapping above with the revision below](focus.mp4). [Watch LOD0, LOD1 and LOD2 from top to bottom](focus-levels.mp4). Each clip tracks the head through Stalk and LookAround so both pupils can be inspected from the front and during turns.

The previous texture offset put each neutral iris center 2.625 mm toward the outside of its corneal shell. Both now sit on the shell centerline. The horizontal texture scale changed from 82 to 70 texels per 21 mm, widening the frontal pupil while preserving some foreshortening at oblique angles. This is an artistic adjustment. The iris still follows the curved eye surface and can appear narrow on the far side of a turn.

Run `python3 assets/tiger/center_iris.py` with NumPy and commit 104df7b available. The script reconstructs all three GLBs and compares the bytes, allowing the horizontal eye texture coordinates and the subsequent LOD2 tail adjustment described below. The gaze morphs, eyelids and animation tracks remain unchanged.

### Tail coat

[Compare the tail without and with the extra fur](tail-coat.mp4), or [watch LOD0, LOD1 and LOD2 from left to right](tail-coat-levels.mp4). Each pass covers Stalk and LookAround. The Godot preview enables this with `--coat`. To isolate the change set `ring_coat` to false on all five layers.

The hairs follow the length of the tail atlas. Their direction changes with the skinned surface. The fiber pattern repeats around the tail, with shorter hairs near the end and reduced opacity at grazing angles. The underlying GLBs are unchanged. The tip is still angular in close views of LOD2.

Run `python3 assets/tiger/check_tail_wrap.py` with NumPy and FFmpeg. The shader mask selects only tail vertices, with positive coverage on 496, 251 and 97 vertices respectively. No adjacent triangle reaches the rump. The repeated texture borders matched in the color, surface and normal maps at all three levels.

### LOD2 tail tip

[Compare 4065b51 on the left and the new tip on the right](round-tip.mp4). [Watch LOD0 through LOD2 together](round-tip-levels.mp4). Both films track the last tail joint for a full Stalk cycle followed by LookAround.

The second-to-last cross-section now sits 9.4 mm closer to the tip. Its radius, tilt, normals and texture coordinates follow the taper more closely. The final ring, joint weights and 4,996-triangle count stay fixed. Run `python3 assets/tiger/round_tip.py` from the repository root with NumPy and commit 4065b51 available to verify the exact edit.

Across 60 poses per loop, the largest sampled difference from the high-detail tip fell from 9.41 to 4.26 mm. At each pose the comparison measured the outermost projection of the last 136 mm of tail along 13 inclinations and 24 azimuths. This checks the outer envelope only. Close views still show the seven-sided cross-section. In 360 samples across the three levels, the tail stayed in contact with the torso and no nonadjacent tail triangles intersected.

### Short coat on the lower legs

[Compare the previous coat on the left with this revision on the right](shin.mp4) or [watch LOD0, LOD1 and LOD2 from left to right](shin-levels.mp4). The camera follows the rear legs during Stalk and the first half of LookAround, then cuts to the front legs. Look at the edges of the dark stripes and the direction of the hair across the hock.

With `--coat`, the five existing fur layers now extend from the paws to the upper legs. The direction changes around the bend in the rear leg. Two projections use the mesh's rest positions so the fine hair pattern follows the skin through UV cuts. Set `shin_coat` to false on all five layers to compare. The GLBs are unchanged. The low mesh still has an angular outline around the joint.

Run `godot --headless --path . --script res://assets/tiger/check_flank_coat.gd` from the repository root. The test checks that each vertex in the new region is primarily bound to the expected leg, counts duplicate positions with different UVs and verifies that the coat samples the matching rest position. Counts include duplicates.

| Detail | Each rear leg | Each front leg | UV duplicates across four legs |
| --- | ---: | ---: | ---: |
| LOD0 | 509 | 264 | 172 |
| LOD1 | 258 | 121 | 124 |
| LOD2 | 104 | 42 | 84 |

### Whisker visibility

[Inspect a matched crop on dark green](whisker-filter.png) or [watch the previous rendering on the left and the filtered whiskers on the right](whisker-filter.mp4). [Compare all three levels from left to right](whisker-filter-levels.mp4). The 34 high-detail and 16 medium-detail whiskers retain their original geometry and motion. With `--coat`, the innermost coat layer adds a pale, translucent edge when the projected radius drops below 0.92 pixels. The extra radius is capped at 1.8 mm. Set `whisker_filter` to false on the coat layers to disable it.

The visibility test uses eight poses per clip and setting at 1440 × 900 in Godot Web. A head-relative camera looks at (1.115, 0.922, 0) in bind space with an orthographic width of 1.10 m for Stalk and 0.72 m for LookAround. The test counts pixels more than 12 gray levels above the plain background, with no bright neighbor among the eight surrounding pixels. It excludes dense patches within a 7 × 7 window. Lower counts indicate fewer disconnected dots. The count also includes stray hairs and does not measure flicker between frames.

| Detail | Stalk off → on | LookAround off → on |
| --- | ---: | ---: |
| LOD0 | 205 → 54 | 269 → 123 |
| LOD1 | 146 → 48 | 178 → 90 |
| LOD2 | 32 → 32 | 89 → 89 |

LOD2 has no whisker geometry. Its paired grayscale frames matched exactly. Use `python3 assets/tiger/check_whisker_filter.py "$lod0" "$lod1" "$lod2"` with NumPy and FFmpeg. Each directory contains PNG captures 0000 through 0031. Capture Stalk then LookAround with the filter off, then repeat with the filter on.

## Forest light at the paws

[Watch the same steps with the original lighting above and revised lighting below](understory.mp4). The camera follows one Stalk cycle and switches to LookAround at 1.8 seconds with the gameplay blend. [Field view](field.mp4) shows the result at normal distance.

The Wildlife Naturalist ground shader in [habitat.gdshader](habitat.gdshader) uses the projected silhouette to remove direct sun from gaps in the canopy. Where foliage already screens the sun, only 22% of the old shadow multiplier remains. Diffuse body and toe shading still follow the rig. This shader needs the field scene's terrain texture, projection and caster viewport. The standalone model preview has its own floor.

Run `python3 check_understory.py` with NumPy and FFmpeg to check the LOD0 comparison. It measures how much of a lower strip gets brighter or darker and monitors a strip above the trail for unintended changes. Across separate captures at all three levels, the median fraction changing by more than ten gray levels above the trail stayed below 0.06% in both behaviors. Compression contributes small differences.

### Forest reflection through a blink

[Compare the original sky stripe on the left with the softer reflection on the right](forest-eye.mp4). The camera follows one eye for 54 Stalk frames and the other for 96 LookAround frames. The cornea now samples gaps in the forest texture in the reflected direction. The sampled area widens with distance, while small highlights from the clearing remain separate. The standalone preview uses a sky gradient with `--field-light`. Wildlife Naturalist uses the forest backdrop. Set `forest_gaps` to false to restore the stripe.

[Inspect six lossless frames during LookAround](forest-blink.png). Each pair of rows shows the old and revised lighting, from LOD0 at the top to LOD2 at the bottom. Run `python3 check_forest_eye.py` with NumPy and FFmpeg. The script checks the moving LOD0 comparison and measures pixel changes on the uncompressed RGB crops at all three levels. The two center columns match exactly while the lid is closed. Both frames before and after those columns show changes. The compressed movie alone has small differences even during closure.

### Fur around the tail base

[Compare the earlier coat on the left with the new pattern on the right](rear-coat.mp4). [Compare LOD0, LOD1 and LOD2 from left to right](rear-coat-levels.mp4). Both recordings show 54 Stalk frames and 96 LookAround frames. The camera sweeps behind the moving tail to show where each bar ends.

With `--coat`, the five existing layers brush hair down and out from the tail base. The shader samples the two flanks at different heights and blends the stripe ends into a warmer center and pale underside. Set `rear_coat` to false for the earlier appearance. The markings are an artistic choice. The embedded textures and geometry are unchanged. The lowest level still shows a pointed underside from behind.

Run `python3 assets/tiger/check_tail_wrap.py` with NumPy and FFmpeg. The haunch mask covers 515, 286 and 149 vertices respectively. It has equal weights on duplicate positions, covers the entire disk under the tail and excludes all triangles touching a tail joint. The script also checks the embedded tail texture borders.

### Underside between the hind legs

[Compare the earlier low mesh on the left and the adjusted mesh on the right](arch-fit.mp4). [Watch LOD0 through LOD2 from left to right](arch-fit-levels.mp4). The rear camera looks up through one Stalk and one LookAround cycle. Four positions on the inner thighs move closer to the belly centerline, with less pull from the hind legs. Their UV duplicates share the same changes. LOD2 remains at 4,996 triangles. Some angular edges remain where the thigh meets the belly.

After generating fresh sample_throat.gd poses with `--paws`, run the following with 5e4b4d7 in Git history.

```sh
python3 assets/tiger/fit_arch.py "$poses"
blender --background --factory-startup --python-exit-code 1 --python assets/tiger/check_arch_contact.py -- "$poses"
```

The fit test compares four points 20 mm either side of the bind centerline across two belly sections. Peak distance to LOD0 fell from 17.32 to 5.32 mm in Stalk, 14.32 to 2.56 mm in LookAround and 17.19 to 5.18 mm during transitions. The 27 affected faces retained positive projected area relative to their previous orientation. Blender found no overlaps between these faces and nonadjacent rear surfaces in 400 samples of each clip and 800 transition samples. These measurements cover the edited patch only.

### Paw profile under load

[Compare the original on the left with the raised knuckles on the right](knuckles.mp4). The camera follows a front paw for one Stalk cycle, then a hind paw, then circles the front paw during LookAround. [Compare the revised levels from LOD0 to LOD2, top to bottom](knuckle-levels.mp4).

The upper profile rises by up to 13 mm in front and 11 mm behind. These are artistic adjustments. The arch tapers to zero at 6 and 102 mm above ground. Rest and loaded normals follow the local slope. The sole positions and load displacements are unchanged. Some faceting remains at the outside toes in LOD2.

Run knuckles.py with NumPy to replay the edit from 6829e61 and check projected triangle areas across 21 loads. Run check_paw_load.py in background Blender using the sample_throat.gd --paws outputs. Each of the four toe shells still met its pad at every load setting on all three meshes. Planted slide stayed under 0.1 mm. These tests cover flat ground. Validation against live tiger footage remains open.

### Short fur across the forehead

[Compare the previous coat on the left with the new coat on the right](forehead.mp4). [Watch all levels from LOD0 to LOD2](forehead-levels.mp4). Each view follows the head through one Stalk and one LookAround cycle. The short hairs sweep upward and outward, carrying color from the stripes into the lighter patches. Their color varies independently of length in the white areas. Some pale regions still look smooth at extreme magnification.

Use `--coat` to see the change in the Godot preview. Set `forehead_coat` to false on the five mantle materials to disable it. The GLBs and animation tracks are unchanged.

Run `python3 assets/tiger/check_forehead.py` with NumPy and FFmpeg from the repository root. The test checks the selection on all meshes and compares the two halves of the LOD0 video. It measures two-pixel luminance differences in pale regions identified in the original view, plus a lower control strip and frame-wide changes. These are image texture checks. Direct comparison with tiger footage remains open.

### Nape silhouette

[Compare the previous and revised nape](crest.mp4) during Stalk and LookAround, or [watch LOD0 through LOD2 side by side](crest-levels.mp4). The raised orange ledges between the ears came from long layers of fur seen almost edge-on. The new hairs lie back along the neck. Their density follows the same three-dimensional coordinates on both sides of the texture seam. Use `--coat` in the Godot preview. Toggle `crest_filter` on all five mantle materials to compare. The GLBs are unchanged.

Run `python3 assets/tiger/check_crest.py` with NumPy and FFmpeg. It checks both sides of the seam on all meshes and measures the first Stalk frame of the LOD0 comparison. Over 244 central columns, the mean absolute step in the top orange edge fell from 0.79 to 0.12 pixels. This measures the jagged outline in that view alone. The exposed ridge still looks smooth in close-up.

### Contact shadows behind the feet

[Compare the original preview above with the corrected preview below](ground-order.mp4). The preview now draws the ground and the contact shadows before the animal. This keeps a distant foot's shadow off nearer legs and preserves the color of the toes. The field scene already used this order. The model files are unchanged.

Append `--check-floor` to the turntable options including `--paw-shade` with a rendering display. Repeat with FAUNA_LOD set to 0, 1 and 2. At 16 poses per level, the test covers the shadows first with the background color and then with green. Pixels unchanged by both background colors identify opaque surfaces. It samples every fourth row and column and flags changes greater than 0.012 in the green channel. Across 48 Godot Web views, zero of 632,723 opaque samples exceeded the threshold, and all views showed shading on the ground. This check excludes partially transparent edges.

### Stripe stability across the back

[Compare the previous coat on the left and the revised coat on the right](saddle.mp4) during Stalk and LookAround. [Watch the new coat at LOD0, LOD1 and LOD2](saddle-levels.mp4). The clearest difference appears where the lit hairs meet the forest behind the tiger.

With `--coat`, the preview adds missing mip levels to the imported textures and requests anisotropic filtering. Godot Web reported 11 smaller levels for both the color and normal maps. The shader shortens the raised fur layers over the spine, lays them back and averages fine hairs separately from larger clumps as the viewing angle changes. The GLBs are unchanged. At extreme magnification a fine line remains along the silhouette. The added texture memory and loading time have not been benchmarked.

Run `python3 assets/tiger/check_saddle.py` with FFmpeg and NumPy. The paired LOD0 film contains 54 Stalk poses and 96 LookAround poses per side. The checker counts pixels that differ from both vertical neighbors by more than 20 luminance steps in the same direction. In the upper crop, the average count fell from 2,116 to 588 during Stalk and from 3,549 to 514 during LookAround. Fewer pixels switched into or out of that group on successive frames. The lower patch retained stripe contrast within 4% at a spacing of 32 pixels for both clips and all three meshes. The upper crop includes some background and the moving outline, so the counts also reflect motion and compression.

### Shoulder fur in motion

[Compare the previous coat on the left with the revised coat on the right](shoulder-fur.mp4). The first 72 frames follow the near shoulder in Stalk. The next 96 move around the opposite shoulder during LookAround. [Compare the revised coat at LOD0, LOD1 and LOD2 from left to right](shoulder-fur-levels.mp4).

With `--coat` enabled, the shader samples a coarser color mip over the shoulder fold and extends the short chest hairs across it. This reduces streaks where the arm stretches the painted texture. It also softens some stripe edges at close range. The GLB geometry and animation are unchanged.

Run `python3 assets/tiger/check_blade.py` from the repository root with NumPy and FFmpeg. In a fixed central area of the paired LOD0 clip, mean horizontal differences between neighboring 8×8 blocks fell from 16.45 to 10.44 in Stalk and from 16.19 to 13.17 in LookAround. Single pixel differences increased from 7.24 to 8.60 and from 6.70 to 7.06 respectively. These values describe the shift from broad streaks to finer texture. They include natural stripes, so use the film to judge the pattern.

### Fur along the outer ear

[Compare the earlier lining on the left with the revised rim on the right](ear-rim.mp4). The camera follows one ear during 54 frames of Stalk and the other during 96 frames of LookAround. [Compare LOD0, LOD1 and LOD2 from left to right](ear-rim-levels.mp4). The low mesh still has angular corners in profile.

With `--coat` enabled, short hairs turn over the ear edge. The pattern uses the original vertex positions so that the hairs move with the ears. LOD2 tapers the fur earlier at the top to keep it clear of the white spots. The GLBs are unchanged.

Run `python3 check_lining.py` here with NumPy to check the triangles touched by both the lining and the new rim. Across LOD0, LOD1 and LOD2, the rim covers 898, 470 and 180 vertices respectively. Only the head and ear bones influence the affected triangles. None of those triangles include the test vertices in the center of either rear spot.

### Light between moving legs

[Compare the original above and the new shading below](limb-light.mp4) or [watch LOD0, LOD1 and LOD2 from left to right](limb-light-levels.mp4). The camera follows one stride and the transition into LookAround. With `--field-light` the Godot preview estimates how much sky each patch of fur can see past the belly and opposite legs. The approximation uses twelve joint positions and tapered segments. It leaves the GLBs unchanged.

Run `godot --headless --script res://assets/tiger/check_canopy.gd -- --field-light` from the repository root with FAUNA_LOD set to 0, 1 and 2. It checks all twelve positions over 600 poses per level. Run `python3 check_limb_light.py` here with NumPy and FFmpeg for a fixed crossing pose and a soil control across the clip. In frame 8 (zero based), mean gray in the far hind leg patch changed from 187 to 136. On the exposed near leg it changed from 107 to 105. Compression affects individual pixels. The largest shift in average brightness across the soil patch was below 0.1 on a 0–255 scale in the LOD0 clip.

### Reflections on the nose

[Compare the original on the left with the revised nose on the right](nose-light.mp4) or [compare LOD0 through LOD2 from left to right](nose-light-levels.mp4). The camera follows the head during Stalk and arcs around it during LookAround. The tight portraits omit ground shadows outside the frame.

With `--field-light`, the Godot preview uses the nose normal map to break up reflections of two openings in the canopy. The existing pink pigment separates the nose from the nostril wells. At a distance the shader softens and broadens the highlights. The GLBs are unchanged.

Run `python3 check_nose_light.py` with NumPy and FFmpeg. The script checks the nasal chart on all three meshes and compares paired LOD0 frames. Within the muzzle crop, the mean increase for the 200 pixels that brightened most varied from 21 to 36 gray levels during Stalk and 24 to 41 during LookAround. Dark pixels gained less than 0.2 levels on average in every LOD0 frame. This recording predates the profile adjustment below.

### Upper nostril profile

[Compare the previous shape on the left with the fitted rim on the right](wing-fit.mp4) or [watch all levels from LOD0 to LOD2](wing-fit-levels.mp4). Watch the outer edge of the pink nose where it meets the fur as the head turns. Ten LOD0 vertices and eight LOD1 vertices moved along the forward axis. The coarse mesh already spans this area with one edge and remains unchanged. Its profile still looks angular up close.

Run `python3 round_naris.py` and `python3 check_wing_fit.py` from this folder in a checkout with commit `15b4c25` available. The first reproduces the binary changes in memory. The second projects the upper rim from eight angles per side, with half-millimeter scan lines in the head frame. The largest inward step in that interval dropped from 0.98 to 0.01 mm on LOD0 and from 1.55 to 0.34 mm on LOD1. These are mesh measurements. The Godot clips also include the coat layers.

The edited triangles follow the head joint without shape displacements. The Blender profile test above checked six cross-sections per mesh, welded edges, UV area, head intersections and whisker attachment. All recesses measured between 4.45 and 11.58 mm.

### Throat fur in the Godot preview

[Compare the throat during Stalk and LookAround](bib-flow.mp4). Columns show LOD0 through LOD2. The upper row disables `throat_flow` and the lower row enables it. Each animation is sampled over 72 frames at 30 fps for comparison. The [field film](field.mp4) shows normal playback.

Hairs fan out from the midline below the jaw. Their direction comes from the skin in the bind pose so the grain follows the neck turn. This changes the preview shader only. LOD2 still has no individual throat tufts in the GLB.

Run `python3 check_bib.py bib-flow.mp4` in this folder with NumPy and FFmpeg. At frames 72 and 108 the camera faces the chest. The test compares mean absolute grayscale differences three pixels across and along the hairs in a 160 × 60 patch below the jaw. The ratio rose from 1.39 to 2.35 at LOD0, 1.15 to 2.34 at LOD1 and 1.29 to 2.36 at LOD2. This measures directional texture in the film. Individual long tufts remain visible in profile at the two higher settings.

### Throat silhouette on the animated meshes

[Watch both loops at LOD0 and LOD1](tuft-length.mp4). The top row shows LOD0 and the lower row shows LOD1. Each row pairs e8ebc75 on the left with the revised mesh on the right. Both use the same directional undercoat. The first 72 frames sample Stalk and the next 72 sample LookAround.

The longest tufts used to stand out individually against the foliage. Each tip now moves toward the center of its own base triangle, with a gradual reduction for longer tufts. The same interpolation applies to joint weights and morph displacements. Roots, triangle counts, textures and the LOD2 file are unchanged.

Run the throat check above to measure exposed lengths along each tuft centerline from its first intersection with the animated skin to the tip. Results in millimeters over 60 poses per loop follow.

| Level | Tufts | Previous maximum | Revised median | Revised 95th percentile | Revised maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| LOD0 | 550 | 62.81 | 25.01 | 28.85 | 30.06 |
| LOD1 | 140 | 56.59 | 22.67 | 26.16 | 26.86 |

All 82,800 sampled centerlines crossed the torso surface. The 33 mm limit checks this particular groom for regressions. Short individual tips remain visible at grazing angles.
