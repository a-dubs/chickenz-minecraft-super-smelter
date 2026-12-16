# Working on the Chickenz super smelter

## Keep one current plan

- Read [super-smelter.html](super-smelter.html) first. It is the living design, including the Journal. Keep it self-contained and usable from a local file. Use the existing sections and visual style.
- Update the current design in place. Append a dated Journal entry for each meaningful decision or experiment, including what changed, why and what is still untested. Preserve prior entries and anchor IDs. Keep the README in sync when published results change.
- Separate measured results, targets and proposals. Use Git for older revisions. Leave existing draft tags and recorded evidence intact. Do not create a second current plan or silently rewrite an archived trial.
- Work independently on reversible changes within scope. Verify the result and flag decisions that need input. Keep private paths, real player worlds, credentials, server binaries and generated build directories out of this public repository.

## Design constraints

- Use vanilla Java 1.21.11 with standard minecart mechanics and loaded chunks. Measure in game ticks (20 per nominal second). Four radial arms each have 12 furnaces outbound and 12 inbound. Keep the balcony distance and hub geometry marked as estimates until surveyed.
- Packed shulkers and the loose-item deposit station share one loading bay. Complete short final batches automatically. Keep shell routing distinct from smelted output. Never break a shulker until the cart is clear and the next cart is held back.
- Preserve the choice between balcony return and water transport to storage. Dried kelp blocks come from the farm. The storage connection can move to suit the build.
- Target 96 items every 200 ticks. Track pickup cutoff to the next first item (at most 104 ticks) and detector-to-detector spacing (200 ticks) separately. The existing test schedules starts and uses commands for supply and cleanup. Automatic swaps, recycling, full distribution and sustained output still require tests.

## Litematica and test workflow

1. Run `python3 gametest/check.py` for offline validation. For changes to mechanics, run the fresh GameTest suite described in [README.md](README.md). Use only disposable worlds. The functions remove carts and item entities.
2. Edit the bench in [gametest/rig.py](gametest/rig.py) and the harness in [gametest/proto.py](gametest/proto.py). Coordinates are relative to the sloped activator rail, with +X east and +Z south. The current bench occupies 18 × 4 × 12 blocks (X, Y, Z), with 104 non-air blocks.
3. [extract.py](gametest/extract.py) reads the settled world. [save.py](gametest/save.py) exports the Litemapy schematic, clears inventory contents, verifies the block states on reload and creates vanilla structure NBT. Keep the initial bulb, stop and activator states intact. Update dimensions, counts and checks together if the geometry changes.
4. [validate.py](gametest/validate.py) and [assess.py](gametest/assess.py) exercise pickup and inventory. [spacing.py](gametest/spacing.py) is the negative control. Check both a normal series and a real box transition when adding the swap circuit. Record the longest gap and any lost, extra or misrouted items.
5. [replay.py](gametest/replay.py), [make-data.py](gametest/make-data.py) and [viewer-template.html](gametest/viewer-template.html) produce the viewer from the measured trace and schematic. Compare the generated layout and replay with the published versions. Export timestamps can change the binary hash even when the blocks match.
6. When promoting a tested revision, keep the root schematic, embedded download, viewer data, standalone viewer and evidence for that revision together. Recheck the offline HTML, timing and Creative paste. Report any validation you could not perform.

The next bench experiment is two consecutive 96-item shulkers with a real changeover. Start by proving cart clearance and shell capture. Measure from the detector edge at tick 157 to the next start at tick 200. The budget for those steps is 43 ticks. Keep the separate [deposit-station Creative build](https://www.youtube.com/watch?v=ojydo0MYJr0&t=335s) on the project list for a future Litematica export.
