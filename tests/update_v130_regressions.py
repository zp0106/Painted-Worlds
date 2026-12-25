from pathlib import Path
root=Path(__file__).parent
def change(n,fn):
 p=root/(n+'.gd');p.write_text(fn(p.read_text()))
def replace(s,a,b):
 assert a in s,a
 return s.replace(a,b)
def setup(s):
 # These historical tests were routing via clicking an old register, now
 # explicitly solve the newly introduced model during setup.
 s=s.replace('s.act("ledger");s.act("box_left")','s.act("ledger");s.complete_puzzle("deposit_deduction",load("res://core/puzzle_registry.gd").model("deposit_deduction").solution("deposit_deduction"));s.act("box_left")')
 s=s.replace('s.act("ledger")\n\ts.act("box_left")','s.act("ledger");s.complete_puzzle("deposit_deduction",load("res://core/puzzle_registry.gd").model("deposit_deduction").solution("deposit_deduction"))\n\ts.act("box_left")')
 return s
for n in ['v02_test','v03_test','v04_test','v06_test','v07_test']:change(n,setup)
def state(s):
 s=s.replace('not state.act("box_right").ok and not state.has_item("key")','state.act("box_right").ok and not state.has_item("key")')
 s=s.replace('not state.act("box_left").ok)','state.act("box_left").ok and not state.has_item("key"))')
 s=s.replace('check("ledger clues", state.act("ledger").ok)','check("ledger launches inference", state.act("ledger").get("kind")=="puzzle")\n\tvar m=load("res://core/puzzle_registry.gd").model("deposit_deduction")\n\tcheck("incorrect register entry denied",not state.complete_puzzle("deposit_deduction",m.initial("deposit_deduction")).ok)\n\tcheck("matching register solved",state.complete_puzzle("deposit_deduction",m.solution("deposit_deduction")).ok)')
 s=s.replace('"glass reveals signs"','"ordinary lamplight reveals signs"')
 return s
change('state_test',state)
def v04(s):
 s=s.replace('check("front combination rejected",not s.combine_pair("card","glass").ok)','check("wrong paired item cannot combine",not s.combine_pair("card","letter").ok)')
 return s
change('v04_test',v04)
def v06(s):
 s=s.replace('contains("蓝、金、绿")','contains("麦色压在夜空下缘")')
 s=s.replace('check("wrong face classified",not s.combine_pair("card","glass").ok)\n\ts.inspect_item("card","back")','check("optional inspection not required",s.can_inspect("card"))')
 return s
change('v06_test',v06)
def v07(s):
 return s.replace('check("actual card observation required",not s.combine_pair("glass","card").ok and not s.flags.has("pigment_seen"))','check("uncombined card does not leak answer",not s.flags.has("pigment_seen"))')
change('v07_test',v07)
def v08(s):
 s=s.replace('check("threshold cannot skip observations",not s.act("return_frame").ok)\n\ts.act("window_voice");s.act("empty_chair");check("return to frame",s.act("return_frame").ok and s.scene=="frame_back")','check("threshold does not force optional observations",s.act("return_frame").ok and s.scene=="frame_back")')
 s=s.replace('s.select("photo_left");check("second fragment acquired",s.act("album").ok and s.has_item("photo_right"))\n\tcheck("photo fragments create new item",s.combine_pair("photo_right","photo_left").ok and s.has_item("old_photo") and not s.has_item("photo_left"))','s.select("photo_left");check("actual fragment puzzle opens",s.act("album").get("kind")=="puzzle")\n\tvar photo_model=load("res://core/puzzle_registry.gd").model("photo_fragment")\n\tcheck("photo fragments create new item",s.complete_puzzle("photo_fragment",photo_model.solution("photo_fragment")).ok and s.has_item("old_photo") and not s.has_item("photo_left"))')
 return s
change('v08_test',v08)
def v09(s):
 s=s.replace('check("moon gate needs clue",not s.act("relief_moon").ok)\n s.act("relief");s.select("glass");check("glass reveals relief",s.act("relief").ok)','check("existing light reveals relief",s.act("relief").ok and s.flags.has("relief_revealed"))')
 s=s.replace('check("toolbox requires observation",not s.act("tool_drawer").ok)\n s.act("tool_record");check("mirror plate acquired",s.act("tool_drawer").ok','s.act("tool_record");check("mirror plate acquired without compulsory reading",s.act("tool_drawer").ok')
 s=s.replace('check("must listen before stepping through",not s.act("cross").ok)\n s.act("cross_voice");s.act("cross_mark");check("prologue complete",s.act("cross").ok','check("prologue complete without redundant gate",s.act("cross").ok')
 return s
change('v09_test',v09)
change('v092_test',lambda s:s.replace('check("not auto revealing clues "+scene_id,sc.get("guide_points",[]).is_empty())','check("guides restricted to actual ground evidence "+scene_id,sc.get("guide_points",[]).is_empty() or scene_id in ["c1_path","c1_rainhall"])'))
def v093(s):
 a='check("cannot blindly select right",not s.act("study_match_right").ok and s.scene=="studies")\n s.act("study_left");check("one observation still insufficient",not s.act("study_match_right").ok)\n s.act("study_right");check("wrong left remains blocked",not s.act("study_match_left").ok)'
 b='check("wrong left remains blocked without arbitrary observation gate",not s.act("study_match_left").ok and s.scene=="studies")'
 assert a in s;return s.replace(a,b)
