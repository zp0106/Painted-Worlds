extends RefCounted
## Only released IDs can load a model/view; no path from save data is executed.
const MODULES={
 "postmark":"1112","ledger":"1112",
 "workbench":"1314","rainmemory":"1516",
 "truth":"1922","exitlight":"1922",
 "deposit_deduction":"130","trail_deduction":"trail132","photo_fragment":"photo130"
}
static func known(id:String)->bool:
 return MODULES.has(id)
static func model(id:String):
 if not known(id):return null
 var path="res://core/puzzles_"+str(MODULES[id])+".gd"
 return load(path) if ResourceLoader.exists(path) else null
static func view(id:String):
 if not known(id):return null
 var path="res://ui/puzzles_"+str(MODULES[id])+".gd"
 return load(path) if ResourceLoader.exists(path) else null
static func valid_progress(value)->bool:
 return value is Dictionary and JSON.stringify(value).length()<=16000
