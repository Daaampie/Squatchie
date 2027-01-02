# Squatchie: master plan

**A cozy camping survival game with a Bigfoot mystery.**

You are a guy on vacation in Gifford Pinecone Forest, and you want to find Bigfoot. You arrive in a crappy car with a tent and a camera, and make yourself a cozy camp. Squatchie always hides. You have to unravel the clues to get even a glimpse of him.

**Tech:** Godot 4.8 stable, Blender, GitHub. **Target:** Android phones, on Google Play.

**Next task:** The icons, notebook and settings, after a yes from Daampie.

Anything marked *(suggestion)* is Claude's idea and is not decided yet.

## How the game works

**The core loop**:

1. **Explore** and find clues.
2. **Gather** wood and food.
3. **Camp:** cook and fix up your spot.
4. **Unravel:** work out where and when to wait.
5. **Glimpse:** see Squatchie for a few seconds and take a photo.
6. **Store:** sell the photo and buy something for your camp. Then a new mystery starts.

**Squatchie stays a mystery.** You never become close friends. Seeing him is rare, short and earned.

- **Most nights** you only get signs: a snapping branch, eyes between the trees, a faraway howl.
- **Your notebook** collects the clues, such as footprints, fur, scratched trees and strange stories.

**No ending**: we keep adding new mysteries, places and things to do.

**Places:**

- **Campground:** your home base, with the parked car (it does not drive), the tent and the campfire.
- **Camp store:** a cozy little shop where you sell photos, buy camp upgrades and hear strange stories. *(Suggestion: a small coffee corner inside.)*
- **Coffee shop:** a cozy place of its own. *(Suggestion: it comes later, and the first version only has the coffee corner.)*
- **Cave:** maybe Squatchie's home, which you have to find out. It comes in a later update.

**No failing.** You can't lose, die or do it wrong. Looking after yourself gives you nice extras, and skipping it costs nothing.

- **A good meal** gives extra energy for the day.
- **A warm fire** makes the night longer and nicer.
- **Clues never disappear,** and a missed glimpse comes around again.

**Taking a photo**:

- Raising the camera shows a frame over the normal game view. It starts blurry.
- Keep Squatchie inside the frame and it slowly comes into focus.
- You choose when to snap. Wait for a sharper photo, and he may be gone. Blurry photos are funny and still sell.

## What matters most

World, looks and controls. When we have to choose where to spend time, these come first.

## How we work

- One chapter at a time. A chapter file in `docs/chapters/` is written only when Daampie says that chapter is starting.
- Claude asks before each new step and waits for a yes.
- Big things, such as the map, start with a sketch or picture.
- Each step gets its own branch. Nothing is merged until Daampie has tried it.
- Claude makes the scenes, scripts and models, and quickly tests the game. Daampie judges screenshots and tries the game.
- After each step: check it off here, note any decisions, and name the single next task.

## Checklist

### Phase 0: Setup

- [x] Starter `.gitignore` for Godot and Blender
- [x] First version of this plan
- [x] Plan rewritten for the new concept
- [x] Daampie approves the plan
- [x] Empty Godot 4.8 project in `godot/`, set up for phones
- [x] First test build opens on the Pixel 10a

### Phase 1: MVP

Only build walking, a small map, one tent, one tree to chop, one meal, a campfire, three clues, one glimpse to photograph, and a simple store with one camp upgrade.

- [x] **Chapter 1: Player movement.** Walk around a plain test area with touch controls and the tilted camera. Details: [chapter file](chapters/01-player-movement.md).
- [x] **Chapter 2: World and map.** Map sketch first (approved), with the camp in the bottom left corner, a small forest, the store, and blocked exits for future areas. Then one small, finished-looking corner of the campground to judge the look, before building the rest. Trees fade when they block the player. Details: [chapter file](chapters/02-world-and-map.md).
- [x] **Main character.** The Cheerful Woodsman replaces the blocky placeholder, and he stands, walks and runs. `blender/make_character.py` makes him.
- [x] **Chapter 3: Camp life.** Put up the tent, chop a tree, find food, cook a meal and light the campfire. Food and fire give bonuses. Details: [chapter file](chapters/03-camp-life.md).
- [x] **Chapter 4: Store, sleeping and saving.** Buy one camp upgrade that you can see at your camp, such as a bigger bear-proof box, sleep until the next day, and save the game. *(Suggestion: until there are photos, the store buys simple things you gather, such as berries or firewood. Sleeping and saving also fit in this chapter.)* Details: [chapter file](chapters/04-store-sleeping-saving.md).
- [x] **Chapter 5: Clues and notebook.** Find three clues that together tell you where and when to wait, and what to bring. Details: [chapter file](chapters/05-clues-and-notebook.md).
- [x] **Chapter 6: The glimpse.** Wait in the right place, spot Squatchie, take the photo before he is gone, and sell it at the store. Daampie: "Works amazingly well". Details: [chapter file](chapters/06-the-glimpse.md).

