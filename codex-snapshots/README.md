# Saved Codex snapshot objects

This archive preserves the Git objects reachable from the three `refs/codex/turn-diffs/*` references in the original outer animals repository. It does not include unreachable Git objects. The parts are stored using Git LFS.

To restore them into a separate Git repository, download all LFS files, run `shasum -a 256 -c SHA256SUMS.txt` in this directory, then concatenate the parts and extract the archive into that repository's `.git` directory. Restore the references using the object IDs and reference names in `refs.txt`. These references point to Git trees; inspect them with `git ls-tree -r <object-id>`.

`github-duplicate-objects.txt` lists unreachable objects from the outer repository which are also reachable from saved branches in `swarmland/wild-animal-gaming-asset-repository`. They can be recovered by Git object ID from those branches.
