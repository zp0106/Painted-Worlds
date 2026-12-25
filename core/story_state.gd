extends RefCounted
## Data-driven interaction engine: scene, item, flag, sequence, save.
const SCHEMA := 1
const PuzzleRegistry=preload("res://core/puzzle_registry.gd")
var data: Dictionary = {}
var scene: String = ""
var inventory: Array = []
var archived: Array = []
var flags: Array = []
var sequence: Array = []
var journal: Array = []
var mechanisms: Dictionary = {}
var puzzle_progress: Dictionary = {}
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
	journal = []
	mechanisms = {}
	puzzle_progress = {}
	selected = ""
	notice = current().get("intro","")
func _visible(action:Dictionary)->bool:
	if action.has("visible_when") and not flags.has(action.visible_when):return false
	for forbidden in action.get("visible_unless",[]):
		if flags.has(forbidden):return false
	return true
func current() -> Dictionary:
	var base:Dictionary=data.get("scenes",{}).get(scene,{})
	for variant in base.get("variants",[]):
		var matches:=true
		if variant.has("when") and not flags.has(variant.when):matches=false
		for required in variant.get("when_all",[]): 
			if not flags.has(required):matches=false
		for forbidden in variant.get("unless",[]):
			if flags.has(forbidden):matches=false
		if not matches:continue
		var view:Dictionary=base.duplicate()
		for key in ["art","intro","hint"]:
			if variant.has(key):view[key]=variant[key]
		var hidden:Array=variant.get("hide_hotspots",[])
		view.hotspots=base.get("hotspots",[]).filter(func(h):return not hidden.has(h.id) and _visible(h))
		var profiles:Dictionary=base.get("npc_profiles",{}).duplicate()
		for id in variant.get("hide_npcs",[]):profiles.erase(id)
		view.npc_profiles=profiles
		return view
	var view:Dictionary=base.duplicate()
	view.hotspots=base.get("hotspots",[]).filter(func(h):return _visible(h))
	return view
func _go(destination:String):
	for departure in current().get("departures",[]):
		if flags.has(departure.get("when","")) and not flags.has(departure.flag):flags.append(departure.flag)
	scene=destination
func chapter() -> String:
	return str(current().get("chapter","prologue"))
func has_item(id: String) -> bool:
	return inventory.has(id)
func select(id: String):
	selected = "" if selected == id or not has_item(id) else id
## Archived clues can be inspected but are never current usable items.
func can_inspect(id:String)->bool:
	return data.get("items",{}).has(id) and (has_item(id) or archived.has(id))
func inspect_item(id:String,side:String)->Dictionary:
	if not can_inspect(id) or not side in ["front","back"]:return _result(false,"没有这件道具。","missing_item")
	var info:Dictionary=data.items[id]
	var observation="inspected:"+id+":"+side
	if not flags.has(observation):flags.append(observation)
	var text:String=info.get("back_description",info.description) if side=="back" else info.description
	var reveal:Dictionary=info.get("reveal",{})
	if not reveal.is_empty() and side==reveal.get("side","back") and flags.has(reveal.get("flag","")):
		text=str(reveal.get("description",text))
		# An already inspected face can gain a visible clue; refresh only that fact.
		for entry in journal:
			if entry.get("id","")=="item:"+id+":"+side:entry.text=text
	_remember("item:"+id+":"+side,info.name,text)
	return _result(true,text)
