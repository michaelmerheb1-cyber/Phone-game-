# Hordehall models

Made by the models thread. Source: branch `claude/project-thread-sdw6yk`, folder `tools/forge`. Michael judges what is finished; nothing here is.

## How to read this

- **Units:** meters, y up. Every model faces +z with its feet on 0, like the old ones. Turn the hero by PI to look up the hall.
- **Pictures:** `name.png` = paint, alpha is 1 minus glow. `name_n.png` = red and green are the surface direction, blue is gloss. Import both with mipmaps. Import `_n` as plain data, not as a normal map and not as sRGB (the shader reads it raw).
- **Moves** run at 30 pictures a second. A loop's last picture equals its first.
- **meters** is how far the ground passes in one loop. Play a walk or run at `ground speed / meters` loops a second and the feet do not slide.

## Batch 1: the hero and his gun

| File | What | Triangles | Pictures |
|---|---|---|---|
| `models/bellkeeper.glb` | the Bellkeeper, 2.0 tall, 31 bones | 32,878 | 2048 paint, 1024 detail |
| `models/gun_chain.glb` | chain gun with elbow guard, crank and ammo belt. Origin = middle of his forearm, points to +z | 17,598 | 1024, 1024 |
| `godot/figure.gdshader` | put in `view/`. For hero, guns and bosses | | |
| `godot/keeper.gd` | put in `view/`. Mixes the moves and drives the gun | | |

| Move | Seconds | Kind | Meters |
|---|---|---|---|
| walk | 0.80 | loop | 0.79 |
| run | 0.57 | loop | 2.32 |
| run_l, run_r | 0.57 | loop, leaning into a swerve | 2.28 |
| side_l, side_r | 0.50 | loop, side steps for the boss fight | 1.24 |
| idle | 2.20 | loop, gun up | |
| home | 5.00 | loop, gun down, for the title | |
| ring, hit | 0.70, 0.47 | once, use above the belt only | |
| die | 2.17 | once, stays down | |
| cheer | 1.20 | loop | |

`_l` is the player's left when he is seen from behind.

### Putting him in

```
var kp := Keeper.new()
add_child(kp)
kp.setup("bellkeeper", "gun_chain")     # reads res://models/
# every frame
kp.position = Vector3(sim.x, 0, 0)
kp.rotation.y = PI
kp.firing = shots_per_second            # spins barrels and crank
kp.tick(dt, ground_speed, steer)        # steer -1 left .. 1 right. ground_speed 0 = side steps and idle
kp.shot()                               # for each shot: recoil through gun, arm and chest
kp.hurt(); kp.ring(); kp.fall(); kp.stand(); kp.cheer(true); kp.home(true)
```

- **The slow start of a run:** pass a small `ground_speed` (about 1 to 2.5) and he walks, then it turns into the run by itself.
- **Muzzle flash:** draw it at `kp.muzzle()`. The game draws one flash at a fixed place, which now lands on his helmet.
- **Hit flash and coat color:** `hit` and `coat` on `kp.body_mat` and `kp.gun_mat`.
- Tested in a copy of the overhaul branch at 780 x 1688. The change to `hall_view.gd` was: hide the old hero, gun and gear, then the lines above in `_draw_hero`.
- **Cost:** one draw each for hero and gun. If memory is tight on the phone, the 2048 paint can be imported at 1024.

## Batch 2: the first hall's six monsters and the Candlemaker

In `crowd/`. Same file kind and names as the old ones: `name.bin` goes to `game/models/`, `name.png` and `name_far.png` to `game/textures/`. They drop in with no other change, but do the four small things below.

| Model | Tall | Triangles near / far | Ground per walk loop, in body heights |
|---|---|---|---|
| cinderling | 1.24 | 1,638 / 300 | 0.66 |
| censer | 2.4 | 4,902 / 607 | 0.50 |
| ramhorn | 1.8 | 5,033 / 727 | 0.72 (`run` 0.72) |
| powderback | 3.4 | 6,014 / 826 | 0.52 |
| doorman | 1.8 | 4,863 / 665 | 0.60 |
| raiser | 2.6 | 7,398 / 795 | 0.50 |
| candlemaker | 6.71, as before | 14,930 / 2,301 | 0.46 |

**Monster moves:** `walk` (no hop, the body dips about a hundredth of its height), dances `pull`, `sway`, `star` in the same beats as before, two new dances `bang` (2 beats) and `stomp` (4 beats), `lunge`, `die`, `rise`, `stun`. The ram also has `run` for its charge. Every dance keeps the feet under the body, so the blend from walk to dance that is already in the game stays clean.

