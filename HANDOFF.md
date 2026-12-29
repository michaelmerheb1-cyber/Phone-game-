# Hordehall handoff

For an agent who knows nothing about this project. December 29, 2026. Work on branch **`overhaul`**. `main` is old.

**In one line:** a 3D corridor roguelike for phones, held upright, one thumb. You walk forward and shoot by yourself, steer left and right, walk through one of two banners to get stronger, and fight a boss at the end of each of six halls. It runs in a phone browser. There is no store build yet.

**Your job:** audit it first (section 7), tell Michael what works and what doesn't, then finish it (section 8).

---

## 1. What Michael wants, in his words

Quotes are his, some shortened.

He has not seen most of what was built since his last notes. His last score was **5 out of 10** for the version of December 29, 4 AM. He wants a 10.

**How it plays**
- "They should be moving in strict lines. They shouldn't be shifting left or right, the enemies. They move straight."
- "They should only start dancing after the music kicks up in the game. So they should be moving normally, and then they dance whenever the music starts kicking up and it gets more heated."
- "It starts off slow in the beginning, and every time they start fresh, if they start a new run."
- "The fire rate's slower in the beginning, there's less guys, and you have more time to shoot them."
- "You start off weak and it's slow, and then you have to like tank the damage, and there should be like these guys that are healers", in another color, "and they have like little health boxes on them, and then when you kill them" it gives "a little bit of health back, and it increases your overall health". "And then maybe you can get like armor."
- "All of these things are randomly shuffled", and "you can like exile some of them or something, and that those won't show up anymore".
- "You should have more time to where like you can see what's offered in front of you, so you can actually read it." And "you shouldn't pick until you actually go through the actual colored banner thing."
- "The gun doesn't shoot straight or whatever. It shoots off to the side a little bit. It's weird."
- "It should show you on the left side how far up you are until the next boss", in meters. "There should be like a little moment before the boss that it gets really intense for a certain amount of distance, like meters. And then the boss comes out, and then you're fixed in like an area where you can only go left and right, and you don't go forward anymore."
- "There should be many bosses down the road all the way to the end as it gets harder and progresses."
- What makes this kind of game special to him: the enemies "do this little dance once you get farther along, and there's really good music", damage styles, scaling, and "if you keep doing spread, you can be shooting like so many rounds".

**How it looks and moves**
- "The animation should be flawless, smooth, clean."
- About the older hero: "Low quality, low effort, low texture." He has been remade twice since. Michael has not scored the new one.
- He did not like "the guys that are jumping and bouncing on the side". They are gone. Keep it that way.

**How to work**
- "You should play the game. Go through all the levels, all the bosses, all the things." Play, look, fix, repeat.
- Only necessary art. No skill tree: "That's going to be a roguelike", with items every round.
- Free to play with ads you choose to watch and purchases, "not pay to win".
- "Just remember that this is for mobile." He has an iPhone 16 Pro.
- Keep messages to him short and simple.

**Ask him first** before anything that costs money, is public (hosting, store pages, posts), changes who can see this repo, or uses paid AI credits. **This repo is public:** put no keys, personal details or other studios' footage, art or sound in it. Names, art and music must stay our own.

## 2. Set it up

Followed word for word on a fresh Linux copy with Python 3.13 and Node 22: it worked. Mac was not tried. You need about 3 GB of free space, because the export templates are 1.4 GB.

```bash
git clone --depth 1 --branch overhaul https://github.com/michaelmerheb1-cyber/Phone-game-.git hordehall
cd hordehall

# Godot 4.8 stable, as "godot4" on your PATH
curl -LO https://github.com/godotengine/godot/releases/download/4.8-stable/Godot_v4.8-stable_linux.x86_64.zip
unzip Godot_v4.8-stable_linux.x86_64.zip && sudo mv Godot_v4.8-stable_linux.x86_64 /usr/local/bin/godot4

# its export templates, needed for the web build
curl -LO https://github.com/godotengine/godot/releases/download/4.8-stable/Godot_v4.8-stable_export_templates.tpz
mkdir -p ~/.local/share/godot/export_templates && unzip -q Godot_v4.8-stable_export_templates.tpz
mv templates ~/.local/share/godot/export_templates/4.8.stable

# for the picture tools and the model tools
python3 -m pip install pillow numpy brotli
sudo apt-get install -y xvfb          # pictures without a screen
```

You can delete the two downloads afterwards. The full history is large, so use `--depth 1` unless you need it.

## 3. Run, test, build