## Order-independent, data-driven recipes. UI never receives suggested partners.
func combine_pair(a:String,b:String)->Dictionary:
	if a==b or not has_item(a) or not has_item(b):return _result(false,"没有发生变化。","wrong_item")
	for recipe in data.get("combinations",[]):
		var pair:Array=recipe.get("items",[])
		if pair.size()!=2 or not pair.has(a) or not pair.has(b):continue
		var token="combined:"+str(recipe.get("id",""))
		if recipe.get("once",true) and flags.has(token):return _result(false,"没有发生变化。","wrong_item")
		var valid=true
		for requirement in recipe.get("requires",[]):
			if not flags.has(requirement):valid=false
		for item in recipe.get("consume",[]):
			if not has_item(item):valid=false
		for item in recipe.get("gain",[]):
			if not data.items.has(item) or has_item(item) or archived.has(item):valid=false
		if not valid:return _result(false,"没有发生变化。","wrong_item")
		for item in recipe.get("consume",[]):_retire(item)
		for item in recipe.get("gain",[]):inventory.append(item)
		for flag in recipe.get("flags",[]):
			if not flags.has(flag):flags.append(flag)
		if not flags.has(token):flags.append(token)
		selected=""
		var reveal:String=recipe.get("reveal_item","")
		var result_items:Array=recipe.get("gain",[])
		var title:String=data.items.get(reveal,{}).get("name","组合结果")
		_remember(token,title,recipe.get("journal",recipe.get("text","")))
		var result=_result(true,recipe.get("text","组合完成。"))
		result["reveal_item"]=reveal
		result["reveal_side"]=recipe.get("reveal_side","front")
		result["gain"]=result_items.duplicate()
		result["used"]=[a,b]
		return result
	return _result(false,"没有发生变化。","wrong_item")
func transition_text(from_scene:String,to_scene:String)->String:
	return data.get("transitions",{}).get(from_scene+">"+to_scene,"")
func remember_transition(from_scene:String,to_scene:String):
	var value=transition_text(from_scene,to_scene)
	_remember("transition:"+from_scene+">"+to_scene,data.scenes[to_scene].get("location",""),value)
func _remember(id:String,title:String,text:String):
	if text.is_empty():return
	for entry in journal:
		if entry.get("id","")==id:return
	journal.append({"id":id,"title":title,"text":text})
	if journal.size()>64:journal.pop_front()
func _result(ok: bool, text: String, kind: String="") -> Dictionary:
	notice = text
	return {"ok":ok,"text":text,"kind":kind if not kind.is_empty() else ("ok" if ok else "blocked")}
func act(id: String) -> Dictionary:
	var action: Dictionary = {}
	for object in current().get("hotspots",[]):
		if object.get("id") == id and _visible(object):
			action = object
			break
	if action.is_empty():
		return _result(false,"这里没有可以进行的操作。","wrong_target")
	if action.has("alias"):return act(str(action.alias))
	if action.has("reusable_flag") and flags.has(action.reusable_flag):
		_go(str(action.goto))
		selected = ""
		return _result(true, action.get("text","通路已经打开。"))
	# A physical target can accept several appropriate items; ordinary observation
	# follows the current state rather than replaying stale text.
	var item_variants:Array=action.get("item_variants",[]).duplicate()
	if action.has("item_variant"):item_variants.append(action.item_variant)
	var used_variant=false
	for variant in item_variants:
		if selected!=variant.get("item","") or selected.is_empty():continue
		var observed_flag:String=str(variant.get("observe_flag",""))
		if not observed_flag.is_empty() and not flags.has(observed_flag):continue
		action=variant.duplicate(true);used_variant=true;break
	if not used_variant:
		for variant in action.get("state_variants",[]):
			if flags.has(variant.get("when","")):
				return _result(true,variant.get("text",""))
	if action.has("dialogue"):
		var response=_dialogue(action)
		if response.ok and action.get("remember",false):_remember("npc:"+str(response.text).sha256_text(),action.label,response.text)
		return response
	if action.has("once") and flags.has(action.once):
		return _result(true,action.get("repeat","这件事已经完成。"))
	for requirement in action.get("requires",[]):
		if not flags.has(requirement):
			return _result(false,action.get("blocked_by",{}).get(requirement,action.get("blocked","还缺少关键线索。")),"missing_clue")
	if action.has("item") and selected != action.item:
		if action.has("item_hint"):return _result(false,action.item_hint,"missing_item")
		return _result(false,"还没有选中道具。" if selected.is_empty() else "这件道具与目标不匹配。","missing_item" if selected.is_empty() else "wrong_item")
	if action.get("wrong",false):
		return _result(false,action.get("text","似乎不对。"),"wrong_target")
	if action.has("puzzle_id"):
		var puzzle_id:String=action.puzzle_id
		if flags.has("puzzle_complete:"+puzzle_id):return _result(true,action.get("repeat","这件事已经完成。"))
		if PuzzleRegistry.model(puzzle_id)==null:return _result(false,"机关暂不可用。","wrong_target")
		var launch=_result(true,action.get("prompt","仔细观察。"),"puzzle");launch["puzzle_id"]=puzzle_id
		return launch
	if action.has("mechanism"):
		var mode:Dictionary=action.mechanism
		var group:String=mode.group;var slot:String=mode.slot
		if not mechanisms.has(group):mechanisms[group]={}
		var values:Dictionary=mechanisms[group]
		values[slot]=(int(values.get(slot,0))+1)%maxi(2,int(mode.get("states",4)))
		return _result(true,"机关转动。","progress")
	if action.has("check_mechanism"):
		var check:Dictionary=action.check_mechanism
		var values:Dictionary=mechanisms.get(check.group,{})
		for slot in check.target:
			if int(values.get(slot,0))!=int(check.target[slot]):
				return _result(false,"机关没有产生预期变化。再观察附近的线索。","wrong_order")
	if action.has("sequence"):
		var target: Array = action.sequence
		var symbol: String = action.id
		if sequence.size() >= target.size():
			sequence.clear()
		if target[sequence.size()] != symbol:
			sequence.clear()
			return _result(false,"顺序不符，色盘已复位。再核对发现的线索。","wrong_order")
		sequence.append(symbol)
		if sequence.size() != target.size():
			return _result(true,"色盘：%s / %s" % [sequence.size(),target.size()],"progress")
		sequence.clear()
	return _apply_action(action,id)

