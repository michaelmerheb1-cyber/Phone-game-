#!/bin/bash
# setup.sh WORKFOLDER [GAMEFOLDER] [ARTSHEETS] [GODOT]
#   WORKFOLDER  a new, empty folder (absolute path) that everything is built in
#   GAMEFOLDER  the Godot project (the folder with project.godot); the build reads monsters.json from it
#   ARTSHEETS   folder with the 41 art sheets (branch art-sheets, art/sheets); needed only by the compare tools
#   EMPTY=1 bash setup.sh ...  leaves the finished meshes out, to prove a build from nothing
#   GODOT       the Godot 4.8 Linux program; needed only to see a model in the game
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; MODELS="$(dirname "$HERE")"; W="$1"; GAME="$2"; ART="$3"; GD="$4"
[ -n "$W" ] || { sed -n 2,7p "$0"; exit 1; }
[ -e "$W/forge" ] && { echo "$W/forge is already there: choose a new folder"; exit 1; }
mkdir -p "$W/tmp" "$W/dl" "$W/game_test" "$W/art/art"; W="$(cd "$W" && pwd)"
cp -r "$HERE/forge" "$W/forge"; mkdir -p "$W/forge/out" "$W/forge/cache"
# finished meshes and full-size pictures, so moves can be rebuilt without baking (bakes themselves are too big to keep)
if [ -z "$EMPTY" ]; then cp "$HERE"/quick/out/*.png "$W/forge/out/"; for f in "$HERE"/quick/cache/*.gz; do b="$(basename "$f" .gz)"; gzip -dc "$f" > "$W/forge/cache/$b"; done; fi
# the scripts were written for /root/w; point them at this folder instead
find "$W/forge" -type f \( -name '*.py' -o -name '*.sh' -o -name '*.gd' \) -exec sed -i -e "s#/root/w/#$W/#g" -e "s#/mnt/project-files/hordehall-models#$MODELS#g" -e "s#/mnt/project-files/hordehall-game/game#${GAME:-$W/game_source}#g" {} +
chmod +x "$W"/forge/*.sh
"${PYTHON:-python3}" -m venv "$W/v"; "$W/v/bin/python" -m pip install -q -r "$HERE/requirements.txt"
[ -n "$ART" ] && ln -s "$(cd "$ART" && pwd)" "$W/art/art/sheets"
[ -n "$GD" ] && cp "$GD" "$W/dl/Godot_v4.8-stable_linux.x86_64" && chmod +x "$W/dl/Godot_v4.8-stable_linux.x86_64"
if [ -n "$GAME" ]; then cp -r "$GAME" "$W/game_test/game"; cp "$W"/forge/godot/{studio,film,crowdstudio,dancehall}.gd "$W/game_test/game/tests/"; fi
echo "ready: cd $W/forge"
