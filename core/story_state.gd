extends RefCounted
## Data-driven interaction engine: scene, item, flag, sequence, save.
const SCHEMA := 1
var data: Dictionary = {}
var scene: String = ""
var inventory: Array = []
var archived: Array = []
var flags: Array = []
var sequence: Array = []
var selected: String = ""
var notice: String = ""
func setup(path: String):
	var file := FileAccess.open(path,FileAccess.READ)
	data = JSON.parse_string(file.get_as_text()) as Dictionary if file else {}
	reset()
func reset():
	scene = str(data.get("start","station"))
	inventory = data.get("initial_inventory",[]).duplicate()
	archived = []
	flags = []
	sequence = []
	selected = ""
	notice = current().get("intro","")
func current() -> Dictionary:
	return data.get("scenes",{}).get(scene,{})
func has_item(id: String) -> bool:
	return inventory.has(id)
func select(id: String):
	selected = "" if selected == id or not has_item(id) else id
## Item inspection and reversible material combinations also work for archived clues.
func can_inspect(id:String)->bool:
	return data.get("items",{}).has(id) and (has_item(id) or archived.has(id))
func inspect_item(id:String,side:String)->Dictionary:
	if not can_inspect(id) or not side in ["front","back"]:return _result(false,"没有这件道具。")
	var info:Dictionary=data.items[id]
	return _result(true,info.get("back_description",info.description) if side=="back" else info.description)
func combine_items(base:String,tool:String,side:String)->Dictionary:
	if not can_inspect(base) or not has_item(tool):return _result(false,"缺少道具。")
	var combo:Dictionary=data.items[base].get("combination",{})
	if combo.is_empty() or combo.get("tool")!=tool or combo.get("side")!=side:
		return _result(false,"没有发生变化。")
	var flag:String=combo.get("flag","")
	if not flag.is_empty() and not flags.has(flag):flags.append(flag)
	return _result(true,combo.get("description",""))
func _result(ok: bool, text: String) -> Dictionary:
	notice = text
	return {"ok":ok,"text":text}
func act(id: String) -> Dictionary:
	var action: Dictionary = {}
	for object in current().get("hotspots",[]):
		if object.get("id") == id:
			action = object
			break
	if action.is_empty():
		return _result(false,"这里没有可以进行的操作。")
	if action.has("reusable_flag") and flags.has(action.reusable_flag):
		scene = str(action.goto)
		selected = ""
		return _result(true, "门已经打开。")
	if action.has("dialogue"):
		return _dialogue(action)
	if action.has("once") and flags.has(action.once):
		return _result(true,action.get("repeat","这件事已经完成。"))
	for requirement in action.get("requires",[]):
		if not flags.has(requirement):
			return _result(false,action.get("blocked","还缺少关键线索。"))
	if action.has("item") and selected != action.item:
		return _result(false,action.get("blocked","试试背包中合适的物件。"))
	if action.get("wrong",false):
		return _result(false,action.get("text","似乎不对。"))
	if action.has("sequence"):
		var target: Array = action.sequence
		var symbol: String = action.id
		if sequence.size() >= target.size():
			sequence.clear()
		if target[sequence.size()] != symbol:
			sequence.clear()
			return _result(false,"色盘复位。再观察三张习作的先后关系。")
		sequence.append(symbol)
		if sequence.size() != target.size():
			return _result(true,"色盘：%s / %s" % [sequence.size(),target.size()])
		sequence.clear()
	for flag in action.get("flags",[]):
		if not flags.has(flag):
			flags.append(flag)
	for item in action.get("gain",[]):
		if not has_item(item) and not archived.has(item):
			inventory.append(item)
	for item in action.get("retire",[]):
		_retire(item)
	if action.has("item"):
		selected = ""
	if action.has("goto"):
		scene = str(action.goto)
		selected = ""
	var msg: String = action.get("text",current().get("intro",""))
	return _result(true,msg)
func _dialogue(action: Dictionary) -> Dictionary:
	var item_lines: Dictionary = action.get("item_dialogue", {})
	if item_lines.has(selected):
		var line: String = item_lines[selected]
		selected = ""
		return _result(true, line)
	for entry in action.get("flag_dialogue", []):
		var valid := true
		for f in entry.get("requires", []):
			if not flags.has(f): valid = false
		if valid: return _result(true, entry.text)
	for entry in action.dialogue:
		var stage_flags: Array = entry.get("flags", [])
		if stage_flags.is_empty() or not flags.has(stage_flags[0]):
			for f in stage_flags:
				if not flags.has(f): flags.append(f)
			return _result(true, entry.text)
	return _result(true, action.text)
func _retire(id: String):
	if inventory.has(id):
		inventory.erase(id)
		if not archived.has(id): archived.append(id)
	if selected == id: selected=""
func snapshot() -> Dictionary:
	return {"schema":SCHEMA,"scene":scene,"inventory":inventory.duplicate(),"archived":archived.duplicate(),"flags":flags.duplicate(),"sequence":sequence.duplicate()}
func restore(saved: Dictionary) -> bool:
	if saved.get("schema") != SCHEMA or not data.get("scenes",{}).has(saved.get("scene","")):
		return false
	for field in ["inventory","flags","sequence"]:
		if not saved.get(field) is Array:
			return false
	for item in saved.inventory:
		if not data.get("items",{}).has(item):
			return false
	if saved.sequence.size() > 2 or not Array(["blue","gold"]).slice(0,saved.sequence.size()) == saved.sequence:
		return false
	scene = saved.scene
	inventory = saved.inventory.duplicate()
	archived = saved.get("archived",[]).duplicate() if saved.get("archived",[]) is Array else []
	archived = archived.filter(func(id):return data.get("items",{}).has(id))
	for id in archived: inventory.erase(id)
	flags = saved.flags.duplicate()
	# Preserve existing solved or partially entered V0.3 palette sequences.
	if (not saved.sequence.is_empty() or flags.has("painting_ready") or flags.has("complete")) and not flags.has("pigment_seen"):flags.append("pigment_seen")
	if (scene in ["studio","painting"] or flags.has("studies_seen") or flags.has("painting_ready")) and not flags.has("studio_open"): flags.append("studio_open")
	if flags.has("studio_open"):
		_retire("key");_retire("card")
	sequence = saved.sequence.duplicate()
	selected = ""
	notice = current().get("intro","")
	return true
