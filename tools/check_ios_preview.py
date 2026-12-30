"""Prepare a team-free Hordehall test project. Does not sign or invoke Xcode."""
import argparse
import configparser
import json
import plistlib
import re
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
PLACEHOLDER = "UNASSIGNED"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def prepare(folder):
    project = folder / "Hordehall.xcodeproj"
    settings = project / "project.pbxproj"
    options = folder / "Hordehall/export_options.plist"
    text = settings.read_text()
    export = plistlib.loads(options.read_bytes())
    # Remove only known placeholder assignments. Never erase a real team.
    for key in ("DevelopmentTeam", "DEVELOPMENT_TEAM"):
        pattern = rf"(?m)^[ \t]*{key}\s*=\s*([^;]*);[ \t]*$"
        for value in re.findall(pattern, text):
            check(value.strip().strip('"') in ("", PLACEHOLDER), "Use an unsigned test export")
        text = re.sub(pattern, "", text)
    check(export.get("teamID", "") in ("", PLACEHOLDER), "Test export already has a team")
    export.pop("teamID", None)
    check(not any(export.get("provisioningProfiles", {}).values()), "Unexpected profile")
    check(PLACEHOLDER not in text and not re.search(r"=\s*;", text), "Invalid build setting")

    presets = configparser.ConfigParser(interpolation=None)
    presets.read(ROOT / "game/export_presets.cfg")
    android = presets["preset.1.options"]
    for name, key in [("PRODUCT_BUNDLE_IDENTIFIER", "package/unique_name"),
                      ("MARKETING_VERSION", "version/name"), ("CURRENT_PROJECT_VERSION", "version/code")]:
        expected = android[key].strip('"')
        values = re.findall(rf"(?m)^\s*{name}\s*=\s*([^;]+);", text)
        check(len(values) == 2 and all(v.strip('"') == expected for v in values), f"Check {name}")

    for suffix in ("*.xcscheme", "*.xcworkspacedata"):
        for path in project.rglob(suffix):
            ElementTree.parse(path)
    privacy = plistlib.loads((folder / "PrivacyInfo.xcprivacy").read_bytes())
    check(privacy.get("NSPrivacyTracking") is False, "Check tracking declaration")
    check("PrivacyInfo.xcprivacy in Resources" in text, "Privacy manifest missing from resources")
    info = plistlib.loads((folder / "Hordehall/Hordehall-Info.plist").read_bytes())
    check(info["UISupportedInterfaceOrientations"] == ["UIInterfaceOrientationPortrait"], "Check orientation")
    check((folder / "Hordehall.pck").stat().st_size > 0, "Missing game pack")
    for framework in ("Hordehall", "AccessKit", "MoltenVK"):
        base = folder / (framework + ".xcframework")
        libs = plistlib.loads((base / "Info.plist").read_bytes())["AvailableLibraries"]
        ios = [lib for lib in libs if lib["SupportedPlatform"] == "ios"]
        for variant in (None, "simulator"):
            check(any("arm64" in lib["SupportedArchitectures"] and lib.get("SupportedPlatformVariant") == variant
                      for lib in ios), f"Missing {framework} iOS {variant or 'device'} slice")
        for lib in ios:
            binary = base / lib["LibraryIdentifier"] / lib["LibraryPath"]
            check(binary.is_file() and binary.stat().st_size > 0, f"Missing {binary.name}")
    icons = folder / "Hordehall/Images.xcassets/AppIcon.appiconset"
    files = {slot["filename"] for slot in json.loads((icons / "Contents.json").read_text())["images"]
             if slot.get("filename")}
    check(files and all((icons / f).read_bytes()[25] == 2 for f in files), "Run ios_icons.gd first")
    settings.write_text(text)
    options.write_bytes(plistlib.dumps(export))
    print(f"Checked unsigned preview metadata, three frameworks and {len(files)} RGB icons")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="directory containing Hordehall.xcodeproj")
    prepare(parser.parse_args().folder)