**Boss moves:** `idle` (4 beats), `walk` (4), `dance` (4), `rave` (4, both arms up, for the last third of its health), `enter` (once, about 3 s: head down, wakes, two stamps, roar), `slam`, `pour` (hits land at 0.64), `roar` (call at 0.40), `hurt` (once), `stun` (2 beats), `die` (once, about 2.4 s: knees, then falls forward). Every other boss will have the same names and timings.

**Four small things in `hall_view.gd`:**
1. **Stride:** each file says its own: `float(c.model.head.get("stride", STRIDE)) * tall` in place of `STRIDE * tall`. Without it the feet slide.
2. **Dark paint:** the light is already in the paint. Use `model.head.get("deep", old value)` for `deep`, monsters and boss. Without it the ram turns nearly black.
3. **`godot/crowd.gdshader`:** a softer orange on glowing parts and firelight along top edges. Replaces `view/crowd.gdshader`.
4. **Boss moves melt into each other:** in `Actor.pose`, keep the last frame when the move changes and send it as the first frame with the blend rising over 0.17 s. The lines are in the branch, `tools/forge/gamepatch.py`.

Seen in a copy of the game at 780 x 1688, standing pictures only. Speed on his phone is not measured.

## Batch 3: bosses for halls 2, 3 and 4

In `crowd/`, already named so the game picks them up: `h.boss` for the bosses, the monster id for the thin gardener. Same moves, beats and hit times as the Candlemaker.

| File | Hall | Tall | Triangles near / far | Ground per walk loop |
|---|---|---|---|---|
| organ | 2 | 5.8, about 5 wide | 17,539 / 2,360 | 0.24 |
| gardeners (the big one) | 3 | 6.1 | 16,652 / 2,100 | 0.42 |
| thin (his brother, monster id `thin`) | 3 | 7.6 | 15,795 / 1,184 | 0.46 |
| warden | 4 | 6.9 | 17,036 / 2,059 | 0.44 |
| candlemaker, again | 1 | 6.71 | 14,930 / 2,301 | 0.46 |

**To do in the game:**
1. **Shine on metal, wax and ice.** New files `name_gloss.png` go to `game/textures/` and `godot/boss.gdshader` to `game/view/`. Import `_gloss` as plain data with mipmaps. In `Actor.setup`: if `res://textures/<name>_gloss.png` exists, use `boss.gdshader` instead of `crowd.gdshader` and set its `detail` to that picture. Everything else about the two shaders is the same. The lines are in the branch, `tools/forge/gamepatch.py`.
2. **The thin gardener waters its brother.** It has its own looping move, `mend` (4 beats). In the crowd drawing, right after `if into >= 1.0: id = move`: when the model has `mend` and is not stunned, rising or dying, use `mend` and set `into` to 0.
3. **It stands hidden.** It is spawned at x 2.4, behind the big one, who is 5 wide. Please move the big one to about x -1.6 and the thin one to about x 3.4 at z -12.5, so both are in sight and he can choose. Its health bar height comes from `tall` 3.2, but the model is now nearly as tall as its brother.

Seen in a copy of the game through the start of each fight, several seconds each, as pictures one second apart. Later attacks, the deaths and phone speed are not checked in the game.

## Batch 4: last two bosses, a new ram, the hero again, and a bug in the deaths

| File | Tall | Triangles near / far | Ground per walk loop |
|---|---|---|---|
| silence (hall 6) | 7.6 | 17,156 / 2,500 | 0.36, it glides |
| paymaster (hall 5) | 6.2 | 18,214 / 1,975 | 0.40 |
| ramhorn, rebuilt | 1.8 | 5,547 / 586 | 0.72, `run` 0.72 |
| `models/bellkeeper.*`, `models/gun_chain.*` | 2.0 | 32,210 and 17,598 | same moves, bones and names as before |

**Bug: no boss death has ever been seen in the game.** In `_draw_boss`, the branch for `_boss_t >= 0.0` never moves `boss._mix` on, so the blend stays on the last frame of the move before and the boss just sinks. Fix, both lines are in `tools/forge/gamepatch.py`:
1. `boss._mix = minf(1.0, boss._mix + dt * 6.0)` before `boss.pose("die", ...)`, and `_boss_t / 2.2` in place of `/ 1.6`.
2. Do not squash, tilt or sink him while he falls: `Transform3D(Basis.from_scale(Vector3.ONE * BIG), Vector3(_boss_x, -maxf(0.0, _boss_t - 1.9) * 4.0, -15.0))`. He hits the floor at about 1.65 s, just when your burst goes off.

With this, all six deaths play in my copy: the Candlemaker drops his ladle and falls on his face, the organ's pipes topple, the Paymaster's door swings open on the gold, the Silence empties to a heap. Seen as ten pictures a second.