```bash
godot4 --path game --import            # once, after cloning
godot4 --path game                     # play it in a window. Mouse or arrow keys steer, space rings the bell

tests/run_all.sh                       # every check that needs no screen, about 3 minutes. One known FAIL, see section 5
tools/play/stills.sh /tmp/a.jpg hall=choir no=2 seed=5 runes=side:2,crank:2 plan=100,130,195,212      # pictures of real play
tools/play/balance.sh 0.5 1 20         # 60 runs of hall 1 by an average computer player, about 1 minute
tools/play/balance.sh 1 6 8            # 24 whole games by a good one, about 4 minutes
tools/play/triangles.sh 8 5            # the heaviest moments, keep under about 350,000

python3 tools/build_web.py             # web build into build/web/page
node tests/web_boot.mjs 700 195,745    # starts that build without a browser and reports errors
python3 -m http.server 8000 -d build/web/page      # then open http://<this computer's address>:8000 on a phone on the same Wi-Fi
```

**The play page** Michael uses is private and sits in his Claude account. Only Claude can update it (it needs `index.html` and `game.bin` from `build/web/page`, at most 33.5 MB a file). You can give him your build another way, like the Wi-Fi line above. The server hands out the files, but nobody has opened the build from it in a browser yet.

In the game, the pause screen has a **speed test** and a "Picture: light" switch.

## 4. Where things are

| Place | What |
|---|---|
| `game/data/*.json` | every rune, item, monster, hall, boss, wave and sound, as plain lists |
| `game/sim/sim.gd` | all rules, no drawing. Tuning numbers are the `static var`s in capitals |
| `game/sim/bot.gd` | the computer player used by the tests |
| `game/view/hall_view.gd` | reads the rules and draws them. `crowd_body.gdshaderinc` moves the crowd, `keeper.gd` the hero, `shot.gdshader` the shots |
| `game/view/audio.gd`, `web/page.html` | sound. In a browser the page plays it, elsewhere Godot does |
| `game/ui/`, `game/main.gd` | bars, cards and screens; input, saving, automatic step-down when a phone is slow |
| `game/tests/`, `tests/`, `tools/play/` | tests. Each file says in its first lines what it measures |
| `tools/sculpt/`, `tools/music/` | made the halls, and the music and sounds |
| `hordehall-models/` | all monsters, bosses and heroes. Start with `MODELS-HANDOFF.md`: how to rebuild one, file format, scores, faults. `source/` has the scripts that make them, `MANIFEST.md` every batch. `crowd_closer/` has versions closer to the art sheets |
| branch `art-sheets` | the 41 painted sheets everything is based on |
| `docs/` | design, build plan, art list. Where they differ from this file, this file is right |

Traps: rules and drawing are separate, so `sim.gd` must never read the view. Many shots are drawn as one dash (`sim.sw`), so the drawn list is shorter than the shot list. Models in `game/models` are packed; run `python3 tools/squeeze.py game/models/*.bin` after copying new ones. `tools/music/render.py` overwrites `game/data/music.json` and loses the volumes set by hand.

## 5. What works, and how we know

"Measured" is a test in this repo. "Seen" is in pictures of real play by the computer player. **No person has played this version by hand.**

| Works | How we know |
|---|---|
| Six halls, six bosses with own bodies, attacks and deaths | Good computer player: 11 of 24 games got through all six. Deaths seen in stills. Endless, after hall 6, is in the rules but was not looked at |
| Monsters keep to straight lines | Measured, 0.0 cm off, 462 monsters |
| Gun and all upgrades shoot straight; side barrels fire in lanes beside the main line | Measured for five heroes and 18 upgrades, 0.0 cm off |
| Walk first, dance only when the music is hot; the dance leans on the beat | Measured in the crowd's movement. The beat was compared with the game's clock, not by ear |
| Slow, weak start; no single hit takes more than about a third of full health | Measured. Average computer player clears hall 1 in 49 of 60 runs |
| Distance bar on the left, last stretch from 612 m, fixed boss arena | Seen |
| Healer and four other carriers with a box that shows what they give; armor | Seen |
| Banners pick only when you walk through; cards at the bottom show for about nine seconds before | Seen, and in the rules |
| Exile, star, reroll, 35 runes, 12 rune pairs, 48 items, shop, keep one rune, two doors | In the rules. Not every rune and item was checked one by one |
| Tower, five heroes, deeds, vows, saved between runs | Seen earlier. Not checked again after the latest changes |
| Web build | Starts and runs 1,200 frames without errors in a pretend browser |

**Never checked by anyone**
- **Played by hand.** Feel, fairness and fun are guesses from a computer player.
- **On his iPhone 16 Pro, or any phone.** Speed, heat, loading time and touch are unknown. So is the automatic step-down, which was only tried with a pretend slow phone.
- **Heard.** The music and sounds were made and measured by code. Nobody has listened.
- **A native iPhone or Android build.** None was ever made.

Our own scores, set by the builder beside footage of the reference game, probably too kind: crowd 8, hits 8, shots 8, camera 8, looks 7.5. The reference: 9, 8, 9, 8 for the first four.

A stricter review of only the models, also our own, gave **looks 5.0 to 7.0 and movement 4.6 to 6.6**. Trust these more than the 8s. The table is in `hordehall-models/MODELS-HANDOFF.md`. The 16 lowest were reworked right after (Batch 20) and are in the game. Nobody has scored them since.

