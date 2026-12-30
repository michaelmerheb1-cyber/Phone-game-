extends SceneTree
## Godot exports opaque app icons as RGBA. Keep artwork intact and strip
## the unused alpha channel before archiving the Xcode project.
func _init() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		printerr("Pass the exported AppIcon.appiconset directory after --")
		quit(1)
		return
	var folder := args[0]
	var catalog := folder.path_join("Contents.json")
	if not FileAccess.file_exists(catalog):
		printerr("Missing icon catalog")
		quit(1)
		return
	var content = JSON.parse_string(FileAccess.get_file_as_string(catalog))
	if not content is Dictionary or not content.get("images") is Array:
		quit(1)
		return
	var icons := {}
	for slot in content.images:
		var name: String = slot.get("filename", "")
		if name.is_empty(): continue
		if name != name.get_file() or not name.ends_with(".png"):
			quit(1)
			return
		var path := folder.path_join(name)
		var icon := Image.load_from_file(path)
		if icon == null or icon.detect_alpha() != Image.ALPHA_NONE:
			printerr("Check icon transparency: ", name)
			quit(1)
			return
		icon.convert(Image.FORMAT_RGB8)
		icons[path] = icon
	if icons.is_empty():
		quit(1)
		return
	for path in icons:
		if icons[path].save_png(path) != OK:
			quit(1)
			return
	print("Verified %d opaque RGB icons" % icons.size())
	quit()
