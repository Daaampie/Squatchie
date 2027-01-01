# Chapter 4: Store, sleeping and saving

**Status:** started. The first part, walking into the store, waits for Daampie's try on the Pixel 10a.

**Goal:** sell what you gathered at Bass Squatch, buy something you can see at your camp, sleep until the next day, and find everything back the next time you play.

**Branch:** `claude/project-thread-uq6vp2`

## Checklist

First part, the store itself:

- [x] Pictures of the store first. Daampie on the flat colors: "Try to make everything looks better! Not just colors only really try to paint stuff"
- [x] Everything painted with brush strokes: wood, stone, fabric, signs, a fish tank and a wall painting. Daampie said yes to these pictures
- [x] The painted store on the map, with the sign "Bass Squatch"
- [x] Walk in through the door, look around, and walk out again
- [x] Automatic check of all of this
- [ ] Daampie tries it on the Pixel 10a: the look, and the speed

Next parts, each after Daampie's yes:

- [ ] Sell berries and firewood, and buy a bigger backpack, a bigger box and the wooden deck
- [ ] Sleep in the tent, and save the game

## How it works

- **The door** is a spot like all others: stand at the steps and the button says "Go in". Inside, the door mat says "Go out".
- **The room** lies far away from the map (`scenes/store_inside.tscn`). Only the map or the room is there at a time, so the phone never draws both.
- **The camera** stays in one place inside and leans along a little. On a less wide screen it steps back.
- **Time goes on** while he is inside.
- **The paint** is one big picture, `assets/textures/store_paint.png`. The left half has surfaces that get their color from the model, and the right half has signs and pictures.
- **The light inside** is calculated in Blender and saved as a picture, so the phone only has to show it. The fire flickers and the water moves a little.

## Change something

| What | Where |
| --- | --- |
| The name on the sign | `STORE_NAME` in `blender/paint_store.py`, then run that file |
| Other signs and pictures | `blender/paint_store.py` |
| Where things stand in the shop | `blender/make_store.py`, and the shapes under Body in `scenes/store_inside.tscn` |
| The light in the shop | At the end of `store_inside` in `blender/make_store.py` |
| How long the screen goes dark | `DARK` in `scripts/store_visit.gd` |

The letters on the signs are the font Rye (`blender/fonts`), which is free to use.

## Check the store

```sh
godot --headless --path godot --fixed-fps 60 --script res://tests/test_store.gd
```

Pictures of the room are very slow to make in the cloud, because there the compressed textures are unpacked by the processor. Load the `.png` files directly for a picture. A phone does this in its graphics chip.
