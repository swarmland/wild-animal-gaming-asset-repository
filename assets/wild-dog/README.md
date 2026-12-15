# African wild dog

*Lycaon pictus* · metre scale · [species reference](https://animals.sandiegozoo.org/animals/painted-dog-african-hunting-dog)

The Trot cycle covers 1.3 m in 0.8 s at 1.6250 m/s along +X. Listen runs for 3.2 s. Both clips are in place. Timing is an animation choice.

## Preview

Run from the project root with Godot 4.7.2. Choose 0, 1 or 2 for FAUNA_LOD.

```sh
FAUNA_LOD=0 godot --path . --script res://assets/wild-dog/preview.gd
```

[Watch the Godot turntable](turntable.mp4). The preview switches clips every four seconds and orbits the model. Use the embedded image setting in preview.gd for runtime loading. The default extraction path crashed in a standalone test.

The narrower jaw and rounded nose use a continuous facial texture. Eye and nose roughness vary separately from the coat. The field video closes in during Listen.

[Watch the moving-ground field recording](field.mp4). Four additional tail joints delay the white tip through each swing. Each paw has four modeled toes, and the shoulders sit closer to the ribcage. The torso shifts during the stride and breathes at rest. The leg chains compensate for the torso offset to preserve the foot trajectories.

## Checks and limits

A continuous torso texture carries the coat around the chest. The underside of the jaw uses a separate projection, and shoulder markings follow the adjacent flank. LOD0 and LOD1 add 550 and 150 tapered throat tufts respectively. LOD2 relies on the coat texture. Check the shoulder join during travel and the chin from below.

The upper and lower eyelids use a Blink morph target in Listen at all three detail levels. In Godot the sampled weight peaked above 0.99 at each level, returned to zero at both endpoints and stayed at zero during locomotion. Inspect the lid edges around 8.45 seconds in the field recording. Timing is an animation choice.

LOD0 / LOD1 / LOD2 contain 35,244 / 15,234 / 4,758 triangles. Every edge had two incident faces after welding coincident positions. UVs stayed inside the unit square and all UV triangles had nonzero area. Separate closed parts overlap at joints. Each GLB embeds base color, metallic-roughness and normal maps.

Godot 4.7.2 loaded each GLB with GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED. Both clips moved and matched local bone poses at the seam across 121 samples per clip per LOD. For each foot, 101 samples over the 44% stance interval measured at most 2 mm longitudinal drift after adding travel and 0.67 mm height change across the three LODs. Measurements use joint transforms on flat ground.

Check the cheek texture transition and the ear edges in close-up. The five-minute uneven-terrain test, complete gait coverage and separate GPU and skinning measurements remain open.

### Standing contact

Godot now retains constant animation tracks when loading the GLBs. Switching to rest from 16 stride phases with direct or blended playback returned all four foot joints to their rest positions within 1 mm at all three LODs. The field film adds directional light, a projected skinned shadow and lift-sensitive contact shading. The shadow mask covered 144 sampled planted positions within two mask pixels per axis. The GLBs are unchanged.

Run this check from the project root in Godot 4.7.2. The test compares foot joint origins to the skeleton rest pose at nine points in the standing clip. It exits with a failure if any displacement reaches 1 mm. It does not test toe mesh penetration.

```sh
for level in 0 1 2; do
  FAUNA_LOD=$level godot --headless --path . --script res://assets/wild-dog/preview.gd -- --check-stance || exit 1
done
```

## Sources

Original meshes, skeleton, weights, animations and procedural surface maps by myxoh with Codex. The embedded color sheet and the layered habitat backdrop in the field recording were generated with OpenAI image generation for this project. The linked species page is an anatomy reference. All submitted assets are offered under the repository MIT license.

## Ten-instance playback

Godot 4.7.2 Mobile on Metal, Apple M5 Pro, 1920 × 1080. Ten independently animated instances shared the mesh and textures. Each lighting pass used 30 warm-up frames and 60 measured frames with VSync disabled. The final draw count was 10 in each pass. Animation time covers CPU calls to advance all ten players. The GPU counter returned zero and is unavailable. These are frame intervals under ambient and directional light. HDRI and isolated skinning measurements remain open.

| LOD | Lighting | Median frame ms | P95 frame ms | Median animation ms |
| --- | --- | ---: | ---: | ---: |
| 0 | Soft | 8.078 | 9.243 | 0.026 |
| 0 | Harsh | 8.098 | 9.22 | 0.03 |
| 1 | Soft | 8.064 | 9.183 | 0.026 |
| 1 | Harsh | 8.08 | 9.204 | 0.027 |
| 2 | Soft | 8.202 | 9.223 | 0.032 |
| 2 | Harsh | 8.627 | 8.929 | 0.145 |