func _puzzle_action(puzzle_id:String)->Dictionary:
	for candidate in current().get("hotspots",[]):
		if candidate.get("puzzle_id","")==puzzle_id and _visible(candidate):return candidate
	return {}
func _puzzle_requirements_met(action:Dictionary)->bool:
	if action.is_empty():return false
	for requirement in action.get("requires",[]):
		if not flags.has(requirement):return false
	if action.has("item") and selected!=action.item:return false
	return true
func puzzle_state(puzzle_id:String)->Dictionary:
	var model=PuzzleRegistry.model(puzzle_id)
	if model==null:return {}
	var initial:Dictionary=model.initial(puzzle_id)
	var saved=puzzle_progress.get(puzzle_id,{})
	if PuzzleRegistry.valid_progress(saved):
		for key in initial:
			if saved.has(key) and (typeof(initial[key])==typeof(saved[key]) or (typeof(initial[key]) in [TYPE_INT,TYPE_FLOAT] and typeof(saved[key]) in [TYPE_INT,TYPE_FLOAT])):
				initial[key]=saved[key]
	return initial.duplicate(true)
func update_puzzle(puzzle_id:String,progress:Dictionary)->bool:
	if not _puzzle_requirements_met(_puzzle_action(puzzle_id)) or flags.has("puzzle_complete:"+puzzle_id) or not PuzzleRegistry.valid_progress(progress) or PuzzleRegistry.model(puzzle_id)==null:return false
	puzzle_progress[puzzle_id]=progress.duplicate(true)
	return true
func complete_puzzle(puzzle_id:String,progress:Dictionary)->Dictionary:
	var action=_puzzle_action(puzzle_id)
	if not _puzzle_requirements_met(action):return _result(false,"还缺少关键线索。","missing_clue")
	if flags.has("puzzle_complete:"+puzzle_id):return _result(true,action.get("repeat","这件事已经完成。"))
	var model=PuzzleRegistry.model(puzzle_id)
	if model==null or not PuzzleRegistry.valid_progress(progress) or not model.check(puzzle_id,progress):return _result(false,"机关没有产生预期变化。","wrong_order")
	puzzle_progress[puzzle_id]=progress.duplicate(true)
	flags.append("puzzle_complete:"+puzzle_id)
	return _apply_action(action,str(action.id))

