extends RefCounted
const SAVE_PATH := "user://painted_worlds_v01.json"
static func save(state, path: String = SAVE_PATH) -> bool:
	var file := FileAccess.open(path,FileAccess.WRITE)
	if not file: return false
	file.store_string(JSON.stringify(state.snapshot()))
	file.flush()
	return true
static func load_into(state, path: String = SAVE_PATH) -> bool:
	if not FileAccess.file_exists(path): return false
	var file := FileAccess.open(path,FileAccess.READ)
	if not file: return false
	var parsed = JSON.parse_string(file.get_as_text())
	return state.restore(parsed) if parsed is Dictionary else false