**Also:**
- `godot/boss.gdshader` is new: black insides stay black, so the Silence's hood and robe read as empty.
- `godot/crowd.gdshader` has one more setting, `dye` (0 by default), for the carriers that come next: `mat.set_shader_parameter("dye", float(model.head.get("dye", 0.0)))` in `Crowd._one`.
- `deep` in the file's header must be read (you do this already). Ram 0.62, Silence 0.5.
- **For the small crowd monsters of halls 2 to 6, coming next as `drip`, `sprout`, `rime`, `penny`, `hush`:** `_make_crowds` gives room for 40 to everything but `cinderling`. They will need as much room as the cinderling and its nearer `split`.

## Batch 5: monsters for halls 2 to 5, and far models that were broken

**Replace every file in `crowd/` again.** The far model of most monsters (censer, ram, powder ogre, door bearer, miner, and some bosses) was speckled junk from about 22 m on. All are new. Far triangles are higher now: 1,100 to 2,200 for the specials, 300 to 660 for the small ones.

| File (named like the monster id, picked up by itself) | Hall | Tall | Triangles near / far | Ground per walk loop |
|---|---|---|---|---|
| singer | 2 | 2.0 | 5,109 / 1,080 | 0.50 |
| drip | 2, small | 1.24 | 1,621 / 387 | 0.50 |
| briar | 3 | 2.0 | 5,398 / 1,397 | 0.52 |
| sprout | 3, small | 1.24 | 1,727 / 664 | 0.56 |
| lancer | 4 | 2.0 | 5,258 / 1,643 | 0.72, has `run` |
| rime | 4, small | 1.24 | 1,388 / 591 | 0.62 |
| mimic | 5 | 1.8 | 5,260 / 1,444 | 0.50, has `run` and `hide` |
| penny | 5, small | 1.24 | 1,195 / 472 | 0.60, has `run` |

Each has its own attack and its own death: the drip bursts into a puddle, the sprout wilts, the rime shatters, the penny spins and settles flat, the briar's pot drops, the singer crumples, the lancer falls to his knees, the mimic slams shut.

**To do in the game:**
1. **Room for the small ones:** in `_make_crowds`, give every monster with `part` "crowd" or "helper" the cinderling's count and its nearer `split`, or only 40 will be drawn.
2. **Mimic:** play `hide` (4 beats, shut, peeps out once) while `ms == S_HIDE`. Now it shows a frozen walk.
3. The carriers come next, each with its own body and its own big thing to carry, named like their ids, so no tint is needed.
4. **Memory on the phone:** a 1024 picture takes about 5.5 MB there, a 2048 one 22 MB. `_make_crowds` loads every monster of all six halls at the start. Please load a monster or boss when its hall opens and let go of the last hall's.

## Batch 6: five carriers, hall 6, the first hall again, and the Grinder

**Carriers** (`crowd/`, named by monster id, drawn in their own colors with no tint, so nothing to change):

| File | He carries | Tall with it | Triangles near / far |
|---|---|---|---|
| mender | a huge glowing heart, held up. It beats, and bursts when he dies | 2.9 | 5,045 / 1,500 |
| plater | a tower shield | 2.0 | 5,447 / 1,500 |
| smith | a hammer, hot on one side | 2.5 | 4,438 / 1,500 |
| crankman | a turning gear | 3.0 | 4,791 / 1,500 |
| ringer | a swinging bell | 2.8 | 5,075 / 1,500 |

Ground per walk loop 0.50. In my copy the healer is known by his heart 30 m away, without the sign. The sign box covers carriers walking right behind; a smaller box, or one that fades beyond 20 m, would show more of them.

**Hall 6:** shade 2.0 tall, 4,650 / 1,099, 0.62, has `run`. hush 1.24 tall, 1,622 / 456, 0.42. The shade's dash only jumps: play `run` for about 0.3 s when it dashes.

**First hall, second pass:** censer 5,856 / 1,636 (0.50), raiser 8,100 / 2,400 (0.50), powderback 6,196 / 2,300 (0.52), doorman 5,025 / 1,999 (0.60), cinderling 1,714 / 300 (0.66). Each now has its own attack and its own death. `deep` in the header is used again (censer 0.40, powderback 0.42, doorman 0.28), so keep reading it.

**The Grinder** (`models/`, same bones and moves as the Bellkeeper): `grinder.glb/.png/_n.png` 28,451 triangles, `gun_rapid.glb/.png/_n.png` 13,085. To let a keeper wear his own body, in `hall_view.gd`:

