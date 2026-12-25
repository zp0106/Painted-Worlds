extends SceneTree
var fail:=0
func check(label:String,ok:bool):
 print("PASS " if ok else "FAIL ",label)
 if not ok:fail+=1
func run():
 var s=load("res://core/story_state.gd").new();s.setup("res://content/mvp.json")
 check("exact prologue length",s.data.scenes.keys().filter(func(id):return not str(id).begins_with("c1_")).size()==18)
 check("no extra cross chapter items",s.data.items.keys().filter(func(id):return s.data.items[id].get("chapter","prologue")=="prologue").size()==13)
 check("no unnecessary hat or bandage",not s.data.scenes.desk.hotspots[0].text.contains("帽") and not s.data.scenes.desk.hotspots[0].text.contains("绷带"))
 check("lamp physical mount hotspot",s.data.scenes.lamp_repair.hotspots[1].rect.map(func(v):return int(v))==[548,89,86,112])
 check("tools drawer on storage unit",s.data.scenes.tools.hotspots[1].rect.map(func(v):return int(v))==[531,338,389,88])
 check("optics physical lamp mechanism",s.data.scenes.optics.hotspots[2].rect.map(func(v):return int(v))==[606,302,79,67])
 check("portal dark-window aligned",s.data.scenes.portal.hotspots[1].rect.map(func(v):return int(v))==[538,211,85,82])
 var old=s.snapshot();old.scene="desk";old.flags=["portrait_seen"];old.journal=[{"id":"action:portrait","title":"无名习作","text":"帽子和绷带仍在空椅。"}]
 check("old save restore",s.restore(old))
 check("previous still-life journal updated",s.journal.size()==1 and not s.journal[0].text.contains("绷带"))
 check("wide menu composition included",ResourceLoader.exists("res://art/title-wide.jpg"))
 for scene_id in s.data.scenes:
  var sc:Dictionary=s.data.scenes[scene_id]
  check("art exists "+scene_id,ResourceLoader.exists("res://art/"+sc.art))
  for overlay in sc.get("state_overlays",[]):
   if overlay.has("icon"):check("overlay asset "+overlay.icon,ResourceLoader.exists("res://assets/items/"+overlay.icon+".svg"))
  for h in sc.hotspots:
   var r:Array=h.rect
   check("inside canvas "+scene_id+"/"+h.id,r[0]>=0 and r[1]>=0 and r[0]+r[2]<=1000 and r[1]+r[3]<=560)
  check("guides restricted to actual ground evidence "+scene_id,sc.get("guide_points",[]).is_empty() or scene_id in ["c1_path","c1_rainhall"])
 print("V092 design failures ",fail)
 quit(1 if fail else 0)
func _initialize():call_deferred("run")
