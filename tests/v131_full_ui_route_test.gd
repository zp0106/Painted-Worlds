extends SceneTree
const Main=preload("res://ui/main.gd")
const Reg=preload("res://core/puzzle_registry.gd")
var fails=0
var count=0
func _initialize():call_deferred("run")
func check(ok:bool,msg:String):
 print("PASS " if ok else "FAIL ",msg)
 if not ok:fails+=1
func idle(game):
 var deadline=Time.get_ticks_msec()+4000
 while game.busy and Time.get_ticks_msec()<deadline:await process_frame
 await process_frame
func run():
 Engine.time_scale=16
 var viewport=Vector2(1212,560) if OS.get_environment("PW_UI_MOBILE")=="1" else Vector2(1000,560)
 root.size=Vector2i(viewport)
 var game=Main.new();game.size=viewport;root.add_child(game);await process_frame
 game.audio.music_on=false;game.audio.effects_on=false
 game._start_game();await idle(game)
 check(game.marks.get_index()>game.mechanism_layer.get_index(),"collectible layer above compartment state overlay")
 var route=[
  ["station",["use:letter:lamp","map_iris"]],
  ["inn",["mara","cabinet"]],
  ["cabinet",["puzzle:deposit_deduction","take_key","take_glass","take_card","street"]],
  ["street",["use:glass:lamp_post","use:key:door17"]],
  ["studio",["studies","pair:pigment_card","blue","gold","green","canvas"]],
  ["painting",["window"]],
  ["threshold",["window_voice","empty_chair","return_frame"]],
  ["frame_back",["wear_marks","latch_a","latch_b","latch_b","latch_b","latch_c","latch_c","frame_open","take_seal","take_photo_left","to_desk"]],
  ["desk",["portrait","pair:seal_letter","desk_note","to_album"]],
  ["album",["puzzleuse:photo_fragment:photo_left","take_old_photo","use:old_photo:show_mara","to_florist"]],
  ["florist",["herman","use:old_photo:herman","flower_receipt","inspect:old_photo:back","flower_iris","take_repair_key","to_lamp"]],
  ["lamp_repair",["use:repair_key:box_lock","take_lens","use:lamp_lens:lens_mount","reflector_mark","reflector","reflector","lamp_test","to_lane"]],
  ["lane",["use:glass:relief","relief_moon","take_brass_ring","to_tools"]],
  ["tools",["tool_record","tool_drawer","take_mirror_plate","pair:reflector_build","to_optics"]],
  ["optics",["optics_diagram","use:optical_reflector:optics_mount","optics_rotate","optics_test","to_studies"]],
  ["studies",["study_left","study_right","study_match_right"]],
  ["portal",["use:optical_reflector:dark_window","to_crossing"]],
  ["crossing",["cross_voice","cross_mark","cross"]],
  ["c1_entry",["entry_frame","entry_tracks","to_fork"]],
  ["c1_fork",["optional:fork_left","optional:fork_right","fork_tracks","fork_center"]],
  ["c1_mill",["mill_wings","mill_rope","mill_brake","mill_enter"]],
  ["c1_mill_inside",["inside_note","inside_rope","inside_hook","inside_brake","pair:mill_pull_build","use:mill_pull:inside_brake","inside_exit"]],
  ["c1_mill",["to_bridge"]],
  ["c1_bridge",["bridge_board","bridge_wedge","inspect:wood_wedge:front","use:wood_wedge:bridge_board","bridge_tracks","to_path"]],
  ["c1_path",["path_moon","path_shadow","path_warm","puzzleuse:trail_deduction:mill_note","to_house"]],
  ["c1_house",["house_shoes","house_window","house_knock"]],
  ["c1_porch",["porch_coats","porch_mara","to_kitchen"]],
  ["c1_kitchen",["kitchen_table","kitchen_cups","kitchen_chair","inspect:old_photo:front","use:old_photo:kitchen_table","stage_done"]],
  ["c1_living",["living_mara","living_empty_chair","to_window"]],
  ["c1_window",["window_wipe","window_latch","to_pantry"]],
  ["c1_pantry",["pantry_pages","take_blotter","puzzle:postmark","to_desk"]],
  ["c1_desk",["desk_ledger","puzzle:ledger","to_yard"]],
  ["c1_yard",["yard_well","yard_barrel","yard_cloth","to_workshop"]],
  ["c1_workshop",["workshop_record","workshop_driver","puzzle:workbench","take_window_latch","to_bedroom"]],
  ["c1_bedroom",["use:window_latch:bedroom_window","to_clock"]],
  ["c1_clock",["clock_note","puzzle:rainmemory","stage2_done"]],
  ["c1_rainhall",["rain_footprint","rain_envelope","to_hiddenroom"]],
  ["c1_hiddenroom",["hidden_curtain","pair:blot_notice","hidden_matches","use:matchbox:hidden_lamp","use:dry_notice:hidden_lamp","to_truth"]],
  ["c1_truth",["truth_notes","puzzle:truth","take_hospital_notice","to_farewell"]],
  ["c1_farewell",["farewell_mara","farewell_chair","to_returnpath"]],
  ["c1_returnpath",["to_exitframe"]],
  ["c1_exitframe",["use:flat_driver:exit_glass","puzzle:exitlight","to_realstudio"]],
  ["c1_realstudio",["real_canvas","use:old_photo:real_compare","to_realinn"]],
  ["c1_realinn",["real_cups","use:old_photo:real_mara","chapter1_done"]]
 ]

 for row in route:
  if game.state.scene!=row[0]:check(false,"expected "+row[0]+", got "+game.state.scene);break
  print("SCENE ",row[0])
  for op in row[1]:
   var parts=op.split(":");var target=op
   if parts[0]=="inspect":
    game._inspect(parts[1]);await process_frame
    game.state.inspect_item(parts[1],parts[2]);game._close_modal();await process_frame
    continue
   if parts[0]=="pair":
    var recipe=game.state.data.combinations.filter(func(r):return r.id==parts[1])[0]
    for requirement in recipe.get("requires",[]):
     if str(requirement).begins_with("inspected:"):
      var f=str(requirement).split(":")
      game._inspect(f[1]);await process_frame;game.state.inspect_item(f[1],f[2]);game._close_modal();await process_frame
    game._combine();await process_frame
    var bench=game.modal.get_child(game.modal.get_child_count()-1)
    bench._pick(recipe.items[0]);bench._pick(recipe.items[1]);bench._combine()
    var deadline=Time.get_ticks_msec()+4000
    while bench.locked and Time.get_ticks_msec()<deadline:await process_frame
    check(bench.outcome.get("ok",false),"combination "+parts[1]);game._close_modal();await process_frame
    continue
   if parts[0]=="optional":
    target=parts[1]
    if not game.state.current().hotspots.any(func(h):return h.id==target):continue
   elif parts[0]=="use":
    if game.state.selected!=parts[1]:game._select(parts[1])
    target=parts[2]
   elif parts[0] in ["puzzle","puzzleuse"]:
    if parts[0]=="puzzleuse" and game.state.selected!=parts[2]:game._select(parts[2])
    var p_action=game.state.current().hotspots.filter(func(h):return h.get("puzzle_id","")==parts[1])
    if p_action.is_empty():check(false,"missing puzzle "+parts[1]);break
    target=p_action[0].id
   elif not game.state.selected.is_empty():game._select(game.state.selected)
   var hits=game.state.current().hotspots.filter(func(h):return h.id==target)
   if hits.is_empty():check(false,"missing target "+target);break
   var r=hits[0].rect
   var pos=game.scene_origin+Vector2(r[0]+r[2]/2.0,r[1]+r[3]/2.0)*game.scene_scale
   # Send actual mouse events through the viewport instead of calling state.act.
   var down=InputEventMouseButton.new();down.position=pos;down.global_position=pos;down.button_index=MOUSE_BUTTON_LEFT;down.pressed=true
   root.push_input(down,true);await process_frame
   var up=down.duplicate();up.pressed=false;root.push_input(up,true);await idle(game)
   if parts[0] in ["puzzle","puzzleuse"]:
    check(game.active_puzzle_id==parts[1],"actual hit opens "+target)
    if game.active_puzzle_id!=parts[1]:break
    var view=game.modal.get_child(game.modal.get_child_count()-1)
    var solved=Reg.model(parts[1]).solution(parts[1])
    if parts[1]=="postmark":
     solved={"pieces":[2,0,3,1],"turns":[1,1,1,1]}
     view.setup(parts[1],game.size,solved,{})
     view.submit()
    else:view.completed.emit(parts[1],solved)
    await process_frame
    check(game.state.flags.has("puzzle_complete:"+parts[1]),"UI solves "+parts[1])
   else:
    check(not game.state.notice.is_empty() or hits[0].has("goto"),"actual target "+target)
   count+=1
  if fails>0:break
 check(game.state.flags.has("c1_chapter_done"),"actual scene route finishes first chapter")
 print("UI_ACTIONS ",count)
 game.free();quit(fails)