```
	gun_size = 1.22 + 0.06 * minf(8.0, all) + 0.12 * sim.evolved.size()
	if want != gun_kind: set_gun(want)


var _body := "bellkeeper"


## Every keeper who has a body of his own wears it: res://models/<keeper id>.glb
func _dress(id: String) -> void:
	var b := id if ResourceLoader.exists("res://models/%s.glb" % id) else "bellkeeper"
	if b == _body: return
	_body = b
	hero.queue_free()
	hero = Keeper.new()
	add_child(hero)
	hero.setup(b, "gun_" + gun_kind)


func set_gun(k: String) -> void:
	gun_kind = k
	hero.arm("gun_" + k)


const BUILD := {"glazier": Vector3(0.84, 1.10, 0.86), "sexton": Vector3(1.13, 0.93, 1.10), "cantor": Vector3(0.96, 1.06, 0.96)}      ## not everyone is built like the Bellkeeper


var _barrel := Vector3(0, 1.3, -1.4)
```

and call `_dress(sim.keeper)` where the hero is drawn. A keeper with his own body gets `coat` = `Color(1, 1, 1, 0)`. The Cantor, the Sexton and the Glazier come next under their ids, with `gun_fan`, `gun_heavy` and `gun_lens`.

Checked as pictures and frame strips, not at full speed.
`BUILD` stretches keepers who still wear the Bellkeeper's body. A keeper with his own body should not be stretched.

## Batch 7: the last three keepers, smoother moves for all five, reworked bosses

**Take these again, all of them:** `crowd/*`, `models/*`, `godot/keeper.gd`.

**The hero's feet flipped over for one picture on every running step.** Measured: his shin turned 180 degrees between two pictures, for each foot in each stride, and in the death. That is gone. All five keepers' moves now have 60 pictures a second, and `keeper.gd` must be the new one, because it reads them at 60.

New in `keeper.gd`:
- It measures how fast he really moves sideways and steps faster to match, so his feet slide less in a swerve and in the boss fight. Nothing to call; it reads its own place.
- In my measure the sharpest foot jump in the run fell from about 3,000 to about 150 (meters a second, each second). A fast swipe of 13 m a second is still quicker than any feet, so he slides there.

**Quick strikes of monsters and bosses** have 2.5 times the pictures, so arms shrink far less in the middle of a blow (a few of the fastest still turn 80 to 110 degrees between two pictures). No change needed. Not yet filmed in the game with the new files: the hit, the bell ring and the death of the hero.

| Keeper | Body | Triangles | Gun | Triangles |
|---|---|---|---|---|
| Cantor | `cantor.*` | 22,355 | `gun_fan.*`, three horns | 12,379 |
| Sexton | `sexton.*` | 24,470 | `gun_heavy.*` | 12,938 |
| Glazier | `glazier.*` | 22,292 | `gun_lens.*` | 12,956 |

All `_n` pictures of bodies are 1024 now, for memory. `tower.gd` still stretches keepers with `BUILD`: leave that out for a keeper with his own body, as `hall_view.gd` already does.

**Reworked after your notes:** warden (tall crown, clear neck, fists), organ (hard shell claws, clean copper), Paymaster (real separate coins), mimic (closed lid and hinges on the back, no gaps), lancer (thicker, frost glows a little so he shows in the blue hall), ram (dark layered iron). Header `deep` changed: ram 0.30, lancer 0.12.

The shade is redone in batch 8.

## Batch 8: a bigger dance, and a new shade

**Take these again:** `crowd/` files of cinderling, censer, raiser, powderback, singer, drip, briar, sprout, thin, rime, penny, mimic, hush, shade. Same names, same clips, same beats, no code change needed.

- **Dance:** both arms go up clear of the head, and the whole body leans with the crowd. In a dance the arms are 1.1 to 1.7 times their size, so they show from far. The feet stay in the lane. `star` no longer leaves the floor by more than about a twentieth of its height, because he dislikes hopping.
- **Suggestion:** `DANCES` in `hall_view.gd` plays `star` every other time. `sway` is the one that looks like his clips, so I would play `sway` every other time instead.
- **Coal monster:** red hot fists. They are what you see from 15 to 25 m.
- **Shade:** new body, one lock of flowing smoke with pale glowing edges, 5,152 / 1,099 triangles. The bronze mask is the only orange on it. Hush has brighter hands.
- **Hero:** the hit, the bell ring and the death were filmed in a copy of the game at 30 pictures a second. No jumps seen.

`godot/dancehall.gd` fills a hall with any monsters, dancing, seen from the game's camera. `pictures/The new dance.gif` shows it.

## Batch 8b: smaller files, and the shade as smoke

**Take all of `crowd/*.bin` again, and `shade.*`.** Same names, same format, no code change.

- **Size:** the 28 crowd files are 7.6 MB instead of 11.5 MB as packed here. Numbers are rounded to half a millimeter. Checked in a copy of the game: no difference seen. With `squeeze.py` on top I measured about 34 to 40 percent less on four of them.
- **More to save, your settings:** the normal pictures (`cantor_n`, `sexton_n`, `glazier_n`, `gun_*_n`) can go to a size limit of 512, because a keeper is about 250 pixels tall on the phone. The boss `_far` pictures can go to 128, because a boss is never far away.
- **Shade:** soft black smoke now, no shine. Only the bronze mask is bright, and it shows from far.
- **The page limit:** new models from here on replace old files at the same size or smaller.

