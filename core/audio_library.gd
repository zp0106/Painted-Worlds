extends Node
## Chapter-aware local audio with gentle crossfades; sound effects never reset music.
var music:AudioStreamPlayer
var outgoing:AudioStreamPlayer
var effects:AudioStreamPlayer
var config:Dictionary={}
var music_on:=true
var effects_on:=true
var started:=false
var requested_chapter:="prologue"
var active_fade:Tween
const PREFS="user://painted_audio.cfg"
const MUSIC_DB=-13.0
const SILENT_DB=-48.0
func setup(data:Dictionary):
 config=data
 music=AudioStreamPlayer.new();music.volume_db=MUSIC_DB;add_child(music)
 outgoing=AudioStreamPlayer.new();outgoing.volume_db=SILENT_DB;add_child(outgoing)
 effects=AudioStreamPlayer.new();effects.volume_db=-7.0;add_child(effects)
 var prefs=ConfigFile.new()
 if prefs.load(PREFS)==OK:
  music_on=prefs.get_value("audio","music",true)
  effects_on=prefs.get_value("audio","effects",true)
func activate(chapter:=""):
 # Synchronous resource loading stays inside the game/gesture, not a separate download.
 if chapter.is_empty():chapter=requested_chapter
 var filename:String=config.get("music",{}).get(chapter,"")
 if filename.is_empty():return
 var path="res://assets/audio/"+filename
 requested_chapter=chapter
 if not music_on:return
 if started and music.stream and music.stream.resource_path==path:
  if not music.playing:music.play()
  return
 if not ResourceLoader.exists(path):
  push_warning("Missing chapter soundtrack: "+path);return
 var stream=load(path) as AudioStream
 if stream==null:return
 if stream is AudioStreamOggVorbis:stream.loop=true
 if active_fade and active_fade.is_valid():active_fade.kill()
 outgoing.stop()
 if music.playing:
  # Reuse two players, swap their roles, and fade on the entered chapter.
  var previous=music;music=outgoing;outgoing=previous
  outgoing.volume_db=MUSIC_DB
  music.stream=stream;music.volume_db=SILENT_DB;music.play()
  active_fade=create_tween()
  var incoming_player=music;var retiring_player=outgoing
  # Equal-power curve prevents the thin, near-silent midpoint of a linear dB fade.
  active_fade.tween_method(func(progress:float):
   incoming_player.volume_db=MUSIC_DB+linear_to_db(maxf(.0178,sin(progress*PI/2.0)))
   retiring_player.volume_db=MUSIC_DB+linear_to_db(maxf(.0178,cos(progress*PI/2.0))),0.0,1.0,2.6)
  var old_player=outgoing
  active_fade.finished.connect(func():old_player.stop();old_player.stream=null)
 else:
  music.stream=stream;music.volume_db=MUSIC_DB;music.play()
 started=true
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
  activate(requested_chapter)
 else:
  if active_fade and active_fade.is_valid():active_fade.kill()
  music.stop();outgoing.stop();music.volume_db=MUSIC_DB;outgoing.volume_db=SILENT_DB
 _save()
func toggle_effects():
 effects_on=not effects_on
 if not effects_on:effects.stop()
 _save()
func stop_playback():
 if active_fade and active_fade.is_valid():active_fade.kill()
 active_fade=null
 for player in [music,outgoing,effects]:
  if is_instance_valid(player):player.stop();player.stream=null
 started=false
 if is_instance_valid(music):music.volume_db=MUSIC_DB
 if is_instance_valid(outgoing):outgoing.volume_db=SILENT_DB
func _exit_tree():
 stop_playback()
func _save():
 var p=ConfigFile.new();p.set_value("audio","music",music_on);p.set_value("audio","effects",effects_on);p.save(PREFS)