change('v093_test',v093)
def v101(s):
 s=s.replace('check("one route requires footprint evidence",not s.act("fork_center").ok and s.scene=="c1_fork")\n s.act("fork_tracks")\n check("observations support correct physical path",s.act("fork_center").ok and s.scene=="c1_mill")','check("one real route directly traversable",s.act("fork_center").ok and s.scene=="c1_mill")')
 s=s.replace('check("photo alone cannot solve without independent evidence",not s.flags.has("c1_photo_matched"))','check("photo can match directly at the actual table",s.flags.has("c1_photo_matched"))')
 return s
change('v101_puzzles_test',v101)
change('v102_migration_test',lambda s:s.replace('and s.inventory==old.inventory)','and old.inventory.all(func(i):return s.inventory.has(i)))').replace('and s.inventory==old.inventory)','and s.has_item("mill_note") and old.inventory.all(func(i):return s.inventory.has(i)))'))
def v103(s):
 s=s.replace('check("hidden pigment still needs actual back-side evidence",not s.combine_pair("card","glass").ok)\n s.inspect_item("card","back");check("pigment works after turning card",s.combine_pair("card","glass").ok)','check("pigment filter works directly",s.combine_pair("card","glass").ok)\n check("pigment cannot be repeated",not s.combine_pair("card","glass").ok)')
 s=s.replace('check("single road still requires actual footprint observation",not s.act("fork_center").ok)\n s.act("fork_tracks");check("matching actual tracks allows the route",s.act("fork_center").ok and s.scene=="c1_mill")','check("single road does not require repetitive footprint observation",s.act("fork_center").ok and s.scene=="c1_mill")')
 return s
change('v103_interaction_test',v103)
change('v103_gm_ui_test',lambda s:s.replace('"V1.2"','"V1.3"').replace('"V1.1.2"','"V1.3"'))
def v10(s):
 s=s.replace('check("entry observation mandatory",not s.act("to_fork").ok)\n s.act("entry_frame");s.act("entry_tracks");check("entry to fork",s.act("to_fork").ok and s.scene=="c1_fork")\n check("blind route rejected",not s.act("fork_center").ok)\n s.act("fork_tracks");check("two adult tracks give legitimate path",s.act("fork_center").ok and s.scene=="c1_mill")','s.act("entry_tracks");check("entry to fork without mandatory landmark",s.act("to_fork").ok and s.scene=="c1_fork")\n check("single road directly traversable",s.act("fork_center").ok and s.scene=="c1_mill")')
 s=s.replace('check("blind track choice rejected",not s.act("real_track").ok)\n s.act("path_moon");s.act("path_shadow");s.act("path_warm");check("shadow path does not pass",not s.act("false_track").ok)\n check("real tracks continue",s.act("real_track").ok and s.scene=="c1_house")','check("track choice opens an evidence puzzle",s.act("real_track").get("kind")=="puzzle")\n var t=load("res://core/puzzle_registry.gd").model("trail_deduction")\n check("unsupported track choice rejected",not s.complete_puzzle("trail_deduction",t.initial("trail_deduction")).ok and not s.act("to_house").ok)\n check("shadow remains inspectable without advancing",s.act("false_track").ok and s.scene=="c1_path")\n check("real evidence supports route",s.complete_puzzle("trail_deduction",t.solution("trail_deduction")).ok and s.act("to_house").ok and s.scene=="c1_house")')
 s=s.replace('check("photo cannot bypass observation",not s.flags.has("c1_photo_matched"))','check("photo directly matches location",s.flags.has("c1_photo_matched"))')
 return s
change('v10_test',v10)
def integration(s):
 s=s.replace('s.restore(gm.solved[scene].duplicate(true));s.scene=scene','s.restore((entrances[scene] if action.has("item") else gm.solved[scene]).duplicate(true));s.scene=scene\n   if action.has("item"):s.select(action.item)')
 s=s.replace('check(s.restore(roundtrip) and s.puzzle_progress.get(id)==partial,"partial save roundtrip "+id)','check(s.restore(roundtrip) and s.puzzle_progress.get(id)==partial,"partial save roundtrip "+id)\n   if action.has("item"):s.select(action.item)')
 s=s.replace('check(count==6,"six principal puzzles across both released batches")','check(count==9,"nine principal puzzles across the released scenes")')
 return s
change('v110_puzzle_integration_test',integration)
def uiintegration(s):
 s=s.replace('game.state.restore(gm.solved[scene].duplicate(true));game.state.scene=scene','game.state.restore((fixtures[scene] if action.has("item") else gm.solved[scene]).duplicate(true));game.state.scene=scene\n   if action.has("item"):game.state.select(action.item)')
 return s
change('v110_puzzle_ui_integration_test',uiintegration)
change('v112_spatial_flow_test',lambda s:s.replace('check(s.act("bedroom_window").ok and s.current().art=="c1_bedroom_fixed.jpg"','s.select("window_latch");check(s.act("bedroom_window").ok and s.current().art=="c1_bedroom_fixed.jpg"'))
