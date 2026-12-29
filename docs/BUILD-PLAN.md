# Hordehall build plan

**Blender for models, Godot 4.8 for the game.** One project makes the iPhone app, the Android app and a test version that opens in a phone's browser.

- **Drawing mode:** Godot's Compatibility mode. It is the only one that runs in a browser, and it suits older phones, so the test version and the store app look the same.
- **Why not three.js:** it runs inside a browser window, which is slower for hundreds of monsters, and store apps, ads and purchases take more extra work.

## From a sheet to a model

1. **Trace.** Front, side and back views give the outline and depth.
2. **Build in parts.** Head, arms, weapon and body are separate, so they can move.
3. **Paint.** The sheet is projected onto the model and cleaned up where the views meet, so the painted look comes from the art.
4. **Bake.** Soft shadows and glow go into the texture.
5. **Move.** Walk, attack, hurt and break animations are made in Blender.
6. **Compare.** Each model is rendered beside its sheet and fixed until they match.

Hall pieces, surfaces and props are modeled from the hall paintings. The other looks of each monster are new materials and small add-on pieces on the same model.

## Drawing the crowd

- Each kind of monster is drawn in one go, with its movement stored in a small texture.
- Monsters far down the hall use a simpler model.
- No live shadows. Each monster has a soft dark spot under it.
- Broken pieces fly for a second, then become a flat mark on the floor.

## Limits that keep it smooth

| Thing | Limit |
|---|---|
| Speed | 60 frames a second on a recent phone, 30 on an old one |
| Monsters on screen | 300 |
| Triangles on screen | about 180,000 |
| Separate draws per frame | under 80 |
| Cinderling | 600 triangles close, 200 far |
| Other monsters | 1,200 to 2,000 |
| Bellkeeper | 8,000 |
| Boss | up to 15,000 |
| One hall piece | 1,500 |
| Hero texture | 1024 x 1024 |
| Boss textures | two at 1024 x 1024 |
| Monsters in one hall | one shared 2048 x 2048 texture |
| Hall surfaces | three at 1024 x 1024 |
| Download size | under 200 MB |

These are starting limits. A test on a real phone decides the final ones.

## Order of work

1. **First hall, playable.** Art 01 to 10, 13 and 15. The hall, the Bellkeeper, six kinds of monsters, the gates, the bell, 10 runes and a rush. It is played in a phone's browser and the feel is fixed before going further.
2. **First hall, finished.** Art 11, 12 and 14. The Candlemaker, "keep one rune", the Tallow Man's shop, effects, sound and the main screens.
3. **Drowned Choir**, then **Thorn Orangery**, then **Frost Vault.**
4. **The Belfry**, the final boss, the story and endless mode.
5. **Gilded Treasury**, the secret rooms and the rest of the runes and items.
6. **Outfits, ads and purchases.**
7. **Balance.** A computer player runs thousands of games to find runes that are too weak or too strong.
8. **Stores.** Test versions first, then release.

The iPhone app has to be built on a Mac or a rented cloud Mac. The name needs a check before release.