func _apply_action(action:Dictionary,id:String)->Dictionary:
	for flag in action.get("flags",[]):
		if not flags.has(flag):
			flags.append(flag)
	for flag in action.get("remove_flags",[]):
		flags.erase(flag)
	for item in action.get("gain",[]):
		if not has_item(item) and not archived.has(item):
			inventory.append(item)
	for item in action.get("retire",[]):
		_retire(item)
	if action.has("item"):
		selected = ""
	if action.has("goto"):
		_go(str(action.goto))
		selected = ""
	var msg: String = action.get("text",current().get("intro",""))
	if action.get("remember",false):_remember("action:"+str(action.get("remember_id",id)),action.label,msg)
	var result=_result(true,msg)
	if action.has("feedback"):result["feedback"]=action.feedback
	return result
func _dialogue(action: Dictionary) -> Dictionary:
	var item_lines: Dictionary = action.get("item_dialogue", {})
	if item_lines.has(selected):
		var entry=item_lines[selected]
		selected = ""
		if entry is Dictionary:
			for flag in entry.get("flags",[]):
				if not flags.has(flag):flags.append(flag)
			return _result(true,str(entry.get("text","")))
		return _result(true,str(entry))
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
	return {"schema":SCHEMA,"rules_version":data.get("rules_version","1.2"),"scene":scene,"inventory":inventory.duplicate(),"archived":archived.duplicate(),"flags":flags.duplicate(),"sequence":sequence.duplicate(),"journal":journal.duplicate(true),"mechanisms":mechanisms.duplicate(true),"puzzle_progress":puzzle_progress.duplicate(true)}
