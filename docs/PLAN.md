# Squatchie: master plan

**A cozy camping survival game with Bigfoot in it.**

You are on vacation in Gifford Pinecone Forest, and you want to find Bigfoot. You arrive in a crappy car with a tent and a camera, and make yourself a cozy camp. Squatchie is shy, cheeky and always one step ahead. He keeps hiding, and you have to unravel everything just to get a glimpse of him.

**Tech:** Godot 4.8 stable, Blender, GitHub. **Target:** Android phones, on Google Play.

**Next task:** Daampie reviews this plan and answers the open questions below.

Anything marked *(proposed)* is Claude's idea and is not decided yet.

## How the game works

**The core loop** *(proposed)*:

1. **Explore:** collect wood and food in the forest, and look for clues.
2. **Camp:** chop wood, light the fire, cook a meal and fix up your spot.
3. **Unravel:** put your clues together in your notebook to work out where, when and with what bait to wait.
4. **Night:** most nights you only hear or find signs of him. If you worked it out, you get a glimpse of a few seconds. Grab your camera!
5. **Morning:** wake up to a surprise, such as footprints or a missing sausage. It may be a new clue.
6. **Store:** sell your funny photos and buy something for your camp.

**Squatchie stays a mystery.** He never becomes your buddy. Seeing him is rare, short and earned.

**Clues and the notebook** *(proposed)*:

- Clues are things like footprints, fur, a half-eaten snack or a strange sound.
- Each clue goes into your notebook and tells you one thing: a place, a time or a favorite food.
- Clues never disappear, so you can always take your time.

**No ending** *(proposed)*: you can always keep camping, and we can keep adding things in updates. Small goals keep it fun: a camp to build up, new mysteries to unravel, and a photo album of rare glimpses.

**Places:**

- **Campground:** your home base, with the parked car (it does not drive), the tent and the campfire.
- **Store:** a small roadside shop for photos and camp items.
- **Cave:** where Squatchie maybe lives, a secret to discover. *(Proposed: it comes in an update, with the deep forest.)*

**No failing.** You can't lose, die or do it wrong. Looking after yourself gives you nice extras, and skipping it costs nothing. *(The bonuses are proposed.)*

- **A good meal** gives extra energy for the day.
- **A warm fire** makes the night longer and nicer.
- **A missed glimpse** is fine. You keep your clues and get another chance.

**Taking a photo** *(proposed)*:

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
- [ ] Daampie approves the plan and the open questions are answered
- [ ] Empty Godot 4.8 project in `godot/`, set up for phones
- [ ] First test build opens on the Pixel 10a

### Phase 1: MVP *(proposed)*

The first version is small: set up camp with one tree, one meal and a fire, find three clues, work out where and when to wait, photograph one glimpse, and buy one camp upgrade.

The glimpse comes third, because it is the big moment of the game and we should find out early if it feels exciting.

- [ ] **Chapter 1: Player movement.** Walk around a plain test area with touch controls and the tilted camera.
- [ ] **Chapter 2: World and map.** Map sketch first, with the camp in the middle, a small forest, the store, and blocked exits for future areas. Then one small, finished-looking corner of the campground to judge the look, before building the rest. Trees fade when they block the player.
- [ ] **Chapter 3: The glimpse.** Squatchie appears for a few seconds at night, and you try to photograph him before he is gone.
- [ ] **Chapter 4: Camp life.** Put up the tent, chop a tree, find food, light the campfire and cook a meal. A good meal and a warm fire give bonuses.
- [ ] **Chapter 5: Clues and notebook.** Find three clues that together tell you where and when to wait. Only then does the glimpse happen.
- [ ] **Chapter 6: Store.** Sell your photo and buy one camp upgrade that you can see at your camp.
- [ ] **Chapter 7: Day after day.** Sleep, wake up to a morning surprise, and save the game.

**The MVP is done when** you can play on a phone from setting up camp, through the three clues, to a photo of Squatchie and the camp upgrade, and your progress is saved.

**Built to grow:** items, recipes, clues and glimpses are each a small data file, so adding a new one doesn't mean changing the rest of the game.

### Phase 2: Polish

