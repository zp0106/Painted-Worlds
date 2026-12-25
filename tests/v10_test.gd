extends SceneTree
var fails:=0
func check(n:String,ok:bool):
 print("PASS " if ok else "FAIL ",n)
 if not ok:fails+=1
func _initialize():call_deferred("run")
func run():
 var s=load("res://core/story_state.gd").new();s.setup("res://content/mvp.json")
 check("26 principal scenes plus one windmill interior",s.data.scenes.size()==27)
 if not s.data.scenes.has("c1_entry"):quit(1);return
 s.scene="crossing";s.inventory=["letter","glass","old_photo"];s.flags=["cross_voice_seen","cross_mark_seen"]
 check("natural prologue to chapter one",s.act("cross").ok and s.scene=="c1_entry" and s.flags.has("prologue_complete"))
 check("old inventory inherited",s.inventory==["letter","glass","old_photo"])
 check("entry observation mandatory",not s.act("to_fork").ok)
 s.act("entry_frame");s.act("entry_tracks");check("entry to fork",s.act("to_fork").ok and s.scene=="c1_fork")
 check("blind route rejected",not s.act("fork_center").ok)
 s.act("fork_left");s.act("fork_right");s.act("fork_tracks");check("two adult tracks give legitimate path",s.act("fork_center").ok and s.scene=="c1_mill")
 check("can't turn mill blindly",not s.act("to_bridge").ok)
 s.act("mill_wings");s.act("mill_rope");s.act("mill_brake")
 check("windmill entrance",s.act("mill_enter").ok and s.scene=="c1_mill_inside")
 s.act("inside_note");s.act("inside_rope");s.act("inside_hook");s.act("inside_brake")
 s.inspect_item("mill_rope_item","front");s.inspect_item("mill_hook","front")
 check("build real brake tool",s.combine_pair("mill_rope_item","mill_hook").ok)
 s.select("mill_pull");check("release mill brake",s.act("inside_brake").ok and s.flags.has("c1_wind_free"))
 check("return from interior",s.act("inside_exit").ok and s.scene=="c1_mill")
 s.act("back_fork");check("wind state remains after return",s.flags.has("c1_wind_free") and s.act("fork_center").ok)
 check("proceed to bridge",s.act("to_bridge").ok and s.scene=="c1_bridge")
 check("bridge wrong click not pass",not s.act("to_path").ok)
 s.act("bridge_board");s.act("bridge_wedge");check("wedge acquired once",s.has_item("wood_wedge"));s.act("bridge_wedge");check("one wedge",s.inventory.count("wood_wedge")==1)
 s.select("wood_wedge");check("uninspected wedge blocked",not s.act("bridge_board").ok)
 s.inspect_item("wood_wedge","front");s.act("bridge_board");check("bridge fixed and temporary wedge retired",s.flags.has("c1_bridge_fixed") and not s.has_item("wood_wedge"))
 s.act("bridge_tracks");check("path reached",s.act("to_path").ok and s.scene=="c1_path")
 check("blind track choice rejected",not s.act("real_track").ok)
 s.act("path_moon");s.act("path_shadow");s.act("path_warm");check("shadow path does not pass",not s.act("false_track").ok)
 check("real tracks continue",s.act("real_track").ok and s.scene=="c1_house")
 s.act("house_shoes");s.act("house_window");check("house knock",s.act("house_knock").ok and s.scene=="c1_porch")
 s.act("porch_coats");s.act("porch_mara");check("kitchen entered",s.act("to_kitchen").ok and s.scene=="c1_kitchen")
 s.select("old_photo");s.act("kitchen_table");check("photo cannot bypass observation",not s.flags.has("c1_photo_matched"))
 s.act("kitchen_table");s.act("kitchen_cups");s.act("kitchen_chair");s.inspect_item("old_photo","front");s.select("old_photo");check("photo matches, stays reusable",s.act("kitchen_table").ok and s.has_item("old_photo") and s.flags.has("c1_photo_matched"))
 check("stage can complete",s.act("stage_done").ok and s.flags.has("c1_part1_complete"))
 check("stage completion status persists",s.restore(s.snapshot()) and s.scene=="c1_kitchen" and s.flags.has("c1_photo_matched"))
 s.act("back_porch");check("can backtrack after stage",s.scene=="c1_porch" and s.flags.has("c1_photo_matched"))
 check("chapter music map",s.data.audio.music.get("chapter_1","")=="chapter_1.ogg")
 var a=load("res://core/audio_library.gd").new();root.add_child(a);a.setup(s.data.audio);a.music_on=true;a.activate("prologue");a.activate("chapter_1");await process_frame
 check("crossfade targets chapter one",a.requested_chapter=="chapter_1" and a.music.stream.resource_path.ends_with("chapter_1.ogg"))
 a.action("box_left");check("effects never reset chapter music",a.requested_chapter=="chapter_1")
 await create_timer(2.9).timeout
 check("old stream stops after equal-power fade",not a.outgoing.playing and a.outgoing.stream==null and a.music.playing and absf(a.music.volume_db-(-13.0))<.1)
 a.toggle_music();check("mute stops both music players",not a.music.playing and not a.outgoing.playing);a.queue_free();a=null;await process_frame;await create_timer(.18).timeout
 print("V10 failures ",fails);quit(1 if fails else 0)
