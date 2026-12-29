# Hordehall models: handoff

For whoever takes over the models, textures and movement. Written December 29, 2026, after batch 20.
There are no Blender files. Every model is a Python script that sculpts, paints, rigs and moves it. Change the script, run one command, get the game's files.

## 1. What is where

| Folder | What |
|---|---|
| `crowd/` | the 28 finished monsters and bosses: `<name>.bin` (mesh, bones, moves), `.png` (paint, alpha = 255 minus glow), `_far.png`, bosses also `_gloss.png`. **Newest: batch 20** |
| `models/` | the 5 heroes and 5 guns: `.glb`, `.png`, `_n.png` (normal + shine) |
| `crowd_closer/`, `models_closer/` | older versions that sit closer to the art sheets, same names, can be swapped in |
| `godot/` | shaders, `keeper.gd` (hero), checks. The game's own copies may be newer: the game wins |
| `pictures/` | what each batch looked like |
| `MANIFEST.md` | every batch in detail |
| `source/forge/` | all scripts |
| `source/quick/` | finished meshes and full-size pictures, so moves can be changed without baking |
| `source/setup.sh` | makes a working folder |

## 2. Set up

Linux, Python 3.13, about 4 GB of free memory for a small model (more for a boss) and 1 to 2 GB of disk for each bake. For pictures from the game also Godot 4.8 (Linux), `xvfb` and Mesa's software OpenGL (`libgl1`).

```bash
cd hordehall-models/source
bash setup.sh /some/new/folder /path/to/game /path/to/art/sheets /path/to/Godot_v4.8-stable_linux.x86_64
cd /some/new/folder/forge
```

The game folder is the one holding `project.godot` (needed: the build reads `data/monsters.json`). The last two are optional. The scripts have a fixed work folder written into them; `setup.sh` changes it in your copy, so always work in the copy, then copy changed scripts back to `source/forge/`. `EMPTY=1 bash setup.sh ...` leaves the finished meshes out.

## 3. Rebuild a model

Monsters and bosses:

```bash
../v/bin/python crowdbin.py cinderling 2048          # everything: sculpt, bake, paint, rig, moves
../v/bin/python crowdbin.py cinderling 2048 again    # paint and moves only (needs the bake from the line above)
../v/bin/python crowdbin.py cinderling 2048 moves    # moves only, works right after setup.sh
```

Results are in `out/`: `<name>.bin`, `.png`, `_far.png`, `_gloss.png`. The big gardener is `gardener` here and `gardeners` in the game: copy its files to the new name.

