# Hordehall art list

**41 images.** This is all the art the game needs from an image tool. Everything else is made in Blender and Godot from these.

Work from top to bottom. The first 15 images are enough to build the first hall.

## Rules

1. Make every picture with a real image generation tool, one request for each file, at the highest quality. 41 lines means 41 image files.
2. Never join several files into one board, and never cut one picture into several files. Never draw a picture with code, SVG, HTML or shapes. A written description is not a finished image.
3. Start every request with the **Style** text below, word for word. Then add the layout rule for that line, then the line itself.
4. If a line names a reference, open that finished image first and match its style. Keep the design the same where it shows the same character.
5. Open each image after making it. Make it again if it has words, letters or numbers, cut-off subjects, extra subjects, a wrong count, or views that don't match each other.
6. Save as PNG in `art/sheets/`, with the exact file name shown. The short side must be at least 900 pixels.
7. If an image with the right name is already in `art/sheets/`, skip it.
8. If you made Hordehall images earlier, with names starting with `HH-`, reuse any that fit a line here and follow these rules, saved under the new name.

## Style

> Original stylized 3D game art for a phone game. Chunky, simple shapes with big readable silhouettes, hand-painted textures, soft worn edges, thick forms and no tiny details. Dark storybook fantasy with a little humor. A world of old bronze, candle wax, ash and warm lantern light. No blood or gore. No words, letters, numbers, logos or watermarks. No crosses or real religious symbols. Do not copy any existing game, film or character.

## Layouts

| Layout | Shape | Rule |
|---|---|---|
| **TURNAROUND** | wide 3:2 | The same character three times in one row: exact front, exact left side, exact back. Straight-on camera, no perspective, all three the same height and standing on the same line. Full body, as large as fits. Neutral pose, arms slightly away from the body. Flat light, plain mid-gray background. |
| **OBJECTS** | wide 3:2 | Only the listed objects, large, well apart, straight front view. Flat light, plain mid-gray background. |
| **HALL** | tall 2:3 | An empty hall with no characters, seen from behind and above like 01, looking down its length. Both side walls, the floor and the ceiling must be clear, with repeating pillars and arches. Bright enough to see every stone. |
| **SCENE** | tall 2:3 | A finished painting with strong rim light and deep shadows. |
| **SHOP** | tall 2:3 | A finished painting, straight-on view. The shopkeeper is large, waist up, in the middle, looking at the viewer. Keep the bottom third a plain dark counter top, because buttons go there. |
| **ICONS** | wide 3:2 | Only the listed icons, 4 across and 3 down, all the same size, with clear space between them, plain dark background. Each is one bold bronze-edged shape with a glowing color that still reads when very small. |

## The list

### The first hall (15)

Enough to build and finish the first hall.

