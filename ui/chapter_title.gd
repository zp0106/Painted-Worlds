extends Control
## Canonical chapter titles from docs/story/Story_Outline_V0.1.md.
## Chapter identity is distinct from narrative bridges; flags persist in schema 1.
const P=preload("res://ui/palette.gd")
const ORDER=["prologue","chapter_1","chapter_2","chapter_3","chapter_4","epilogue"]
const TITLES={
 "prologue":["序章","不记得悲伤的人"],
 "chapter_1":["第一章","麦田尽头的月光"],
 "chapter_2":["第二章","画室里的契约"],
 "chapter_3":["第三章","没有悲伤的小镇"],
 "chapter_4":["第四章","最后一幅自画像"],
 "epilogue":["终章","尚未完成的画"]
}
const SEEN_PREFIX="chapter_title_seen:"
var shade:ColorRect
var typography:Control
var chapter_label:Label
var heading:Label
var divider:ColorRect
static func text_for(chapter:String)->Array:
 return TITLES.get(chapter,[])
static func should_show(state,chapter:String)->bool:
 return TITLES.has(chapter) and not state.flags.has(SEEN_PREFIX+chapter)
static func mark_seen(state,chapter:String)->bool:
 if not should_show(state,chapter):return false
 state.flags.append(SEEN_PREFIX+chapter);return true
static func migrate_resume(state)->bool:
 # Current chapter and actual prior visit evidence identify migrated saves.
 # Older prologue-only builds also set prologue_complete without entering c1.
 var furthest:=ORDER.find(state.chapter())
 for flag in state.flags:
  for i in range(1,5):
   if str(flag).begins_with("c"+str(i)+"_"):furthest=maxi(furthest,i)
 # Transition journal can independently establish a previously visited chapter.
 for entry in state.journal:
  var key:String=str(entry.get("id",""))
  if not key.begins_with("transition:") or not key.contains(">"):continue
  var destination:String=key.get_slice(">",1)
  var scene:Dictionary=state.data.get("scenes",{}).get(destination,{})
  if not scene.is_empty():furthest=maxi(furthest,ORDER.find(scene.get("chapter","prologue")))
 var changed:=false
 for i in range(furthest+1):
  if mark_seen(state,ORDER[i]):changed=true
 return changed
func present(chapter:String):
 var words:Array=text_for(chapter)
 if words.is_empty():return
 mouse_filter=Control.MOUSE_FILTER_STOP
 set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
 shade=ColorRect.new();shade.color=Color("#121d27");shade.mouse_filter=Control.MOUSE_FILTER_STOP;add_child(shade)
 typography=Control.new();typography.mouse_filter=Control.MOUSE_FILTER_IGNORE;add_child(typography)
 chapter_label=P.label(typography,words[0],Vector2.ZERO,Vector2(500,54),32,P.GOLD)
 heading=P.label(typography,words[1],Vector2.ZERO,Vector2(700,88),48,P.PALE)
 chapter_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;heading.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
 divider=ColorRect.new();divider.color=Color(0.75,0.60,0.38,.72);divider.mouse_filter=Control.MOUSE_FILTER_IGNORE;typography.add_child(divider)
 resized.connect(_arrange);_arrange()
 modulate.a=0.0;typography.modulate.a=0.0
 var intro=create_tween().set_trans(Tween.TRANS_SINE)
 intro.tween_property(self,"modulate:a",1.0,.35)
 intro.tween_property(typography,"modulate:a",1.0,.55)
 intro.tween_interval(1.5)
 intro.tween_property(typography,"modulate:a",0.0,.40)
 await intro.finished
func _arrange():
 if not is_instance_valid(shade):return
 shade.size=size;typography.size=size
 var middle:=size.y*.45
 chapter_label.position=Vector2((size.x-500)/2,middle-68)
 heading.position=Vector2((size.x-700)/2,middle+10)
 divider.position=Vector2((size.x-78)/2,middle);divider.size=Vector2(78,1.5)
func finish():
 var fade=create_tween().set_trans(Tween.TRANS_SINE);fade.tween_property(self,"modulate:a",0.0,.40);await fade.finished
 queue_free()
