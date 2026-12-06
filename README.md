# wild-animal-gaming-asset-repository
Wild Animal Gaming Asset Repository: A global repository of ready-to-use, near-photorealistic animal gaming assets with wild behavior animations.

## Animals

[Seven-spotted lady beetle](assets/seven-spot/README.md) — life-size adult with a walking loop and three detail levels.

## Check an in-place animation loop

From the repository root, run this command with Godot 4 (tested with 4.7.2). Supply a self-contained GLB and the clip name as imported by Godot.

```sh
godot --headless --script tools/check_loop.gd -- /absolute/path/animal.glb swim
```

The command compares the first and last local transforms of each enabled position, rotation and scale track. It reports the track path for translation gaps over 1 mm, orientation differences over 0.1 degrees, or scale changes over 0.001 on any axis. Exit status 0 means all checked tracks closed, 1 means a tolerance was exceeded, and 2 means the input or clip could not be checked.

Use this for clips intended to loop in place. Review repeated playback separately for changes in velocity at the seam, sliding feet, clipping and natural movement.
