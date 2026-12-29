# Where Hordehall stands

Read this first if you are picking the game up.

## Done

- **Rules:** the whole run. Six halls, six bosses, 35 runes, 12 rune pairs, items, gems, bell, blaze, lamps that blow out, surge gates, rush, spare or snuff, keep one rune, shop, two doors, endless scaling after hall 6. A hall is 600 m and straight: a slow start, a rush at 272 m, the last 120 m to the boss, then a fixed arena. Monsters keep to nine lanes. They walk, and dance only while the music is hot. Each boss has its own fight.
- **First hall, finished:** the Ember Crypt with its crowd, boss, shop, music and sounds. Hero, five keepers, guns, monsters and boss are sculpted by `tools/sculpt` from the sheets.
- **Between runs:** a tower with nine floors, five keepers with three lessons each, deeds and vows.
- **Runs in a phone browser** as well as on a computer. Laid out for 402 by 874 with the island and home bar kept clear.

## Not done

- **All six halls** are built from their own art sheets by `tools/sculpt/halls.py`: own stones, floor, fire bowls and things between the pillars. Halls 2 to 6 still borrow the first boss's body and some monsters until the new models are in.
- **Speed on a real phone** has not been measured. The pause screen has a speed test and a "Picture: light" switch.
- **The ad** after a death is pretend. No real ads or purchases yet.
- Saving a run halfway, vibration, story, store builds.

## Where things are

| Folder | What |
|---|---|
| `game/data/` | every rune, item, monster, hall, boss, wave and sound, as plain lists |
| `game/sim/sim.gd` | the rules. No drawing in here. Tuning numbers are the `static var`s in capitals |
| `game/sim/bot.gd` | the computer player |
| `game/view/` | drawing and sound. `hall_view.gd` reads the rules and draws them, `common.gdshaderinc` holds the light, the bend and the bell's wave |
| `game/ui/` | the bars, cards and screens |
| `game/main.gd` | input, screens, saving, keeping it smooth, the speed test |
| `tools/sculpt/` | makes the models, their paint and their moves |
| `tools/music/` | writes the music and the sounds, `check.py` measures them |
| `web/page.html` | the page around the browser version, with its sound player |

`tools/blender/` is the older way of making models. `tools/make_*.py` still use the sheets for icons and pictures.

## Commands

```
# look at a model without starting the game
python3 tools/sculpt/preview.py /tmp/out.png cinderling star

# measure the finished music
python3 tools/music/check.py

# play it (Godot 4.8)
godot4 --path game

# fights by the computer player. skill 0 only sways, 1 plays well, random=1 picks gates blindly
godot4 --headless --path game -s tests/balance.gd -- runs=20 skill=1 halls=1 random=0

# time spent on 300 monsters, and on a huge spread build
godot4 --headless --path game -s tests/perf.gd

# pictures of a run at 8, 40 and 111 seconds, and of screens
godot4 --path game --resolution 390x844 -s tests/shots.gd -- out=/tmp/s plan=8,40,111 seed=6 screen=shop,keep

# browser version into build/web/page, then start it without a browser to catch errors
python3 tools/build_web.py && node tests/web_boot.mjs 700 195,745
```

## Judging it

Never trust 16 runs: with so few, luck hides whether choices matter. Use 40 or more, with different seeds (`from=500`).
