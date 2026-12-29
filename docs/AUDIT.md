# Hordehall audit before edits

Baseline fd77391 on Godot 4.8, Linux. Scripted tests and rendered gameplay. Stills use health assistance. No physical phone available.

| Section 7 | Verdict | Evidence |
|---|---|---|
| Setup and suite | Broken | 3 failures. Lane test timed out under load, export flagged errors, 5 picks unused. Simulated web boot ran 700 frames, pack 31,754,908 bytes. |
| Hall 1 by hand | Can't tell | 0 human runs. Bot reached the boss at 212 s in the capture. |
| Phone | Can't tell | 0 device samples. Hall 1 at 196 s used 279,491 triangles in 95 draws. |
| Touch | Broken | Two simulated 90 px swipes reached ±2.05 m. Both pauses retained finger 1, blocking a different finger. |
| Sound | Can't tell | Auditioned a 4 s rush mix. Repeated shots dominate. Web cue waits for a 4-beat bar, up to about 2 s after the rush starts. Live speaker sync unverified. |
| First minute | Broken | 6 seeds averaged 7.1–8.8 visible, peaks 17–23. Target 3–6. Gun starts at 4/s. |
| Monsters | Can't tell | 6 rush captures show formations. Lane test hit the 300 s timeout. |
| Gun | Works | Straightness suite passed. Hall 1 at 95 s showed 8 shots with 69 enemies. Visibility across every build unverified. |
| Banners | Works | Both cards visible at 48 s. Rule checks crossing at z above −0.3 m. |
| 35 runes and 48 items | Broken | 5 of 109 effect keys unused. Static coverage cannot establish every combination. |
| Exile, star, reroll | Works | 3 copies after star, 0 returns in 100 rerolls after exile. |
| Carriers | Can't tell | 5 carrier types route to gifts, health also restores 15%. Distance recognition unverified. |
| Hits | Broken | Injected large hit removed 45% of full HP. |
| Distance | Works | 724 m at start, 681 at 12 s, 552 at 48 s. |
| Rush and arena | Works | Hall 1 rush at 196 s. All 6 forced arenas advanced 0 m over 60 ticks each. Bot reached Hall 7. Rush pictures captured in all 6 halls at 95 s. |
| Bosses | Can't tell | All 6 loaded including gardeners. No manual dodge trials. |
| Death, revive, restart | Can't tell | Forced death and revive restored 70%. Banking across a restart unverified. |
| Reopen | Broken | 1 profile JSON file, 0 active run checkpoints in save code. |
| Endless | Works | 6 forced wins opened 2 endless doors. Bot reached 68 s in Hall 7. Base enemy health scales 3× per extra hall. |
