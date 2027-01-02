# Chapter 2: World and map

**Status:** done. Daampie approved it on the Pixel 10a ("looks pretty sick, plays really well").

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
- [x] Daampie walks around the whole map on the Pixel 10a
- [x] Fix from that: a real wooden bridge, a river that lies lower than the ground, and mist that no longer cuts lines through things
- [x] A second look at every model and its place: new logs, rocks, mushrooms, flowers and reeds, better brambles, nothing that floats
- [x] Automatic check: you can't stand over the river anywhere, except on the bridge and the stones
- [x] Sketch of a map three times as big (about 145 by 87 meters), with long stretches of forest: Daampie said yes
- [x] Build the bigger map: same layout, more forest, and four small sights away from the paths
- [x] Gentle slopes that run down to the river, with a few steep rocky spots. You can walk down to the water
- [x] Automatic check: you can walk every path, reach every sight, walk down to the water, and never stand in it
- [x] Daampie tries the bigger map on the Pixel 10a, and it runs smoothly
- [x] Daampie approves the map

## The map

- About 145 by 87 meters, with the camp in the bottom left corner. Running straight across takes about half a minute.
- A river splits the camp from the store. You cross by the road bridge or the stepping stones.
- One main path: camp, picnic shelter, stepping stones, coffee shop, store.
- Three blocked exits: a rockslide (lake), a fallen tree (lookout tower) and brambles (deep forest and cave).
- Paths lie far enough apart that you normally see only one at a time.
- You can walk through the woods between the paths.
- Four small sights, away from the paths: a giant old tree, a flower meadow, a ring of stones and an old canoe.

## How the map works

- `godot/scenes/river_bend.tscn` holds everything. You can click and move every tree and prop in Godot.
- `python3 tools/make_map.py` lays out the map again. It overwrites changes made by hand. The approved camp comes from `tools/camp_layout.json` and stays the same.
- `blender --background --factory-startup --python blender/make_models.py` makes all models again. `blender/models.blend` shows them side by side.
- Trees and buildings fade when they hide the player.
- The river bed is part of the ground (`assets/models/ground.obj`, made by `make_map.py`). The water is a flat surface 1.4 meters lower. `scripts/ground.gd` lets you walk on the slopes.
- Invisible walls run along the edges, and next to the stepping stones.
- The tent and fire are already set up, to judge the look. Chapter 3 makes them something you do yourself.
- The store has its own scripts, `blender/paint_store.py` and `blender/make_store.py`, and you can go inside (chapter 4). The coffee shop has an "Opening soon" sign until we decide when it opens.

## Colors and light

| What | Where |
| --- | --- |
| Sun, sky color and fog | `scenes/main.tscn`: Sun and WorldEnvironment |
| Ground colors | `assets/materials/ground.gdshader` |
| Water and foam | `assets/materials/water.gdshader` |
| Mist between the trees | `assets/materials/mist.gdshader`, and Mist in the map scene |
| How trees fade and sway | `assets/materials/leaves.gdshaderinc` and `scripts/forest.gd` |
| How buildings fade | `assets/materials/house.gdshader` |

## Not in this step

- The inside of the store and the coffee shop
- The areas behind the three exits
- The real character model
- Things to do at the camp (chapter 3)