func restore(saved: Dictionary) -> bool:
	var destination:String=str(saved.get("scene",""))
	if destination=="c1_truth" and not data.get("scenes",{}).has(destination):destination="c1_hiddenroom"
	if saved.get("schema") != SCHEMA or not data.get("scenes",{}).has(destination):
		return false
	for field in ["inventory","flags","sequence"]:
		if not saved.get(field) is Array:
			return false
	for item in saved.inventory:
		if not data.get("items",{}).has(item):
			return false
	if saved.sequence.size() > 2 or not Array(["blue","gold"]).slice(0,saved.sequence.size()) == saved.sequence:
		return false
	scene = destination
	inventory = saved.inventory.duplicate()
	archived = saved.get("archived",[]).duplicate() if saved.get("archived",[]) is Array else []
	archived = archived.filter(func(id):return data.get("items",{}).has(id))
	for id in archived: inventory.erase(id)
	flags = saved.flags.duplicate()
	# V1.0 completed this location using the original quick brake action.
	# Offer optional repair in the existing scene without erasing progress.
	if flags.has("c1_wind_free") and not flags.has("combined:mill_pull_build") and not flags.has("c1_replay_active"):
		if not flags.has("c1_legacy_mill"):flags.append("c1_legacy_mill")
	if flags.has("combined:mill_pull_build") and not flags.has("c1_replay_active"):
		flags.erase("c1_legacy_mill")
	# Preserve already progressed V1.1 saves, including GM snapshots. A latch-only
	# observation at the window never grants the newly required cleared-glass state.
	var after_porch := scene in ["c1_kitchen","c1_living","c1_window","c1_pantry","c1_desk","c1_yard","c1_workshop","c1_bedroom","c1_clock"] or flags.has("c1_photo_matched") or flags.has("c1_part1_complete") or flags.has("c1_husband_waiting")
	if after_porch and flags.has("c1_porch_entered") and not flags.has("c1_porch_departed"):flags.append("c1_porch_departed")
	var after_window := scene in ["c1_pantry","c1_desk","c1_yard","c1_workshop","c1_bedroom","c1_clock"] or flags.has("c1_postmark_proven") or flags.has("c1_dates_linked") or flags.has("c1_latch_repaired")
	if after_window and flags.has("c1_window_view") and not flags.has("c1_window_clear"):flags.append("c1_window_clear")
	# Old saves have already completed this conversation; do not resurrect Mara at the album.
	if flags.has("photo_shown") and not flags.has("mara_album_departed"):flags.append("mara_album_departed")
	# Preserve existing solved or partially entered V0.3 palette sequences.
	if (not saved.sequence.is_empty() or flags.has("painting_ready") or flags.has("complete")) and not flags.has("pigment_seen"):flags.append("pigment_seen")
	if (scene in ["studio","painting"] or flags.has("studies_seen") or flags.has("painting_ready")) and not flags.has("studio_open"): flags.append("studio_open")
	if flags.has("studio_open"):
		_retire("key")
		# V0.4/V0.5 retired the card too early. Restore only already-owned evidence.
		if not flags.has("painting_ready") and not flags.has("complete"):
			archived.erase("card")
			if not inventory.has("card"):inventory.append("card")
	if flags.has("painting_ready") or flags.has("complete"):_retire("card")
	journal=[]
	if saved.get("journal",[]) is Array:
		for entry in saved.get("journal",[]):
			if entry is Dictionary and entry.get("id") is String and entry.get("title") is String and entry.get("text") is String:
				_remember(entry.id,entry.title,entry.text)
	# Recover only facts proved by flags, never invent an unseen dialogue.
	if journal.is_empty():
		for scene_id in data.scenes:
			for action in data.scenes[scene_id].get("hotspots",[]):
				var fs:Array=action.get("flags",[])
				if action.get("remember",false) and not action.has("dialogue") and not fs.is_empty() and flags.has(fs[0]):
					_remember("action:"+str(action.id),action.label,action.get("text",""))
		if flags.has("pigment_seen"):
			for recipe in data.get("combinations",[]):
				if recipe.get("id","")=="pigment_card":_remember("combined:pigment_card",data.items.card.name,recipe.get("journal",""))
	# A completed legacy revelation is already a completed once-only recipe.
	if flags.has("pigment_seen") and not flags.has("combined:pigment_card"):flags.append("combined:pigment_card")
	mechanisms={}
	if saved.get("mechanisms",{}) is Dictionary:
		for group in saved.get("mechanisms",{}):
			if saved.mechanisms[group] is Dictionary:
				mechanisms[group]={}
				for slot in saved.mechanisms[group]:mechanisms[group][slot]=clampi(int(saved.mechanisms[group][slot]),0,3)
	# Refresh already discovered evidence without granting new clues.
	journal=journal.filter(func(entry):return entry.id not in ["action:fork_left","action:fork_right","action:fork_left_route","action:fork_right_route"])
	var revised_places={"fork_tracks":"c1_fork","path_shadow":"c1_path","path_moon":"c1_path","path_warm":"c1_path"}
	for entry in journal:
		if entry.id=="transition:crossing>c1_entry":entry.text=transition_text("crossing","c1_entry")
		if entry.id=="transition:c1_entry>c1_fork":
			entry.title=data.scenes.c1_fork.location;entry.text=transition_text("c1_entry","c1_fork")
		if entry.id=="transition:c1_mill>c1_fork":
			entry.title=data.scenes.c1_fork.location;entry.text=transition_text("c1_mill","c1_fork")
		if not str(entry.id).begins_with("action:"):continue
		var action_id:String=str(entry.id).trim_prefix("action:")
		if revised_places.has(action_id):
			for clue in data.scenes[revised_places[action_id]].hotspots:
				if clue.id==action_id:
					entry.title=clue.label;entry.text=clue.text
	for entry in journal:
		if entry.id=="action:flower_receipt" and flags.has("flower_receipt"):
			for a in data.scenes.florist.hotspots:
				if a.id=="flower_receipt":entry.text=a.text
		if entry.id=="action:portrait" and flags.has("portrait_seen"):
			for a in data.scenes.desk.hotspots:
				if a.id=="portrait":entry.text=a.text
		if entry.id=="item:old_photo:back" and flags.has("inspected:old_photo:back"):
			entry.text=data.items.old_photo.back_description
	puzzle_progress={}
	if saved.get("puzzle_progress",{}) is Dictionary:
		for puzzle_id in saved.get("puzzle_progress",{}):
			if puzzle_id is String and PuzzleRegistry.known(puzzle_id) and PuzzleRegistry.valid_progress(saved.puzzle_progress[puzzle_id]):
				puzzle_progress[puzzle_id]=_normalize_puzzle_numbers(saved.puzzle_progress[puzzle_id])
	# V1.3 changes the physical items used in later scenes. Credit only a
	# stage the old save actually completed, not arbitrary new puzzle answers.
	if str(saved.get("rules_version","")) not in ["1.3","1.3.1","1.3.2"] and data.get("rules_version","") in ["1.3","1.3.1","1.3.2"]:
		if flags.has("deposit"):
			_migration_flag("puzzle_complete:deposit_deduction")
			_migration_flag("ledger_seen")
			_migration_flag("signs")
		if flags.has("photo_joined"):_migration_flag("puzzle_complete:photo_fragment")
		if flags.has("painting_ready"):_retire("glass")
		if flags.has("c1_wind_free"):
			_migration_flag("c1_inside_note")
			_migration_item("mill_note")
		if flags.has("c1_path_proven"):
			_migration_flag("puzzle_complete:trail_deduction")
			_retire("mill_note")
		if flags.has("c1_postmark_proven") and not flags.has("c1_words_found") and not flags.has("c1_notice_dried"):_migration_item("blotter")
		if flags.has("c1_latch_repaired"):
			_migration_flag("c1_driver_taken")
			_migration_item("flat_driver")
			if not flags.has("c1_window_fixed"):_migration_item("window_latch")
		if flags.has("c1_rain_letter") and not flags.has("c1_words_found") and not flags.has("c1_notice_dried"):_migration_item("wet_notice")
		if flags.has("c1_words_found"):
			_migration_flag("c1_lamp_lit")
			_migration_flag("c1_matches_taken")
			_migration_flag("c1_notice_dried")
			_migration_item("dry_notice")
		if flags.has("c1_truth_proven"):
			_retire("dry_notice")
			_migration_item("hospital_notice")
	if str(saved.get("rules_version","")) not in ["1.3.1","1.3.2"] and data.get("rules_version","") in ["1.3.1","1.3.2"]:
		var pickups={"deposit_key_taken":"key","deposit_glass_taken":"glass","deposit_card_taken":"card","seal_taken":"moon_seal","photo_left_taken":"photo_left","album_photo_taken":"old_photo","repair_key_taken":"repair_key","lamp_lens_taken":"lamp_lens","brass_ring_taken":"brass_ring","blotter_taken":"blotter","window_latch_taken":"window_latch","hospital_notice_taken":"hospital_notice"}
		for flag in pickups:
			if inventory.has(pickups[flag]) or archived.has(pickups[flag]):_migration_flag(flag)
		if flags.has("deposit"):
			for flag in ["deposit_key_taken","deposit_glass_taken","deposit_card_taken"]:_migration_flag(flag)
		if flags.has("plate_found"):_migration_flag("drawer_open")
		if flags.has("photo_joined") and (inventory.has("old_photo") or archived.has("old_photo")):_migration_flag("album_photo_taken")
		if (flags.has("deposit") or inventory.has("glass") or archived.has("glass")) and not flags.has("ring_found") and not flags.has("relief_revealed"):
			archived.erase("glass");_migration_item("glass")
	if str(saved.get("rules_version",""))!="1.3.2" and data.get("rules_version","")=="1.3.2":
		if flags.has("c1_wind_free"):_retire("mill_note")
		if not flags.has("c1_path_proven"):puzzle_progress.erase("trail_deduction")
		if flags.has("c1_words_found"):
			_migration_flag("c1_curtain_open")
			_migration_flag("c1_lamp_lit")
		for entry in journal:
			if entry.id=="action:inside_note":entry.text="维修图：铁钩穿入刹杆铁眼，短绳固定钩柄后下拉。"
	sequence = saved.sequence.duplicate()
	selected = ""
	notice = current().get("intro","")
	return true

func _migration_flag(id:String):
	if not flags.has(id):flags.append(id)
func _migration_item(id:String):
	if data.items.has(id) and not inventory.has(id) and not archived.has(id):inventory.append(id)

# Godot JSON decodes all numbers as floats. Puzzle inputs are discrete steps;
# restore whole numbers losslessly so reopened states compare and render exactly.
func _normalize_puzzle_numbers(v:Variant)->Variant:
	if v is float and is_finite(v) and v==floor(v):return int(v)
	if v is Array:
		var out:Array=[]
		for item in v:out.append(_normalize_puzzle_numbers(item))
		return out
	if v is Dictionary:
		var out:Dictionary={}
		for key in v:out[key]=_normalize_puzzle_numbers(v[key])
		return out
	return v
