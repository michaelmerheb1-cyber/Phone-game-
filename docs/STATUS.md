# Where Hordehall stands

Read this first if you are picking the game up.

## Done

- **Rules:** the whole run. Six halls, six bosses, 35 runes, 48 items, gems, bell, flare, surge gates, rush, spare or snuff, keep one rune, shop, two doors, endless scaling after hall 6.
- **First hall in its real art:** the Ember Crypt, the Bellkeeper, Cinderling, Censer, Ramhorn, Powderback, Doorman, Raiser, the Candlemaker, the Tallow Man's shop, every rune and item icon, all six shopkeepers.
- **Dance:** the crowd walks out of step at first and dances on the beat further in. Four moves, eight beats each.
- **Runs in a phone browser** as well as on a computer.

## Stand-ins

- **Halls 2 to 6** use the first hall's shapes in their own colors. Their special monsters use the Ramhorn's shape and their bosses the Candlemaker's. The sheets for all of them are finished, on the `art-sheets` branch.
- **All sounds and the music** are made by `tools/make_sounds.py`. `game/data/sounds.json` lists what each one should become.
- **The ad** after a death is pretend. No real ads or purchases yet.
- **Banners, posts, gems and seals** are simple shapes from `tools/blender/blocks.py`.

## Not done

Saving a run halfway, the starting items, the wick ending, vibration, settings screen, story, outfits, store builds.

## Where things are

| Folder | What |
|---|---|
| `game/data/` | every rune, item, monster, hall, boss, wave and sound, as plain lists |
| `game/sim/sim.gd` | the rules. No drawing in here. Tuning numbers are at the top |
| `game/sim/bot.gd` | the computer player |
| `game/view/` | drawing and sound. `hall_view.gd` reads the rules and draws them, `crowd.gdshader` holds the dance |
| `game/ui/` | the bars, cards and screens |
| `game/main.gd` | input, screens, saving, keeping it smooth, the speed test |
| `tools/blender/models.py` | the finished models. Each shape is given in the sheet's own pixels and wears the painting |
| `web/page.html` | the page around the browser version, with its sound player |

## Commands

```
# art: get the sheets, then rebuild models, icons and shop pictures
git archive origin/art-sheets art/sheets | tar -x -C /tmp
pip install bpy scipy pillow
python3 tools/blender/models.py /tmp/art/sheets [name]
python3 tools/make_icons.py /tmp/art/sheets
python3 tools/make_ui.py /tmp/art/sheets

# play it (Godot 4.8)
godot4 --path game

# thousands of fights by the computer player. skill 0 only sways, 1 plays sensibly
godot4 --headless --path game -s tests/balance.gd -- runs=20 skill=1 halls=6 why=1

# time spent on 300 monsters, and on a huge spread build
godot4 --headless --path game -s tests/perf.gd

# pictures of a run at 8, 40 and 111 seconds, and of screens
godot4 --path game --resolution 390x844 -s tests/shots.gd -- out=/tmp/s plan=8,40,111 seed=6 screen=shop,keep

# browser version into build/web/page, then start it without a browser to catch errors
python3 tools/build_web.py && node tests/web_boot.mjs 700 195,700
```

New painted textures need `process/fix_alpha_border=false` and `mipmaps/generate=true` in their `.import` file: the see-through part of the paint marks what glows.

## Adding a hall

1. Model its monster and boss in `models.py` the way `censer()` and `candlemaker()` are done. Give each part a crowd part number so it can dance.
2. Cut its floor, candle and props the way `hall()` does, and load that model for the hall in `hall_view.gd`.
3. Nothing in the rules has to change: `monsters.json`, `bosses.json` and `halls.json` already name the sheets.