**The MVP is done when** you can play on a phone from setting up camp, through the three clues, to a photo of Squatchie that you sell at the store, and your progress is saved.

**Built to grow:** items, recipes, clues and glimpses are each a small data file, so adding a new one doesn't mean changing the rest of the game.

### Phase 2: Polish

- [ ] **Graphics.** The first step, right after the glimpse chapter: paint the rest of the game like Bass Squatch. Read [the art direction](ART_DIRECTION.md) first. Every step gets before and after pictures and a speed check on the Pixel 10a, we track fps, memory use and app size, and we can stop when it is pretty enough:
  - [x] A small test area: the camp corner. Daampie: "Yes everything works beautifully!!" How it works and the measurements: [the art direction](ART_DIRECTION.md#the-painted-camp-corner)
  - [x] Trees and ground, with plants and rocks, on the whole map, with the road and the river banks. Daampie: "Works and runs perfect!"
  - [x] The details of the camp: patches and seams on the tent, glowing logs and sooty stones, bare wood, scratches on the bear box, a chipped mug, berries in the stew, and a deck and string lights to match. Daampie: "merge it and continue!" The details are small from the high camera, so the next steps go for bigger changes first
  - [x] 1. Light and colors: golden sun, sunbeams, deeper and bluer shadows, a fog that keeps its colors, and a stronger glow at night from the fire, the tent, the lamps and the shops. Daampie: "Its looking faboulus"
  - [x] 2. Buildings and vehicles, one at a time, each with its own test app:
    - [x] The coffee shop and its "Opening soon" board. Daampie: "looks good!" The round cup sign hangs lower, so you can see it from the path
    - [x] The coffee shop gets its name, The Big Sip, and things from Daampie's pack: a name sign, the big red mug, a pie, bigger lamps and flowers. Daampie: "Looks amazing continue!"
    - [x] The inside of The Big Sip, which you walk into like Bass Squatch: a counter with somebody behind it, a wood stove, a plaid corner bench, a braided rug, and coffee and pie to buy. The "Opening soon" board is gone. Daampie: "looks amazing!"
    - [x] He holds his coffee by the ear of the mug and takes two sips, with a movement of its own. Daampie: "that animation looks AMAZING"
    - [x] The picnic shelter and its table: a higher mossy roof so you can see the table, flat stones, little lamps that glow at night, a set table, and a sign that says "Guard your sandwich"
    - [x] The car: the same crappy car, now painted, with a green door from another car, a taped bumper, one broken lamp, a missing hubcap, tied luggage, and his coffee on the hood. Graphics chip at the camp: 8.3 to 8.7 ms
  - [x] 3. The river and living nature: clear moving water with stones on the bed, gusts of wind, grass that bends around his legs, fireflies at night, and footprints that fade away. Daampie: "the water looks amazing and performance is still top notch" (81 fps, graphics chip 8.1 to 8.2 ms at the river). Bushes and grass move less than in the first version, as Daampie asked
  - [x] 4. The guy: painted checks, folds, locks in his beard, a knitted hat, worn jeans and boots, and both backpacks. Same shape and movements. Daampie: "looks amazing!!!" The speed on the phone is not measured for this step
  - [ ] 5. Icons, notebook and settings together. Icons: drawn by us, and a bit simpler than the examples. Notebook: tap a photo to see it bigger, and your own photo of Squatchie gets a place in it. Settings: "Start over" stands apart, with a clear Cancel button. The clock choices are fine already
  - [ ] 6. The main menu: the tent and the campfire at dusk, built from the real camp. Trees that move a little hint at Squatchie
- [x] The fps choice in the settings, under "Graphics": 60 fps or no limit. Daampie: "works a lot better". More graphics choices can go in the same place
- [x] A speed round, so there is room for a bigger game: lighter shadows, mist, see-through trees and ground, with the same look. Daampie: "plays perfectly fine", and smoother, but about the same fps (85 at best on the road)
- [ ] One more look at the light and colors, when everything is painted
- [ ] Sound and music
- [ ] Pause, and a short how-to-play (the title screen is the main menu above)
- [ ] Runs smoothly on the Pixel 10a
- [ ] Fixes from playtesting

### Phase 3: Google Play

- [ ] Google Play developer account
- [ ] Check that the name Squatchie is free to use
- [ ] Check the name Bass Squatch, the store in the game. It is a wink at a real shop, so its sign, logo, letters and colors stay our own, and the name must be easy to change
- [ ] App icon, screenshots, store text and privacy policy
- [ ] Take the time choice for testing out of the settings (`TIMES` in `settings_menu.gd`, `hold` in `daylight.gd`), and the speed meter. They only show in test apps, but nobody needs them any more
- [ ] Signed release build (`.aab`) that meets Google's current target Android version
- [ ] Closed test. New personal accounts need [at least 12 testers for 14 days in a row](https://support.google.com/googleplay/android-developer/answer/14151465?hl=en), so find testers early.
- [ ] Release

## Look and feel

How everything should look, in detail: [the art direction](ART_DIRECTION.md). In short:

- 2.5D: stylized low-poly 3D world, fixed tilted high-angle camera, free movement in all directions.
- Chunky trees and long shadows. Painted brush strokes like Bass Squatch: new things right away, and the older, flat-colored things in the graphics step of Polish.
- Base colors: dark wet greens, red-brown bark, pale grey mist.
- Accents: deep barn red, faded forest green, bright mustard yellow.
- Warm golden light glowing from the tent and campfire.
- Firewatch is inspiration for color and mood only. We never copy it.
- Animal Crossing and Tomodachi are inspiration for the relaxed, no-failing feel only. We never copy them.

### Reference pictures

Daampie sent seven pictures. They set the mood, and we never copy a building, sign, name or brand from them.

- **Light and depth:** a warm orange sunset, and forest ridges in layers that get paler with distance.
- **Weather:** a foggy forest road, and wet ground that reflects warm lights.
- **Camp:** a canvas tent on a wooden deck with a smoking stovepipe, a mossy log cabin, a picnic shelter, and a fire pit with log benches.
- **Camp store:** a small barn-red building with yellow window frames and a green roof under huge trees, with a handmade, slightly crooked roadside charm.

## Controls

The phone is held sideways (landscape), and a joystick appears where the left thumb lands. A small push walks quietly, a full push runs.

On the right are two buttons:

- **Action:** one big button that changes with what is near you: chop, pick up, cook or talk.
- **Camera:** a smaller button. Tap it to raise or lower the camera. While it is up, the joystick moves the frame and the big button takes the photo.

### What other games do

- [Among Us](https://www.ludo.guide/guide/among-us/introduction-to-among-us/1-4-understanding-the-ui-controls): joystick on the left, Use button on the right, and extra buttons that appear only when they can be used.
- [Brawl Stars](https://www.memuplay.com/blog/best-brawl-stars-control-and-sensitivity-settings.html): the right thumb handles every action button, with the main one where the thumb rests.
- [Call of Duty: Mobile](https://blog.activision.com/call-of-duty/2019-10/Getting-a-Grip-on-the-Call-of-Duty-Mobile-Controls): joystick on the left, and pushing it forward sprints.
- [Apple's game design guide](https://developer.apple.com/design/human-interface-guidelines/game-controls.md): show the joystick wherever the thumb lands, and combine walking and sprinting in one control.

## Similar games

We checked these so that ours stays its own game. Bigfoot and photo games are a shared idea, so what counts is that our name, art, characters, story and text are all our own.

| Game | What it is | How ours differs |
| --- | --- | --- |
| [Sneaky Sasquatch](https://en.wikipedia.org/wiki/Sneaky_Sasquatch) | You play the Sasquatch and steal food (Apple Arcade) | You are the camper, and Squatchie is a mystery you rarely see |
| [CryptidCam](https://store.steampowered.com/app/3772620) | Cozy, funny first-person photo game with eight creatures (PC and Mac) | A camping game seen from above, with one rare creature and clues to work out |
| [Bigfoot Quest](https://store.steampowered.com/app/2798250) | Point-and-click puzzles in the Pacific Northwest, with clues that lead to Bigfoot's den (PC and mobile). **The closest one to ours,** so we keep checking it. | Free movement, a camp to build up, and clues about his habits instead of puzzle screens |
| [Bigfoot Photo Hunter](https://hauntedwindow.itch.io/bigfoot-photo-hunter) | Quiet first-person walk with a camera (PC, Mac and Linux) | Funny, with cooking, a camp and a store |

## Open questions

| Question | Claude's suggestion |
| --- | --- |
| What are the bonuses for food and fire? | Claude's choice, easy to change: a meal makes him run 15% faster for half a day, and a fire lets him cook and wait for the morning |
| What does the store buy before there are photos? | Simple things you gather, such as berries or firewood |
| Where do sleeping and saving go? | In the store chapter |
| When does the coffee shop come? | First a coffee corner inside the camp store, and a separate coffee shop later |

## Decisions

| Date | Decision |
| --- | --- |
| 2026-12-31 | New concept: a cozy camping survival game with a Bigfoot mystery. This replaces playing as a snack-stealing Sasquatch, which was too close to Sneaky Sasquatch. |
| 2026-12-31 | A game we can keep adding to, with a map that grows through updates |
| 2026-12-31 | Mood: cozy and funny, with only very slightly spooky nights |
| 2026-12-31 | No failing. Food and warmth give bonuses, never penalties. |
| 2026-12-31 | Squatchie keeps hiding and does not become a good friend. You unravel clues to earn a glimpse of him. |
| 2026-12-31 | Places: campground, cozy camp store, coffee shop and cave |
| 2026-12-31 | Godot 4.8 stable, Blender and GitHub |
| 2026-12-31 | 2.5D low-poly look with a fixed, tilted high-angle camera |
| 2026-12-31 | Landscape, with a joystick under the left thumb |
| 2026-12-31 | World, looks and controls matter most |
| 2026-12-31 | The forest is called Gifford Pinecone Forest |
| 2026-12-31 | Test phone: Google Pixel 10a |
| 2026-12-31 | Chapter order: walking, map, camp life, store, clues, glimpse |
| 2026-12-31 | You sell photos at the store |
| 2026-12-31 | Two buttons on the right: one for actions, one for the camera |
| 2026-12-31 | You photograph other animals instead of hunting them (later) |
| 2026-12-31 | Walking 1.8 and running 5 meters per second, the camera distance and the joystick size stay as they are. Daampie tried them on the Pixel 10a and likes all three. |
| 2026-12-31 | No ending. We keep adding new mysteries, places and things to do. |
| 2026-12-31 | The core loop and the small first version, as described above |
| 2026-12-31 | The camp sits in the bottom left corner of the map, so new areas grow up and to the right |
| 2026-12-31 | The first map is "River bend": a river between the camp and the store, one winding main path, three blocked exits, and messy woods you can walk through |
| 2026-12-31 | The river lies lower than the ground, with grassy slopes down to it and a real wooden bridge over it |
| 2026-12-31 | The map is about 145 by 87 meters, three times the first version, so you can wander off into long stretches of forest. Four small sights lie away from the paths |
| 2026-12-31 | Daampie approved the map and its look on the Pixel 10a ("plays really well") |
| 2026-12-31 | Daampie loves the look of the camp corner, and it runs well on the Pixel 10a. The rest of the map gets the same style. |
| 2026-12-31 | The tent stands on the ground, without a wooden deck |
| 2026-12-31 | The main character is "The Cheerful Woodsman", picked from four versions: ginger hair, a big beard, slightly chubby, with a yellow beanie, red flannel shirt, suspenders and a green backpack |
| 2026-12-31 | He walks and runs upright and relaxed, without rocking from side to side. Daampie: "its great!" |
| 2027-01-01 | Daampie likes how chopping feels, with one more swing: four for a small tree |
| 2027-01-01 | Time passes slowly by itself, with relaxed days. A clock shows it, and mornings start with fog and dew that slowly clear |
| 2027-01-01 | The backpack holds about 6 logs. A bear-proof box at the camp stores wood, food and later finds. Both come with berries and cooking |
| 2027-01-01 | The store sells a bigger backpack and a bigger box as upgrades |
| 2027-01-01 | The tent starts in its bag and goes up in three steps. Cooking takes three berries |
| 2027-01-01 | There are four clocks: a painted tree slice (the first one), a little forest window, a slim sky path, and just the time. The player picks one in a small settings menu |
| 2027-01-01 | The store is called Bass Squatch: a big outdoor-store lodge shrunk to a cozy little shop, in our own design. You can walk inside |
| 2027-01-01 | You walk in and out of the store without a button, the porch can be walked on, and the camera follows him inside. Wishes of Daampie after trying it |
| 2027-01-01 | Everything in the store is really painted, with brush strokes instead of flat colors. Daampie picked this style from pictures |
| 2027-01-01 | The store buys berries and firewood until there are photos, and the coffee shop stays closed for now |
| 2027-01-01 | Seasons follow a small in-game calendar, not the real one. Both come later |
| 2027-01-01 | The money is called cones. You earn it with berries and firewood, and there are no bills or debts. Real money is never involved |
| 2027-01-01 | Upgrades are for sale where they stand in the shop, not at the counter. The wooden deck under the tent is back, as something you can buy |
| 2027-01-01 | The whole game gets the painted look of Bass Squatch, as the first step of Polish, after the glimpse. New things that we make before then are painted right away |
| 2027-01-01 | [The art direction](ART_DIRECTION.md) is the guide for everything you can see, from now on. Bass Squatch is the example for quality, and approved designs stay |
| 2027-01-01 | The game saves itself, so there is no save button. He can sleep in his tent at any time of the day |
| 2027-01-01 | The first three clues: footprints with seven pebbles (the ring of stones), a trail camera on the giant tree (at night) and a licked-out pot (berry stew) |
| 2027-01-01 | The notebook works out the answers by itself. Each clue you find fills in where, when or what to bring |
| 2027-01-01 | Squatchie is a low-poly giant after two pictures of Daampie: red-brown fur in jagged layers, a broad nose, big bare hands and feet, and small dark eyes |
| 2027-01-01 | Photos have three qualities: a blurry blob, "that could be him", and really him. The longer he is in the frame, the sharper it gets *(suggestion, as are the prices: 10, 25 and 50 cones)* |
| 2027-01-01 | Squatchie comes at most once a night. A missed photo costs nothing but a new bowl of stew *(suggestion)* |
| 2027-01-02 | Daampie approved the painted look of the camp corner on the Pixel 10a. The rest of the map gets the same look |
| 2027-01-02 | The 30 example pictures of trees, stones, plants, camp things and materials that Daampie had made with ChatGPT are examples for painting only. We make everything ourselves, and the camp things keep their own shapes |
| 2027-01-02 | The player picks 60 fps or no limit in the settings, a wish of Daampie. 60 is the first choice, because it saves battery, and it stays the goal for every step |
| 2027-01-02 | The second set of example pictures shows how to paint the camp things. Our own shapes, places and the red lamp stay. We don't use its clue pictures, because they don't match our clues |
| 2027-01-02 | The light comes before the buildings, because it changes the whole screen at once. Daampie let Claude pick the order |
| 2027-01-02 | The coffee shop is called The Big Sip (Daampie: "yes i lov eit"). The game stays Squatchie, and the camp store stays Bass Squatch |
| 2027-01-02 | You will be able to walk into the coffee shop. The outside comes first, then the inside, then the picnic shelter and the car |
| 2027-01-02 | The Big Sip sells coffee (2 cones) and berry pie (4 cones). They make you a bit faster for a while, like a meal, and pie lasts longer. It adds up to one whole day at most. The prices and times are Claude's choice |
| 2027-01-02 | Plants move calmly. Daampie found the first version of the bushes and the grass too lively |

## Later (not in the MVP)

The first version has the camp in the bottom left corner, a small forest next to it, and the roadside store. Blocked exits, such as a fallen tree or a broken bridge, show where new areas open later.

1. **Lake** with fishing
2. **Lookout tower,** a Daampie favorite, with a look clearly different from Firewatch's tower
3. **Deep forest** with the secret cave
4. **Photographing other animals**
5. **Coffee shop** of its own *(suggestion)*
6. **Seasons** that follow a small in-game calendar. A paper calendar hangs in the camp, and he crosses off a day every morning. It can also show special days, such as a full moon when Squatchie is more active. *(Suggestions: about 7 game days per season, and autumn first.)*
7. **More of everything:** mysteries, camp items, recipes, weather and visitors

## Folder layout

Folders are added when their first file is made.

```text
Squatchie/
├── .gitignore
├── README.md
├── CLAUDE.md            short rules for Claude
├── docs/
│   ├── PLAN.md          this checklist
│   ├── ART_DIRECTION.md how everything should look
│   └── chapters/        one file per chapter, made when it starts
├── blender/             the models, and the script that makes them
├── tools/               the script that lays out the map
└── godot/               Godot project root
    └── assets/models/   exported .glb files
```
