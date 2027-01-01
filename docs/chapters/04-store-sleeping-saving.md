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
- [x] Daampie tried it on the Pixel 10a: "Looks pretty good!" and "Fps wise its dang good!"
- [x] Daampie's wishes: walk on the porch, walk in without a button, and a camera that follows him inside
- [x] Daampie tried these three changes: "World of difference!!!"

Next parts, each after Daampie's yes:

- [x] Sell berries and firewood at the counter. Daampie calls the money "cones"
- [x] Buy a bigger backpack, a bigger box and the wooden deck. Daampie: "I want people to be able to walk to the items in the store", so each one is for sale where it stands
- [x] Automatic check of selling and buying
- [x] Daampie tried selling and buying on the Pixel 10a: "Yes feels amazing"
- [x] Sleep in the tent until the next morning
- [x] The game saves itself, and "Start over" is in the settings
- [x] Automatic check of sleeping and saving
- [x] Daampie tried sleeping and saving on the Pixel 10a: "the rest works fine!!!"
- [x] Fixed after trying: the big box and the deck touched other things, something invisible on the bridge, the ends of the bridge, and the axe on the button, which also made the game slow. Daampie: "Its fixed!"

## How it works

- **The porch** can be walked on, up the wide steps. The porch roof and the sign fade while he is there, so you can see him.
- **The door** needs no button. Walk into it and the screen goes dark for a moment. Inside, walk over the door mat to go out.
- **The room** lies far away from the map (`scenes/store_inside.tscn`). Only the map or the room is there at a time, so the phone never draws both.
- **The camera** follows him inside, closer and lower than outside, so signs are easy to read. It stops before it would look past the walls too far.
- **Cones** are the money. One log is worth 2 cones and one berry 1, so a full backpack brings 21.
- **Selling** is at the counter: one at a time, or everything of one kind.
- **Buying** is at the thing itself. A small price hangs at each one, and becomes a card when he comes close. Then the button says "Buy", or how many cones he still needs.
- **The upgrades:** the big backpack (30 cones) and the big box (40) hold twice as much. The tent deck (50) is a wooden floor with little lamps. The backpack is on his back at once, and the other two wait at the camp.
- **Sleeping:** stand in front of the tent, at any time of the day, and the button says "Sleep". The screen shows which day it is.
- **Saving** goes by itself: every morning, after selling and buying, every half minute, and when you leave the game. There is one saved game, on the phone itself.
- **What is kept:** where he is, the day and the time, his cones, upgrades and backpack, the box, the wood rack, the tent, the fire, and the trees and bushes of today. In the store, he comes back at its door.
- **Starting over** is in the settings. It asks once more before it throws the game away.
- **Time goes on** while he is inside.
- **The paint** is one big picture, `assets/textures/store_paint.png`. The left half has surfaces that get their color from the model, and the right half has signs and pictures.
- **The light inside** is calculated in Blender and saved as a picture, so the phone only has to show it. The fire flickers and the water moves a little.

## Change something

| What | Where |
| --- | --- |
| A price, or the words about an upgrade | The files in `godot/data/upgrades` |
| What the store pays, and what the lady says | `worth` and `thanks` in `godot/data/wood.tres` and `berries.tres` |
| The name of the money | `MONEY` in `scripts/wallet.gd`. Its picture is `CONE` in `scripts/icons.gd`. After a change there, run `tools/make_icons.gd`, which puts all icons in one picture (drawing them from shapes in every frame is slow on a phone) |
| A new thing that has to be saved | Put it in the group "saved" and give it `save_state` and `load_state`, like `bear_box.gd` |
| A new thing for sale | A new file in `data/upgrades`, and a ForSale spot under Shop in `scenes/store_inside.tscn`. Whatever changes, listens to `got` of his wallet, like `bear_box.gd` |
| The name on the sign | `STORE_NAME` in `blender/paint_store.py`, then run that file |
| Other signs and pictures | `blender/paint_store.py` |
| Where things stand in the shop | `blender/make_store.py`, and the shapes under Body in `scenes/store_inside.tscn` |
| The light in the shop | At the end of `store_inside` in `blender/make_store.py` |
| The camera inside: height, distance and tilt | The View marker in `scenes/store_inside.tscn` |
| How far the camera goes along | `camera_area` in `scripts/store_visit.gd` |
| How long the screen goes dark | `DARK` in `scripts/store_visit.gd` |

The letters on the signs are the font Rye (`blender/fonts`), which is free to use.

## Check the store

```sh
godot --headless --path godot --fixed-fps 60 --script res://tests/test_store.gd
godot --headless --path godot --fixed-fps 60 --script res://tests/test_shopping.gd
godot --headless --path godot --fixed-fps 60 --script res://tests/test_saving.gd
```

Pictures of the room are very slow to make in the cloud, because there the compressed textures are unpacked by the processor. Load the `.png` files directly for a picture. A phone does this in its graphics chip.