- [ ] Final colors, light, mist and long shadows
- [ ] Sound and music
- [ ] Title screen, pause, and a short how-to-play
- [ ] Runs smoothly on the Pixel 10a
- [ ] Fixes from playtesting

### Phase 3: Google Play

- [ ] Google Play developer account
- [ ] Check that the name Squatchie is free to use
- [ ] App icon, screenshots, store text and privacy policy
- [ ] Signed release build (`.aab`) that meets Google's current target Android version
- [ ] Closed test. New personal accounts need [at least 12 testers for 14 days in a row](https://support.google.com/googleplay/android-developer/answer/14151465?hl=en), so find testers early.
- [ ] Release

## Look and feel

- 2.5D: stylized low-poly 3D world, fixed tilted high-angle camera, free movement in all directions.
- Flat colors, chunky trees, long shadows.
- Base colors: dark wet greens, red-brown bark, pale grey mist.
- Accents: deep barn red, faded forest green, bright mustard yellow.
- Warm golden light glowing from the tent, the campfire and the store.
- Firewatch is inspiration for color and mood only. We never copy it.
- Animal Crossing and Tomodachi are inspiration for the relaxed, no-failing feel only. We never copy them.

## Controls

**Decided:** the phone is held sideways (landscape), and a joystick appears where the left thumb lands. A small push walks quietly, a full push runs.

**Proposed for the new game:**

- **Action:** a big button on the right that changes with what is near you: chop, pick up, cook, light fire, talk or enter.
- **Camera:** a smaller button on the right. Tap it to raise or lower the camera. While it is up, the joystick moves the frame and the big button takes the photo.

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

These are Claude's suggestions. **None of them is decided yet.**

| Question | Suggestion |
| --- | --- |
| Core loop | The six steps in "How the game works" |
| Clues | A notebook where clues combine into where, when and with what bait to wait |
| Ending | None. You can always keep camping and finding new clues. |
| First version | The small MVP and the chapter order above |
| Buttons | One changing action button, plus a camera button |
| Hunting | Daampie's idea, still being discussed. Suggestion: "hunt" animals with the camera, because shooting them would clash with the cozy mood. |

## Decisions

| Date | Decision |
| --- | --- |
| 2026-12-31 | New concept: a cozy survival game with Bigfoot in it. This replaces playing as a snack-stealing Sasquatch, which was too close to Sneaky Sasquatch. |
| 2026-12-31 | A game we can keep adding to, with a map that grows through updates |
| 2026-12-31 | Mood: cozy and funny, with only very slightly spooky nights |
| 2026-12-31 | No failing. Food and warmth give bonuses, never penalties. |
| 2026-12-31 | Squatchie keeps hiding and does not become a good friend. You unravel clues to earn a glimpse of him. |
| 2026-12-31 | Three places: campground, store and cave |
| 2026-12-31 | Godot 4.8 stable, Blender and GitHub |
| 2026-12-31 | 2.5D low-poly look with a fixed, tilted high-angle camera |
| 2026-12-31 | Landscape, with a joystick under the left thumb |
| 2026-12-31 | World, looks and controls matter most |
| 2026-12-31 | The forest is called Gifford Pinecone Forest |
| 2026-12-31 | Test phone: Google Pixel 10a |

## Updates (after the first version)

**The map grows** *(order proposed)*. The first version has the camp in the middle, a small forest around it, and the roadside store. Blocked exits, such as a fallen tree or a broken bridge, show where new areas open later.

1. **Lake,** with fishing as the first extra activity
2. **Lookout tower,** a Daampie favorite, with a look clearly different from Firewatch's tower
3. **Deep forest,** with the secret cave

**Other ideas:**

- Camp items: string lights, a camp chair, a hammock, a better grill
- Recipes and food: marshmallows, pancakes, fish dishes
- New glimpses and mysteries, each with its own clues
- Photo album
- Seasons: autumn leaves, snow, a holiday camp
- Visitors: a raccoon, a park ranger, a lost tourist
- Weather

## Folder layout

Folders are added when their first file is made.

```text
Squatchie/
├── .gitignore
├── README.md
├── docs/
│   ├── PLAN.md          this checklist
│   └── chapters/        one file per chapter, made when it starts
├── blender/             raw .blend files, outside Godot's import folder
└── godot/               Godot project root
    └── assets/models/   exported .glb files
```
