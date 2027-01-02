# Squatchie: art direction

How everything in the game should look. Read this before making or changing anything you can see. It counts **from now on**: new things get this look right away, and older things get it in the graphics steps of [the plan](PLAN.md#phase-2-polish).

Lists of things to make are ideas. They don't add gameplay, and not all of them have to be made.

## The look

**A handmade little wilderness: low-poly 3D with hand-painted textures, natural materials and the feel of an old American camping trip in the Pacific Northwest.** Cozy, charming, adventurous and slightly mysterious, like a living miniature.

**Bass Squatch is the example for quality.** Look at its painted wood, its construction and its care for detail. Trees, rocks and other common things don't need as much detail as a landmark like the store.

In the end, everything should look as if one artist made it for this one game.

## What stays

Daampie approved these. Make them prettier, but keep their shape, proportions, place and how they work:

- The camp
- The world and the map, with its paths and collisions
- The main character
- The Bass Squatch store
- The fixed, tilted high-angle camera
- The clocks, the notebook and the buttons, in how they work

## Style

**Do:**

- Clear shapes that you recognize from the game camera
- Natural, slightly crooked and uneven forms
- Visible brush strokes, with soft painted light and shadow
- Materials you can recognize: wood grain, bark, cracks in stone, fabric
- A little wear: scratches, moss, faded paint
- Matte surfaces and warm, earthy colors

**Don't:**

- Photorealism, voxels or extreme cartoon proportions
- Plain flat colors where paint would help
- Shiny plastic, loud colors or busy, noisy surfaces
- Extra shapes or details that nobody sees

**Detail follows the camera.** The camera is high up, so tire tread and stitching are wasted on most things. Save small details for what you see up close: the inside of the store, the notebook and the clues.

## Colors

| Use | Colors |
| --- | --- |
| Base | Dark wet greens, red-brown bark, pale grey mist |
| Accents, used sparingly | Deep barn red, faded forest green, bright mustard yellow |
| Light | Warm gold from the tent, windows and campfire |

**At night** the forest is dark blue, and warm light shows where it is cozy. Shapes stay readable, and it is only slightly spooky. Check everything new at night too, because that is when the glimpse happens.

**Seasons come later.** Keep the colors of leaves, grass and ground easy to change, and don't paint one season into the textures.

## Each part of the world

### Trees and plants

- Tree families from the Pacific Northwest: Douglas fir, red cedar and hemlock. Also young trees, old hollow ones, and dead or fallen ones.
- Differences in height, width, branches, bark color, roots and moss. Reuse a few models, and vary their size, turn and color.
- Keep the chunky tree shapes, and keep the small, light green pines easy to spot, because those can be chopped.
- Low plants: sword ferns, salal, huckleberry, wildflowers, mushrooms, grass, moss and pinecones, in natural groups.
- Paths, clues and things you can use always stay easy to see.

### Ground and rocks

- Painted grass, dirt, pine needles, leaves and worn paths, with soft changes from one to the other.
- Rocks with painted cracks and moss, partly sunk into the ground.
- Paint a detail on the ground before building it as a shape.

### Camp

- Canvas with painted seams, wood with grain, sooty logs and stones, split firewood with rings.
- Old lanterns, enamel mugs, a worn cooler and rolled blankets fit here.
- The camp stays tidy and easy to read.

### Buildings and the car

- The coffee shop and later buildings share the language of Bass Squatch: painted planks, shingles, visible beams, stone feet, handmade signs, warm windows and a welcoming door. Each keeps its own shape.
- The car gets painted metal, some scratches, clear windows and lights. It stays the same crappy car.

### The main character

- Painted folds and fabric, better boots and a better backpack. He stays the Cheerful Woodsman.

### Squatchie

- Gentle, shy and mysterious. Never scary or aggressive, and never your buddy: he always hides.
- Big, with a shape you recognize at once, and painted fur.
- Approved by Daampie in chapter 6: red-brown fur in big jagged layers of flat, painted planes, a pointed crown, a dark brow, a broad dark nose, big bare hands and feet, and small dark eyes. `blender/make_squatchie.py` makes him.
- He looks curious, not angry. In the game he lifts his head when he looks at you, so the camera above sees his face.

### Light and air

- Warm sun, cool forest shadows, and ridges that get paler with distance.
- The light of each part of the day is a list of numbers at the top of `godot/scripts/daylight.gd`: morning, golden afternoon, sunset and night. The day itself is set in `main.tscn`. The sun is warm and bright and the light in the shadows is blue, so the two stay apart. `Grade` in `main.tscn` makes the dark parts a bit blue and the light parts a bit warm. At night `Moonlight` in `player.tscn` shines on him alone, so you see him away from the lamps while the forest stays dark.
- `godot/scripts/sunbeams.gd` puts beams of sunlight around the camera, all in one drawing, next to the trees. Each has its own width and brightness, slowly comes and goes, and stands somewhere else every morning. One that would lie over him is hardly there. Daampie likes them, but not too much of them. They are strongest in the morning and around sunset, faint at noon, and gone at night. `beams` in `daylight.gd` says how bright they are. If they cost too much on the phone, make them fewer or thinner first.
- `godot/scripts/halos.gd` draws a soft glow around lamps at night. It doesn't light up anything, so it costs almost nothing.
- Keep the day, sunset, night, fog and dew that we have. The white haze in the morning is fog, and it is meant to be there. Rain and snow don't exist yet, and are not part of this.

### Living nature

- **Already in the game, so improve it:** swaying trees and plants, the river, gusts of wind, fireflies, footprints, sunbeams, and the embers and smoke of the campfire.
- **New ideas:** falling leaves and small animals.
- Add one at a time, and check the speed each time.

### Buttons, icons and menus

- Wood, enamel, field guides and handmade trail signs, in earthy colors with easy letters. Our own design, never a real park logo.
- Draw icons after the real thing, so they don't look computer-made.
- Keep them big enough for thumbs and easy to read on a phone.

## Always our own

Reference pictures and other games are for mood and colors only. Never copy their designs, characters, names, signs or brands. The pictures stay out of this public repository.

## Keeping it fast

The goal is a steady 60 fps on the Google Pixel 10a, without a hot phone or an empty battery. Only the phone itself can show the real speed.

The player can also pick "No limit" in the settings. Android 15 and newer keep every game at 60 until it asks for more, so `godot/scripts/frame_limit.gd` asks for a faster screen. `swappy_mode` in the project settings is 0, because the automatic mode drops to 40 or 60 fps and stays there when a few frames are late. Measure the speed of a graphics step with "60 fps" first. "No limit" then shows how much room is left. On the Pixel 10a, "60 fps" stays steady since the speed round.

`delta_smoothing` in the project settings is off, and has to stay off. With it on, Godot guesses the speed of the screen, and when the fps suddenly went up, the whole game ran up to 1.5 times too fast for a moment. Daampie saw the guy rush near Bass Squatch. `max_physics_steps_per_frame` is 3, so after a hitch he goes on from where he was instead of jumping ahead.

Test apps have a speed meter in the settings (`godot/scripts/speed_meter.gd`). On the Pixel 10a with no limit, after the speed round: 82 to 95 fps in the fog and 101 fps at the camp by day. The code of the game takes 1.7 ms per picture, preparing the drawing 2.2 ms, and the graphics chip 7.4 to 8.0 ms. At 120 Hz a picture has to be ready in 8.3 ms, so the chip is often just too late and waits for the next turn: that is why the fps lies between 60 and 120. At 60 fps there are 16.7 ms, so about half is still free. With the camp details: 80 fps in the fog (chip 7.9 ms) and 81 fps with the fire lit (chip 8.6 ms). With the first, brighter sunbeams: 83 fps in the morning (chip 8.1 ms). Keep the graphics chip under 12 ms in every next step.

**What slowed the game down before:**

- **See-through layers over the whole screen.** The first morning fog dropped it to 35 to 40 fps.
- **Detailed shapes drawn again every frame.** One new icon dropped it to 30 to 40 fps.
- **Things that appear for the first time.** The first axe swing stuttered, until the game prepared it at the start.

**So be careful with:** sunbeams, smoke, extra fog, lots of small plants, and lamps that really light up what is around them. For a lamp, paint the glow first. Full-screen effects and extra real lights need a speed test and Daampie's yes.

**What works well, so keep using it:**

- The Mobile renderer, and simple materials that many things share
- One shared paint picture, colored by the model, instead of a new picture for each thing. `blender/brushes.py` has the brush strokes, and `blender/paint_store.py` and `blender/make_store.py` show how to use them
- Light calculated in Blender and saved as a picture, for places that don't change
- Grass drawn in groups (MultiMesh), and movement in the shader
- New effects in the WarmUp list in `godot/scenes/main.tscn`
- Shadows that reach only as far as the camera sees (24.5 meters). They were more than half of everything that is drawn
- No shadow under small things that stand everywhere, such as flowers and mushrooms: the `NO_SHADOW` list in `tools/make_map.py`
- Fading (`discard` in a shader) only on the few trees in front of him. `godot/scripts/forest.gd` takes care of it
- One sheet of mist, only as big as the view

**App size:** the test app grew from about 29 to 48 MB with the painted store, and is now about 50 MB. New painted textures add the most, so let things share them.

**Track three numbers in every graphics step:** fps, memory use and app size. Write them down before and after, so we see what each step costs.

Don't make up limits for triangles or textures. Measure the game first. If something makes the game slower, look for a cheaper way before giving up on it.

## The painted camp corner

The first graphics step painted only the camp, to try the look. Daampie: "everything works beautifully". The second step did the rest of the forest the same way:

- `blender/paint_nature.py` paints two pictures: `nature_paint.png` for things, and `ground_paint.png` for the ground. They have their own strokes for bark, needles, leaves, moss, stone, canvas and wood.
- `blender/make_nature.py` paints and saves all trees, plants, rocks, logs and camp things. The trees, bushes, ferns, grass and rocks get their shape there. The others keep the shape that `make_models.py` gives them.
- Still flat, and made by `make_models.py`: the car, the forest sign, the bridge, the canoe and the road blocks. The water and the guy are flat too.
- Colors for another season: the uniforms at the top of `ground.gdshader`, and the greens at the bottom of `make_nature.py`.
- Tufts of grass come from `grass.res`. After changing the tuft, save the mesh of `grass.glb` there again.

| Measured | All flat | Camp painted | Forest painted |
| --- | --- | --- | --- |
| App size | 52.9 MB | 57.3 MB | 57.2 MB |
| Memory for the two new pictures (calculated) | | about 4 MB | the same |
| Triangles in view at the camp, by day | 105,000 | 144,000 | 153,000 |
| Triangles in view at the giant tree and the meadow | | 124,000 and 156,000 | 183,000 and 206,000 |
| Things drawn per frame at the giant tree and the meadow | | 478 and 586 | 480 and 590 |
| The same three places after the speed round | | | 111,000, 110,000 and 122,000 |
| Things drawn after the speed round, at the tree and the meadow | | | 304 and 362 |
| On the Pixel 10a | 60 fps | no number, but "works beautifully" | no number, but "works and runs perfect" |

The third step gave the camp things their details, in `make_models.py`:

- Small marks are flat shapes on top of the model, so they need no new picture: `chips` for worn paint, `claws` for scratches, and the stitches around the patches of the tent.
- `stand` makes a thing darker near the ground, and `shade` paints any other soft shadow, such as the soot on the fire stones.
- The glow around the campfire lies over everything near it and makes dark things pale. It is softer in the middle now, so you can see the soot, the charcoal and the coals.

## The coffee shop

It has the same picture and shader as Bass Squatch, so it adds only one small shadow picture (about 1 MB). `blender/paint_coffee.py` paints its signs, the chalkboard and the view through the window in the empty part of `store_paint.png`. Run it after `paint_store.py`. `blender/make_coffee_shop.py` makes the shop, the room inside and the mug in his hand. The name is only written in `paint_coffee.py`. The lamps glow at night with `Bulbs` in `coffee_shop.tscn`.

Signs that lean back about 20 degrees are easy to read from the high camera.

The room works like the one of Bass Squatch: `scenes/coffee_inside.tscn`, with `store_visit.gd`. All light in it is calculated before, so it is light work for the phone (58,000 triangles and about 40 things drawn per frame). The windows have their own small shader, `window_view.gdshader`, so it gets dark behind them at night. For another building you can enter, copy that scene, add it to `rooms` of `WarmUp` in `main.tscn`, and give the building a `Door` and an `Outside` marker. The door finds its own room.

## The picnic shelter

`blender/make_picnic.py` makes the shelter and the table, and the end of `paint_coffee.py` paints the sign and the map on the table. The roof is higher than a real one, so you see the table from the high camera. It fades when he stands under it or behind it: see `porch` in `painted.gdshader`. The glow of a `...Light` in `make_map.py` must stay small near open ground, or its edge draws a straight line there.

## The car

`blender/make_car.py` makes the car, and the end of `paint_coffee.py` paints its paint, windows, plate and sticker. It is the same shape and size as the first car, so nothing changes for walking. From the high camera you mostly see the roof, the hood and the side with the green door, so those get the brightest colors. Dust sits only at the bottom: see `dusty`. No real car brands.

## The river and the living nature

- **The river** (`water.gdshader`) looks clear, but it is not see-through, because that costs a phone too much. The stones on the bed are drawn on the water and shifted a little, so they seem to lie deeper. `blender/paint_water.py` paints the stones, the strokes and the web of light. `tools/make_map.py` makes `water.obj`, whose UVs follow the stream, and `river_foam.png`, with the foam around the rocks.
- **Wind and grass:** `wind.gdshaderinc` has one gust for the ground and all plants, so you see it pass. Low plants bend away from `player_position`, and from `player_trail`, which follows him a little later. That is why they need a moment to stand up again. Daampie wants the plants calm, so keep `bends` and `sway` low: grass and flowers use `leaves_low.tres` and bend gently, and bushes, ferns and reeds use `leaves_bush.tres` and hardly move. It all happens in `leaves.gdshaderinc`.
- **Fireflies** (`fireflies.gd`) are one drawing around the camera, like the sunbeams. The shader makes them wander, blink and avoid him.
- **Footprints** (`footprints.gd`) come when a foot of the model touches the ground, at most 48 at once. They are clear on earth and in the dew, faint in the grass, and not there on the road, wood or stone.

## The guy

- `blender/make_character.py` makes his shape and how he moves, and gives every piece a material, such as `kind="jeans"`. `blender/paint_guy.py` paints them into one picture, `guy_paint.png`, with one small function for every material. Run `make_character.py` after any change; it does both in about 20 seconds.
- Every dot of the picture knows where it is on his body. So the checks run on around his shirt and sleeves, and the strokes of his beard follow the hair.
- Keep him readable from the high camera: big checks, clear locks of hair and a light face. Small lines there only flicker.
- He stays the Cheerful Woodsman: same shape, colors and movements. New are the painted surfaces, soft edges on both backpacks and rounder toes on his boots.
- The soft shadows are painted into the picture, so he costs one picture (about 1.4 MB) and a simple material (`guy.tres`).

## How a graphics step goes

The steps and their order are in [the plan](PLAN.md#phase-2-polish). Daampie can stop after any step, when it is pretty enough.

1. Ask Daampie before starting.
2. Take pictures and measure fps, memory use and app size before changing anything.
3. Make the change, and judge it from the game camera.
4. Show before and after: same place, same camera, same time of day, same weather. Add one at night.
5. Daampie tries it on the Pixel 10a, for the look and the speed. Measure the three numbers again.
6. Only then merge it and use it in more places.
