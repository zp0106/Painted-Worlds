extends SceneTree
var fails:=0
func check(label:String,ok:bool):
 print("PASS " if ok else "FAIL ",label)
 if not ok:fails+=1
func _initialize():
 call_deferred("run")
func run():
 var s=load("res://core/story_state.gd").new();s.setup("res://content/mvp.json")
 check("same 18 scenes and 13 items",s.data.scenes.size()==18 and s.data.items.size()==13)
 check("letter reveal belongs to letter not lamp",s.data.items.letter.get("reveal",{}).get("flag","")=="letter_seen")
 check("station feedback is a paper overlay",s.data.scenes.station.get("state_overlays",[]).size()==1 and s.data.scenes.station.state_overlays[0].get("icon","")=="v093_station_letter_reveal")
 check("letter reveal unreached before actual illumination",not s.flags.has("letter_seen"))
 s.select("letter");check("light reveals original letter",s.act("lamp").ok and s.flags.has("letter_seen") and s.has_item("letter"))
 var seen=s.inspect_item("letter","back")
 check("letter can recheck the revealed iris after light",seen.ok and seen.text.contains("鸢尾"))
 check("actual photo target has speaking NPC profile",s.data.scenes.album.get("npc_profiles",{}).has("show_mara"))
 s.scene="album";s.inventory=["old_photo"];s.flags=[]
 check("unshown photo cannot unlock flower shop",not s.act("to_florist").ok)
 s.select("old_photo");check("Mara receives photo, still retained",s.act("show_mara").ok and s.has_item("old_photo") and s.flags.has("photo_shown"))
 check("Mara stays to speak before departure",not s.flags.has("mara_album_departed"))
 check("Mara unlocks flower shop and returns to counter",s.act("to_florist").ok and s.scene=="florist" and s.flags.has("mara_album_departed"))
 s.scene="album";s.select("old_photo")
 check("return to album cannot speak to absent Mara",not s.act("show_mara").ok)
 check("departed portrait and NPC hitbox both removed",s.current().art=="album_departed.jpg" and not s.current().npc_profiles.has("show_mara") and not s.current().hotspots.any(func(h):return h.id=="show_mara"))
 s.scene="inn";check("Mara still present at the original counter",s.current().art=="inn.jpg" and not s.current().npc_profiles.is_empty());s.scene="album"
 check("departed state persists after save restore",s.restore(s.snapshot()) and s.flags.has("mara_album_departed"))
 s.flags.erase("mara_album_departed");check("migrate previously completed photo dialogue",s.restore(s.snapshot()) and s.flags.has("mara_album_departed"))
 s.scene="studies";s.flags=["optics_aligned"]
 check("cannot blindly select right",not s.act("study_match_right").ok and s.scene=="studies")
 s.act("study_left");check("one observation still insufficient",not s.act("study_match_right").ok)
 s.act("study_right");check("wrong left remains blocked",not s.act("study_match_left").ok)
 check("correct right selects and advances",s.act("study_match_right").ok and s.flags.has("study_match") and s.scene=="portal")
 s.scene="studies";check("prior solved study save can continue",s.restore(s.snapshot()) and s.act("to_portal").ok and s.scene=="portal")
 s.scene="desk";s.flags=["portrait_seen"];s.journal=[{"id":"action:portrait","title":"无名习作","text":"旧的空椅描述"}]
 check("old journal migrates current narrative meaning",s.restore(s.snapshot()) and s.journal[0].text.contains("等待"))
 print("V093 failures ",fails);quit(1 if fails else 0)