## Batch 9: the five weakest of a strict review, seen from the game's camera

**Take again:** `crowd/` files of ramhorn, raiser, lancer, paymaster, hush, ringer. Same names, same clips.

| Model | What was wrong | Now | Triangles |
|---|---|---|---|
| Stone ram | a black lump | lighter stone, a real spiral horn, big angry eyes. `deep` is 0 | 6,080 / 1,999 |
| Candle miner | grey-brown mush | white beard, five lit candles, thick staff with a big green flame | 6,640 / 1,860 |
| Paymaster | all orange, no face | dark iron box, red copper door with eyes and a lit keyhole, gold arms that bend | 17,670 / 5,710 |
| Hush | dark specks | lighter violet robe, bone white bandage | 1,622 / 456 |
| Ice lancer | washed out, looked like Rime | deep blue armor, a flame on the helm, bright spear | 5,310 / 1,899 |

The bell carrier wears white now, because yellow and orange looked the same in warm light. If the game draws its own `BUILD` or tint on any of these, leave it out.

Not looked at in play: the ram's charge with the bigger horn. The ram's stone looks lilac in the purple hall.

## Batch 10: the next five weakest, the ram's head, and far models at half the triangles

**Take again:** all of `crowd/` except organ, gardeners, thin, warden, paymaster. Same names, same clips, no code change needed.

**Far models.** They now have their own simple mesh and their own 256 picture, so they are no longer stuck at 1,500 to 2,300 triangles:

| | before | now |
|---|---|---|
| powderback | 2,300 | 822 |
| mimic | 2,230 | 838 |
| ramhorn, doorman | 1,999 | 832, 835 |
| lancer | 1,899 | 791 |
| raiser | 1,860 | 813 |
| censer | 1,636 | 816 |
| carriers | 1,500 | 810 to 822 |
| singer, briar | 1,126, 1,397 | 579, 634 |
| shade | 1,099 | 848 |

- **Suggestion:** `c.split = -22.0` for the big ones in `hall_view.gd` can be `-18.0`. At 14.5 m I could see the difference, so not closer than that. I did not measure the speed on a phone.
- The far pictures are 256 now, so the download shrinks too. **If an old import setting limits them to less than 256, take that limit off,** or the faces go.

**Reworked:**
- **Mimic:** a biting chest with teeth, green eyes and a tongue. 6,111 near.
- **Doorman:** scowling eyes in the slot and a glowing grin in the boards. 5,029.
- **The Silence:** cold eyes in the hood, pale faces inside the robe, one closed hem. 17,200.
- **Candlemaker:** black iron, leather apron, brass bands, an angry lid and iron teeth in the furnace. 14,920.
- **Singer:** bone white with a wine robe, so she no longer melts into the green hall. 5,106.
- **Stone ram:** two big horns out to the sides, head lower and lighter, back darker. 5,676.
- **Penny:** pale gold rims, so the coins part from the floor and the mimics.

These add things the art sheets don't have: the mimic's teeth, eyes and tongue, the door's grin, the Silence's faces, the ram's side horns, the singer's wine robe.

## Batch 11: five more, each with its own expression

**Take again:** `crowd/` files of shade, censer, lancer, briar, ramhorn. Same names, same clips, no code change.

- **Shade:** the bronze mask is a real face with cold slanted eyes. Pale arms and claws. 5,152 / 848 triangles.
- **Ice lancer:** a stocky guard instead of a thin one. Bigger helmet and shoulders, short thick legs, pale chest. 5,310 / 802.
- **Wax monk (censer):** hollow hood with one small candle flame where a face would be, a bigger lantern, ivory wax. 5,866 / 823.
- **Flower (briar):** a sly, sleepy face with two fangs. Magenta petals with pale edges. 4,992 / 633.
- **Stone ram:** pale face and horns on a dark blue-black shell, head higher. 5,676 / 832.

All attacks and deaths of the crowd were looked at, ten pictures each. The death of the ram puts its lower horn into the floor.

### Copies closest to the art sheets: `crowd_closer/`

These models go past the sheets now. The versions closest to the sheets are in `crowd_closer/`, with the same file names and clips. To bring one back, copy its files over the ones in `crowd/`: censer, briar, shade, lancer, ramhorn, mimic, doorman, singer, candlemaker, silence, paymaster.

## Batch 12: the last five of the list, the candle ogre, and no more boots through coats

