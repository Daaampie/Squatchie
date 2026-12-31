# Chapter 2: World and map

**Status:** the whole map is ready for Daampie to try.

**Goal:** a small forest that looks cozy and a bit mysterious, and is nice to wander through.

**Branch:** `claude/project-thread-xmj250`

## Checklist

- [x] Map sketch: Daampie picked "River bend", with fewer paths
- [x] Camp corner: tent, crappy car, campfire, woods, mist and light
- [x] Trees fade when they stand in front of the player
- [x] Automatic check: you can walk everywhere you should, and can't leave
- [x] Daampie tries the camp corner on the Pixel 10a
- [x] Daampie approves the look, with one change: no deck under the tent
- [x] The rest of the map: river, stepping stones, road bridge, picnic shelter, coffee shop, store and the three blocked exits
- [x] Automatic check: you can walk every path, and the water and edges stop you
- [ ] Daampie walks around the whole map on the Pixel 10a
- [ ] Daampie approves the map

## The map

- About 84 by 50 meters, with the camp in the bottom left corner.
- A river splits the camp from the store. You cross by the road bridge or the stepping stones.
- One main path: camp, picnic shelter, stepping stones, coffee shop, store.
- Three blocked exits: a rockslide (lake), a fallen tree (lookout tower) and brambles (deep forest and cave).
- Paths lie far enough apart that you normally see only one at a time.
- You can walk through the woods between the paths.

## How the map works

- `godot/scenes/river_bend.tscn` holds everything. You can click and move every tree and prop in Godot.
- `python3 tools/make_map.py` lays out the map again. It overwrites changes made by hand. The approved camp comes from `tools/camp_layout.json` and stays the same.
- `blender --background --factory-startup --python blender/make_models.py` makes all models again. `blender/models.blend` shows them side by side.
- Trees and buildings fade when they hide the player.
- Invisible walls run along the edges, and next to the stepping stones.
- The tent and fire are already set up, to judge the look. Chapter 3 makes them something you do yourself.
- You can't go inside the store yet (chapter 4). The coffee shop has an "Opening soon" sign until we decide when it opens.

## Colors and light

| What | Where |
| --- | --- |
| Sun, sky color and fog | `scenes/main.tscn`: Sun and WorldEnvironment |
| Ground colors | `assets/materials/ground.gdshader` |
| Mist between the trees | `assets/materials/mist.gdshader`, and Mist1 and Mist2 in the map scene |
| How trees fade and sway | `assets/materials/leaves.gdshader` |
| How buildings fade | `assets/materials/house.gdshader` |

## Not in this step

- The inside of the store and the coffee shop
- The areas behind the three exits
- The real character model
- Things to do at the camp (chapter 3)
