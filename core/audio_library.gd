extends Node
## Audio configuration is per chapter and material, independent of scene logic.
var music:AudioStreamPlayer
var effects:AudioStreamPlayer
var config:Dictionary={}
var music_on:=true
var effects_on:=true
var started:=false
var loading:=false
var requested_chapter:=""
const PREFS="user://painted_audio.cfg"
func setup(data:Dictionary):
	config=data
	music=AudioStreamPlayer.new();music.volume_db=-13.0;add_child(music)
	effects=AudioStreamPlayer.new();effects.volume_db=-7.0;add_child(effects)
	var prefs=ConfigFile.new()
	if prefs.load(PREFS)==OK:
		music_on=prefs.get_value("audio","music",true)
		effects_on=prefs.get_value("audio","effects",true)
func activate(chapter:="prologue"):
	if not music_on or loading:return
	if started and chapter==requested_chapter:
		if music.stream and not music.playing:music.play()
		return
	requested_chapter=chapter
	var filename:String=config.get("music",{}).get(chapter,"")
	if filename.is_empty():return
	loading=true
	if OS.has_feature("web"):
		var url=JavaScriptBridge.eval("new URL('audio/'+ "+JSON.stringify(filename)+",document.baseURI).href")
		var http=HTTPRequest.new();add_child(http)
		http.request_completed.connect(func(result:int,code:int,_headers:PackedStringArray,body:PackedByteArray):
			loading=false
			if result==HTTPRequest.RESULT_SUCCESS and code==200:
				_play_music(AudioStreamOggVorbis.load_from_buffer(body))
			http.queue_free())
		if http.request(str(url))!=OK:
			loading=false;http.queue_free()
	else:
		loading=false;_play_music(load("res://assets/audio/"+filename))
func _play_music(stream:AudioStream):
	if stream==null:return
	if stream is AudioStreamOggVorbis:stream.loop=true
	music.stream=stream;started=true
	if music_on:music.play()
func play_material(id:String):
	if not effects_on or id.is_empty():return
	var path="res://assets/audio/"+id+".ogg"
	if not ResourceLoader.exists(path):return
	effects.stream=load(path);effects.play()
func item(id:String):
	activate();play_material(str(config.get("items",{}).get(id,"")))
func action(id:String):
	activate();play_material(str(config.get("actions",{}).get(id,"")))
func toggle_music():
	music_on=not music_on
	if music_on:
		if started and music.stream:music.play()
		else:activate()
	else:music.stop()
	_save()
func toggle_effects():
	effects_on=not effects_on
	if not effects_on:effects.stop()
	_save()
func _save():
	var p=ConfigFile.new();p.set_value("audio","music",music_on);p.set_value("audio","effects",effects_on);p.save(PREFS)