**Take again:** `crowd/` files of gardeners, drip, smith, crankman, powderback, ramhorn; `models/` files of all five keepers (four only have a new `.glb`, the Cantor has new pictures too). No code change.

- **Hero and the other keepers:** measured in the runs and side steps, a boot came straight through the coat, up to a tenth of his height. It no longer does. The heel kick is a little lower, and the coat swings out of the boot's way.
- **Cantor:** seven polished organ pipes, tallest in the middle, on a plain coat. 18,558 triangles instead of 22,355.
- **Big gardener:** slate coat with pale edges, real shears with bolts, gray moss brows over pale eyes. 16,634 / 3,534.
- **Drip:** white foam head, coral bell, startled eyes. 1,621 / 292.
- **Hammer carrier:** a square sledge hammer. 4,438 / 820. **Gear carrier:** a thick brass gear with 7 big teeth. 4,759 / 820.
- **Candle ogre:** green apron, gray barrels with lit fuses, a dopey face. 6,192 / 840.
- **Ram's death:** it rests on horn and shoulder. The lowest point was 25 percent of its height under the floor, now 2.

All of the crowd was also looked at in the light of the last stretch of all six halls.

**Copies closest to the sheets:** gardeners and powderback are added to `crowd_closer/`, the Cantor is in `models_closer/`.

## Batch 13: movement. Feet that stay on the floor, no more hard cuts

**Take again:** the `.bin` files of all 21 crowd monsters and carriers, and the Paymaster. No pictures changed.
**One code change, please:** run `python3 godot/smoothpatch.py game/view/hall_view.gd` (it changes only `hall_view.gd`, says "patched" when all fits, and was tested against the 14:49 and 15:02 versions). What it does:

1. **Step length follows body size.** The walk used the kind's height but not `_size(i)`, so small ones (1.34) and brutes (1.5) slid over the floor. Running uses the file's own `run_stride`.
2. **Every change of move blends** over 0.13 seconds (0.20 into a dance), from the pose the monster really was in. Before, walk to attack, stunned to walk and rising to walk were cuts of 20 to 95 percent of a body height in one picture. Now 0.
3. **A dying monster falls in its own size, out of its own pose.** Before, all were drawn at size 1.0 the moment they died, so small ones shrank and brutes too.

Measured over 12 seconds of play in each hall, 60 pictures a second (`godot/motion.py` reads a recording):

| Planted feet slide, percent of ground walked | before | now |
|---|---|---|
| coal imp | 40 | 13 |
| ice rime | 42 | 10 |
| coin | 34 | 11 |
| bud sprout | 32 | 11 |
| hush | 38 | 14 |
| stone ram | 25 | 6 |

Also in the files: coin, mimic, ram and lancer run in long bounds instead of 5 to 9 leg cycles a second; flipping arms in the deaths of the carriers and the ogre, the monk's lamp when he rises, the Paymaster's dial and the shade's tail are smooth.

Still sliding 35 to 40 percent, hidden by robe or bell: healer, hammer, gear and bell carriers, drip. Hall 1 shows more slide while shots push monsters back.

Cost: one small lookup per monster per picture. Not timed on a phone.

## Batch 14: halls 2, 4 and 6 in new colors, carriers that walk, attacks you can read

**Take again:** `crowd/` files of rime, lancer, drip, singer, shade, hush, doorman, mender, plater, smith, crankman, ringer, cinderling, censer, and the bosses organ, candlemaker, warden. No code change.

- **Healer and the other carriers:** robe 21 percent shorter so both boots show, steps of 1.35 m instead of 0.95. Planted feet slide 0 to 13 percent in play (healer 6 to 13; was 53 to 58 before Batch 13). Load goes behind the head, holds, then hits. 4,376 to 5,385 triangles, all fewer than before.
- **Organ crab:** claws stretch up beside the pipes, hang, crash down and the shell bounces. The sweep leaves the body's outline. In death it drops and tips over, pipes late.
- **Candlemaker's sweep** and **ice warden's slam** have a held wind-up, a hit and a recovery. The warden topples like a statue. Hit times did not move.
- **Coal imp:** marching walk, held wind-up, falls to a heap with the flame last. **Wax monk:** procession walk, the lamp swings round in a wide arc.
- **Ice imp:** near-black body, four big shards, gleeful amber grin. 1,298 / 288. **Ice lancer:** dark armor, silver plates, crimson tabard. 5,310 / 798.
- **Drip:** glossy deep blue drop with real feet. 1,621 / 292. **Singer:** bigger head, wide glowing mouth, a swoon for a death. 5,153 / 596.
- **Shade:** one thick violet-gray plume with an ember inside, big hands. 5,152 / 845. **Hush:** leans and swings its arms; finger to the lips, a spin, an empty cloak. 1,622 / 370. Its death would read better at 0.6 seconds than 0.42, if that is easy.
- **Door bearer:** the door rocks on each step and rebounds when it lands.

