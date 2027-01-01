# Chapter 5: Clues and notebook

**Status:** done. Daampie tried it on the Pixel 10a ("Alright it works!").

**Goal:** find three clues in the forest that together tell you where and when to wait for Squatchie, and what to bring.

**Branch:** `claude/project-thread-8sg9hi`

## Checklist

- [x] Pictures of the clues and the notebook first. Daampie said yes, and chose that the notebook works out the answers by itself
- [x] Three painted clues on the map
- [x] Look at a clue with the action button, and it goes into the notebook
- [x] The notebook, with its own button under the gear
- [x] Found clues are saved
- [x] Automatic check of all of this
- [x] Daampie tried it on the Pixel 10a: "Alright it works!"
- [x] Fix from that: the pot was hard to find, so its hint now names the picnic shelter

## The clues

| Clue | Where you find it | What it tells him |
| --- | --- | --- |
| Big footprints, with seven pebbles in a circle | On the path, just across the stepping stones | Where: the ring of stones |
| An old trail camera with one photo: a big eye, at 10 at night | On the giant old tree | When: at night |
| A licked-out pot and a bitten spoon | In front of the picnic shelter | Bring: berry stew |

## How it works

- **Any order.** Each clue fills in its own answer. Until then, the notebook has a small hint in pencil.
- **Looking once is enough.** The notebook opens by itself and he writes it down. What he looked at stays where it is, without a button.
- **The game waits** while the notebook is open.
- **The waiting itself** and the glimpse come in chapter 6. `knows_everything()` in `scripts/notebook.gd` tells if he has all three.

## Change something

| What | Where |
| --- | --- |
| What he writes, the hints and the answers | The files in `godot/data/clues`. Three short lines fit |
| The order in the notebook | `scripts/clues.gd` |
| Where the clues lie, and how close he has to be | `scenes/clues.tscn` |
| The pages and the little paintings | `blender/paint_clues.py notebook` |
| The mud with the footprints | `blender/paint_clues.py mud`. If it moves, also change `PRINTS` in `tools/make_map.py`, so nothing grows there |
| The pebbles, the trail camera and the pot | `blender/make_clues.py` |
| How fast he writes | `LETTERS` in `scripts/notebook.gd` |

The handwriting is the font Patrick Hand (`godot/assets/fonts`), which is free to use. The brush strokes that the store and the clues share are in `blender/brushes.py`.

The notebook is one ready-made picture, and only the words are drawn by the game. It is drawn again only while something on the page moves, so it stays fast on a phone.

## Check the clues

```sh
godot --headless --path godot --fixed-fps 60 --script res://tests/test_clues.gd
```
