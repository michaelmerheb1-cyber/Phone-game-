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