Known: hands and hems of the singer and the warden dip a little under the floor in one move; the coal imp still shows 30 percent slide in hall 1, where shots push it back.

**Copies closest to the sheets:** drip, hush, rime and the five carriers are added to `crowd_closer/`.

## Batch 15: Silence and warden, door bearer, coin, and a dance of its own for each kind

**Take again:** `crowd/` files of silence, warden (with `_gloss.png`), doorman, penny, powderback, and the `.bin` of singer, drip, briar, sprout, lancer, rime, mimic, hush, shade, raiser, ramhorn, mender, plater, smith, crankman, ringer. No code change. The drip's colors did not change.

- **The Silence:** pale hands, cold eyes and a mask edge that stays, the robe full of glowing sad faces. 16,698 / 2,500.
- **Ice warden:** dark skirt with an icy hem, solid legs in big frosted boots, bright brass keys. 17,144 / 4,314.
- **Door bearer:** a tired brute looking over a narrow arched door. 4,854 / 825. **Coin:** pale gold with dark rim, gloves and boots; limbs draw in one by one when it dies. 1,483 / 410.
- **Candle ogre's death:** barrels tumble and land, one pops, he sits down hard and falls back.
- **`sway` is different for each kind,** all on the same beat and leaning to the same side at the same time (`swaytest.py`: every kind matches the coal imp at +0.9 or better). Feet stay in place, arms stay high.

**Correction to Batch 14:** the coal imp's 30 percent slide in hall 1 was my measuring, not the imp. At that hall's slow walk the foot swinging past was counted too. Its planted feet slide 6 percent, so no stagger step is needed.

**Copies closest to the sheets:** penny and warden are added to `crowd_closer/`.

## Batch 16: the five heroes and their guns

**Take again:** `models/` all five `gun_*.glb` with their pictures, all five keeper `.glb` (pictures did not change), `godot/keeper.gd`, and `crowd/` `.bin` of briar, mimic and ramhorn.

**Two lines for the game** (`hall_view.gd`):
- `elif sim.phase == "won": hero.cheer(true)` becomes `elif sim.phase == "won": hero.win()`. May be called every picture. `cheer(true)` still works for the tower, where he already faces the player.
- `hero.boost()` once in `_events` at `"evolve"`, and at the biggest runes if you like. He crouches, leaps 34 cm and punches the air. It does nothing while a hit is playing.

`keeper.gd` is your newest one with every line of yours kept (AIM, `_straight`, the chest lean, the muzzle from the bones); `figure.gdshader` is yours unchanged. `tests/straight.gd` with it: all straight, 0.0 cm, five heroes.

- **Guns:** each is now the boldest thing on its hero from behind. Blued steel and a brass flare (chain), pale steel with a red drum (rapid), three bright horns (fan), black iron with a white and gold band (heavy), dark frame with yellow lenses (lens). 12,067 to 16,146 triangles, pictures 1024. Bones, grip and muzzle in the same places.
- **Cloth and pack:** the hem of the coat, the bell and its clapper, the pipes and so on are springs now. They come late when he side steps and swing on when he stops.
- **Hit:** knees give, back folds, shoulders and head go down, the coat flies out and the bell kicks up. The gun arm stays on its line.
- **Bell:** a dip first, then the bell tips up behind him. **Big pick-up** and **win** are new. In the win he leaps round to face the player, gun straight up, and pumps his fist.
- **Dances:** the briar really leans (upper half 34 percent of its height, was 3), the mimic pulls to the same side as the rest, and the ram has its own pull and stomp and an unmirrored star. `swayall.py` compares all five dances of all 21 kinds with the coal imp: 0.87 or better everywhere.

**Older guns:** `models_closer/`. Picture: `pictures/batch16.png`.

## Batch 17: heroes whose legs show when they run

