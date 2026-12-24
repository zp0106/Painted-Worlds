extends SceneTree
var failed:=0
func check(n:String,ok:bool):
	print("PASS " if ok else "FAIL ",n)
	if not ok:failed+=1
func _initialize():call_deferred("run")
func run():
	var s=load("res://core/story_state.gd").new();s.setup("res://content/mvp.json")
	var a=load("res://core/audio_library.gd").new();root.add_child(a);a.setup(s.data.audio)
	a.music_on=true;a.effects_on=true
	a.activate()
	await process_frame
	check("public-domain prologue stream",a.started and a.music.stream!=null and a.music.stream.loop)
	a.item("glass");await process_frame
	check("glass material effect loaded",a.effects.stream!=null and a.effects.stream.resource_path.ends_with("glass.ogg"))
	a.action("box_left");await process_frame
	check("wood material effect loaded",a.effects.stream.resource_path.ends_with("wood.ogg"))
	a.toggle_music();check("music stop",not a.music_on and not a.music.playing)
	var n=load("res://ui/npc_performance.gd").new();root.add_child(n)
	n.configure(s.data.scenes.inn.npc_profiles);n.speak("mara",0.2)
	check("NPC talk begins",n.speaker=="mara")
	await create_timer(0.3).timeout
	check("NPC returns to idle",n.speaker.is_empty())
	a.queue_free();n.queue_free();await process_frame;print("Audio/NPC failures ",failed);quit(1 if failed else 0)
