# Native device tests

Use Godot 4.8 with matching export templates. The Android and iOS presets use the temporary identifier `game.hordehall.preview`. Keep credentials in local editor settings and build output outside the source tree. The presets include the original audio tracks and exclude tests.

## Android

With Java and Android SDK paths configured in Godot, create a local debug APK from the repository root.

```sh
mkdir -p build
godot4 --headless --path game --export-debug Android "$PWD/build/Hordehall.apk"
apksigner verify --verbose build/Hordehall.apk
zipalign -c -P 16 4 build/Hordehall.apk
```

This build supports arm64 and x86_64. Debug signing is for testing only. Keep the same local debug key to update an existing installation without clearing progress.

## iPhone

Export the iOS project into an empty directory under build. Select the development team locally. Open the exported Xcode project on macOS, select a simulator or a connected device and run the Hordehall scheme. Physical device builds need local signing and an available bundle identifier. Keep team IDs and profiles out of the repository.

## Checks before release

1. Start in portrait, turn music down independently, then test effects, vibration and mute. Close and reopen to check settings.
2. Pause during a hall and run Speed test. Record both frame rates, 95th percentile frame times, stalls over 50 ms and resolution. Repeat after ten minutes. Target 60 fps in both workloads. A cloud render cannot establish device performance.
3. Return to the run. Verify health, runes, incoming banner and position. Interrupt the test once by switching applications and confirm the same run resumes paused.
4. Play through the two rushes, keep the bell on beat and verify that boss warnings remain audible. Check safe areas and readability during a dense volley.
5. Background and reopen at a gate, in the shop and in each arena. Check that purchases, rewards and revives apply once. Exercise both endings and Endless.

### First gate and automatic quality changes

Repeat in the browser and the native app. Start a fresh run. Both choices and Reroll should appear together before the bell fills. Tap Reroll as soon as the bell fills. Check that one die is spent, both choices change and the bell stays ready. Drag in the hall to steer before crossing.

If automatic quality changes during play or the speed test, watch the walls and floor for a black flash. Check a recording frame by frame at each change. The compatibility renderer uses one extra draw when switching resolution or anti-aliasing. Record any visible hitch and the affected device, browser and quality setting.

### Verify packaged assets

The Android gameplay vibration setting needs the VIBRATE permission. Check the manifest and the adaptive launcher resource with the SDK build tools after exporting.

```sh
aapt2 dump permissions build/Hordehall.apk
aapt2 dump xmltree build/Hordehall.apk --file res/mipmap-anydpi-v26/icon.xml
```

Expect the foreground, background and monochrome layers. The Godot debug template can report an unused themed_icon.xml entry. The manifest uses mipmap/icon. Verify the selected icon on a launcher with themed icons enabled.

Before archiving the iOS project, run this from the repository root with the exported asset catalog path. It validates every referenced PNG and removes unused alpha channels. It stops if an icon has transparent pixels.

```sh
godot4 --headless --path game -s ../tools/ios_icons.gd -- "$PWD/build/Hordehall/Images.xcassets/AppIcon.appiconset"
```

### Return to combat

Pause during the first hint, wait five seconds, then continue. Check that the 1.5 second countdown gives way to the unfinished hint. Repeat with a page reload or by closing and reopening the app. During the countdown, verify that a horizontal drag steers immediately and a charged bell can interrupt an unguarded attack. Repeat during a guarded attack and check that the shield and floor markings remain visible. The countdown holds the simulation still and adds no invulnerability after play resumes.

### Browser storage

Use a disposable browser profile. A run and its tower progress share one localStorage record named `hordehall.recovery.v1`. This protects recent actions while the browser commits the game files to IndexedDB. Both are local to the site. Clearing site data removes both. Use a single tab when testing.

1. Start a run and reroll. Reload as soon as the offers change. Check that both offers and the die count are preserved.
2. Play beyond the first quarter of the Crypt, end the run and note the balance. Reload from the results. Check that the tower shows the same balance and the finished run stays closed.
3. Repeat in a test profile with IndexedDB unavailable and localStorage enabled. Then test with localStorage blocked and IndexedDB enabled, allowing time for the database write. Disabling both removes persistence.
4. Check for a hitch at each five-second checkpoint during a crowded rush and after the first save on a new installation.

### Portable unsigned Xcode preview

Use a disposable project copy when preparing a team-free preview. In that copy only, set `application/app_store_team_id="UNASSIGNED"` in the iOS preset options if Godot requires a team to export the project. Export the debug project as Hordehall into a fresh folder. After the icon check above, run the following from the repository root, passing the parent of Hordehall.xcodeproj.

```sh
python3 tools/check_ios_preview.py build
```

This removes placeholder signing assignments, checks the iOS device and simulator libraries, and compares both Xcode version settings with Android. It refuses projects with a real team or provisioning profile. Run it only on the generated preview before selecting a team. Keep the source preset free of signing details. Change the marketing version in project.godot and both native presets together, and increment the Android version code and iOS build number together for distribution.

Open the result in Xcode on macOS and build for an Apple Silicon simulator or sign locally for a device. The metadata check cannot confirm compilation, signing or installation.