**Take again:** all five keeper `.glb` in `models/`. No picture and no code changed since Batch 16. (Needs Batch 16's `keeper.gd`.)

- The coat ends high over the legs at the back, with a narrow split tail between them that still swings. Boots, shins and the sole in the heel kick show in every step from the game's camera.
- The Bellkeeper's bell is a quarter smaller and flatter, it used to cover both legs.
- The heel kick is back to its full height. `tests/straight.gd`: all straight, five heroes.
- The long coats are kept in `models_closer/<name>_longcoat.glb`. Picture: `pictures/batch17.png`.

## Batch 18: five carriers with five bodies, a new organ crab, nothing under the floor

**Take again:** everything in `crowd/` (27 `.bin`, and the pictures of mender, plater, smith, crankman, ringer, organ with `_gloss`, hush, singer; all `_far.png`). No code change. Clip names, lengths and hit times are the same.

- **Healer:** a small round herb gnome hugging a big red heart. It throws the heart up in the dances and slams it down to hit. **Shield:** a low turtle peeking over a tall sun shield. **Hammer:** broad, bearded, bare forearms, leather apron. **Gear:** barrel body, goggles, one big brass arm, the gear turning on its back. **Bell:** tall, thin and bent under a yoke, the bell swinging late. Each has its own walk, attack and death. 5,018 to 5,466 triangles near, 839 to 916 far.
- **Heights** changed a little: mender 2.27, smith 2.45, crankman 2.58, plater 2.01 m. The badge sits in front of the lower body as before.
- **Organ crab:** a turquoise crab with slit yellow eyes, a piano-key grin and two raised claws, carrying the organ. Six legs step in threes, pipes lag, claws snap. In death one side gives way and the pipes drop one by one. 16,908 / 4,185. **It is wider now:** please check the width that shots hit.
- **Hush:** torn hem, thick pale scarf, bent hood. `hall_view.gd` tints it `Color(0.22, 0.17, 0.42, 0.8)`; an alpha near 0.35 would let the pale scarf and hands show. **Singer:** longer steps and a real scream for an attack.
- **Deaths fixed:** rime (no hanging shards), briar, mimic (stays shut), doorman, powderback. **Hits:** raiser, sprout and penny keep their faces visible.
- **Floor:** no hand, hem, key or weapon dips under the floor any more, in any clip but `rise` and the bosses' `enter` (`floor.py`).
- **Far models:** a part never loses half of itself now (the far bell did).

**Older organ:** `crowd_closer/`. Picture: `pictures/batch18.png`.

## Batch 19: four monsters in bolder colors, three bosses, six new walks

**Take again:** in `crowd/`: raiser, doorman, sprout, shade, paymaster, candlemaker, gardeners, thin, lancer, censer, ramhorn, cinderling, powderback, briar, ringer (`.bin` and pictures). Clip names, lengths and hit times are the same.

**Looks**
- **Candle miner:** mustard coat, gray beard, blue eyes, green flame. **Door bearer:** crimson door with gold trim, bigger tired face. **Sprout:** pink bud with sly eyes and fangs, bright leaves. **Shade:** near-black violet smoke with glowing claws and a larger gold mask.

**Bosses**
- **Paymaster:** red dial and gold trim. In death the door bursts open, coins flood out in a heap, he sits down hard, his lamps go out and the door falls last. The arm stays clear of the open door. Far version is 13 percent heavier (6,441 triangles).
- **Candlemaker:** shoulders and ladle swing late, the belly sinks with each step, the head stays on the player.
- **Gardeners:** heavier walk and slam. The thin one is crimson, violet and gold and always moves.
- **For the game:** the thin gardener appears with 3 percent of the boss's health (`_mate` in `sim.gd`) and dies almost at once, so players see one gardener, not two. Suggested: let him walk in with the boss, give him 12 to 15 percent, and bring him back after 8 seconds.

**Movement**
- New walks for lancer (parade march), censer (procession, wide lamp), ramhorn, cinderling, powderback and briar; attacks with a held wind-up, a fast hit and a settle. Planted feet in play: cinderling 8 to 15 percent (was 15 to 29), censer 6 to 11 (was 16 to 23), ramhorn 5, lancer 6 to 11, briar 4.

**Older versions:** raiser, sprout and thin are added to `crowd_closer/`. Picture: `pictures/batch19.png`.

## Batch 20: the lowest scores of the fifth review

**Take again:** in `crowd/`: doorman, censer, ramhorn, raiser, lancer, sprout, singer, ringer, crankman, hush, plater, mender, smith, warden, silence, gardeners (`.bin` and pictures). No code change; clip names, lengths and hit times are the same.

- **Hall 1:** door bearer with a door up to his chin and a red shirt; wax monk with a wider, brighter lamp and violet robe; stone ram walks with chest and snout up (its `run_stride` was wrong, 0.24, now 1.27); miner's staff no longer goes through him.
- **Hall 2:** drowned singer with a big teal face, dark hair and a glowing mouth; the healer's face shows above the heart.
- **Hall 3:** orange sprout; the shield carrier steps under a tapered shield.
- **Hall 4:** ice lancer with a red cloak; the smith holds his hammer with both hands.
- **Hall 5:** teal gear. **Hall 6:** bell carrier in navy with a 40 percent bigger bell in front; hush with a wide cyan scarf.
- **Bosses:** the warden breaks into chunks of ice when he dies (17,612 / 4,790 triangles, 24 bones). The Silence leans and dips as it walks, cloth trails. The gardener's shears snap shut at the hit, the second pair a moment later.

Seen in stills in a test copy of the game, not yet scored by a fresh reviewer. Picture: `pictures/batch20.png`.
