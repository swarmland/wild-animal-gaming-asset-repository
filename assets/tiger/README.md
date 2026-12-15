# Bengal tiger

*Panthera tigris tigris* · metre scale · [species reference](https://animals.sandiegozoo.org/animals/tiger)

The Stalk cycle covers 0.96 m in 1.8 s at 0.5333 m/s along +X. LookAround runs for 3.2 s. Both clips are in place. Timing is an animation choice.

## Preview

Run from the project root with Godot 4.7.2. Choose 0, 1 or 2 for FAUNA_LOD.

```sh
FAUNA_LOD=0 godot --path . --script res://assets/tiger/preview.gd
```

[Watch the Godot turntable](turntable.mp4). The preview switches clips every four seconds and orbits the model. Use the embedded image setting in preview.gd for runtime loading. The default extraction path crashed in a standalone test.

A continuous facial texture blends the cheek stripes into the profile. Raised eyelids and muzzle contours now catch light during LookAround. The field video closes in on the head.

[Watch the moving-ground field recording](field.mp4). Five additional tail joints delay the tip through each swing. Broader forelegs support the chest, and each paw now has four modeled toes. The torso shifts during the stride and breathes at rest. The leg chains compensate for the torso offset to preserve the foot trajectories.

## Checks and limits

A continuous torso texture carries the coat around the chest. The underside of the jaw uses a separate projection, and shoulder markings follow the adjacent flank. LOD0 and LOD1 add 1,250 and 340 tapered throat tufts respectively. LOD2 relies on the coat texture. Check the shoulder join during travel and the chin from below.

The upper and lower eyelids use a Blink morph target in LookAround at all three detail levels. In Godot the sampled weight peaked above 0.99 at each level, returned to zero at both endpoints and stayed at zero during locomotion. Inspect the lid edges around 8.25 seconds in the field recording. Timing is an animation choice.

LOD0 / LOD1 / LOD2 contain 45,356 / 18,458 / 5,122 triangles. Every edge had two incident faces after welding coincident positions. UVs stayed inside the unit square and all UV triangles had nonzero area. Separate closed parts overlap at joints. Each GLB embeds base color, metallic-roughness and normal maps.

Godot 4.7.2 loaded each GLB with GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED. Both clips moved and matched local bone poses at the seam across 121 samples per clip per LOD. For each foot, 101 samples over the 72% stance interval measured at most 3.31 mm longitudinal drift after adding travel and 0.76 mm height change across the three LODs. Measurements use joint transforms on flat ground.

Check the cheek ruff, neck texture changes and lower jaw from oblique angles. The five-minute uneven-terrain test, complete gait coverage and separate GPU and skinning measurements remain open.

### Standing contact

Godot now retains constant animation tracks when loading the GLBs. Switching to rest from 16 stride phases with direct or blended playback returned all four foot joints to their rest positions within 1 mm at all three LODs. The field film adds directional light, a projected skinned shadow and lift-sensitive contact shading. The shadow mask covered 168 sampled planted positions within two mask pixels per axis.

Stalk paws flex up to 24.5° during swing. The sampled planted soles cleared the floor by 0.79–1.54 mm. The Godot preview lifts each leg chain during blends as needed. Across all three LODs, sampled sole vertices stayed at least 0.09 mm above the floor when switching behaviors in either direction. Other players must supply their own floor correction.

Run this check from the project root in Godot 4.7.2. The test compares foot joint origins to the skeleton rest pose at nine points in the standing clip. It exits with a failure if any displacement reaches 1 mm. It also checks rigid sole vertices against the floor after each of 25 steps of 15 ms, starting from 16 phases in each direction. This covers a 360 ms blend on a level surface. It excludes partially weighted vertices and uneven terrain.

```sh
for level in 0 1 2; do
  FAUNA_LOD=$level godot --headless --path . --script res://assets/tiger/preview.gd -- --check-stance || exit 1
done
```

## Sources

Original meshes, skeleton, weights, animations and procedural surface maps by myxoh with Codex. The embedded color sheet and the layered habitat backdrop in the field recording were generated with OpenAI image generation for this project. The linked species page is an anatomy reference. All submitted assets are offered under the repository MIT license.

The lower jaw now tapers beneath the whisker pads. Cheek fur continues under the jaw to replace a gray texture band. LOD0 has 350 tapered tufts per cheek and LOD1 has 100, drawn from the existing throat geometry budget. LOD2 uses the reshaped silhouette and texture alone. Inspect the cheek-to-neck join and the stiff tips in extreme close-up.

The nape now uses a transverse fur patch. The rear head seam previously stretched 140 LOD0 triangles across the atlas. In Godot the widest head triangle now spans 0.70% of the texture width at LOD0, 1.13% at LOD1 and 2.26% at LOD2. Run --check-stance to test for spans reaching 4%.

## Ten-instance playback

Godot 4.7.2 Mobile on Metal, Apple M5 Pro, 1920 × 1080. Ten independently animated instances shared the mesh and textures. Each lighting pass used 30 warm-up frames and 60 measured frames with VSync disabled. The final draw count was 10 in each pass. Animation time covers CPU calls to advance all ten players. The GPU counter returned zero and is unavailable. These are frame intervals under ambient and directional light. HDRI and isolated skinning measurements remain open.

| LOD | Lighting | Median frame ms | P95 frame ms | Median animation ms |
| --- | --- | ---: | ---: | ---: |
| 0 | Soft | 8.337 | 8.519 | 0.083 |
| 0 | Harsh | 8.345 | 8.587 | 0.08 |
| 1 | Soft | 8.319 | 8.621 | 0.081 |
| 1 | Harsh | 8.339 | 8.628 | 0.08 |
| 2 | Soft | 8.334 | 8.648 | 0.083 |
| 2 | Harsh | 8.336 | 8.564 | 0.082 |