## 6. Known faults, worst first

1. **Speed on a phone is unknown and at risk.** Fullest rush seen: 335,009 triangles and 154 draws, both before the last models went in (326,225 and 145 after), while the plan said 180,000 and 80. `tools/play/triangles.sh 8 5`
2. **Quitting in the middle of a run loses it.** Only what lasts between runs is saved (`_store` in `main.gd`). On a phone, people get interrupted.
3. **Five picks promise something that does nothing:** items Clean Blood, Lucky Seal, Broken Seal; the special gems of Debt and Twin Shadow. `python3 tools/check_data.py`
4. **Luck decides too much.** Good players still die in hall 1 now and then, nearly always after second 190, and strong rune pairs carry some games while others stall. `tools/play/balance.sh 1 6 8`
5. **Late fights are crowded with numbers and light.** Numbers overlap monsters and each other. `tools/play/stills.sh /tmp/a.jpg hall=belfry no=6 seed=8 runes=heavy:6,crank:6 plan=180,188,196`
6. **Some feet still slide,** worst: penny 39 % of the ground, rime 31, doorman 30, lancer 27, ramhorn 22. `python3 tools/slidecheck.py`. The models side measures it another way and gets lower numbers for some. Nobody has settled which is right.
7. **Side Barrels changed today** from an angled fan to straight lanes. Only the computer player has tried the new balance.
8. **The halls share much of their build.** Fewer things stand between the pillars than on the art sheets, and the arches are hard to see.
9. **`game.bin` is 32.0 MB,** close to the page's 33.5 MB limit. A store app doesn't have that limit.
10. **The first hall has the most polish.** Halls 4 to 6 were looked at less.

## 7. Audit list

Go through it in this order. For each line write **works**, **broken** or **can't tell**, with a picture or a number.

| Check | It works if |
|---|---|
| Setup and `tests/run_all.sh` | Everything passes except the known line about picks |
| Play hall 1 by hand, twice | You feel weak at first, always know what to do, and want another run |
| On a real phone | Speed test says 60 frames a second with 300 monsters. No stutter in a rush, no heat after 10 minutes |
| Touch | Steering follows the thumb at once, no button is under the thumb or the home bar |
| Music and sounds, with ears | It sounds good, it builds up, and the dance hits the beat you hear |
| First 60 seconds | Slow gun, three to six monsters in view, no dancing |
| Monsters | Nobody steps sideways. Everyone dances together in the rush, legs still walking |
| Gun, plain and with each upgrade | Shots go straight up the hall, you can count the lines, and you can still see the crowd |
| Banners | You can read both before you reach them. Standing near one picks nothing |
| Each of the 35 runes and 48 items | It does what its text says. Add one with `runes=<id>:1` in `stills.sh` |
| Exile, star, reroll | An exiled rune never comes back in that run |
| Healer, armor, damage, fire rate and bell carriers | You can tell them apart from far away, and you get what the box shows |
| Taking hits | You can block with your body, see what it cost, and never lose more than a third at once |
| Distance bar | Meters count down to the boss |
| Last stretch and arena, all six halls | It gets intense, then you can only move left and right |
| Each boss | You can see each attack coming and dodge it. The two gardeners read as a pair |
| Death, revive, second run | A new run starts weak again. What you earned is kept |
| Close and reopen the game | Progress is there. The run itself is lost, fault 2 |
| After hall 6 | Endless starts and gets harder |

## 8. What is left until it is in the stores

| Piece | Now |
|---|---|
| iPhone and Android builds | Nothing. Only a web export exists. iPhone needs a Mac with Xcode and an Apple developer account, Android a signing key |
| Touch | Built for one thumb, laid out for 402 x 874 with the island and home bar kept clear. Never tried on a phone |
| Saving | Between runs only |
| Ads | None. After a death, "revive" is free (`_pretend_ad` in `main.gd`) |
| Purchases | None. The plan is in `docs/DESIGN.md`, section 15 |
| Vibration, story, tutorial beyond first-run tips | None |
| Store name, icon, pages, privacy text, age rating | None. "Hordehall" has not been checked for trademarks |

**Phases**
1. **Audit** (section 7) and a short report to Michael.
2. **Phone first.** Get it onto his iPhone, read the speed test, and fix speed before adding anything.
3. **Faults** 2 to 7, then the audit's findings, worst first. Run `tests/run_all.sh` after each.
4. **Feel, by hand and by ear.** All six halls, every boss, every rune. Ask Michael for a new score.
5. **Phone apps.** iPhone and Android test builds, saving in the middle of a run, vibration.
6. **Ads you choose and purchases,** never power for money. His yes before any account or cost.
7. **Stores.** Name check, icon, pages, test groups, release. His yes before anything is public.