| File | Layout | What to draw | Reference | Used to |
|---|---|---|---|---|
| `01-key-scene.png` | SCENE | The game as it looks on a phone held upright. Camera behind and above the hero, looking down a long, tall stone hall that fades to black. The hero is low in the middle, firing a chain gun. A packed crowd of small charcoal creatures with candle-flame hair fills the hall. Two hanging cloth banners, one red and one blue, block the way side by side. Ember-red light. No screen buttons. The hero is the Bellkeeper from the bellkeeper line and the creatures are from the cinderling line. | none | sets the look of the whole game |
| `02-bellkeeper.png` | TURNAROUND | The Bellkeeper: short and very broad, dented dark bronze plate over a patched midnight-blue coat, round glass visor glowing warm amber, heavy boots. A huge cracked bronze bell is strapped to the back like a turtle shell. A hand-cranked chain gun with four barrels is fixed to the right arm. The back view matters most, because players see it all the time. | 01 | model the hero |
| `03-hero-gear.png` | OBJECTS | the chain gun with its ammo belt, a small matching side gun, the cracked bell with straps, a glowing amber bullet. | 02 | model the gun and bell, which the hero sheet partly hides |
| `04-cinderling.png` | TURNAROUND | Knee-high creature of cracked charcoal with glowing orange cracks, stubby arms, big round head, one candle flame for hair, two bright dot eyes. No horns. | 01, 02 | model it |
| `05-censer.png` | TURNAROUND | Tall, thin hooded figure of melted wax with no face, swinging a smoking lamp on a chain. A large glowing gem floats inside the lamp. | 02 | model it |
| `06-ramhorn.png` | TURNAROUND | Bull-shaped beast of black iron and ash with one huge curled battering plate for a forehead, low and heavy, ready to charge. | 02 | model it |
| `07-powderback.png` | TURNAROUND | Huge, round, slow ogre of lumpy wax with powder kegs sunk into its back and a lit fuse on top. | 02 | model it |
| `08-doorman.png` | TURNAROUND | Stocky wax soldier hiding behind a heavy wooden dungeon door that it carries as a shield. Only its eyes show through the small window. | 02 | model it |
| `09-raiser.png` | TURNAROUND | Stooped old candle-lighter with a very long lighting pole, a coat covered in small unlit candles, and a small green flame at the tip of the pole. | 02 | model it |
| `10-ember-crypt.png` | HALL | Red-brown stone, iron braziers, melted candles along the walls. Ember red. | 01 | build the walls, floor and props |
| `11-candlemaker.png` | TURNAROUND | Giant whose body is an iron wax boiler, with a leather apron, a ring of candles for a crown and a huge ladle dripping burning wax. | 02 | model it |
| `12-shop-tallow-man.png` | SHOP | The Tallow Man, a friendly, sly half-melted candle in a fine waistcoat with a small flame on his head, behind a counter made from an old piano crate. Candle-lit room, shelves of odd relics. | 01 | the shop screen, used as painted |
| `13-rune-icons-1.png` | ICONS | heavy bullet, spinning crank, drill tip, wide cannon mouth, two side barrels, three bullets in a row, jumping lightning, giant boot, one shining bullet beside three plain ones, target straight ahead, bell with speed lines, bell with one huge bullet. | none | the upgrade pictures |
| `14-item-icons-1.png` | ICONS | long gun barrel, grease pot with a brush, riveted iron plate, steaming soup bowl, tin heart, light winged boots, pair of ivory dice, single burning match, bronze clapper, short rope with a knot, plain old songbook, tuning fork. | 13 | the shop pictures |
| `15-screen-parts.png` | OBJECTS | a round glass health orb in a bronze frame, a round bronze button, a wide empty bronze button, an empty panel frame of bronze and wax, an empty upright card frame, an empty diamond gem frame. | 01 | the buttons and frames on screen |

### Drowned Choir (4)

Hall two.

| File | Layout | What to draw | Reference | Used to |
|---|---|---|---|---|
| `16-drowned-choir.png` | HALL | Shallow water on the floor, broken wooden choir seats, dripping arches. Teal green. | 10 | build the walls, floor and props |
| `17-drowned-singer.png` | TURNAROUND | Pale green wax singer in a dripping robe, mouth open in a perfect circle, small shells growing on the shoulders. | 02 | model it |
| `18-organ.png` | TURNAROUND | Giant crab whose shell is a rusted pipe organ. Water pours from the pipes. | 02 | model it |
| `19-shop-bell-seller.png` | SHOP | A cheerful otter in a raincoat with small bells sewn on, behind a wooden cart full of old bells in ankle-deep water. Teal lantern light. | 12 | the shop screen, used as painted |

### Thorn Orangery (5)

Hall three.

| File | Layout | What to draw | Reference | Used to |
|---|---|---|---|---|
| `20-thorn-orangery.png` | HALL | Indoor garden hall, cracked glass roof, huge vines and thorns. Purple and leaf green. | 10 | build the walls, floor and props |
| `21-briar.png` | TURNAROUND | Walking knot of thorny vines wrapped around a cracked flowerpot, purple flower for a head. | 02 | model it |
| `22-big-gardener.png` | TURNAROUND | Giant, heavy gardener with garden shears for arms, a leather coat overgrown with moss and a cracked flowerpot for a hat. | 02 | model it |
| `23-thin-gardener.png` | TURNAROUND | Tall, thin gardener with a watering can for a head, long arms and a coat of hanging roots. Looks like a pair with the big gardener. | 22 | model it |
| `24-shop-coal-seller.png` | SHOP | A big soot-covered mole with round goggles and a leather apron, behind a counter of coal sacks in a warm boiler room. A stove glows behind. | 12 | the shop screen, used as painted |

### Frost Vault (4)

Hall four.

| File | Layout | What to draw | Reference | Used to |
|---|---|---|---|---|
| `25-frost-vault.png` | HALL | Prison hall frozen solid, icicles, frosted cell doors. Cold blue. | 10 | build the walls, floor and props |
| `26-ice-lancer.png` | TURNAROUND | Thin knight of blue ice and frosted wax with a long icicle lance. | 02 | model it |
| `27-warden.png` | TURNAROUND | Giant jailer of blue ice with a ring of enormous keys and a frozen cell door on each arm. | 02 | model it |
| `28-shop-bone-doctor.png` | SHOP | A tall, gentle heron in a long white coat with small glasses, behind a tidy clinic counter in a frozen prison. Shelves of bones and bottles, one warm lamp. | 12 | the shop screen, used as painted |