Heroes (the Grinder, Cantor, Sexton and Glazier wear the Bellkeeper's bones, so build `bellkeeper` first if starting from nothing):

```bash
../v/bin/python make.py sexton 2048        # everything, with the long coat
mv cache/sexton_long.pkl /tmp/             # or shortcoat.py starts from the OLD long coat
../v/bin/python shortcoat.py sexton        # short coat, so the legs show
../v/bin/python repack.py sexton           # writes out/sexton.glb. Alone, this is the "moves only" build
```

Guns: `make.py gun_heavy 2048`, nothing after it.

Hand over with `../v/bin/python deliver.py sexton:2048 gun_heavy` (writes `models/`, shrinks the pictures to the size the game expects) and `./shipcrowd.sh cinderling` (writes `crowd/`). Both overwrite the shipped files, so keep the old ones if you are unsure.

Into the game: `.bin` to `game/models/`, `.png` to `game/textures/`; heroes and guns, all three files, to `game/models/`. Then run the game's `python3 tools/squeeze.py game/models/<name>.bin` (packs it smaller; safe twice), then `godot --headless --path game --import`.

**Tried from a clean folder:** yes, it worked, on December 29, 2026, in a new folder with its own fresh Python install.

- Full build of the cinderling with nothing kept: 2 min 42 s. Same body, same bones, and every pose identical to the shipped file. The paint is laid out differently in the picture each time (colors match to within 1%), so **always copy the `.bin` and its pictures together**.
- Full build of the Bellkeeper with nothing kept, then `shortcoat.py` and `repack.py`: about 2 min. `.glb` byte for byte the shipped one, color picture pixel for pixel. The normal picture too, once shrunk to 1024 by `deliver.py`.
- "Moves only" straight after `setup.sh`: sprout, ramhorn and the Sexton came out identical to the shipped files, 14 to 36 s each.
- Not tried from the clean folder: the other models, and most of the picture tools in section 10. `mon.sh` and `dh.sh` did work there and showed the rebuilt cinderling in the game.

## 4. How a model script is built

`<name>.py`: units are pixels of the art sheet, x = the character's left, y = back, z = up. `SCALE` turns them into meters.
- `parts`: `Part(name, shape, paint, bones, ...)`, shapes from `sdf.py` and `shapes.py`
- `PAINT`: one function per part, returns color, shine, metal, glow (0 to 1). Helpers in `paint.py`, `mats.py`, `crowdkit.py`
- `BONES`: name, parent, pivot. `TEX` picture size, `GLOSS` shine picture, `FAR` triangles of the far mesh

`<name>_moves.py`: `clips(rig)` returns the moves. `rig.py` has the rig, foot placing and springs. Clip names the game asks for:
- crowd: walk, run, sway, star, pull, bang, stomp, lunge, die, rise, stun (the mimic also hide)
- bosses: idle, walk, dance, rave, enter, slam, pour, roar, hurt, stun, die. The blow lands at 64% of slam and pour, 40% of roar
- heroes: run, walk, run_l, run_r, side_l, side_r, idle, hit, ring, boost, die, cheer, home

## 5. The `.bin` format

The file is gzip or brotli (gzip starts with `1f 8b`). Unpacked:

1. 4 bytes, little endian: length n of the header
2. n bytes of JSON: `name`, `bones` (names), `pivots`, `clips` (rows of name, first frame, frame count, loops, beats), `frames`, `meshes`, `height` in meters, `stride` and `run_stride` (ground covered in one pass of the walk or run clip, divided by the `tall` value in `monsters.json`), `anim`, and options like `boss`, `deep`, `dye`
3. the data. `meshes.near` and `meshes.far` are each `[vertex offset, vertex count, index offset, index count]`, offsets in bytes from the end of the header
   - a vertex is 10 float32: position xyz, normal xyz, u, v, `bone0 + 64 * bone1`, share of bone0
   - an index is an int32
   - `anim` is the offset of the poses: frames x bones x 12 float32, a finished 3 x 4 skin matrix each, row by row

Writers: `crowdbin.py` (`write`), `slim.py` (rounds and packs), `restride.py` (measures and writes the strides).
Reader: `game/view/model.gd` unpacks it and turns the poses into a float texture. `game/view/hall_view.gd` draws each kind as one MultiMesh and hands every monster two frames and a blend; the shader (`crowd.gdshader`, bosses `boss.gdshader`) bends the body. The far mesh is used beyond about 22 m. How far a monster has walked decides its step, through `stride x tall x size`. Bones whose name starts with `leg`, `shin` or `foot` keep walking while the rest dances, so keep those names. Heroes are ordinary GLB files read by `view/keeper.gd`.

## 6. Every model: sheet, size, latest scores

Scores are out of 10 from the fifth strict review, **before batch 20**, by a computer reviewer looking at footage of the game. Such scores have run about 2 too high against Michael's own (last: 5/10 for the whole game). A star means the model was reworked in batch 20 and nobody has scored it since.

| Model | Where | Art sheet | Looks | Movement |
|---|---|---|---|---|
| bellkeeper + gun_chain | hero 1 | 02, 03 | 6.4 | 5.7 |
| grinder + gun_rapid | hero 2 | none | 5.9 | 5.5 |
| cantor + gun_fan | hero 3 | none | 5.7 | 5.4 |
| sexton + gun_heavy | hero 4 | none | 5.1 | 5.4 |
| glazier + gun_lens | hero 5 | none | 6.2 | 5.5 |
| cinderling | hall 1 | 04 | 6.4 | 5.9 |
| censer * | hall 1 | 05 | 5.5 | 6.1 |
| ramhorn * | hall 1 | 06 | 6.5 | 4.6 |
| powderback | hall 1 | 07 | 5.7 | 6.2 |
| doorman * | hall 1 | 08 | 5.3 | 4.8 |
| raiser * | hall 1 | 09 | 5.6 | 5.4 |
| candlemaker | boss 1 | 11 | 6.3 | 5.8 |
| singer * | hall 2 | 17 | 5.0 | 5.3 |
| drip | hall 2 | none | 6.6 | 6.2 |
| organ | boss 2 | 18 | 7.0 | 6.2 |
| briar | hall 3 | 21 | 6.0 | 6.0 |
| sprout * | hall 3 | none | 6.3 | 5.7 |
| gardeners * and thin | boss 3 | 22, 23 | 6.0 | 5.2 |
| lancer * | hall 4 | 26 | 5.6 | 5.3 |
| rime | hall 4 | none | 6.3 | 6.3 |
| warden * | boss 4 | 27 | 6.2 | 5.1 |
| mimic | hall 5 | 34 | 6.9 | 5.9 |
| penny | hall 5 | none | 6.2 | 6.2 |
| paymaster | boss 5 | 35 | 6.7 | 6.6 |
| shade | hall 6 | 30 | 5.7 | 5.6 |
| hush * | hall 6 | none | 5.9 | 5.7 |
| silence * | boss 6 | 31 | 6.5 | 5.0 |
| mender * (healer) | all halls | none | 6.1 | 6.0 |
| plater * (shield) | all halls | none | 6.0 | 4.9 |
| smith * (hammer) | all halls | none | 6.4 | 5.8 |
| crankman * (gear) | all halls | none | 5.5 | 5.8 |
| ringer * (bell) | all halls | none | 5.2 | 5.9 |

"None" means designed here in the style of the sheets. The 41 sheets are on branch `art-sheets`, `art/sheets/`. Many monsters now go past their sheet on purpose (bolder color, bigger face) so they read on a phone.

## 7. What each batch changed

1 hero and gun. 2 hall 1 and the Candlemaker. 3 bosses 2 to 4. 4 last two bosses, new ram. 5 monsters for halls 2 to 5. 6 carriers, hall 6, Grinder. 7 last three heroes. 8 bigger dance, smaller files. 9 to 12 the weakest of each review, lighter far meshes. 13 feet stay on the floor, no hard cuts. 14 new colors in halls 2, 4, 6, readable attacks. 15 Silence, warden, a dance per kind. 16 five guns, springs in the coats, flinch, win. 17 shorter coats. 18 five carriers with five bodies, new organ crab. 19 bolder raiser, doorman, sprout, shade, six new walks. 20 sixteen of the lowest scores. Details: `MANIFEST.md`.

## 8. Known faults, and what I would do next, worst first

1. **Score batch 20 again**, from moving footage at 1206 x 2609, not stills. Trust Michael's eye over any computer score.
2. **Sexton.** Gray coat, gray stone and dark gun melt into the blue floor. Give him one light, warm coat color and keep the headstone the only gray thing.
3. **Cantor and Grinder** need the same: fewer small details, one big color area, a clear outline from behind and above.
4. **Hall 1 is still mostly tan wax.** Powderback, candlemaker's ogre body and miner share one tone. Push each to its own color.
5. **Attacks stop dead.** Most crowd lunges need overshoot and settle after the hit. The ram's snout still drops in his wind-up.
6. **Feet slide.** The game's own check (`tools/slidecheck.py`) lists penny 39%, rime 31, doorman 30, lancer 27, ramhorn 26, measured before batch 20. My tool (`slide.py`) says raiser is worst. Agree on one measure first.
7. **Small readability faults.** The game's badge covers the front healer's smile and the plater's boots. The smith's hammer hides its shaft at the hit. The plater's eyes sit low under the hood in the rush. Lancers far away are mostly lances. Hero soles flash pale blue.
8. **Weight.** Far meshes above their target: paymaster 6,441 triangles, warden 4,790, lancer 1,413.
9. **Not checked:** glowing cracks late in the fight on the Candlemaker, Paymaster and warden; some Paymaster frames in the game show the door without its eyes; the white death flash hides part of the warden's crown.
10. **Never tried on a phone.** Speed on Michael's iPhone 16 Pro is unknown.

`rise` and the bosses' `enter` go below the floor on purpose. `porter*` and `carrier.py` are older shared bodies, not in the game; some scripts still import them. No half-finished model is in `crowd/` or `models/`.

## 9. Rules from Michael

- Enemies walk in strict straight lines. No drifting left or right, no hopping.
- They walk normally first and dance only once the music kicks up.
- Healers have their own color and a health box.
- The gun shoots straight.
- It is for a phone, portrait. He called the hero low quality twice: the hero matters most.
- Nothing copied from the reference game into the game or the repo.

What worked: paint against the hall's light, one bold outline, one big readable face, two or three flat color areas.

## 10. Checking tools (run in `forge/`)

| Command | Shows |
|---|---|
| `./refresh.sh` | takes the newest game as the test copy (needs `gamepatch.py`) |
| `./mon.sh names`, `./sync.sh keepers` or `guns` | puts your models in the test copy |
| `./six.sh out` / `./six.sh out rush=1` | all six halls at phone size, `tmp/r4/` (make that folder first) |
| `./fights.sh`, `./runfilm.sh` | six boss fights; five heroes running |
| `./film.sh out from take args` | frames from the real game, options in `godot/film.gd` |
| `./moves_sheet.sh out clip names` | one move of several models side by side |
| `floor.py`, `slide.py`, `crowdjerk.py`, `swayall.py` names | feet through the floor; sliding; jerks; does everyone dance on one beat (keep above 0.9) |
| `python grid.py` / `cmp.py` | model beside its art sheet |

The other small `.sh` files are one-off picture helpers.
