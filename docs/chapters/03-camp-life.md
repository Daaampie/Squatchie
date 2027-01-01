# Chapter 3: Camp life

**Status:** the first part is done. The next part is the time of day.

**Goal:** a cozy day at the camp: put up the tent, chop a tree, find food, cook a meal and light the campfire.

**Branch:** `claude/project-thread-zo1h24`

## Checklist

First part:

- [x] One big action button on the right that changes with what is near
- [x] Chop a small tree: it falls and turns into three logs
- [x] Stack firewood in the rack
- [x] Light the campfire with three logs
- [x] Orange sunset, then a dark blue night where the fire and the tent glow
- [x] Wait at the fire for the morning
- [x] Automatic check of a whole day at the camp
- [x] Daampie tries it on the Pixel 10a: "Tree chopping feels good"
- [x] Fixes from that: one more swing per tree (four), and the glow of the fire fades out softly instead of stopping at a circle
- [x] Daampie tries the fixes on the Pixel 10a: "Wood cutting is perfect!"

Next part, time of day (Daampie's ideas):

- [ ] Time passes slowly by itself, with relaxed days. The evening also comes without a fire
- [ ] A slim wheel at the edge of the screen that turns from sun to moon
- [ ] Morning fog and dew that clear during the morning

After that:

- [ ] Put up the tent
- [ ] Find berries and cook a meal
- [ ] A limit to what fits in the backpack: about 6 logs, which is two trees or two fires
- [ ] A bear-proof box for his wood, food and later finds
- [ ] Bonuses for food and a warm fire (still to be picked)

## How it works

- **The button** only shows when there is something to do. Tap for one swing of the axe, or hold it to keep chopping. It is grey when something is missing, such as wood.
- **Every small, light green pine** can be chopped, in the whole forest. Four swings. They are back the next morning.
- **Firewood** sits on his backpack. He can stack up to 12 logs in the rack. The fire uses wood from his backpack first and then from the rack.
- **There is no clock yet.** The next part changes this. For now it stays day until he lights the fire. The sunset takes about 45 seconds in total, and then it stays night until he chooses "Till morning" at the fire.
- The phone buzzes softly when the axe hits.

## Numbers to play with

| What | Now | Where |
| --- | --- | --- |
| Button size | 84 (about 15 mm across on the Pixel 10a) | `scenes/main.tscn`, UI/ActionButton |
| Swings and logs per tree | 4 and 3 | `scripts/chop_tree.gd` |
| Wood for a fire | 3 | `scripts/campfire.gd` |
| Seconds to sunset, sunset stays, to night | 7, 25, 14 | `scenes/main.tscn`, Daylight |
| Colors of the sunset and night | | `scripts/daylight.gd` |
| Colors of the day | | `scenes/main.tscn`: Sun and WorldEnvironment |

## Adding something to do

Make a script that extends `scripts/spot.gd`, and put it on a node at that place. It says which word and picture the button shows, and what happens. `tools/make_map.py` has a list, `SPOTS`, for props that get one everywhere. New movements go in `blender/make_character.py` under `ACTIONS`.

## Not in this chapter

- Sleeping in the tent, saving and the store (chapter 4)
- A bigger backpack and a bigger bear-proof box, as things to buy (chapter 4)
- The camera button and clues (chapters 5 and 6)
- Sound, fireflies and other extras (polish)

## Check a day at the camp

```sh
godot --headless --path godot --fixed-fps 60 --script res://tests/test_camp_life.gd
```