### The Belfry (4)

The last hall and the final boss.

| File | Layout | What to draw | Reference | Used to |
|---|---|---|---|---|
| `29-belfry.png` | HALL | Bell tower hall with giant gears, ropes and hanging bells above, a floor of dark metal. Black and pale silver. | 10 | build the walls, floor and props |
| `30-shade.png` | TURNAROUND | Tall ribbon of black smoke with a broken bronze mask and two long hands. | 02 | model it |
| `31-silence.png` | TURNAROUND | Towering faceless figure in a robe of black cloth, hollow like a bell, with a giant bronze clapper hanging inside where the body should be. | 02 | model it |
| `32-shop-seal-keeper.png` | SHOP | An ancient tortoise in a clerk's robe with wax seals stuck on the shell, behind a stamp press in a round room inside a clock. Walls of tiny drawers. | 12 | the shop screen, used as painted |

### Gilded Treasury (4)

The optional hall.

| File | Layout | What to draw | Reference | Used to |
|---|---|---|---|---|
| `33-gilded-treasury.png` | HALL | Tall shelves of gold, coin piles against the walls, polished dark floor. Gold and deep brown. | 10 | build the walls, floor and props |
| `34-coin-mimic.png` | TURNAROUND | A heap of gold coins that stands up on short legs, with a treasure chest lid for a mouth. | 02 | model it |
| `35-paymaster.png` | TURNAROUND | Walking bank vault with thick legs, a round vault door for a face and long arms made of coin stacks. | 02 | model it |
| `36-shop-moneylender.png` | SHOP | A very small magpie in a very large fur collar, behind a tall desk with coin stacks and money scales. Rich dark office. | 12 | the shop screen, used as painted |

### The other icons (5)

Upgrades and items that open up later.

| File | Layout | What to draw | Reference | Used to |
|---|---|---|---|---|
| `37-rune-icons-2.png` | ICONS | armored shoulder with a bell, bell with light beams, cracked glass heart, bright lantern flare, flame, four claw marks, melting wax pool, lantern with side barrels, green rot cloud, scattered bullets, angry fist, glowing moth. | 13 | the upgrade pictures |
| `38-rune-icons-3.png` | ICONS | Eleven only: spiked shield, stack of coins on a skull, chain with a heavy weight, huge bell with rings, brick wall with an arrow, iron cannonball, two overlapping echo rings, a wave, a glowing halo, six small doors, a figure with its shadow. | 13 | the upgrade pictures |
| `39-item-icons-2.png` | ICONS | two wax ear plugs, bell with a deep wave under it, bell wrapped in cloth, golden rope, glowing red coal, short lit fuse, leather bellows, ash-gray coat, boots with burning soles, soot-black mask, black powder horn, one last glowing ember in a hand. | 13 | the shop pictures |
| `40-item-icons-3.png` | ICONS | bulging coin purse, gold-plated armor, bullets made of gold, gun crank made of gold, gold vial of blood-red potion, rolled loan paper with a wax seal, golden lamp, horseshoe magnet with coins, feather-light hollow bone, strong bent back with a rucksack, iron heart, piece of leather sewn with thread. | 13 | the shop pictures |
| `41-item-icons-4.png` | ICONS | single rib bone, clear water drop in a bottle, pair of iron lungs, cracked glass bone, gold wax seal with a grin, gray lead wax seal, wax seal with a shield, wax seal with sound waves, wax seal with an empty purse, wax seal with a bite taken out, wax seal with a four-leaf clover, wax seal broken in two. | 13 | the shop pictures |

## Sizes for modeling

Heights compared to the Bellkeeper. Leave these out of the image requests.

cinderling 0.45, briar 0.8, coin mimic 0.8, ramhorn 0.9, doorman 0.9, bellkeeper 1, drowned singer 1.1, censer 1.2, raiser 1.3, ice lancer 1.3, shade 1.4, powderback 1.7, organ 3.2, big gardener 3.5, thin gardener 3.8, paymaster 3.8, candlemaker 4, warden 4.2, silence 5.

## Don't make these

They are made in Blender and Godot from the images above:

- the other looks of each monster in each hall, and the gold and lead Cinderlings
- poses, animations, top views, separate parts and size charts
- floor, wall and trim textures, doors, lights and props
- gates, gems, coins, seals, keys and chests
- gunfire, flames, explosions, the bell's ring and boss attacks
- the secret rooms and the story scenes
- small menu icons, screens, letters and numbers
- outfits, the app icon and store pictures
